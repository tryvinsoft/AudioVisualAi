"""Folhas de estilo audiovisuais: como editar. A identidade diz de quem é o vídeo."""
from copy import deepcopy
import json
import math
from pathlib import Path
import re
from .effects import REGISTRY
from .effects.base import rgb
from .storage import ROOT, atomic_write, json_text, now, read_json
from .validation import schema_validate

SHEETS, IDENTITIES = ROOT / "biblioteca/folhas-de-estilo", ROOT / "biblioteca/estilos-visuais"
PENDING = "A INTERPRETAR"


def _load(folder, name, schema):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise ValueError("Use o ID em minúsculas com hífens")
    path = folder / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"{name} não existe em {folder.relative_to(ROOT) if folder.is_relative_to(ROOT) else folder}; disponíveis: " + ", ".join(sorted(p.stem for p in folder.glob("*.json"))))
    value = read_json(path)
    schema_validate(value, schema)
    if value["id"] != name:
        raise ValueError(f"ID diverge do arquivo: {path.name}")
    return value


def load_sheet(name, folder=SHEETS):
    return check_sheet(_load(Path(folder), name, "style-sheet"))


def contrast(a, b):
    """Razão de contraste WCAG entre duas cores."""
    def light(color):
        values = [v / 255 for v in rgb(color)[:3]]
        values = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in values]
        return .2126 * values[0] + .7152 * values[1] + .0722 * values[2]
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + .05) / (low + .05)


def load_identity(name, folder=IDENTITIES):
    """ID da biblioteca ou caminho de um JSON de identidade de produção."""
    if str(name).endswith(".json"):
        value = read_json(Path(name))
        schema_validate(value, "visual-identity")
    else:
        value = _load(Path(folder), str(name), "visual-identity")
    ratio = contrast(value["cores"]["fundo"], value["cores"]["texto"])
    if ratio < 4.5:
        raise ValueError(f"Identidade {value['id']}: contraste de texto {ratio:.1f}, mínimo 4,5")
    return value


def check_sheet(sheet):
    """Regras que o schema não expressa: efeitos existentes, frações e coerência."""
    schema_validate(sheet, "style-sheet")
    names = [sheet["transicoes"]["capitulo"], sheet["transicoes"]["padrao"]] + sheet["efeitos_visuais"] + sheet["motion"]["componentes"]
    unknown = sorted({n for n in names if n != "corte-seco" and n not in REGISTRY})
    if unknown:
        raise ValueError(f"{sheet['id']}: efeitos inexistentes: {', '.join(unknown)}")
    for name in ("padrao", "capitulo"):
        effect = sheet["transicoes"][name]
        if effect != "corte-seco" and REGISTRY[effect].category != "transicoes":
            raise ValueError(f"{sheet['id']}: {effect} não é transição")
    if abs(sum(v["fracao"] for v in sheet["narrativa"]) - 1) > .011:
        raise ValueError(f"{sheet['id']}: frações da narrativa devem somar 1")
    if sheet["corte"]["plano_minimo_s"] >= sheet["corte"]["plano_maximo_s"]:
        raise ValueError(f"{sheet['id']}: plano mínimo deve ser menor que o máximo")
    return sheet


def override(sheet, changes):
    """Ajustes `secao.campo=valor`, só em campos existentes e revalidados."""
    result = deepcopy(sheet)
    for change in changes or ():
        path, separator, raw = change.partition("=")
        keys = path.split(".")
        if not separator or keys[0] in {"id", "schema_version", "status", "evidencias", "fontes"}:
            raise ValueError(f"Ajuste inválido: {change}; use secao.campo=valor")
        target = result
        for key in keys[:-1]:
            target = target.get(key) if isinstance(target, dict) else None
        if not isinstance(target, dict) or keys[-1] not in target:
            raise ValueError(f"Campo inexistente na folha: {path}")
        try:
            target[keys[-1]] = json.loads(raw)
        except json.JSONDecodeError:
            target[keys[-1]] = raw
    return check_sheet(result)


