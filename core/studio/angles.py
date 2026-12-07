"""Uma gravação de câmera parada, vários ângulos.

`angle_plan` calcula recortes a partir da posição do rosto e roda localmente.
`refilm_plan` só prepara trechos e prompts para um modelo de vídeo externo:
nada é enviado e nenhum custo é gerado aqui.
"""
from itertools import permutations
from pathlib import Path
import math
import os
import tempfile
from PIL import Image, ImageDraw
from .cutting import _words, envelope, speech_regions
from .media import probe, run
from .storage import json_text

# Altura do rosto no quadro, posição do rosto no quadro e perspectiva em graus.
SHOTS = {
    "medio": {"rosto": .2, "em": (.5, .32), "giro": 0, "inclinacao": 0, "quando": "explicação"},
    "close": {"rosto": .36, "em": (.5, .4), "giro": 0, "inclinacao": 0, "quando": "ênfase e opinião"},
    "lateral-esquerda": {"rosto": .24, "em": (.62, .34), "giro": -7, "inclinacao": 0, "quando": "mudança de argumento"},
    "lateral-direita": {"rosto": .24, "em": (.38, .34), "giro": 7, "inclinacao": 0, "quando": "contraponto"},
    "de-cima": {"rosto": .16, "em": (.5, .36), "giro": 0, "inclinacao": 8, "quando": "comentário à parte"},
    "maos": {"quando": "gesto ou objeto citado na fala", "giro": 0, "inclinacao": 0},
}
ORDER = ("aberto", "close", "lateral-esquerda", "maos", "medio", "lateral-direita", "de-cima")
SOFT, LIMIT = 1.35, 2.0


def _box(box, name):
    if len(box) != 4 or any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in box) or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        raise ValueError(f"{name}: use x0,y0,x1,y1 entre 0 e 1")
    return [float(v) for v in box]


def picture_size(video):
    """Tamanho como aparece na tela, já com a rotação de vídeo de celular."""
    stream = next((s for s in probe(video)["streams"] if s["codec_type"] == "video"), None)
    if not stream:
        raise ValueError("Arquivo sem vídeo")
    turn = next((d["rotation"] for d in stream.get("side_data_list", []) if "rotation" in d), stream.get("tags", {}).get("rotate", 0))
    size = stream["width"], stream["height"]
    return size[::-1] if round(abs(float(turn))) % 180 == 90 else size


