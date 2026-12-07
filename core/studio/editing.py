"""Da gravação ao projeto editável: folha de estilo, cortes, motion, som e legenda."""
from pathlib import Path
import math
import shutil
import tempfile
from .cutting import cut_plan
from .effects import REGISTRY
from .media import probe, run
from .project import init_project, state_documents
from .semantic import plan_visuals
from .sfx import LENGTHS, write_sfx
from .storage import digest, json_text, project_lock, read_json, transaction
from .styles import resolve_style
from .validation import schema_validate, validate_project

LIMIT = 100 * 1024 ** 2
TYPING = {"teclado", "maquina-de-escrever", "barra-de-comentario"}
HITS = {"contador", "cartoes-comparacao", "palavras-cineticas", "texto-atras", "gibi"}


def semantic_rules(sheet):
    motion = sheet["motion"]
    return {"conceitos": motion["conceitos"], "intervalo_minimo_s": motion["intervalo_minimo_s"], "maximo_por_minuto": motion["maximo_por_minuto"]}


def styled_cuts(video, transcript, sheet, angles=None):
    """Cortes com os enquadramentos da folha ou, com `angle-plan`, os desta gravação."""
    if not angles:
        framings = [{k: f[k] for k in ("nome", "escala", "x", "y")} for f in sheet["enquadramentos"]]
        return cut_plan(video, transcript, sheet["formato"]["fps"], sheet["corte"], framings)
    from .angles import apply_marks, check_angles
    cycle, named = check_angles(angles, sheet["formato"]["largura"], sheet["formato"]["altura"])
    return apply_marks(cut_plan(video, transcript, sheet["formato"]["fps"], sheet["corte"], cycle), angles, named)


def plan_edit(video, transcript, sheet="reels-educativo", identity="neutro-grafite", changes=None, cues=None, apps=None, broll=None, angles=None):
    """Plano completo sem criar arquivos. B-roll entra só na palavra indicada."""
    style = resolve_style(sheet, identity, changes)
    sheet = style["folha"]
    fps = sheet["formato"]["fps"]
    cuts = styled_cuts(video, transcript, sheet, angles)
    visuals = plan_visuals(cuts["words"], fps, cuts["duration_frames"], semantic_rules(sheet), cues, apps, style["opcoes_de_efeito"]) if cuts["words"] else {"fps": fps, "insercoes": [], "descartadas": [], "limitations": []}
    inserts = []
    from .semantic import _find
    for n, item in enumerate(broll or [], 1):
        if not isinstance(item, dict) or set(item) - {"arquivo", "ancora", "ocorrencia", "duracao_s", "origem", "licenca", "motivo"} or any(not item.get(k) for k in ("arquivo", "ancora", "origem", "licenca", "motivo")):
            raise ValueError("B-roll requer arquivo, ancora, origem, licenca e motivo")
        at = _find(cuts["words"], item["ancora"], item.get("ocorrencia", 1))[0]
        start = round(cuts["words"][at]["start"] * fps)
        end = min(cuts["duration_frames"], start + round(item.get("duracao_s", 2) * fps))
        if end <= start or any(start < i["end_frame"] and end > i["start_frame"] for i in inserts):
            raise ValueError(f"B-roll sem espaço ou sobreposto: {item['ancora']}")
        inserts.append({**item, "asset_id": f"broll{n:02}", "start_frame": start, "end_frame": end})
    # Trecho sem novidade visual: o agente decide por B-roll, motion ou silêncio.
    marks = sorted({0, cuts["duration_frames"], *(s["start_frame"] for s in cuts["segments"]), *(v for c in visuals["insercoes"] + inserts for v in (c["start_frame"], c["end_frame"])),
                    *(c["start_frame"] + round(v * fps) for c in visuals["insercoes"] for v in c["opcoes"].get("tempos", []))})
    limit = sheet["ritmo"]["novidade_maxima_s"] * fps
    quiet = [{"start_frame": a, "end_frame": b, "fala": " ".join(w["text"] for w in cuts["words"] if a / fps <= w["start"] < b / fps)} for a, b in zip(marks, marks[1:]) if b - a > limit]
    return {"style": style, "cuts": cuts, "visuals": visuals, "broll": inserts, "quiet": quiet}


