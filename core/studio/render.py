"""Backend FFmpeg v0.1: cortes, títulos cinéticos, legendas, tons e mixagem."""
from pathlib import Path
import math
import shutil
import tempfile
import uuid
from .media import run, probe, require_tools, inspect_media
from .storage import local_path, json_text, atomic_write, project_lock, digest
from .validation import validate_project
from .project import require_approval

AUDIO_KINDS = {"narration", "dialogue", "sfx", "music", "foley", "ambience"}
SUPPORTED = AUDIO_KINDS | {"tone", "subtitle", "cut"}
# Estes tipos só têm backend quando nomeiam um efeito da biblioteca.
EFFECT_KINDS = {"motion-graphic", "vfx", "transition", "counter", "camera"}


def is_effect(event):
    return event["kind"] in EFFECT_KINDS and "effect" in event["params"]


def finite_number(value, lower, upper):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not lower <= value <= upper:
        raise ValueError(f"Parâmetro numérico fora do intervalo [{lower}, {upper}]")
    return value


def render_project(project, scene_id=None, final=False):
    project = Path(project).resolve()
    with project_lock(project):
        return _render(project, scene_id, final)


def _render(project, scene_id, final):
    require_tools()
    data = validate_project(project)
    if final:
        require_approval(project)
    timeline = data["timeline"]
    scenes = [s for s in timeline["scenes"] if not scene_id or s["id"] == scene_id]
    if not scenes:
        raise ValueError("Cena não encontrada")
    if any(s["source"] == "external" for s in scenes):
        raise ValueError("Cena external precisa ser produzida por outro backend antes de montar")
    fps = timeline["fps"]
    start, end = scenes[0]["start_frame"], scenes[-1]["end_frame"]
    duration = (end - start) / fps
    width, height = (timeline["resolution"][k] for k in ("width", "height"))
    if width % 2 or height % 2:
        raise ValueError("H.264 yuv420p requer dimensões pares")
    if not final:
        scale = min(1, 640 / width, 640 / height)
        width, height = max(16, int(width * scale) // 2 * 2), max(16, int(height * scale) // 2 * 2)
    if duration > 120 or width * height > 3840 * 2160:
        raise ValueError("Backend inicial limitado a 120s e 4K; divida em cenas para revisar custo")
    if shutil.disk_usage(project).free < 256 * 1024**2:
        raise ValueError("Menos de 256 MiB livres em disco")
    assets = {a["id"]: a for a in data["assets"]["assets"]}
    output_dir = local_path(project, "exportacoes" if final else "previews")
    output_dir.mkdir(exist_ok=True)
    label = "final" if final else "preview"
    output = output_dir / f"{label}-{scene_id or 'all'}-{uuid.uuid4().hex[:10]}.mp4"
    events = [e for e in timeline["events"] if e["start_frame"] < end and e["end_frame"] > start]
    missing = sorted({e["kind"] for e in events if e["kind"] not in SUPPORTED and not is_effect(e)})
    if missing:
        raise ValueError("Trecho contém eventos sem backend implementado: " + ", ".join(missing))
    effects = [e for e in events if is_effect(e)]
    if effects and width * height > 1920 * 1080:
        raise ValueError("Efeitos da biblioteca são limitados a 1080p")
    boundaries = {s["start_frame"] for s in timeline["scenes"][1:]}
    for event in events:
        if event["kind"] == "cut" and (event["params"] or event["start_frame"] not in boundaries or event["end_frame"] != event["start_frame"] + 1):
            raise ValueError("cut aceita somente params vazio e marcador de 1 frame na fronteira entre cenas")
    motion_sources = []
    with tempfile.TemporaryDirectory(prefix=".render-", dir=output_dir) as tmp:
        work = Path(tmp)
        for n, scene in enumerate(scenes):
            length = scene["end_frame"] - scene["start_frame"]
            args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-filter_threads", "1"]
            if scene["source"] == "motion":
                from .motion import render_motion_clip
                motion_report = render_motion_clip(scene["motion"], work / f"motion{n}.mp4", width=width, height=height, fps=fps, frames=length)
                motion_sources.append({"scene_id": scene["id"], **{k:v for k,v in motion_report.items() if k != "output"}})
                args += ["-i", f"motion{n}.mp4"]
            elif scene["source"] == "color":
                args += ["-f", "lavfi", "-i", f"color=c={scene.get('color', '#101827')}:s={width}x{height}:r={fps}"]
            else:
                asset = assets.get(scene.get("asset_id"))
                if not asset or asset["kind"] != scene["source"]:
                    raise ValueError("Cena deve indicar asset compatível com source")
                source = local_path(project, asset["path"])
                if scene["source"] == "image":
                    args += ["-loop", "1", "-framerate", str(fps)]
                else:
                    args += ["-ss", str(scene.get("source_in_frame", 0) / fps)]
                    meta = probe(source)
                    if float(meta["format"]["duration"]) + 1 / fps < (scene.get("source_in_frame", 0) + length) / fps:
                        raise ValueError("Vídeo fonte menor que o trecho solicitado")
                args += ["-i", str(source)]
            filters = []
            if scene.get("framing"):
                if scene["source"] not in {"video", "image"}:
                    raise ValueError("framing exige cena de vídeo ou imagem")
                f = scene["framing"]
                filters.append(f"crop=w='min(iw,ih*{width}/{height})/{f['scale']}':h='min(ih,iw*{height}/{width})/{f['scale']}':x='(iw-ow)*{f['x']}':y='(ih-oh)*{f['y']}'")
            # O recorte já tem a proporção da tela; ajustar e preencher deixaria um fio preto na borda.
            fit = [f"scale={width}:{height}"] if scene.get("framing") else [f"scale={width}:{height}:force_original_aspect_ratio=decrease", f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"]
            filters += [*fit, f"fps={fps}", "setsar=1", "setpts=PTS-STARTPTS"]
            if scene.get("color_grade"):
                grade = scene["color_grade"]
                filters.append("eq=" + ":".join(f"{name}={value}" for name, value in grade.items()))
            if scene.get("title"):
                (work / f"title{n}.txt").write_text(scene["title"], encoding="utf-8")
                filters.append(f"drawtext=textfile=title{n}.txt:expansion=none:fontsize={max(12, width//24)}:fontcolor=white:x=(w-tw)/2+20*sin(2*t):y=(h-th)/2")
            for j, event in enumerate(events):
                if event["kind"] != "subtitle" or event["start_frame"] >= scene["end_frame"] or event["end_frame"] <= scene["start_frame"]:
                    continue
                if (set(event["params"]) - {"burn_in"} != {"text"} or not isinstance(event["params"]["text"], str)
                        or not isinstance(event["params"].get("burn_in", True), bool)):
                    raise ValueError("subtitle aceita somente params.text string e burn_in booleano")
                if not event["params"].get("burn_in", True):
                    continue  # Texto já desenhado na cena; permanece em SRT/VTT.
                (work / f"caption{n}-{j}.txt").write_text(event["params"]["text"], encoding="utf-8")
                a = max(0, event["start_frame"] - scene["start_frame"])
                b = min(length, event["end_frame"] - scene["start_frame"])
                filters.append(f"drawtext=textfile=caption{n}-{j}.txt:expansion=none:fontsize={max(12,width//30)}:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=6:x=(w-tw)/2:y=h-th-h/10:enable='gte(n,{a})*lt(n,{b})'")
            args += ["-vf", ",".join(filters), "-an", "-frames:v", str(length), "-c:v", "libx264", "-threads", "2", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p", f"scene{n}.mp4"]
            run(args, cwd=work, timeout=180)
        # MP4 container durations are rounded to milliseconds. Supply the frame
        # durations to the concat demuxer to keep cut points on the timeline.
        playlist = []
        for n, scene in enumerate(scenes):
            seconds = (scene["end_frame"] - scene["start_frame"]) / fps
            playlist.append(f"file 'scene{n}.mp4'\nduration {seconds:.9f}\n")
        (work / "concat.txt").write_text("".join(playlist))
        run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "concat", "-safe", "1", "-i", "concat.txt", "-c", "copy", "joined.mp4"], cwd=work)
        picture = "joined.mp4"
        if effects:
            from .effects import apply_events
            from .effects.engine import read_frames, writer
            def resolve(name):
                if name not in assets:
                    raise ValueError(f"Efeito referencia asset inexistente: {name}")
                return local_path(project, assets[name]["path"])
            picture = "composed.mp4"
            with writer(work / picture, width, height, fps) as write:
                for image in apply_events(read_frames(work / "joined.mp4", width, height, fps, frames=end - start), effects, width, height, fps, resolve, start):
                    write(image)
        args = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-filter_complex_threads", "1", "-i", picture,
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        graph = [f"[1:a]atrim=duration={duration},asetpts=PTS-STARTPTS[base]"]
        labels = ["[base]"]
        audio_events = [e for e in events if e["kind"] in AUDIO_KINDS | {"tone"}]
        for n, event in enumerate(audio_events, start=2):
            params = event["params"]
            permitted = {"frequency", "gain_db"} if event["kind"] == "tone" else {"gain_db", "source_in_frame", "fade_ms"}
            if event["kind"] == "music":
                permitted.add("duck_db")
            if set(params) - permitted:
                raise ValueError("Parâmetros de áudio sem implementação: " + ", ".join(set(params) - permitted))
            length = (event["end_frame"] - event["start_frame"]) / fps
            crop = max(0, start - event["start_frame"]) / fps
            actual = (min(end, event["end_frame"]) - max(start, event["start_frame"])) / fps
            gain = finite_number(params.get("gain_db", -12), -60, 12)
            if event["kind"] == "tone":
                freq = finite_number(params.get("frequency", 440), 20, 20000)
                args += ["-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=48000:duration={length}"]
                source_start = crop
            else:
                asset = assets.get(event.get("asset_id"))
                if not asset or asset["kind"] != "audio":
                    raise ValueError("Evento de áudio precisa de asset de áudio")
                source = local_path(project, asset["path"])
                offset = finite_number(params.get("source_in_frame", 0), 0, 100000000) / fps
                if float(probe(source)["format"]["duration"]) + 1 / fps < offset + length:
                    raise ValueError("Áudio fonte menor que o evento")
                args += ["-i", str(source)]
                source_start = offset + crop
            delay = round(max(0, event["start_frame"] - start) * 48000 / fps)
            # Speech regions use the same half-open frame intervals as captions.
            # Evaluate in preview time after delay, including partial-scene renders.
            attenuation = ""
            if "duck_db" in params:
                db = finite_number(params["duck_db"], -48, 0)
                overlaps = [e for e in audio_events if e["kind"] in {"dialogue", "narration"}
                            and e["end_frame"] > event["start_frame"] and e["start_frame"] < event["end_frame"]]
                windows = [f"gte(t,{max(0,e['start_frame']-start)/fps})*lt(t,{(e['end_frame']-start)/fps})"
                           for e in overlaps]
                if windows:
                    attenuation = f",volume={db}dB:enable='" + "+".join(windows) + "'"
            fade = finite_number(params.get("fade_ms", 0), 0, 1000) / 1000
            # Evita estalo na emenda; não muda a duração do evento.
            fades = f",afade=t=in:d={fade},afade=t=out:st={max(0, actual - fade)}:d={fade}" if fade else ""
            graph.append(f"[{n}:a]atrim=start={source_start}:duration={actual},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo{fades},volume={gain}dB,adelay={delay}S:all=1{attenuation}[a{n}]")
            labels.append(f"[a{n}]")
        graph.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95:level=0[mix]")
        args += ["-filter_complex", ";".join(graph), "-map", "0:v:0", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", str(duration), "-movflags", "+faststart", "result.mp4"]
        run(args, cwd=work, timeout=180)
        report = inspect_media(work / "result.mp4", end - start, fps, (width, height))
        if not report["passed"]:
            raise ValueError("QC técnico falhou: " + ", ".join(report["errors"]))
        # Só publicar o arquivo após teste completo; nomes únicos evitam sobrescrita.
        shutil.move(str(work / "result.mp4"), output)
    report.update(project_id=timeline["project_id"], scene_id=scene_id, mode=label,
                  timeline_sha256=digest(project / "timeline.json"), rendered_frames=end-start, motion_sources=motion_sources)
    report["probe"]["format"]["filename"] = str(output)
    atomic_write(output.with_suffix(".qc.json"), json_text(report))
    subtitles = [e for e in events if e["kind"] == "subtitle"]
    for suffix in ("srt", "vtt"):
        atomic_write(output.with_suffix("." + suffix), subtitle_text(subtitles, fps, start, end, suffix))
    return {"output": str(output), "qc": str(output.with_suffix(".qc.json")), "frames": end-start,
            "note": "Preview técnico; revisão criativa/auditiva ainda necessária" if not final else "Exportação com aprovação de storyboard registrada; revisão perceptual ainda necessária"}


def subtitle_text(events, fps, start, end, kind):
    def stamp(frame):
        ms = round(frame / fps * 1000)
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02}{',' if kind=='srt' else '.'}{ms:03}"
    text = "WEBVTT\n\n" if kind == "vtt" else ""
    for n, event in enumerate(sorted(events, key=lambda e: (e["start_frame"], e["end_frame"], e["id"])), start=1):
        text += f"{n}\n{stamp(max(start, event['start_frame'])-start)} --> {stamp(min(end,event['end_frame'])-start)}\n{event['params']['text']}\n\n"
    return text