def framings(source, output, face, hands=None, path=None, limit=LIMIT):
    """Recortes no formato de `scene.framing`. `path` são os centros do rosto ao longo do tempo."""
    (iw, ih), (ow, oh) = source, output
    face = _box(face, "rosto")
    full = min(iw, ih * ow / oh), min(ih, iw * oh / ow)
    fx, fy, fh = (face[0] + face[2]) / 2 * iw, (face[1] + face[3]) / 2 * ih, (face[3] - face[1]) * ih
    centers = [(x * iw, y * ih) for x, y in path or []] or [(fx, fy)]
    half = (face[2] - face[0]) * iw / 2, fh / 2
    kept, dropped = [], []

    def build(name, scale, x, y, shot):
        cw, ch = full[0] / scale, full[1] / scale
        left, top = min(max(0, x - cw / 2), iw - cw), min(max(0, y - ch / 2), ih - ch)
        return {"nome": name, "escala": round(scale, 4), "x": round(left / (iw - cw), 4) if iw - cw > .5 else .5, "y": round(top / (ih - ch), 4) if ih - ch > .5 else .5,
                "giro": shot["giro"], "inclinacao": shot["inclinacao"], "quando": shot["quando"], "ampliacao": round(ow / cw, 2),
                "recorte": [round(v) for v in (left, top, left + cw, top + ch)]}
    for name in ORDER:
        if name == "aberto":
            item = build(name, 1, fx, ih / 2 if full[1] >= ih - .5 else fy + full[1] * .12, {"giro": 0, "inclinacao": 0, "quando": "contexto e gesto"})
        elif name == "maos":
            if not hands:
                continue
            h = _box(hands, "mãos")
            item = build(name, min(full[0] / ((h[2] - h[0]) * iw * 1.25), full[1] / ((h[3] - h[1]) * ih * 1.25)), (h[0] + h[2]) / 2 * iw, (h[1] + h[3]) / 2 * ih, SHOTS[name])
        else:
            shot = SHOTS[name]
            scale = shot["rosto"] * full[1] / fh
            item = build(name, scale, fx + (.5 - shot["em"][0]) * full[0] / scale, fy + (.5 - shot["em"][1]) * full[1] / scale, shot)
        reason = None
        l, t, r, b = item["recorte"]
        if item["escala"] < 1:
            reason = "a gravação já é mais fechada que este plano"
        elif item["ampliacao"] > limit and name != "aberto":
            reason = f"ampliaria {item['ampliacao']}× e perderia nitidez"
        else:
            for other in kept:
                ratio = max(item["escala"], other["escala"]) / min(item["escala"], other["escala"])
                shift = math.hypot((l + r - sum(other["recorte"][::2])) / 2, (t + b - sum(other["recorte"][1::2])) / 2) / (r - l)
                if ratio < 1.2 and shift < .18:
                    reason = f"parecido demais com {other['nome']}; o corte pareceria um salto"
        if reason:
            dropped.append({"nome": name, "motivo": reason})
            continue
        item["nitidez"] = "boa" if item["ampliacao"] <= 1 else "aceitável" if item["ampliacao"] <= SOFT else "macia"
        if name != "maos":
            out = sum(not (l <= x - half[0] and x + half[0] <= r and t <= y - half[1] and y + half[1] <= b) for x, y in centers)
            item["rosto_fora"] = round(out / len(centers), 3)
        kept.append(item)
    # Vizinhos na sequência, inclusive ao recomeçar, precisam ser planos distintos.
    def contrast(a, b):
        return abs(math.log(a["escala"] / b["escala"])) + abs(a["giro"] - b["giro"]) / 60 + abs(a["inclinacao"] - b["inclinacao"]) / 60
    cycle = [k for k in kept[1:] if k["nome"] != "maos"]
    best = max(permutations(cycle), key=lambda order: min(contrast(a, b) for a, b in zip((kept[0], *order), (*order, kept[0]))))
    # As mãos só aparecem quando a fala pede: entram por marca, nunca por rodízio.
    return [kept[0], *best, *({**k, "so_por_marca": True} for k in kept if k["nome"] == "maos")], dropped


def angle_plan(video, face, hands=None, width=1080, height=1920, at=0.0, limit=LIMIT, follow=True, sheet=None):
    """Plano revisável; com `sheet`, grava uma folha de contato dos recortes."""
    source = picture_size(video)
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 32 for v in (width, height)) or not 1 <= limit <= 4:
        raise ValueError("Tamanho de saída ou limite de ampliação inválido")
    duration = float(probe(video)["format"]["duration"])
    if not 0 <= at < duration:
        raise ValueError("Instante do rosto fora do vídeo")
    warnings, path = [], None
    if follow and duration - at > .5:
        from .effects import track_video
        seconds = min(60, duration - at)
        try:
            tracked = track_video(video, _box(face, "rosto"), seconds, at, 10)
            path = tracked["points"]
            if len(tracked["lost_frames"]) > len(path) * .1:
                warnings.append("O rastreamento perdeu o rosto em parte do trecho; confira os recortes em vários momentos.")
        except ValueError as exc:
            warnings.append(f"Movimento do rosto não medido: {exc}")
        if at or duration - at > 60:
            warnings.append(f"Movimento do rosto medido só de {at:g}s a {at + seconds:g}s.")
    shots, dropped = framings(source, (width, height), face, hands, path, limit)
    warnings += [f"{s['nome']}: o rosto sai do recorte em {s['rosto_fora']:.0%} do trecho medido." for s in shots if s.get("rosto_fora")]
    warnings += [f"{s['nome']}: ampliação de {s['ampliacao']}×, imagem macia; use em trechos curtos ou grave mais perto." for s in shots if s["nitidez"] == "macia"]
    if sum(not s.get("so_por_marca") for s in shots) < 3:
        warnings.append("Menos de três planos distintos: grave mais aberto ou em resolução maior.")
    if sheet:
        _contact(video, at, shots, width, height, Path(sheet))
    return {"tipo": "angulos", "origem": {"arquivo": Path(video).name, "largura": source[0], "altura": source[1]}, "saida": {"largura": width, "altura": height},
            "enquadramentos": shots, "marcas": [], "descartados": dropped, "warnings": warnings, **({"folha_de_contato": str(sheet)} if sheet else {}),
            "limitations": ["Recortes de uma só câmera: mudam distância e perspectiva aparente, sem mostrar o que a câmera não viu.", "O rosto é marcado por quem edita; não há detecção automática."]}