def _scenes(plan):
    """Segmentos da gravação, abertos onde o B-roll cobre a imagem."""
    marks = sorted({v for s in plan["cuts"]["segments"] for v in (s["start_frame"], s["end_frame"])} | {v for b in plan["broll"] for v in (b["start_frame"], b["end_frame"])})
    scenes = []
    for start, end in zip(marks, marks[1:]):
        cover = next((b for b in plan["broll"] if b["start_frame"] <= start < b["end_frame"]), None)
        scene = {"id": f"s{len(scenes) + 1:03}", "start_frame": start, "end_frame": end}
        if cover:
            if scenes and scenes[-1].get("asset_id") == cover["asset_id"]:
                scenes[-1]["end_frame"] = end
                continue
            scene.update(source=cover["kind"], asset_id=cover["asset_id"], framing={"scale": 1, "x": .5, "y": .5}, notes="B-roll: " + cover["motivo"])
        else:
            segment = next(s for s in plan["cuts"]["segments"] if s["start_frame"] <= start < s["end_frame"])
            frame = segment["framing"]
            scene.update(source="video", asset_id="gravacao", source_in_frame=segment["source_in"] + start - segment["start_frame"], framing={"scale": frame["escala"], "x": frame["x"], "y": frame["y"]}, notes=f"{segment['id']}, plano {frame['nome']}" + (f": {segment['motivo']}" if segment.get("motivo") else ""))
        scenes.append(scene)
    for n, scene in enumerate(scenes, 1):
        scene["id"] = f"s{n:03}"
    return scenes


def _perspectives(plan):
    """Um evento de câmera por plano com giro; o B-roll fica como foi filmado."""
    events = []
    for scene in _scenes(plan):
        if scene["asset_id"] != "gravacao":
            continue
        frame = next(s["framing"] for s in plan["cuts"]["segments"] if s["start_frame"] <= scene["start_frame"] < s["end_frame"])
        if frame.get("giro") or frame.get("inclinacao"):
            events.append({"id": f"angulo{len(events) + 1:03}", "kind": "camera", "start_frame": scene["start_frame"], "end_frame": scene["end_frame"],
                           "params": {"effect": "angulo-virtual", "options": {"giro": frame["giro"], "inclinacao": frame["inclinacao"], "arco": False}}})
    return events


def _captions(plan, events, resolve):
    """Legenda sem colisão: move o componente; se não couber, move ou pausa a legenda (o SRT continua)."""
    from .effects.engine import footprint
    sheet, cuts, options = plan["style"]["folha"], plan["cuts"], plan["style"]["opcoes_de_efeito"]
    look, fps, total = sheet["legendas"], cuts["fps"], cuts["duration_frames"]
    size = sheet["formato"]["largura"], sheet["formato"]["altura"]
    half = .025 + look["tamanho"] * size[0] / size[1] if size[0] < size[1] else .025 + look["tamanho"]
    pieces = []
    for event in sorted((e for e in events if e["kind"] == "motion-graphic"), key=lambda e: e["start_frame"]):
        name, chosen = event["params"]["effect"], event["params"]["options"]
        if name == "palavras-cineticas":  # Já escreve a fala inteira na tela.
            pieces.append((event["start_frame"], event["end_frame"], None))
            continue
        box = footprint(event, *size, fps, resolve)
        if not box or box[1] <= look["y"] - half or box[0] >= look["y"] + half:
            continue
        current = chosen.get("y", REGISTRY[name].params["y"].default if "y" in REGISTRY[name].params else None)
        moves = [look["y"] + half - box[0], look["y"] - half - box[1]]
        moves = [m for m in moves if abs(m) <= .15 and box[0] + m >= .05 and box[1] + m <= .93]
        if current is not None and "y" not in chosen and moves:
            chosen["y"] = round(current + min(moves, key=abs), 3)
            continue
        spots = [y for y in (box[1] + half, box[0] - half) if .58 <= y <= .93]  # Acima disso fica o rosto no plano vertical.
        plan.setdefault("caption_moves", []).append({"efeito": name, "start_frame": event["start_frame"], "legenda_y": round(spots[0], 3) if spots else None})
        pieces.append((event["start_frame"], event["end_frame"], spots[0] if spots else None))
    result, at = [], 0
    for a, b, y in pieces + [(total, total, None)]:
        for start, end, place in ((at, a, look["y"]), (a, b, y)):
            said = [w for w in cuts["words"] if start / fps <= (w["start"] + w["end"]) / 2 < end / fps]
            if place is None or not said or end - start < 2:
                continue
            words = [{"text": w["text"], "start": round(max(0, w["start"] - start / fps), 3), "end": round(min(end / fps, w["end"]) - start / fps, 3)} for w in said]
            result.append({"id": f"legenda{len(result) + 1:03}", "kind": "motion-graphic", "start_frame": start, "end_frame": end, "params": {"effect": "legenda-palavra",
                "options": {**options, "palavras": words, "por_grupo": look["palavras_por_grupo"], "y": round(place, 3), "tamanho": look["tamanho"], "realce": look["realce"], "maiusculas": look["maiusculas"]}}})
        at = max(at, b)
    return result