def effect_options(identity):
    """Cores e fonte da identidade no formato comum a todos os efeitos."""
    colors = identity["cores"]
    return {"fundo": colors["fundo"], "texto_cor": colors["texto"], "destaque": colors["destaque"], **({"fonte": identity["fontes"]["arquivo"]} if identity["fontes"].get("arquivo") else {})}


def resolve_style(sheet, identity="neutro-grafite", changes=None):
    sheet = override(load_sheet(sheet) if isinstance(sheet, str) else sheet, changes)
    identity = load_identity(identity) if not isinstance(identity, dict) else identity
    return {"folha": sheet, "identidade": identity, "opcoes_de_efeito": effect_options(identity)}


def list_sheets():
    return [{k: sheet[k] for k in ("id", "nome", "uso", "status")} for sheet in (load_sheet(p.stem) for p in sorted(SHEETS.glob("*.json")))]


def check_library():
    """Confere todas as folhas e identidades da biblioteca."""
    sheets = [load_sheet(p.stem)["id"] for p in sorted(SHEETS.glob("*.json"))]
    identities = [load_identity(p.stem)["id"] for p in sorted(IDENTITIES.glob("*.json"))]
    return {"valid": True, "folhas": len(sheets), "identidades": len(identities)}


def _pending(value):
    if isinstance(value, str):
        return PENDING in value
    return any(map(_pending, value.values() if isinstance(value, dict) else value)) if isinstance(value, (dict, list)) else False


def save_sheet(draft, folder=SHEETS, approval=None):
    """Publica uma folha revisada. Estado acima de experimental exige evidência e aprovação."""
    sheet = read_json(Path(draft))
    check_sheet(sheet)
    pending = [k for k, v in sheet.items() if _pending(v)]
    if pending:
        raise ValueError("Seções ainda sem interpretação: " + ", ".join(pending))
    if sheet["status"] == "validado" and (not approval or not sheet["evidencias"]):
        raise ValueError("Folha validada exige evidências e --approval com a referência da aprovação humana")
    target = Path(folder) / f"{sheet['id']}.json"
    if target.exists():
        raise FileExistsError(f"{target} já existe; crie outro ID ou edite a folha com revisão")
    if approval:
        sheet["evidencias"].append(f"Aprovação humana registrada em {now()}: {approval}")
    atomic_write(target, json_text(sheet))
    return {"sheet": str(target), "status": sheet["status"]}


# Aprendizado por referências -------------------------------------------------

