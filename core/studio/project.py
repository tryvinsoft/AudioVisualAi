"""Produções e passagem de contexto sem memória proprietária."""
from pathlib import Path
import re
from .storage import ROOT, atomic_write, json_text, read_json, now, transaction, project_lock, artifact_digest
from .validation import validate_project

STAGES = [s["id"] for s in read_json(ROOT / "workflows/universal.json")["stages"]] if (ROOT / "workflows/universal.json").exists() else []


OUTPUT_FORMATS = {
    "vertical": (1080, 1920), "horizontal": (1920, 1080), "quadrado": (1080, 1080),
    "feed": (1080, 1350), "4k": (3840, 2160),
}


def init_project(base, slug, title, idea, output_format=None):
    width, height = OUTPUT_FORMATS[output_format] if output_format else (640, 360)
    if not title.strip() or not idea.strip():
        raise ValueError("Título e ideia não podem estar vazios")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", slug):
        raise ValueError("Use slug minúsculo com letras, números e hífens (até 64)")
    path = Path(base) / slug
    path.mkdir(parents=True, exist_ok=False)
    for name in ("storyboard", "media", "previews", "exportacoes"):
        (path / name).mkdir()
    timestamp = now()
    manifest = {"schema_version": "1.0", "id": slug, "title": title, "created_at": timestamp,
                "updated_at": timestamp, "revision": 0, "stage": "briefing", "history": [],
                "next_action": "Completar briefing, pesquisar referências e preparar storyboard para aprovação."}
    files = {
        "manifest.json": json_text(manifest),
        "timeline.json": json_text({"schema_version": "1.0", "project_id": slug, "fps": 24,
            "resolution": {"width": width, "height": height}, "duration_frames": 48,
            "scenes": [{"id": "s01", "start_frame": 0, "end_frame": 48,
                        "source": "color", "color": "#101827", "title": title}], "events": []}),
        "assets.json": json_text({"schema_version": "1.0", "project_id": slug, "assets": []}),
        "approvals.json": json_text({"schema_version": "1.0", "approvals": []}),
        "PROJECT.md": f"# {title}\n\n## Ideia original\n\n{idea}\n\n## Briefing\n\nDefinir público, mensagem, duração, plataforma, formato, emoção, orçamento e direitos dos materiais.\n",
        "TASKS.md": "# Atividades\n\n- [ ] Completar briefing e fontes\n- [ ] Story Bible, roteiro e storyboard\n- [ ] Apresentar storyboard e obter aprovação humana\n- [ ] Produzir recursos, montar, revisar e exportar\n",
        "DECISIONS.md": "# Decisões\n\nRegistrar data, agente, alternativas, decisão, motivo e impacto.\n",
        "CHANGELOG.md": f"# Histórico\n\n- {timestamp}: projeto criado; nenhuma produção definitiva aprovada.\n",
        "storyboard/STORYBOARD.md": "# Storyboard — rascunho\n\nNão aprovado. Descrever cenas, frames, voz, ações, personagens, câmera, iluminação, SFX, legendas, transição e keyframe.\n",
    }
    files.update(state_documents(manifest))
    with project_lock(path):
        transaction(path, files)
    return path


def state_documents(manifest):
    last = manifest["history"][-1] if manifest["history"] else None
    summary = last["summary"] if last else "Projeto criado; briefing pendente."
    header = f"Revisão: {manifest['revision']} · Atualizado: {manifest['updated_at']}\n"
    return {"STATUS.md": f"# Estado\n\n{header}\nEtapa: {manifest['stage']}\n\n{summary}\n",
        "HANDOFF.md": f"# Continuidade\n\n{header}\n{summary}\n\nPróxima ação: {manifest['next_action']}\n\nLeia PROJECT, STATUS, TASKS, DECISIONS, este HANDOFF, manifest, timeline, assets, CHANGELOG e approvals antes de trabalhar. Execute validate e plan. Não infira aprovação do histórico de conversa.\n"}


def checkpoint(project, agent, stage, summary, next_action):
    if not summary.strip() or not next_action.strip():
        raise ValueError("Resumo e próxima ação não podem estar vazios")
    if stage not in STAGES or agent not in ("codex", "claude", "human"):
        raise ValueError("Agente ou etapa inválidos")
    with project_lock(project):
        manifest = validate_project(project)["manifest"]
        event = {"at": now(), "agent": agent, "stage": stage, "summary": summary, "next_action": next_action}
        manifest["revision"] += 1
        manifest.update(stage=stage, updated_at=event["at"], next_action=next_action)
        manifest["history"].append(event)
        files = state_documents(manifest)
        files["manifest.json"] = json_text(manifest)
        files["CHANGELOG.md"] = (Path(project) / "CHANGELOG.md").read_text() + f"\n- {event['at']} [{agent}/{stage}]: {summary}\n"
        transaction(project, files)
    return manifest


def approve(project, by, reference, decision="approved"):
    if by != "human" or not reference.strip():
        raise ValueError("Aprovação requer --by human e referência à autorização explícita do usuário")
    with project_lock(project):
        data = validate_project(project)
        value = {"subject": "storyboard", "decision": decision, "by": by, "reference": reference,
                 "at": now(), "artifact_sha256": artifact_digest(project)}
        data["approvals"]["approvals"].append(value)
        transaction(project, {"approvals.json": json_text(data["approvals"])})
    return value


def require_approval(project):
    entries = read_json(Path(project) / "approvals.json")["approvals"]
    if not entries or entries[-1]["decision"] != "approved" or entries[-1]["artifact_sha256"] != artifact_digest(project):
        raise ValueError("Storyboard sem aprovação atual. Apresente-o ao usuário; registre a autorização somente após recebê-la.")


def plan(project):
    data = validate_project(project)
    workflow = read_json(ROOT / "workflows/universal.json")
    return {"project_id": data["manifest"]["id"], "current_stage": data["manifest"]["stage"],
        "next_action": data["manifest"]["next_action"], "stages": workflow["stages"],
        "note": "Plano declarativo; etapas criativas requerem o agente. Marcar etapa em checkpoint não certifica conclusão."}
