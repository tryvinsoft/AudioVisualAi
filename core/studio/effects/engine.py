"""Leitura e escrita de frames por pipe e composição de eventos sobre um vídeo."""
import contextlib
from fractions import Fraction
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from PIL import Image, ImageChops, ImageDraw
from ..media import probe
from .base import CATEGORIES, REGISTRY, Ctx, normalize

IMAGES = {".png", ".jpg", ".jpeg", ".webp"}


@contextlib.contextmanager
def _process(args, **kwargs):
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(args, stderr=log, **kwargs)
        try:
            yield process, log
        finally:
            for stream in (process.stdin, process.stdout):
                if stream and not stream.closed:
                    with contextlib.suppress(OSError):
                        stream.close()
            if process.poll() is None:
                process.kill()
            process.wait()


def read_frames(path, width, height, fps, start=0.0, frames=None, gray=False):
    """Frames PIL na taxa e no tamanho pedidos; imagem parada é repetida."""
    path = Path(path)
    if path.suffix.lower() in IMAGES:
        with Image.open(path) as source:
            still = source.convert("L" if gray else "RGB").resize((width, height), Image.Resampling.LANCZOS)
        for _ in range(frames) if frames is not None else iter(int, 1):
            yield still
        return
    mode, depth = ("gray", 1) if gray else ("rgb24", 3)
    args = ["ffmpeg", "-v", "error", "-nostdin", "-ss", str(start), "-i", str(path), "-an",
            "-vf", f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"]
    if frames is not None:
        args += ["-frames:v", str(frames)]
    size = width * height * depth
    with _process(args + ["-f", "rawvideo", "-pix_fmt", mode, "-"], stdout=subprocess.PIPE) as (process, log):
        while len(data := process.stdout.read(size)) == size:
            yield Image.frombytes("L" if gray else "RGB", (width, height), data)


@contextlib.contextmanager
def writer(output, width, height, fps):
    args = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{width}x{height}",
            "-framerate", str(fps), "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
    with _process(args, stdin=subprocess.PIPE) as (process, log):
        def write(image):
            try:
                process.stdin.write(image.tobytes())
            except BrokenPipeError:
                raise ValueError("FFmpeg interrompeu a codificação dos efeitos") from None
        yield write
        process.stdin.close()
        if process.wait(timeout=180):
            log.seek(0)
            raise ValueError("FFmpeg recusou os frames: " + log.read().decode(errors="replace")[-500:])


def _prepare(event, resolve):
    """Valida o evento e resolve assets antes de gastar tempo com frames."""
    params = event["params"]
    if set(params) - {"effect", "options", "matte_asset", "plate_asset", "matte_in_frame"}:
        raise ValueError(f"{event['id']}: parâmetros de efeito sem implementação")
    options = normalize(params.get("effect"), params.get("options"))
    spec = REGISTRY[params["effect"]]
    matte, plate = (resolve(params[k]) if params.get(k) else None for k in ("matte_asset", "plate_asset"))
    if spec.needs_matte and not matte:
        raise ValueError(f"{event['id']}: {spec.id} exige matte_asset com a máscara do sujeito")
    if spec.needs_plate and not plate:
        raise ValueError(f"{event['id']}: {spec.id} exige plate_asset com o fundo sem o sujeito")
    offset = params.get("matte_in_frame", 0)
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError(f"{event['id']}: matte_in_frame deve ser inteiro não negativo")
    pictures = {}
    for name, param in spec.params.items():
        for value in ([options[name]] if param.kind == "image" else options[name] if param.kind == "images" else []):
            if value:
                with Image.open(resolve(value)) as source:
                    pictures[value] = source.convert("RGB")
    return {"event": event, "spec": spec, "options": options, "matte": matte, "plate": plate, "offset": offset, "images": pictures}


def apply_events(frames, events, width, height, fps, resolve, origin=0):
    """Compõe eventos de efeito sobre frames. `origin` é o frame global do primeiro."""
    jobs = sorted((_prepare(e, resolve) for e in events), key=lambda j: (j["spec"].layer, j["event"]["start_frame"], j["event"]["id"]))
    previous = None
    for index, image in enumerate(frames, start=origin):
        base = image
        for job in jobs:
            start, end = job["event"]["start_frame"], job["event"]["end_frame"]
            if not start <= index < end:
                continue
            if "ready" not in job:
                job["ready"] = True
                job["hold"] = previous if index == start else None
                seek = (job["offset"] + index - start) / fps
                job["mattes"] = read_frames(job["matte"], width, height, fps, seek, gray=True) if job["matte"] else None
                job["plates"] = read_frames(job["plate"], width, height, fps, seek) if job["plate"] else None
            for source, target in (("mattes", "last_matte"), ("plates", "last_plate")):
                if job[source]:
                    job[target] = next(job[source], job.get(target))
                    if job[target] is None:
                        raise ValueError(f"{job['event']['id']}: máscara ou fundo sem frames no trecho")
            ctx = Ctx(index - start, end - start, fps, job.get("last_matte"), job.get("last_plate"), job["hold"], job["images"])
            image = job["spec"].function(image, ctx, job["options"])
        previous = image if jobs else base
        yield image


def footprint(event, width, height, fps, resolve):
    """Faixa vertical (0 a 1) pintada por um efeito já assentado; None se muda o quadro todo."""
    scale = 360 / max(width, height)
    size = max(2, round(width * scale)), max(2, round(height * scale))
    length = event["end_frame"] - event["start_frame"]
    job = _prepare(event, resolve)
    if job["matte"] or job["plate"]:
        return None
    top, bottom = 1.0, 0.0
    for tone in ("#000000", "#ffffff"):
        base = Image.new("RGB", size, tone)
        painted = job["spec"].function(base.copy(), Ctx(max(length // 2, length - round(.35 * fps)), length, fps, None, None, base, job["images"]), job["options"])
        box = ImageChops.difference(base, painted).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
        if box:
            top, bottom = min(top, box[1] / size[1]), max(bottom, box[3] / size[1])
    return None if bottom <= top or bottom - top > .8 else (top, bottom)


def _publish(temporary, output):
    os.link(temporary, output)  # Recusa sobrescrever, inclusive em corrida.


def _target(output):
    output = Path(output)
    if output.suffix.lower() not in {".mp4", ".webp"}:
        raise ValueError("Saída de efeito deve ser .mp4 ou .webp")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("Pasta de saída deve existir")
    if shutil.disk_usage(output.parent).free < 128 * 1024 ** 2:
        raise ValueError("Menos de 128 MiB livres em disco")
    return output


def demo_frame(width, height, t=0.0):
    """Cena sintética própria: cenário, pessoa esquemática, máscara e fundo limpo."""
    s = 2
    w, h = width * s, height * s
    plate = Image.linear_gradient("L").resize((w, h))
    plate = Image.merge("RGB", [plate.point([round(a + (b - a) * v / 255) for v in range(256)]) for a, b in ((92, 40), (112, 52), (128, 70))])
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle((w * .06, h * .16, w * .3, h * .36), w * .02, fill="#c9a66b")
    d.ellipse((w * .72, h * .12, w * .94, h * .12 + w * .22), fill="#e9d9a8")
    d.rectangle((0, h * .8, w, h), fill="#2c2420")
    front, matte = plate.copy(), Image.new("L", (w, h))
    x = w * (.5 + .015 * math.sin(t * 2.1))
    y = h * .44 + w * .01 * math.sin(t * 3)
    for canvas, skin, shirt, hair in ((ImageDraw.Draw(front), "#c98f6b", "#2f6f73", "#33221b"), (ImageDraw.Draw(matte), 255, 255, 255)):
        canvas.rounded_rectangle((x - w * .34, y + w * .24, x + w * .34, h * 1.3), w * .16, fill=shirt)
        canvas.rectangle((x - w * .07, y + w * .12, x + w * .07, y + w * .3), fill=skin)
        canvas.ellipse((x - w * .175, y - w * .25, x + w * .175, y + w * .1), fill=hair)
        canvas.ellipse((x - w * .155, y - w * .19, x + w * .155, y + w * .2), fill=skin)
    d = ImageDraw.Draw(front)
    for side in (-1, 1):
        d.ellipse((x + side * w * .06 - w * .014, y - w * .025, x + side * w * .06 + w * .014, y + w * .012), fill="#1d1713")
    opening = w * .012 * (1 + math.sin(t * 13))
    d.ellipse((x - w * .04, y + w * .1 - opening, x + w * .04, y + w * .11 + opening), fill="#6b2f2a")
    return tuple(v.resize((width, height), Image.Resampling.LANCZOS) for v in (front, matte, plate))


def render_effect(effect_id, output, options=None, source=None, matte=None, plate=None, width=540, height=960, fps=30, seconds=None, start=0.0):
    """Aplica um efeito a um vídeo real ou à cena sintética de demonstração."""
    if effect_id not in REGISTRY:
        raise ValueError(f"Efeito desconhecido: {effect_id}")
    spec = REGISTRY[effect_id]
    output = _target(output)
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (width, height, fps)) or width % 2 or height % 2 or not 32 <= min(width, height) or width * height > 2_073_600 or not 1 <= fps <= 60:
        raise ValueError("Use dimensões pares de 32 px até 1080p e FPS de 1 a 60")
    if source:
        info = probe(source)
        available = float(info["format"]["duration"]) - start
        seconds = min(available, seconds or spec.duration)
        if not 0 <= start or available <= 0:
            raise ValueError("Início fora do vídeo de origem")
    seconds = seconds or spec.duration
    if not 0 < seconds <= 30:
        raise ValueError("Efeito isolado limitado a 30 segundos")
    frames = max(2, round(seconds * fps))
    paths = {}
    params = {"effect": effect_id, "options": options or {}}
    for key, value in (("matte_asset", matte), ("plate_asset", plate)):
        if value:
            params[key] = key
            paths[key] = Path(value).resolve(strict=True)
    if source and start:
        params["matte_in_frame"] = round(start * fps)
    event = {"id": "efeito", "start_frame": 0, "end_frame": frames, "params": params}
    with tempfile.TemporaryDirectory(prefix=".efeito-", dir=output.parent) as temp:
        work = Path(temp)
        if source:
            pictures = read_frames(Path(source).resolve(strict=True), width, height, fps, start, frames)
        else:
            scene = [demo_frame(width, height, n / fps) for n in range(frames)]
            pictures = [v[0] for v in scene]
            if (spec.needs_matte or spec.uses_matte) and not matte:
                with writer(work / "matte.mp4", width, height, fps) as write:
                    for _, mask, _ in scene:
                        write(mask.convert("RGB"))
                params["matte_asset"], paths["matte_asset"] = "matte_asset", work / "matte.mp4"
            if spec.needs_plate and not plate:
                scene[0][2].save(work / "plate.png")
                params["plate_asset"], paths["plate_asset"] = "plate_asset", work / "plate.png"
            if spec.category == "transicoes":
                pictures = _transition_demo(pictures, width, height)
                lead = len(pictures) // 3
                event.update(start_frame=lead, end_frame=min(len(pictures), lead + max(2, round(spec.duration * fps * .6))))
            if any(v.kind == "images" for v in spec.params.values()) and not options:
                names = [work / f"imagem{n}.png" for n in range(2)]
                for n, name in enumerate(names):
                    _placeholder(n).save(name)
                params["options"] = {"imagens": [str(v) for v in names], "tempos": [0, .6]}
        rendered = apply_events(pictures, [event], width, height, fps, lambda name: paths.get(name) or Path(name).resolve(strict=True))
        temporary = work / ("saida" + output.suffix.lower())
        count = 0
        if output.suffix.lower() == ".webp":
            images = list(rendered)
            count = len(images)
            images[0].save(temporary, save_all=True, append_images=images[1:], duration=round(1000 / fps), loop=0, quality=52, method=4)
        else:
            with writer(temporary, width, height, fps) as write:
                for image in rendered:
                    write(image)
                    count += 1
        if count < 2:
            raise ValueError("Nenhum frame gerado")
        _publish(temporary, output)
    return {"output": str(output), "effect": effect_id, "frames": count, "fps": fps, "resolution": {"width": width, "height": height},
            "source": "vídeo fornecido" if source else "cena sintética", "note": "Sem áudio; para montar com som, use o efeito como evento da timeline."}


def _placeholder(n):
    image = Image.new("RGB", (620, 220), "#ffffff")
    d = ImageDraw.Draw(image)
    d.ellipse((24, 40, 104, 120), fill=("#f2b544", "#2f6f73")[n])
    for row, length in enumerate((330, 440, 260)):
        d.rounded_rectangle((130, 48 + row * 46, 130 + length, 72 + row * 46), 12, fill="#c7cbd3")
    return image


def _transition_demo(pictures, width, height):
    """Plano A seguido de plano B, para o efeito ter dois lados do corte."""
    second = [Image.merge("RGB", [v.split()[c] for c in (2, 0, 1)]).transpose(Image.Transpose.FLIP_LEFT_RIGHT) for v in pictures]
    half = max(3, len(pictures))
    return (pictures * 2)[:half] + (second * 3)[:2 * half]


def track_video(source, box, seconds=None, start=0.0, fps=None):
    """Trajetória normalizada de uma região, pronta para rotulo-rastreado."""
    from .tracking import track
    info = probe(source)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("Arquivo sem vídeo")
    fps = fps or max(1, min(60, round(Fraction(video["avg_frame_rate"]))))
    available = float(info["format"]["duration"]) - start
    seconds = min(available, seconds or available)
    if start < 0 or not 0 < seconds <= 60:
        raise ValueError("Rastreamento limitado a 60 segundos dentro do vídeo")
    width = 240
    height = max(32, round(video["height"] * width / video["width"] / 2) * 2)
    result = track(read_frames(Path(source).resolve(strict=True), width, height, fps, start, round(seconds * fps)), box)
    return {"fps": fps, "start_seconds": start, "method": "casamento de blocos em 240 px", **result}


def catalog(effect_id=None):
    """Fichas completas dos efeitos, a partir da única fonte: o registro."""
    import inspect
    from ..storage import ROOT
    if effect_id and effect_id not in REGISTRY:
        raise ValueError(f"Efeito desconhecido: {effect_id}")
    cards = []
    for item in sorted(REGISTRY.values(), key=lambda v: (list(CATEGORIES).index(v.category), v.id)):
        if effect_id and item.id != effect_id:
            continue
        source = Path(inspect.getsourcefile(item.function)).resolve().relative_to(ROOT)
        tools = ["Python", "Pillow", "FFmpeg"] + (["Máscara do sujeito"] if item.needs_matte else []) + (["Fundo sem o sujeito"] if item.needs_plate else [])
        cards.append({"id": item.id, "nome": item.name, "categoria": item.category, "descricao": item.description,
            "codigo": f"{source}::{item.function.__name__}", "preview": f"{folder(item)}/{item.id}.webp",
            "parametros": {name: {"tipo": p.kind, "padrao": p.default, "descricao": p.doc,
                **({"minimo": p.low, "maximo": p.high} if p.kind in ("number", "integer", "numbers") else {}), **({"opcoes": list(p.choices)} if p.choices else {})} for name, p in item.params.items()},
            "ferramentas": tools, "exemplos": list(item.examples), "limitacoes": list(item.limitations), "inspirado_em": item.inspired_by,
            "testes": ["testes/test_effects.py"], "status": "testado",
            "escopo_do_status": "Executado em cena sintética" + (" com máscara sintética" if item.needs_matte else "") + "; acabamento e uso em gravação real exigem revisão por produção."})
    return cards[0] if effect_id else cards


def folder(item):
    """Pasta da ficha na biblioteca, por natureza do efeito."""
    if item.category == "transicoes":
        return "biblioteca/transicoes"
    return "biblioteca/efeitos-visuais" if item.category in {"tratamento", "camera", "profundidade", "mascaras", "sobreposicoes", "rastreamento"} else "biblioteca/componentes-animados"