def check_angles(plan, width, height):
    """Planos do rodízio e planos por nome; recusa arquivo feito para outro formato."""
    if not isinstance(plan, dict) or plan.get("tipo") != "angulos" or not plan.get("enquadramentos"):
        raise ValueError("Arquivo de ângulos inválido; gere com angle-plan")
    out = plan["saida"]
    if abs(out["largura"] / out["altura"] - width / height) > .005:
        raise ValueError(f"Ângulos calculados para {out['largura']}×{out['altura']}; refaça angle-plan em {width}×{height}")
    cycle, named = [], {}
    for item in plan["enquadramentos"]:
        values = [item.get(k) for k in ("escala", "x", "y", "giro", "inclinacao")]
        if not isinstance(item.get("nome"), str) or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values) or values[0] < 1 or not (0 <= values[1] <= 1 and 0 <= values[2] <= 1) or max(map(abs, values[3:])) > 15:
            raise ValueError("Enquadramento inválido no arquivo de ângulos")
        named[item["nome"]] = {k: item[k] for k in ("nome", "escala", "x", "y", "giro", "inclinacao")}
        if not item.get("so_por_marca"):
            cycle.append(named[item["nome"]])
    if not cycle:
        raise ValueError("Arquivo de ângulos sem plano para o rodízio")
    return cycle, named


def apply_marks(cuts, plan, named):
    """Troca o plano do segmento em que a âncora é dita; cada marca precisa de motivo."""
    from .semantic import _find
    for mark in plan.get("marcas", []):
        if not isinstance(mark, dict) or set(mark) - {"ancora", "ocorrencia", "plano", "motivo"} or any(not mark.get(k) for k in ("ancora", "plano", "motivo")):
            raise ValueError("Marca de ângulo requer ancora, plano e motivo")
        if mark["plano"] not in named:
            raise ValueError(f"Plano inexistente: {mark['plano']}; disponíveis: " + ", ".join(named))
        word = cuts["words"][_find(cuts["words"], mark["ancora"], mark.get("ocorrencia", 1))[0]]
        frame = min((word["start"] + word["end"]) / 2 * cuts["fps"], cuts["duration_frames"] - 1)
        segment = next(s for s in cuts["segments"] if s["start_frame"] <= frame < s["end_frame"])
        segment.update(framing=named[mark["plano"]], motivo=mark["motivo"])
    return cuts


def _contact(video, at, shots, width, height, output):
    from .effects.camera import tilt
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(prefix="studio-angulos-") as temp:
        still = Path(temp) / "frame.png"
        run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(at), "-i", str(Path(video).resolve(strict=True)), "-frames:v", "1", str(still)])
        with Image.open(still) as opened:
            frame = opened.convert("RGB")
        cell = 300, round(300 * height / width)
        page = Image.new("RGB", ((cell[0] + 12) * len(shots) + 12, cell[1] + 60), "#14181f")
        draw = ImageDraw.Draw(page)
        from .effects.base import font
        for n, shot in enumerate(shots):
            x = 12 + n * (cell[0] + 12)
            page.paste(tilt(frame.resize(cell, Image.Resampling.LANCZOS, box=shot["recorte"]), shot["giro"], shot["inclinacao"]), (x, 12))
            draw.text((x, cell[1] + 20), f"{n + 1}. {shot['nome']} · {shot['ampliacao']}×", font=font(19), fill="#f6f4ee")
        page.save(output, quality=88)


