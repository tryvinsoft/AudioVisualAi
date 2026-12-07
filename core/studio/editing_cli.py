"""Comandos de estilos, efeitos, cortes e edição semântica."""
from pathlib import Path
import json
from .storage import ROOT, atomic_write, json_text, read_json

NAMES = {"style-list", "style-show", "style-check", "style-learn", "style-save", "effect-list", "effect-show", "effect-render", "effect-previews", "track-object", "cut-plan", "semantic-plan", "edit-init", "angle-plan", "refilm-plan"}


def register(sub):
    def add(name, help):
        return sub.add_parser(name, help=help)
    def styled(d):
        d.add_argument("--sheet", default="reels-educativo", help="Folha em biblioteca/folhas-de-estilo")
        d.add_argument("--identity", default="neutro-grafite", help="ID em biblioteca/estilos-visuais ou JSON da produção")
        d.add_argument("--set", action="append", dest="changes", metavar="SECAO.CAMPO=VALOR")
    add("style-list", "Listar folhas de estilo")
    styled(add("style-show", "Mostrar folha resolvida com identidade e ajustes"))
    add("style-check", "Validar folhas e identidades da biblioteca")
    d = add("style-learn", "Medir de 3 a 5 vídeos locais e criar rascunho de folha")
    d.add_argument("videos", nargs="+", type=Path)
    d.add_argument("--name", required=True)
    d.add_argument("--output-dir", required=True, type=Path)
    d.add_argument("--base", default="reels-educativo")
    d.add_argument("--transcribe", action="store_true", help="Usar o Whisper local")
    d = add("style-save", "Publicar rascunho interpretado na biblioteca")
    d.add_argument("draft", type=Path)
    d.add_argument("--approval", help="Referência da aprovação humana")
    d = add("effect-list", "Listar efeitos da biblioteca")
    d.add_argument("--category")
    add("effect-show", "Mostrar ficha e parâmetros de um efeito").add_argument("effect")
    d = add("effect-render", "Aplicar um efeito a um vídeo ou à cena sintética")
    d.add_argument("effect")
    d.add_argument("output", type=Path)
    d.add_argument("--source", type=Path)
    d.add_argument("--matte", type=Path, help="Máscara em tons de cinza, sujeito em branco")
    d.add_argument("--plate", type=Path, help="Imagem ou vídeo do fundo sem o sujeito")
    d.add_argument("--options", default="{}", help="JSON ou caminho de arquivo .json")
    for name, default in (("width", 540), ("height", 960), ("fps", 30)):
        d.add_argument("--" + name, type=int, default=default)
    d.add_argument("--seconds", type=float)
    d.add_argument("--start", type=float, default=0)
    d = add("effect-previews", "Gerar fichas e previews que faltam na biblioteca")
    d.add_argument("--force", action="store_true", help="Refazer previews existentes")
    d = add("track-object", "Rastrear uma região de um vídeo")
    d.add_argument("source", type=Path)
    d.add_argument("--box", required=True, help="x0,y0,x1,y1 de 0 a 1 no primeiro frame")
    d.add_argument("--start", type=float, default=0)
    d.add_argument("--seconds", type=float)
    d.add_argument("--fps", type=int)
    d.add_argument("--output", type=Path)
    d = add("cut-plan", "Planejar cortes de fala sem alterar a gravação")
    d.add_argument("video", type=Path)
    d.add_argument("--transcript", type=Path)
    d.add_argument("--angles", type=Path, help="JSON de angle-plan")
    styled(d)
    d.add_argument("--output", type=Path)
    d = add("semantic-plan", "Planejar motion a partir da fala transcrita")
    d.add_argument("transcript", type=Path)
    styled(d)
    d.add_argument("--cues", type=Path, help="Marcas do agente ancoradas na fala")
    d.add_argument("--output", type=Path)
    d = add("edit-init", "Criar produção editável a partir de uma gravação")
    d.add_argument("slug")
    d.add_argument("--title", required=True)
    d.add_argument("--video", required=True, type=Path)
    d.add_argument("--transcript", required=True, type=Path)
    d.add_argument("--source", required=True, help="Origem da gravação")
    d.add_argument("--license", required=True)
    styled(d)
    d.add_argument("--cues", type=Path)
    d.add_argument("--apps", type=Path, help='JSON {"nome falado": "captura.png"}')
    d.add_argument("--broll", type=Path, help="JSON com arquivo, ancora, origem, licenca e motivo")
    d.add_argument("--angles", type=Path, help="JSON de angle-plan, no lugar dos enquadramentos da folha")
    d.add_argument("--base", type=Path, default=ROOT / "projetos")
    d = add("angle-plan", "Calcular vários ângulos por recorte de uma câmera parada")
    d.add_argument("video", type=Path)
    d.add_argument("--face", required=True, help="Rosto: x0,y0,x1,y1 de 0 a 1 no instante --at")
    d.add_argument("--hands", help="Mãos ou objeto, no mesmo formato")
    d.add_argument("--at", type=float, default=0)
    d.add_argument("--width", type=int, default=1080)
    d.add_argument("--height", type=int, default=1920)
    d.add_argument("--max-upscale", type=float, default=2.0)
    d.add_argument("--no-track", action="store_true", help="Não medir o movimento do rosto")
    d.add_argument("--contact", type=Path, help="Folha de contato .jpg dos recortes")
    d.add_argument("--output", type=Path)
    d = add("refilm-plan", "Preparar trechos e prompts para refilmagem por IA, sem enviar nada")
    d.add_argument("video", type=Path)
    d.add_argument("--output-dir", required=True, type=Path)
    d.add_argument("--transcript", type=Path)
    d.add_argument("--engine", choices=("servico", "local"), default="servico", help="local: trechos e ajustes para o WanGP na sua GPU")
    d.add_argument("--cameras", help="Lista separada por vírgulas; o padrão depende do motor")
    d.add_argument("--people", default="the same person", help="Descrição de quem aparece, em inglês")
    d.add_argument("--change", default="", help="Mudança de luz ou cenário, em inglês; vazio mantém tudo")
    d.add_argument("--actions", type=Path, help='JSON [[segundo, "stands up"], …] para travar a atuação')
    d.add_argument("--price-per-second", type=float, help="Preço consultado no dia, para estimar")