def _events(plan, available, resolve):
    sheet, cuts, options = plan["style"]["folha"], plan["cuts"], plan["style"]["opcoes_de_efeito"]
    fps, total = cuts["fps"], cuts["duration_frames"]
    sounds, events, cues = sheet["efeitos_sonoros"], [], []
    # Divisões de plano longo continuam a mesma fala: um evento só, sem emenda.
    speech = []
    for s in cuts["segments"]:
        if speech and speech[-1]["source_out"] == s["source_in"]:
            speech[-1].update(source_out=s["source_out"], end_frame=s["end_frame"])
        else:
            speech.append(dict(s))
    for n, s in enumerate(speech, 1):
        events.append({"id": f"voz{n:03}", "kind": "narration", "start_frame": s["start_frame"], "end_frame": s["end_frame"], "asset_id": "voz", "params": {"gain_db": 0, "source_in_frame": s["source_in"], "fade_ms": 8}})
    for n, item in enumerate(plan["visuals"]["insercoes"], 1):
        events.append({"id": f"motion{n:03}", "kind": "motion-graphic", "start_frame": item["start_frame"], "end_frame": item["end_frame"],
                       "params": {"effect": item["efeito"], "options": item["opcoes"], **{k: item[k] for k in ("matte_asset", "plate_asset") if k in item}}})
        role = "digitacao" if item["efeito"] in TYPING else "impacto" if item["efeito"] in HITS else "entrada_de_item"
        cues.append((sounds[role], item["start_frame"]))
        if role == "entrada_de_item":
            cues += [(sounds[role], item["start_frame"] + round(v * fps)) for v in item["opcoes"].get("tempos", [])[1:]]
        elif role == "digitacao":
            text = item["opcoes"].get("texto") or item["opcoes"].get("palavra") or ""
            first, step = {"teclado": (.35, .09), "barra-de-comentario": (.25, .08)}.get(item["efeito"], (0, item["opcoes"].get("duracao_digitacao", 1) / max(1, len(text))))
            cues += [(sounds[role], item["start_frame"] + round((first + step * k) * fps)) for k in range(0, min(len(text), 30), 1 if step * fps >= 2 else 2)]
    for n, b in enumerate(plan["broll"]):
        cues.append((sounds["troca_de_plano"], b["start_frame"]))
    busy = sorted([(e["start_frame"], e["end_frame"]) for e in events if e["kind"] == "motion-graphic"] + [(b["start_frame"], b["end_frame"]) for b in plan["broll"]])
    for c in cuts["cover"]:
        # Cobre o que sobra entre inserções; trecho curto ou sem fala fica para o agente.
        free, at = [], c["start_frame"]
        for a, b in busy + [(c["end_frame"], c["end_frame"])]:
            if min(a, c["end_frame"]) - at >= fps * .6:
                free.append((at, min(a, c["end_frame"])))
            at = max(at, b)
        for a, b in free:
            said = [w for w in cuts["words"] if a / fps - .05 <= w["start"] < b / fps]
            if not said:
                continue
            size = math.ceil(len(said) / min(4, len(said)))
            blocks = [said[k:k + size] for k in range(0, len(said), size)]
            words = [{"text": " ".join(w["text"] for w in v).strip(" ,;:."), "start": max(0, round(v[0]["start"] - a / fps, 3)), "end": max(0, round(v[-1]["end"] - a / fps, 3))} for v in blocks]
            c.setdefault("coberto", []).append([a, b])
            events.append({"id": f"cobertura{sum(e['id'].startswith('cobertura') for e in events) + 1:03}", "kind": "motion-graphic", "start_frame": a, "end_frame": b, "params": {"effect": "palavras-cineticas", "options": {**options, "palavras": words}}})
    events += _perspectives(plan)
    if sheet["legendas"]["ativas"] and cuts["words"]:
        events += _captions(plan, events, resolve)
    from .effects.text import _groups
    for n, group in enumerate(_groups(cuts["words"], 7), 1):
        a = min(total - 1, round(group[0]["start"] * fps))
        b = min(total, max(a + 1, round(group[-1]["end"] * fps)))
        events.append({"id": f"leg{n:03}", "kind": "subtitle", "start_frame": a, "end_frame": b, "params": {"text": " ".join(w["text"] for w in group), "burn_in": False}})
    last = {}
    for name, start in sorted(cues, key=lambda c: c[1]):
        length = math.floor(LENGTHS.get(name, 0) * fps)
        if name == "nenhum" or name not in available or length < 1 or start + length > total or start - last.get(name, -99) < 2:
            continue
        last[name] = start
        events.append({"id": f"sfx{sum(last_kind['kind'] == 'sfx' for last_kind in events) + 1:03}", "kind": "sfx", "start_frame": start, "end_frame": start + length, "asset_id": f"sfx-{name}", "params": {"gain_db": sounds["ganho_db"]}})
    return events