# Refilmagem por IA: só preparação -------------------------------------------

CAMERAS = {
    "aberto": "frontal wide shot, eye level, whole body visible, static tripod",
    "medio-lateral": "medium shot from the side, about 45 degrees to the left of the subject, eye level",
    "plongee": "high-angle shot from above, camera looking down at the subject",
    "close": "extreme close-up of the face, shallow depth of field",
    "maos": "close-up of the hands, then a slow pull-back to a medium shot",
    "arco": "slow arc from the left side to the front of the subject",
    "contra-plongee": "low-angle shot, camera slightly below the chest looking up",
}
DEFAULT_CAMERAS = ("medio-lateral", "plongee", "close", "maos")

# Modelo aberto, na GPU do usuário: LTX-2.3 com a LoRA CrossView de Cseti, pelo WanGP.
# O vocabulário é fixo e cada geração tem uma câmera só; passos pequenos são os confiáveis.
CROSSVIEW = {
    "lateral-esquerda": "slightly to the left, same height, same distance", "lateral-direita": "slightly to the right, same height, same distance",
    "medio-lateral": "to the left, same height, same distance", "plongee": "same angle, higher, same distance",
    "contra-plongee": "same angle, lower, same distance", "close": "same angle, same height, closer", "aberto": "same angle, same height, further",
}
CROSSVIEW_CAMERAS = ("lateral-esquerda", "close", "lateral-direita")
CROSSVIEW_LORA = "LTX2.3-22B_IC-LoRA-CrossView-Prompt_v0.9_13700.safetensors"
CROSSVIEW_FPS = 24


def split_take(duration, pauses, shortest=10.0, longest=20.0):
    """Trechos entre `shortest` e `longest`, cortados no meio da maior pausa próxima."""
    if not 0 < shortest or longest < 2 * shortest:
        raise ValueError("O trecho máximo deve ter ao menos o dobro do mínimo")
    result, at = [], 0.0
    while duration - at > longest:
        low, high = at + shortest, min(at + longest, duration - shortest)
        options = [(b - a, (a + b) / 2) for a, b in pauses if low <= (a + b) / 2 <= high]
        cut = max(options)[1] if options else high
        result.append({"start": round(at, 3), "end": round(cut, 3), "em_pausa": bool(options)})
        at = cut
    result.append({"start": round(at, 3), "end": round(duration, 3), "em_pausa": True})
    return result


def prompt(length, shots, people="the same person", changes="", actions=()):
    """Prompt em inglês: mesma atuação, outra câmera, linha do tempo em segundos."""
    lines = ["Re-shoot this exact take with a different virtual camera. The reference video is the performance; only the items listed below change.",
             f"Keep {people}: same face, hair, accessories, clothes, voice and speech.",
             "Time lock: second N of the output is second N of the reference. Every gesture, head movement and mouth movement happens at the same instant.",
             "Keep the same room, props and light." if not changes else f"Requested change: {changes}. Keep everything else the same.",
             "No new people, no on-screen text, no logos, no music."]
    lines += [f"At {at:g}s in the reference: {what}. Keep it at {at:g}s." for at, what in actions]
    lines.append("Camera timeline:")
    lines += [f"{a:g}-{b:g}s: {CAMERAS[name]}." for a, b, name in shots]
    lines.append(f"Total length: {length:g}s.")
    return "\n".join(lines)


def crossview_settings(name, camera, frames, width, height):
    """Ajustes no formato do WanGP. `video_guide` recebe o caminho completo na hora de rodar."""
    return {"model_type": "ltx2_22B_distilled_gguf_q4_k_m", "prompt": f"crossview. new camera angle: {CROSSVIEW[camera]}.", "video_prompt_type": "VG", "video_guide": f"{name}.mp4",
            "activated_loras": [CROSSVIEW_LORA], "loras_multipliers": "1.3", "num_inference_steps": 8, "video_length": frames, "force_fps": str(CROSSVIEW_FPS), "resolution": f"{width}x{height}", "seed": 7}


