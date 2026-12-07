"""JSON Schema e invariantes temporais/referenciais que schemas não expressam."""
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from .storage import ROOT, read_json, local_path, digest

DOCUMENTS = ("PROJECT.md", "STATUS.md", "TASKS.md", "DECISIONS.md", "HANDOFF.md", "CHANGELOG.md")


def schema_validate(value, schema_name):
    schema = read_json(ROOT / "schemas" / (schema_name + ".schema.json"))
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value),
                    key=lambda e: str(list(e.path)))
    if errors:
        raise ValueError("; ".join(f"{schema_name}/{'.'.join(map(str, e.path))}: {e.message}" for e in errors[:8]))


def validate_project(project, check_assets=True):
    project = Path(project)
    if (project / ".studio-pending.json").exists():
        raise ValueError("Transação incompleta: execute recover")
    for name in DOCUMENTS + ("storyboard/STORYBOARD.md",):
        if not (project / name).is_file():
            raise ValueError(f"Arquivo de continuidade ausente: {name}")
    data = {name: read_json(project / (name + ".json")) for name in
            ("manifest", "timeline", "assets", "approvals")}
    for name, value in data.items():
        schema_validate(value, name)
    manifest, timeline, assets = data["manifest"], data["timeline"], data["assets"]["assets"]
    if timeline["project_id"] != manifest["id"] or data["assets"]["project_id"] != manifest["id"]:
        raise ValueError("project_id divergente")
    scenes = timeline["scenes"]
    ids = [s["id"] for s in scenes]
    event_ids = [e["id"] for e in timeline["events"]]
    asset_ids = [a["id"] for a in assets]
    if any(len(v) != len(set(v)) for v in (ids, event_ids, asset_ids)):
        raise ValueError("IDs duplicados")
    cursor = 0
    for scene in scenes:
        if scene["start_frame"] != cursor or scene["end_frame"] <= cursor:
            raise ValueError("Cenas devem ser ordenadas, contíguas e de duração positiva")
        cursor = scene["end_frame"]
        if scene.get("asset_id") and scene["asset_id"] not in asset_ids:
            raise ValueError(f"Recurso de cena inexistente: {scene['asset_id']}")
        if scene["source"] == "motion":
            if "motion" not in scene:
                raise ValueError("Cena motion requer fonte editável scene.motion")
            if "duration" in scene["motion"] and abs(scene["motion"]["duration"] - (scene["end_frame"]-scene["start_frame"])/timeline["fps"]) > 1e-6:
                raise ValueError("Duração do motion diverge dos frames da cena")
    if cursor != timeline["duration_frames"]:
        raise ValueError("Cenas não cobrem a duração da timeline")
    by_scene = {s["id"]: s for s in scenes}
    for event in timeline["events"]:
        if not 0 <= event["start_frame"] < event["end_frame"] <= cursor:
            raise ValueError(f"Intervalo inválido: {event['id']}")
        if event.get("scene_id"):
            scene = by_scene.get(event["scene_id"])
            if not scene or not scene["start_frame"] <= event["start_frame"] < event["end_frame"] <= scene["end_frame"]:
                raise ValueError(f"Evento fora da cena: {event['id']}")
        if event.get("asset_id") and event["asset_id"] not in asset_ids:
            raise ValueError(f"Recurso de evento inexistente: {event['id']}")
    if check_assets:
        for asset in assets:
            path = local_path(project, asset["path"])
            if not path.is_file() or digest(path) != asset["sha256"]:
                raise ValueError(f"Recurso ausente ou alterado: {asset['id']}")
    return data
