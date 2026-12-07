"""Entradas de CLI para serviços de referência, narração e transcrição."""
from pathlib import Path

from . import openverse_search, synthesize, ytdlp_download, ytdlp_metadata
from ..project import require_approval
from ..storage import project_lock
from ..validation import validate_project

NAMES = ("openverse-search", "tts-generate", "reference-info", "reference-fetch")


def register(sub):
    search = sub.add_parser("openverse-search", help="Buscar metadados e atribuição de referências")
    search.add_argument("query")
    search.add_argument("--kind", choices=("audio", "image"), default="audio")
    search.add_argument("--limit", type=int, default=5)
    info = sub.add_parser("reference-info", help="Inspecionar uma referência pública via yt-dlp")
    info.add_argument("url")
    fetch = sub.add_parser("reference-fetch", help="Obter uma referência autorizada para uma pasta nova")
    fetch.add_argument("url")
    fetch.add_argument("--output-dir", type=Path, required=True)
    fetch.add_argument("--authorized", action="store_true", help="Confirmar permissão para baixar esta mídia")
    tts = sub.add_parser("tts-generate", help="Sintetizar em projeto aprovado com autorização explícita de custo")
    tts.add_argument("project", type=Path)
    tts.add_argument("--provider", choices=("fish", "elevenlabs"), required=True)
    tts.add_argument("--voice-id", required=True)
    tts.add_argument("--text", required=True)
    tts.add_argument("--model")
    tts.add_argument("--output", type=Path, required=True)
    tts.add_argument("--allow-paid", action="store_true")


def execute(args):
    if args.command == "openverse-search":
        return openverse_search(args.query, kind=args.kind, page_size=args.limit)
    if args.command == "reference-info":
        return ytdlp_metadata(args.url)
    if args.command == "reference-fetch":
        return ytdlp_download(args.url, args.output_dir, authorized=args.authorized)
    if args.command == "tts-generate":
        with project_lock(args.project):
            validate_project(args.project)
            require_approval(args.project)
            output = synthesize(args.provider, args.text, args.voice_id, args.output, model=args.model,
                                allow_paid=args.allow_paid)
        return {"provider": args.provider, "file": str(output)}
    raise ValueError("Comando de adaptador desconhecido")