def crossview_plan(video, output, transcript=None, cameras=CROSSVIEW_CAMERAS, shortest=2.5, longest=5.0, side=960):
    """Trechos curtos, uma câmera em cada, para `scripts/refilm_local.py` rodar no PC com GPU."""
    video, output = Path(video).resolve(strict=True), Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("Pasta de saída deve ter um diretório pai existente")
    if not cameras or set(cameras) - set(CROSSVIEW):
        raise ValueError("Câmeras do modelo local: " + ", ".join(CROSSVIEW))
    if isinstance(side, bool) or not isinstance(side, int) or not 320 <= side <= 1280:
        raise ValueError("Lado maior entre 320 e 1280 pixels")
    info = probe(video)
    if {"video", "audio"} - {s["codec_type"] for s in info["streams"]}:
        raise ValueError("O take precisa de vídeo e áudio")
    duration = float(info["format"]["duration"])
    if not 1 <= duration <= 600:
        raise ValueError("Take entre 1 segundo e 10 minutos")
    regions, audio = speech_regions(envelope(video))
    pauses = [(a[1], b[0]) for a, b in zip(regions, regions[1:])] if audio["reliable"] else []
    parts, words = split_take(duration, pauses, shortest, longest), _words(transcript)
    iw, ih = picture_size(video)
    width, height = (max(64, round(v * side / max(iw, ih) / 32) * 32) for v in (iw, ih))
    with tempfile.TemporaryDirectory(prefix=".refilmar-", dir=output.parent) as temp:
        work = Path(temp) / "plano"
        work.mkdir()
        for n, part in enumerate(parts, 1):
            name, camera, length = f"trecho-{n:02}", cameras[(n - 1) % len(cameras)], part["end"] - part["start"]
            frames = max(17, 8 * math.ceil((length * CROSSVIEW_FPS - 1) / 8 - 1e-6) + 1)  # O modelo só aceita 8n+1.
            seconds = frames / CROSSVIEW_FPS
            run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-ss", str(part["start"]), "-t", str(length), "-i", str(video), "-map", "0:v:0", "-map", "0:a:0",
                 "-vf", f"fps={CROSSVIEW_FPS},scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,tpad=stop_mode=clone:stop_duration=1", "-af", "apad", "-t", str(seconds), "-frames:v", str(frames),
                 "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(work / f"{name}.mp4")], timeout=600)
            (work / f"{name}.json").write_text(json_text(crossview_settings(name, camera, frames, width, height)), encoding="utf-8")
            part.update(id=name, video=f"{name}.mp4", ajustes=f"{name}.json", camera=camera, frames=frames, duracao_util_s=round(length, 3),
                        fala=" ".join(w["text"] for w in words if part["start"] <= (w["start"] + w["end"]) / 2 < part["end"]))
        plan = {"tipo": "refilmagem-local", "origem": video.name, "duracao_s": round(duration, 3), "resolucao": {"largura": width, "altura": height}, "fps": CROSSVIEW_FPS, "trechos": parts, "enviado": False,
                "warnings": [f"{p['id']} termina sem pausa próxima." for p in parts if not p["em_pausa"]],
                "limitations": ["Nada foi gerado. A LoRA é um piloto: o ângulo pedido nem sempre sai.", "O modelo pode alterar rosto, mãos e boca; compare com o original.", "Ajustes do WanGP ainda não executados numa GPU real."]}
        (work / "plano.json").write_text(json_text(plan), encoding="utf-8")
        os.rename(work, output)
    return {"output": str(output), **{k: plan[k] for k in ("trechos", "resolucao", "warnings")}, "next": f"No PC com GPU: python3 scripts/refilm_local.py {output} PASTA_DO_WANGP --only trecho-01 --dry-run"}