def _median(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    middle = len(values) // 2
    return values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2


def measure_reference(video, output, transcribe=False, max_seconds=120):
    """Medidas de um vídeo: cortes, movimento, cor, voz e volume. Nada é interpretado."""
    import subprocess
    from PIL import Image, ImageChops, ImageStat
    from .cutting import envelope, speech_regions
    from .effects.engine import read_frames
    from .media import probe
    from .reference import analyze_reference
    info = probe(video)
    total = min(float(info["format"]["duration"]), max_seconds)
    analyze_reference(video, output, max_seconds, max(.5, total / 12))
    analysis = read_json(Path(output) / "analysis.json")
    cuts = analysis["candidate_cut_times"]
    edges = [0, *cuts, total]
    shots = [b - a for a, b in zip(edges, edges[1:])]
    stream = next(s for s in info["streams"] if s["codec_type"] == "video")
    height = max(32, round(stream["height"] * 96 / stream["width"] / 2) * 2)
    rate = 5
    previous, still, longest, motion, pixels = None, 0, 0, [], []
    for n, frame in enumerate(read_frames(Path(video).resolve(), 96, height, rate, frames=max(1, round(total * rate)))):
        if previous is not None:
            change = ImageStat.Stat(ImageChops.difference(previous, frame).convert("L")).mean[0]
            motion.append(change)
            still = still + 1 if change < .6 else 0
            longest = max(longest, still)
        previous = frame
        if n % 5 == 0:
            pixels.append(frame)
    sheet = Image.new("RGB", (96 * len(pixels), height))
    for n, frame in enumerate(pixels):
        sheet.paste(frame, (96 * n, 0))
    quantized = sheet.quantize(5, Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette()
    counts = sorted(quantized.getcolors(), reverse=True)
    saturation, value = (ImageStat.Stat(c) for c in sheet.convert("HSV").split()[1:])
    result = {"arquivo": Path(video).name, "sha256": analysis["source_sha256"], "duracao_s": round(total, 2), "resolucao": [stream["width"], stream["height"]],
        "imagem": {"cortes_candidatos": len(cuts), "cortes_por_minuto": round(len(cuts) / total * 60, 1), "plano_mediano_s": round(_median(shots), 2), "plano_maximo_s": round(max(shots), 2),
                   "maior_trecho_parado_s": round(longest / rate, 1), "movimento_medio": round(sum(motion) / max(1, len(motion)), 2),
                   "cores_dominantes": [{"cor": "#%02x%02x%02x" % tuple(palette[i * 3:i * 3 + 3]), "fracao": round(c / (sheet.width * sheet.height), 2)} for c, i in counts],
                   "brilho": round(value.mean[0] / 255, 2), "contraste": round(value.stddev[0] / 255, 2), "saturacao": round(saturation.mean[0] / 255, 2)},
        "som": None, "fala": None}
    if any(s["codec_type"] == "audio" for s in info["streams"]):
        levels = envelope(video)[:round(total / .01)]
        regions, audio = speech_regions(levels)
        pauses = [b[0] - a[1] for a, b in zip(regions, regions[1:])]
        meter = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-t", str(total), "-i", str(video), "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, timeout=300).stderr
        loud, spread = re.findall(r"I:\s+(-?[\d.]+) LUFS", meter), re.findall(r"LRA:\s+([\d.]+) LU\b", meter)
        result["som"] = {"lufs": float(loud[-1]) if loud else None, "lra": float(spread[-1]) if spread else None, "pausa_mediana_s": round(_median(pauses), 2) if pauses else None,
                         "pausa_maxima_s": round(max(pauses), 2) if pauses else None, "fracao_sem_som": round(1 - sum(b - a for a, b in regions) / total, 2), "separacao_confiavel": audio["reliable"]}
        if transcribe:
            from .adapters.whisper_cpp import whisper_cpp_transcribe
            data = read_json(whisper_cpp_transcribe(video, Path(output) / "transcricao"))
            words = [w for w in data["words"] if w["start"] < total]
            if words:
                result["fala"] = {"palavras_por_minuto": round(len(words) / total * 60), "primeiros_3s": " ".join(w["text"] for w in words if w["start"] < 3), "ultimos_5s": " ".join(w["text"] for w in words if w["end"] > total - 5),
                                  "confianca_media": round(sum(w["p"] for w in words) / len(words), 2)}
    return result


def learn_style(videos, output, name, base="reels-educativo", transcribe=False):
    """De 3 a 5 referências locais a um rascunho original para o agente interpretar."""
    videos = [Path(v).resolve(strict=True) for v in videos]
    if not 3 <= len(videos) <= 5 or len(set(videos)) != len(videos):
        raise ValueError("Forneça de 3 a 5 vídeos de referência diferentes")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise ValueError("Nome do estilo em minúsculas com hífens")
    sheet = deepcopy(load_sheet(base))
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    measured = [measure_reference(v, output / f"referencia-{n}", transcribe) for n, v in enumerate(videos, 1)]
    if len({m["sha256"] for m in measured}) != len(measured):
        raise ValueError("Há referências com o mesmo conteúdo")
    def across(section, key):
        values = [m[section][key] for m in measured if m[section] and m[section].get(key) is not None]
        middle = _median(values)
        if middle is None:
            return {"mediana": None, "valores": [], "padrao": "não medido"}
        steady = len(values) >= 3 and (max(values) - min(values)) <= max(abs(middle) * .5, 1e-6)
        return {"mediana": round(middle, 2), "valores": values, "padrao": "consistente" if steady else "variável"}
    patterns = {f"{s}.{k}": across(s, k) for s, k in (("imagem", "cortes_por_minuto"), ("imagem", "plano_mediano_s"), ("imagem", "plano_maximo_s"), ("imagem", "maior_trecho_parado_s"), ("imagem", "saturacao"), ("imagem", "contraste"),
                ("som", "lufs"), ("som", "pausa_mediana_s"), ("som", "pausa_maxima_s"), ("som", "fracao_sem_som"), ("fala", "palavras_por_minuto"))}
    note = lambda what: f"{PENDING}: {what}"
    sheet.update(id=name, nome=name.replace("-", " ").capitalize(), status="planejado", evidencias=[],
        fontes=[f"{m['arquivo']} (sha256 {m['sha256'][:12]}), referência de estudo" for m in measured],
        uso=note("quando usar este estilo"), identidade_visual=note("princípios próprios; não repetir marca, logotipo ou assinatura das referências"),
        composicao=note("posições e hierarquia observadas, com tempos"), camera=note("movimentos observados, com tempos"),
        gancho=note("função dos primeiros 3 segundos"), encerramento=note("como a ideia fecha"), cta=note("ação pedida e onde entra"))
    sheet["motion"]["descricao"] = note("o que é animado e por qual motivo")
    sheet["trilha"]["descricao"] = note("função da música; ouvir antes de descrever")
    shot, gap, longest = (patterns[k]["mediana"] for k in ("imagem.plano_mediano_s", "som.pausa_maxima_s", "imagem.plano_maximo_s"))
    cut = sheet["corte"]
    cut["plano_maximo_s"] = round(min(30, max(1.5, longest)), 2)
    cut["plano_minimo_s"] = round(min(cut["plano_maximo_s"] * .6, max(.4, shot * .6)), 2)
    if gap:
        cut["pausa_maxima_s"] = round(min(2, max(.2, gap)), 2)
    sheet["ritmo"].update(novidade_maxima_s=round(min(20, max(1, shot)), 2), descricao=note("variação do ritmo ao longo do vídeo"))
    loud = patterns["som.lufs"]["mediana"]
    if loud is not None and math.isfinite(loud):
        sheet["mixagem"]["lufs_alvo"] = round(min(-9, max(-24, loud)), 1)
    check_sheet(sheet)
    atomic_write(output / "medidas.json", json_text({"captured_at": now(), "referencias": measured, "padroes": patterns,
        "limitations": ["Cortes são candidatos por diferença visual; movimento forte e fade confundem a contagem.", "Cores dominantes servem ao estudo e não entram na folha.", "Som medido não é som ouvido: música, efeitos e emoção exigem audição."]}))
    atomic_write(output / f"{name}.json", json_text(sheet))
    table = "".join(f"| {k} | {v['mediana'] if v['mediana'] is not None else '—'} | {', '.join(map(str, v['valores'])) or '—'} | {v['padrao']} |\n" for k, v in patterns.items())
    frames = "".join(f"- {m['arquivo']}: `referencia-{n}/contact-sheet.jpg`, {m['duracao_s']:g}s\n" for n, m in enumerate(measured, 1))
    atomic_write(output / "ANALISE.md", f"# Estudo de estilo — {name}\n\nRascunho. Base técnica: `{base}`.\n\n## Referências\n\n{frames}\n## Medidas\n\n| Medida | Mediana | Por vídeo | Padrão |\n|---|---|---|---|\n{table}\n"
        "## Interpretação do agente\n\nCada linha cita vídeo e tempo observado. O que não foi visto ou ouvido fica como pendente.\n\n| Aspecto | Observado em (vídeo, tempo) | Princípio técnico | Como será diferente aqui |\n|---|---|---|---|\n" +
        "".join(f"| {a} | pendente | pendente | pendente |\n" for a in ("Edição e cortes", "Identidade visual", "Movimentos e transições", "Estrutura narrativa", "Som")) +
        f"\n## Próximos passos\n\n1. Completar os campos “{PENDING}” de `{name}.json`.\n2. Apresentar a folha e o storyboard do demonstrativo ao usuário.\n3. Depois da aprovação, produzir, avaliar e ajustar o demonstrativo.\n4. Publicar com `style-save`.\n")
    return {"output_dir": str(output), "draft": str(output / f"{name}.json"), "analysis": str(output / "ANALISE.md"), "patterns": patterns, "next": "Interpretar os frames e completar o rascunho antes de apresentar ao usuário."}
