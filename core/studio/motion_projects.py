"""Seleção explicável de workflows e fontes editáveis na timeline universal."""
from copy import deepcopy
from pathlib import Path
import math
import re
import unicodedata
from .project import init_project
from .storage import ROOT, json_text, read_json, project_lock, transaction
from .validation import schema_validate

TEMPLATES = ("editorial-documentary", "ecommerce-commercial", "software-advertisement", "product-3d")
ALIASES = {"software-reference-ad": "software-advertisement", "premium-product-3d": "product-3d"}
KEYWORDS = {
    "editorial-documentary": {"documentario":4,"documental":4,"editorial":3,"historia":3,"mapa":4,"geografia":4,"educativo":2,"vox":2},
    "ecommerce-commercial": {"ecommerce":5,"e-commerce":5,"loja":4,"compra":3,"carrinho":4,"entrega":3,"checkout":4,"mercado livre":2,"oferta":2},
    "software-advertisement": {"software":5,"saas":5,"plataforma":4,"interface":4,"aplicativo":4,"ui":3,"notion":2,"dashboard":4},
    "product-3d": {"3d":5,"produto":2,"fisico":3,"pbr":4,"orbital":3,"smartphone":2,"cartao":2,"nomad":2,"iluminacao de estudio":4},
}


def select_motion(idea):
    if not idea.strip():
        raise ValueError("Forneça uma ideia para selecionar o workflow")
    text = "".join(c for c in unicodedata.normalize("NFD", idea.lower()) if not unicodedata.combining(c))
    matches = {key: [term for term in terms if re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)", text)] for key, terms in KEYWORDS.items()}
    scores = {key: sum(KEYWORDS[key][term] for term in terms) for key, terms in matches.items()}
    ordered = sorted(TEMPLATES, key=lambda key: -scores[key])
    selected = ordered[0]
    tied = scores[ordered[0]] == scores[ordered[1]]
    return {"template": selected, "confidence": "low" if tied or scores[selected] == 0 else "rule-match",
        "reason": "Termos encontrados: " + ", ".join(matches[selected]) if matches[selected] else "Sem indício específico; ponto de partida editorial. Confira o objetivo e use --template para substituir.",
        "candidates": [{"template": key, "score": scores[key], "matched_terms": matches[key]} for key in ordered],
        "method": "Regras locais transparentes; não equivale a avaliação artística ou análise de marca."}


def init_motion(base, slug, title, idea, template="auto", duration=None, fps=None, width=None, height=None):
    selection = select_motion(idea)
    selected = selection["template"] if template == "auto" else ALIASES.get(template, template)
    if selected not in TEMPLATES:
        raise ValueError("Template motion desconhecido")
    workflow = read_json(ROOT / "workflows/motion-graphics" / selected / "template.json")
    defaults = workflow["defaults"]
    fps = fps if fps is not None else defaults["fps"]
    width = width if width is not None else defaults["resolution"]["width"]
    height = height if height is not None else defaults["resolution"]["height"]
    seconds = duration if duration is not None else defaults["duration_frames"] / defaults["fps"]
    if isinstance(fps, bool) or not isinstance(fps, int) or not 1 <= fps <= 60:
        raise ValueError("Motion inicial requer FPS inteiro de 1 a 60")
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 32 or v % 2 for v in (width,height)):
        raise ValueError("Motion requer dimensões pares de pelo menos 32 pixels")
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or not 0 < seconds <= 30:
        raise ValueError("Motion inicial suporta até 30 segundos por cena; divida produções maiores")
    frames = round(seconds * fps)
    motion = deepcopy(workflow["motion_spec"])
    motion.update(template=selected, title=title, duration=frames/fps)
    from .motion import normalize_spec
    motion = normalize_spec(motion)
    timeline = {"schema_version": "1.0", "project_id": slug, "fps": fps, "resolution": {"width": width, "height": height},
        "duration_frames": frames, "scenes": [{"id":"s01", "start_frame":0, "end_frame":frames, "source":"motion", "motion":motion}],
        "events": [{"id":"cue01", "kind":"tone", "start_frame":frames//2, "end_frame":min(frames,frames//2+max(1,round(fps*.1))), "params":{"frequency":660,"gain_db":-18}}]}
    schema_validate(timeline, "timeline")
    path = init_project(base, slug, title, idea)
    manifest = read_json(path / "manifest.json")
    manifest["next_action"] = "Conferir briefing, marca e direitos; analisar referências; completar storyboard visual para aprovação."
    from .project import state_documents
    files = {"timeline.json": json_text(timeline), "manifest.json": json_text(manifest),
        "motion-selection.json": json_text({**selection, "selected_template": selected, "override": template != "auto"}),
        "storyboard/STORYBOARD.md": f"# Storyboard proposto — {title}\n\nNão aprovado. Workflow: {selected}. Fonte editável: timeline.json, scenes[0].motion.\n\nDuração: {frames/fps:g}s · {frames} frames · {fps} fps · {width}×{height}.\n\n" +
            "\n".join(f"- {shot.get('id', 'plano')}: {round(shot['start_frame']/defaults['duration_frames']*frames)}–{round(shot['end_frame']/defaults['duration_frames']*frames)} frames. {shot.get('description', shot.get('purpose', 'Consultar template de direção.'))}" for shot in workflow["sequence"]) +
            "\n\nCompletar narração, câmera, iluminação, personagens/objetos, keyframes, transições, SFX e legendas antes de apresentar ao usuário.\n\nPreview usa geometrias/interfaces genéricas identificadas como demonstrativas. Não contém campanha real, locução ou material licenciado de terceiros.\n"}
    files.update(state_documents(manifest))
    with project_lock(path):
        transaction(path, files)
    return {"project": str(path), "template": selected, "selection": selection, "editable_source": str(path / "timeline.json"),
            "next": f"python3 -m studio motion-prepare {path}", "approval": "pending"}