def refilm_plan(video, output, transcript=None, cameras=DEFAULT_CAMERAS, people="the same person", changes="", actions=(), shortest=10.0, longest=20.0, price=None):
    """Corta o take em trechos e escreve um prompt por trecho. Não chama nenhum serviço."""
    video, output = Path(video).resolve(strict=True), Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("Pasta de saída deve ter um diretório pai existente")
    if not cameras or set(cameras) - set(CAMERAS):
        raise ValueError("Câmeras disponíveis: " + ", ".join(CAMERAS))
    if price is not None and (not math.isfinite(price) or price <= 0):
        raise ValueError("Preço por segundo deve ser positivo")
    info = probe(video)
    if {"video", "audio"} - {s["codec_type"] for s in info["streams"]}:
        raise ValueError("O take precisa de vídeo e áudio")
    duration = float(info["format"]["duration"])
    if not 3 <= duration <= 600:
        raise ValueError("Take entre 3 segundos e 10 minutos")
    for item in actions:
        if not isinstance(item, (list, tuple)) or len(item) != 2 or isinstance(item[0], bool) or not isinstance(item[0], (int, float)) or not 0 <= item[0] <= duration or not isinstance(item[1], str) or not item[1].strip():
            raise ValueError("Ações: lista de [segundo do take, descrição]")
    regions, audio = speech_regions(envelope(video))
    pauses = [(a[1], b[0]) for a, b in zip(regions, regions[1:])] if audio["reliable"] else []
    words, warnings = _words(transcript), []
    if not audio["reliable"]:
        warnings.append("Voz e ruído próximos: os cortes não seguem pausas.")
    parts = split_take(duration, pauses, shortest, longest)
    with tempfile.TemporaryDirectory(prefix=".refilmar-", dir=output.parent) as temp:
        work = Path(temp) / "plano"
        work.mkdir()
        for n, part in enumerate(parts, 1):
            length = part["end"] - part["start"]
            count = max(1, min(len(cameras), int(length // 2)))
            marks = [0.0]
            for k in range(1, count):  # Troca de câmera na pausa mais próxima da divisão igual.
                ideal = part["start"] + length * k / count
                gaps = [(a + b) / 2 for a, b in pauses if abs((a + b) / 2 - ideal) < length / count * .4]
                marks.append(round((min(gaps, key=lambda v: abs(v - ideal)) if gaps else ideal) - part["start"], 1))
            marks.append(round(length, 1))
            shots = [(a, b, cameras[k % len(cameras)]) for k, (a, b) in enumerate(zip(marks, marks[1:]))]
            inside = [(round(at - part["start"], 1), what.strip()) for at, what in actions if part["start"] <= at < part["end"]]
            name = f"trecho-{n:02}"
            run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-ss", str(part["start"]), "-i", str(video), "-t", str(length), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(work / f"{name}.mp4")], timeout=600)
            (work / f"{name}.txt").write_text(prompt(round(length, 1), shots, people, changes, inside) + "\n", encoding="utf-8")
            part.update(id=name, video=f"{name}.mp4", prompt=f"{name}.txt", cameras=[{"start": a, "end": b, "camera": c} for a, b, c in shots],
                        fala=" ".join(w["text"] for w in words if part["start"] <= (w["start"] + w["end"]) / 2 < part["end"]))
            if not part["em_pausa"]:
                warnings.append(f"{name} termina sem pausa próxima; a emenda pode cair no meio de uma palavra.")
        plan = {"tipo": "refilmagem", "origem": video.name, "duracao_s": round(duration, 3), "trechos": parts, "warnings": warnings, "enviado": False,
                "custo_estimado": None if price is None else {"por_segundo": price, "so_saida": round(price * duration, 2), "entrada_e_saida": round(price * duration * 2, 2), "nota": "Uma tentativa por trecho. Confirme se o serviço cobra também a entrada."},
                "limitations": ["Nada foi enviado. Gerar exige autorização de custo e consentimento de quem aparece.", "O modelo pode alterar rosto, mãos e boca; compare cada trecho com o original.", "Na montagem, use sempre o áudio original."]}
        (work / "plano.json").write_text(json_text(plan), encoding="utf-8")
        os.rename(work, output)
    return {"output": str(output), **{k: plan[k] for k in ("trechos", "custo_estimado", "warnings", "enviado")}}