def storyboard(title, plan, timeline):
    sheet, cuts, fps = plan["style"]["folha"], plan["cuts"], timeline["fps"]
    clock = lambda frame: f"{frame / fps:.2f}s"
    rows = []
    for s in timeline["scenes"]:
        said = " ".join(w["text"] for w in cuts["words"] if s["start_frame"] / fps <= (w["start"] + w["end"]) / 2 < s["end_frame"] / fps)
        shown = ", ".join(f"{v['efeito']} ({v['motivo']})" for v in plan["visuals"]["insercoes"] if v["start_frame"] < s["end_frame"] and v["end_frame"] > s["start_frame"])
        rows.append(f"| {s['id']} | {clock(s['start_frame'])}–{clock(s['end_frame'])} | {s['notes']} | {said or '—'} | {shown or '—'} |")
    lines = [f"# Storyboard proposto — {title}", "", "Não aprovado. Gerado a partir da gravação; revise antes de apresentar ao usuário.", "",
        f"Folha: `{sheet['id']}` · Identidade: `{plan['style']['identidade']['id']}` · {timeline['resolution']['width']}×{timeline['resolution']['height']} · {fps} fps · {clock(timeline['duration_frames'])}, de {clock(cuts['source_frames'])} gravados.", "",
        "| Cena | Tempo | Plano | Fala | Motion e motivo |", "|---|---|---|---|---|", *rows, "", "## Retirado da gravação", ""]
    lines += [f"- {r['source_in'] / fps:.2f}–{r['source_out'] / fps:.2f}s: {r['reason']}" + (f" — “{r['text']}”" if r["text"] else "") for r in cuts["removed"]] or ["- Nada."]
    pending = [f"- Ouvir {r['start']:.2f}s da gravação ({r['kind']}): “{r['text']}”" for r in cuts["review"]]
    pending += [f"- {clock(c['start_frame'])}–{clock(c['end_frame'])}: imagem com problema ({c['kind']}), " + ("texto cinético cobre " + ", ".join(f"{clock(a)}–{clock(b)}" for a, b in c["coberto"]) + "; confira o restante" if c.get("coberto") else "sem cobertura própria") for c in cuts["cover"]]
    pending += [f"- {clock(q['start_frame'])}–{clock(q['end_frame'])}: sem novidade visual; decidir entre B-roll, motion ou manter. Fala: “{q['fala']}”" for q in plan["quiet"]]
    pending += [f"- {clock(m['start_frame'])}: legenda " + (f"desviada para y={m['legenda_y']}" if m["legenda_y"] else "pausada") + f" durante {m['efeito']}" for m in plan.get("caption_moves", [])]
    pending += [f"- Inserção descartada, {v['efeito']} em “{v['fala']}”: {v['descartado_por']}" for v in plan["visuals"]["descartadas"]] + [f"- {w}" for w in cuts["warnings"]]
    lines += ["", "## Para decidir", "", *(pending or ["- Nada pendente pelas regras; a revisão de sentido continua necessária."]), "", "## Direção da folha", "",
        f"- Gancho: {sheet['gancho']}", f"- Encerramento: {sheet['encerramento']}", f"- CTA: {sheet['cta']}", f"- Câmera: {sheet['camera']}", f"- Trilha: {sheet['trilha']['descricao']}", "", "## Conferência", "", *(f"- [ ] {q}" for q in sheet["qualidade"]), ""]
    return "\n".join(lines)


