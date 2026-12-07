"""CLI comum aos agentes e humanos; todos os efeitos são explícitos."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
from . import agency, editing_cli, graphs, rag
from .adapters import commands as adapter_commands, transcription_cli, voice, AdapterError
from .doctor import doctor
from .media import probe, inspect_media
from .project import init_project, checkpoint, approve, plan, STAGES, OUTPUT_FORMATS
from .render import render_project
from .storage import ROOT, json_text, read_json, transaction, project_lock, digest, recover
from .validation import validate_project


def parser():
    p = argparse.ArgumentParser(description="AI Video Production Studio — CLI compartilhada v0.1")
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("doctor", help="Inventariar ferramentas e recursos, sem instalar")
    d.add_argument("--base", type=Path, default=ROOT)
    for cmd in ("init", "demo"):
        d = sub.add_parser(cmd, help="Criar projeto" if cmd == "init" else "Criar fixture técnica animada de 4 segundos, sem aprovação")
        d.add_argument("slug")
        d.add_argument("--base", type=Path, default=ROOT / "projetos")
        d.add_argument("--title", default="Teste técnico do estúdio" if cmd == "demo" else None, required=cmd == "init")
        d.add_argument("--idea", default="Duas cenas procedurais com movimento, legendas e SFX sintético." if cmd == "demo" else None, required=cmd == "init")
        if cmd == "init":
            d.add_argument("--format", choices=OUTPUT_FORMATS, help="Resolução de entrega, do vertical ao 4K")
    for cmd in ("status", "validate", "plan", "recover"):
        d = sub.add_parser(cmd)
        d.add_argument("project", type=Path)
    d = sub.add_parser("checkpoint")
    d.add_argument("project", type=Path)
    d.add_argument("--agent", choices=["codex", "claude", "human"], required=True)
    d.add_argument("--stage", choices=STAGES, required=True)
    d.add_argument("--summary", required=True)
    d.add_argument("--next", dest="next_action", required=True)
    d = sub.add_parser("approve", help="Registrar somente autorização humana explícita já recebida")
    d.add_argument("project", type=Path)
    d.add_argument("--by", choices=["human"], required=True)
    d.add_argument("--reference", required=True, help="Referência à mensagem/autorização efetiva do usuário")
    d.add_argument("--revoke", action="store_true")
    d = sub.add_parser("render")
    d.add_argument("project", type=Path)
    d.add_argument("--scene", dest="scene_id")
    d.add_argument("--final", action="store_true", help="Exige aprovação atual do storyboard; preview é o padrão")
    for cmd in ("probe", "qc"):
        d = sub.add_parser(cmd)
        d.add_argument("file", type=Path)
    d = sub.add_parser("add-asset")
    d.add_argument("project", type=Path)
    d.add_argument("file", type=Path)
    d.add_argument("--id", required=True)
    d.add_argument("--kind", choices=["video", "image", "audio", "model", "other"], required=True)
    d.add_argument("--source", required=True)
    d.add_argument("--license", required=True)
    d = sub.add_parser("tts-plan", help="Mostrar payload sem chave nem chamada paga")
    d.add_argument("--provider", choices=["fish", "elevenlabs"], required=True)
    d.add_argument("--text", required=True)
    d.add_argument("--voice-id", required=True)
    d = sub.add_parser("motion-select", help="Recomendar workflow por regras explicáveis")
    d.add_argument("--idea", required=True)
    d = sub.add_parser("motion-init", help="Criar produção motion com fonte editável e storyboard proposto")
    d.add_argument("slug")
    d.add_argument("--title", required=True)
    d.add_argument("--idea", required=True)
    d.add_argument("--base", type=Path, default=ROOT / "projetos")
    d.add_argument("--template", default="auto")
    d.add_argument("--duration", type=float)
    d.add_argument("--fps", type=int)
    d.add_argument("--width", type=int)
    d.add_argument("--height", type=int)
    d = sub.add_parser("motion-prepare", help="Renderizar preview técnico a partir da timeline editável")
    d.add_argument("project", type=Path)
    d = sub.add_parser("reference-analyze", help="Extrair frames/cortes candidatos e proposta de storyboard/timeline")
    d.add_argument("file", type=Path)
    d.add_argument("--output-dir", required=True, type=Path)
    d.add_argument("--max-seconds", type=float, default=60)
    d.add_argument("--interval", type=float, default=5)
    d = sub.add_parser("knowledge-search", help="Buscar trechos no Vault, sem RAG nem embeddings")
    d.add_argument("query")
    d.add_argument("--vault", type=Path, default=ROOT / "conhecimento")
    d.add_argument("--status")
    d.add_argument("--category")
    d.add_argument("--limit", type=int, default=5)
    d.add_argument("--record", action="store_true", help="Registrar métricas locais sem armazenar texto da consulta")
    d = sub.add_parser("knowledge-check", help="Verificar metadados, links e Canvas do Vault")
    d.add_argument("--vault", type=Path, default=ROOT / "conhecimento")
    d = sub.add_parser("knowledge-maturity", help="Avaliar necessidade futura de recuperação semântica")
    d.add_argument("--vault", type=Path, default=ROOT / "conhecimento")
    d.add_argument("--projects-dir", type=Path, default=ROOT / "projetos")
    d.add_argument("--output", type=Path)
    d = sub.add_parser("direction-guide", help="Consultar estilos e guias locais de pré-produção")
    d.add_argument("source", choices=("lemo", "higgsfield"))
    d.add_argument("query", nargs="?", default="")
    agency.register(sub)
    graphs.register(sub)
    rag.register(sub)
    editing_cli.register(sub)
    transcription_cli.register(sub)
    adapter_commands.register(sub)
    voice.register(sub)
    return p


def add_asset(args):
    from .storage import local_path
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.id):
        raise ValueError("ID de asset inválido")
    if not args.source.strip() or not args.license.strip():
        raise ValueError("Origem e licença são obrigatórias; use unknown para registrar incerteza")
    source = args.file.resolve(strict=True)
    if not source.is_file():
        raise ValueError("Recurso deve ser um arquivo")
    if source.stat().st_size > 100 * 1024**2:
        raise ValueError("Importação inicial limitada a 100 MiB; não duplica grandes recursos automaticamente")
    suffix = source.suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{1,10}", suffix):
        raise ValueError("Extensão inválida")
    with project_lock(args.project):
        data = validate_project(args.project)
        if any(a["id"] == args.id for a in data["assets"]["assets"]):
            raise ValueError("Asset já existe")
        relative = f"media/{args.id}{suffix}"
        dest = local_path(args.project, relative)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as handle, source.open("rb") as original:
            shutil.copyfileobj(original, handle)
        value = {"id": args.id, "kind": args.kind, "path": relative, "sha256": digest(dest),
                 "source": args.source, "license": args.license}
        data["assets"]["assets"].append(value)
        transaction(args.project, {"assets.json": json_text(data["assets"])})
    return value


def demo(args):
    path = init_project(args.base, args.slug, args.title, args.idea)
    timeline = read_json(path / "timeline.json")
    timeline.update(duration_frames=96, scenes=[
        {"id": "s01", "start_frame": 0, "end_frame": 48, "source": "color", "color": "#101827", "title": "MOVIMENTO / 01"},
        {"id": "s02", "start_frame": 48, "end_frame": 96, "source": "color", "color": "#16373b", "title": "CONTINUIDADE / 02"}], events=[
        {"id": "sub01", "kind": "subtitle", "start_frame": 0, "end_frame": 48, "params": {"text": "Preview técnico • sem narração"}},
        {"id": "sub02", "kind": "subtitle", "start_frame": 48, "end_frame": 96, "params": {"text": "Timeline compartilhada • 24 fps"}},
        {"id": "sfx01", "kind": "tone", "start_frame": 48, "end_frame": 54, "params": {"frequency": 660, "gain_db": -12}}])
    with project_lock(path):
        transaction(path, {"timeline.json": json_text(timeline), "storyboard/STORYBOARD.md":
            "# Teste de engenharia — não aprovado\n\n0–48 frames: fundo azul, título com oscilação horizontal, legenda.\n48–96 frames: corte para fundo verde, segundo título animado, tom sintético no frame 48 e legenda.\n\nEste fixture valida infraestrutura; não representa a qualidade criativa final nem contém voz.\n"})
    return {"project": str(path), "next": f"python3 -m studio render {path}"}


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        cmd = args.command
        if cmd == "doctor": result = doctor(args.base)
        elif cmd == "init": result = {"project": str(init_project(args.base, args.slug, args.title, args.idea, args.format))}
        elif cmd == "demo": result = demo(args)
        elif cmd == "validate": result = {"valid": bool(validate_project(args.project))}
        elif cmd == "status":
            data = validate_project(args.project)
            result = {"manifest": data["manifest"], "approvals": data["approvals"], "documents": {
                name: (args.project / name).read_text(encoding="utf-8") for name in
                ("PROJECT.md", "STATUS.md", "TASKS.md", "DECISIONS.md", "HANDOFF.md", "CHANGELOG.md")}}
        elif cmd == "plan": result = plan(args.project)
        elif cmd == "checkpoint": result = checkpoint(args.project, args.agent, args.stage, args.summary, args.next_action)
        elif cmd == "approve": result = approve(args.project, args.by, args.reference, "revoked" if args.revoke else "approved")
        elif cmd == "render": result = render_project(args.project, args.scene_id, args.final)
        elif cmd == "probe": result = probe(args.file)
        elif cmd == "qc": result = inspect_media(args.file)
        elif cmd == "recover": recover(args.project); result = {"recovered": True}
        elif cmd == "add-asset": result = add_asset(args)
        elif cmd == "tts-plan":
            from .adapters import fish_tts_spec, eleven_tts_spec
            result = (fish_tts_spec if args.provider == "fish" else eleven_tts_spec)(args.text, args.voice_id)
        elif cmd == "direction-guide":
            from .direction import guides
            result = guides(args.source, args.query)
        elif cmd == "motion-select":
            from .motion_projects import select_motion
            result = select_motion(args.idea)
        elif cmd == "motion-init":
            from .motion_projects import init_motion
            result = init_motion(args.base, args.slug, args.title, args.idea, args.template, args.duration, args.fps, args.width, args.height)
        elif cmd == "motion-prepare": result = render_project(args.project)
        elif cmd == "reference-analyze":
            from .reference import analyze_reference
            result = analyze_reference(args.file, args.output_dir, args.max_seconds, args.interval)
        elif cmd in ("graph-global", "graph-local"): result = graphs.execute(args)
        elif cmd in agency.NAMES: result = agency.execute(args)
        elif cmd in rag.NAMES: result = rag.execute(args)
        elif cmd in editing_cli.NAMES: result = editing_cli.execute(args)
        elif cmd == "transcribe": result = transcription_cli.execute(args)
        elif cmd in voice.NAMES: result = voice.execute(args)
        elif cmd in adapter_commands.NAMES: result = adapter_commands.execute(args)
        elif cmd == "knowledge-search":
            from .knowledge import search_knowledge
            result = search_knowledge(args.vault, args.query, status=args.status, category=args.category, limit=args.limit, record=args.record)
        elif cmd == "knowledge-check":
            from .knowledge import check_knowledge
            result = check_knowledge(args.vault)
        elif cmd == "knowledge-maturity":
            from .knowledge import assess_maturity
            result = assess_maturity(args.vault, args.projects_dir)
            if args.output:
                from .storage import atomic_write
                atomic_write(args.output, json_text(result))
        print(json_text(result), end="")
        return 1 if (cmd == "qc" and not result["passed"]) or (cmd == "knowledge-check" and not result.get("valid", result.get("passed", False))) else 0
    except (ValueError, OSError, AdapterError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