def _optional(path):
    return read_json(path) if path else None


def _emit(value, output):
    if not output:
        return value
    if output.exists():
        raise FileExistsError(output)
    atomic_write(output, json_text(value))
    return {"output": str(output)}


def write_previews(force=False):
    """Catálogo e previews derivados do registro; apagar e refazer é seguro."""
    from .effects import REGISTRY, catalog, render_effect
    from .effects.engine import folder
    made = []
    for item in REGISTRY.values():
        target = ROOT / folder(item) / f"{item.id}.webp"
        target.parent.mkdir(parents=True, exist_ok=True)
        if force:
            target.unlink(missing_ok=True)
        if not target.exists():
            render_effect(item.id, target, width=270, height=480, fps=12)
            made.append(item.id)
    cards = catalog()
    for name in sorted({folder(v) for v in REGISTRY.values()}):
        atomic_write(ROOT / name / "catalogo.json", json_text({"gerado_por": "python3 -m studio effect-previews", "efeitos": [c for c in cards if c["preview"].startswith(name + "/")]}))
    return {"effects": len(cards), "rendered": made}


def execute(args):
    cmd = args.command
    if cmd.startswith("style-"):
        from . import styles
        if cmd == "style-list": return {"folhas": styles.list_sheets(), "identidades": sorted(p.stem for p in styles.IDENTITIES.glob("*.json"))}
        if cmd == "style-show": return styles.resolve_style(args.sheet, args.identity, args.changes)
        if cmd == "style-check": return styles.check_library()
        if cmd == "style-learn": return styles.learn_style(args.videos, args.output_dir, args.name, args.base, args.transcribe)
        return styles.save_sheet(args.draft, approval=args.approval)
    if cmd == "effect-list":
        from .effects import CATEGORIES, catalog
        if args.category and args.category not in CATEGORIES:
            raise ValueError("Categorias: " + ", ".join(CATEGORIES))
        return {"efeitos": [{k: c[k] for k in ("id", "categoria", "descricao", "status")} for c in catalog() if args.category in (None, c["categoria"])]}
    if cmd == "effect-show":
        from .effects import catalog
        return catalog(args.effect)
    if cmd == "effect-render":
        from .effects import render_effect
        options = read_json(Path(args.options)) if args.options.endswith(".json") else json.loads(args.options)
        return render_effect(args.effect, args.output, options, args.source, args.matte, args.plate, args.width, args.height, args.fps, args.seconds, args.start)
    if cmd == "effect-previews":
        return write_previews(args.force)
    if cmd == "track-object":
        from .effects import track_video
        return _emit(track_video(args.source, [float(v) for v in args.box.split(",")], args.seconds, args.start, args.fps), args.output)
    if cmd == "cut-plan":
        from .editing import styled_cuts
        from .styles import resolve_style
        sheet = resolve_style(args.sheet, args.identity, args.changes)["folha"]
        return _emit(styled_cuts(args.video, _optional(args.transcript), sheet, _optional(args.angles)), args.output)
    if cmd == "semantic-plan":
        from .cutting import _words
        from .editing import semantic_rules
        from .semantic import plan_visuals
        from .styles import resolve_style
        style = resolve_style(args.sheet, args.identity, args.changes)
        words = _words(read_json(args.transcript))
        if not words:
            raise ValueError("Transcrição sem palavras com tempo; gere com transcribe")
        fps = style["folha"]["formato"]["fps"]
        return _emit(plan_visuals(words, fps, round((words[-1]["end"] + .5) * fps), semantic_rules(style["folha"]), _optional(args.cues), None, style["opcoes_de_efeito"]), args.output)
    if cmd == "angle-plan":
        from .angles import angle_plan
        box = lambda value: [float(v) for v in value.split(",")] if value else None
        if args.output and args.output.exists():
            raise FileExistsError(args.output)
        plan = angle_plan(args.video, box(args.face), box(args.hands), args.width, args.height, args.at, args.max_upscale, not args.no_track, args.contact)
        return {**_emit(plan, args.output), "planos": [s["nome"] for s in plan["enquadramentos"]], "warnings": plan["warnings"]} if args.output else plan
    if cmd == "refilm-plan":
        from .angles import CROSSVIEW_CAMERAS, DEFAULT_CAMERAS, crossview_plan, refilm_plan
        cameras = tuple(args.cameras.split(",")) if args.cameras else CROSSVIEW_CAMERAS if args.engine == "local" else DEFAULT_CAMERAS
        if args.engine == "local":
            if args.change or args.actions or args.price_per_second or args.people != "the same person":
                raise ValueError("O modelo local só troca a câmera: --people, --change, --actions e --price-per-second não se aplicam")
            return crossview_plan(args.video, args.output_dir, _optional(args.transcript), cameras)
        return refilm_plan(args.video, args.output_dir, _optional(args.transcript), cameras, args.people, args.change, _optional(args.actions) or (), price=args.price_per_second)
    from .editing import init_edit
    return init_edit(args.base, args.slug, args.title, args.video, read_json(args.transcript), args.source, args.license, args.sheet, args.identity, args.changes, _optional(args.cues), _optional(args.apps), _optional(args.broll), _optional(args.angles))