def init_edit(base, slug, title, video, transcript, origin, license, sheet="reels-educativo", identity="neutro-grafite", changes=None, cues=None, apps=None, broll=None, angles=None):
    """Cria uma produção com timeline pronta para preview. O original não é alterado."""
    video = Path(video).resolve(strict=True)
    if not origin.strip() or not license.strip():
        raise ValueError("Informe origem e licença da gravação; use unknown para registrar incerteza")
    if not any(s["codec_type"] == "video" for s in probe(video)["streams"]):
        raise ValueError("Gravação precisa conter vídeo")
    pictures = {f"app{n:02}": Path(path).resolve(strict=True) for n, path in enumerate((apps or {}).values(), 1)}
    plan = plan_edit(video, transcript, sheet, identity, changes, cues, dict(zip(apps or {}, pictures)), broll, angles)
    sheet = plan["style"]["folha"]
    if any(k in v for v in plan["visuals"]["insercoes"] for k in ("matte_asset", "plate_asset")):
        raise ValueError("Máscara deve acompanhar a imagem já cortada e reenquadrada: gere o preview, extraia a máscara dele e acrescente o evento à timeline")
    if plan["cuts"]["duration_frames"] > 120 * plan["cuts"]["fps"]:
        raise ValueError("A edição passa de 120 segundos, limite do renderizador; divida a gravação em partes")
    for item in plan["broll"]:
        item["kind"] = "image" if Path(item["arquivo"]).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} else "video"
        if item["kind"] == "video" and float(probe(item["arquivo"])["format"]["duration"]) * plan["cuts"]["fps"] + 1 < item["end_frame"] - item["start_frame"]:
            raise ValueError(f"B-roll menor que o trecho: {item['arquivo']}")
    files = [("gravacao", "video", video, origin, license)] + [(k, "image", v, "Captura fornecida para esta produção", license) for k, v in pictures.items()]
    files += [(i["asset_id"], i["kind"], Path(i["arquivo"]).resolve(strict=True), i["origem"], i["licenca"]) for i in plan["broll"]]
    for _, _, path, _, _ in files:
        if path.stat().st_size > LIMIT:
            raise ValueError(f"{path.name} passa de 100 MiB; gere uma cópia leve antes de importar")
    names = {v for k, v in sheet["efeitos_sonoros"].items() if k != "ganho_db" and v != "nenhum"}
    timeline = {"schema_version": "1.0", "project_id": slug, "fps": plan["cuts"]["fps"], "resolution": {"width": sheet["formato"]["largura"], "height": sheet["formato"]["altura"]},
                "duration_frames": plan["cuts"]["duration_frames"], "scenes": _scenes(plan), "events": _events(plan, names, {id: path for id, _, path, _, _ in files}.__getitem__)}
    schema_validate(timeline, "timeline")
    used = {e.get("asset_id") for e in timeline["events"]}
    with tempfile.TemporaryDirectory(prefix="studio-edit-") as temp:
        voice = Path(temp) / "voz.wav"
        seconds = plan["cuts"]["source_frames"] / plan["cuts"]["fps"]
        run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(video), "-vn", "-ac", "1", "-ar", "48000", "-af", f"apad=whole_dur={seconds + .1}", str(voice)], timeout=300)
        files.append(("voz", "audio", voice, "Áudio extraído de gravacao", license))
        for name in sorted(names):
            if f"sfx-{name}" in used:
                write_sfx(name, Path(temp) / f"{name}.wav")
                files.append((f"sfx-{name}", "audio", Path(temp) / f"{name}.wav", "Sintetizado por core/studio/sfx.py", "Criação própria do estúdio"))
        project = init_project(base, slug, title, f"Edição de {video.name} com a folha {sheet['id']}.")
        assets = []
        for id, kind, path, source, rights in files:
            target = project / "media" / f"{id}{path.suffix.lower()}"
            shutil.copyfile(path, target)
            assets.append({"id": id, "kind": kind, "path": f"media/{target.name}", "sha256": digest(target), "source": source, "license": rights})
    manifest = read_json(project / "manifest.json")
    manifest["next_action"] = "Revisar cortes, motivos do motion e pendências do storyboard; gerar preview e apresentar ao usuário."
    with project_lock(project):
        transaction(project, {"timeline.json": json_text(timeline), "manifest.json": json_text(manifest), "assets.json": json_text({"schema_version": "1.0", "project_id": slug, "assets": assets}),
            "edit-plan.json": json_text(plan), "storyboard/STORYBOARD.md": storyboard(title, plan, timeline), **state_documents(manifest)})
    validate_project(project)
    return {"project": str(project), "sheet": sheet["id"], "source_seconds": round(plan["cuts"]["source_frames"] / timeline["fps"], 2), "edited_seconds": round(timeline["duration_frames"] / timeline["fps"], 2),
            "cuts": len(plan["cuts"]["removed"]), "motion": len(plan["visuals"]["insercoes"]), "to_review": len(plan["cuts"]["review"]) + len(plan["quiet"]), "approval": "pending", "next": f"python3 -m studio render {project}"}
