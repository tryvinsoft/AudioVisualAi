"""Evidências visuais de arquivo local; interpretação criativa fica explícita."""
from fractions import Fraction
from pathlib import Path
import math
import re
import subprocess
from PIL import Image, ImageDraw
from .media import probe, run
from .storage import digest, json_text, atomic_write
from .validation import schema_validate


def analyze_reference(source, output_dir, max_seconds=60, interval=5):
    source = Path(source).resolve(strict=True)
    if not 0 < max_seconds <= 120 or not 0 < interval <= 60:
        raise ValueError("Análise limitada a 120s; intervalo deve ser positivo e até 60s")
    metadata = probe(source)
    video = next((s for s in metadata["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("Referência precisa conter vídeo")
    duration = min(float(metadata["format"]["duration"]), max_seconds)
    if duration <= 0:
        raise ValueError("Referência sem duração")
    target = Path(output_dir).resolve()
    target.mkdir(parents=True, exist_ok=False)
    seconds = [n * interval for n in range(min(12, math.ceil(duration / interval)))]
    frames = []
    for n, second in enumerate(seconds):
        path = target / f"frame-{n:03}.jpg"
        run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-ss", str(second), "-i", str(source), "-frames:v", "1",
             "-vf", "scale=320:-2", "-threads", "1", str(path)], timeout=30)
        if not path.is_file():
            raise ValueError("Não foi possível extrair frame solicitado")
        frames.append({"requested_time_seconds": second, "file": path.name})
    # Candidatos por diferença visual; não são interpretação ou detecção perfeita de cenas.
    try:
        result = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-t", str(duration), "-i", str(source),
            "-vf", "select='gt(scene,0.35)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True, timeout=90)
        if result.returncode:
            raise ValueError("Inspeção de cortes falhou")
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Inspeção de cortes excedeu 90s") from exc
    cuts = sorted({float(t) for t in re.findall(r"pts_time:([0-9.]+)", result.stderr) if 0 < float(t) < duration})
    cells = []
    for entry in frames:
        with Image.open(target / entry["file"]) as original:
            cell = Image.new("RGB", (340, 220), "#101827")
            original.thumbnail((320, 180))
            cell.paste(original, ((340-original.width)//2, 10))
            ImageDraw.Draw(cell).text((10, 198), f"t solicitado: {entry['requested_time_seconds']:g}s", fill="white")
            cells.append(cell)
    columns = min(4, len(cells))
    sheet = Image.new("RGB", (columns*340, math.ceil(len(cells)/columns)*220), "#101827")
    for n, cell in enumerate(cells): sheet.paste(cell, ((n%columns)*340, (n//columns)*220))
    sheet.save(target / "contact-sheet.jpg")
    source_fps = Fraction(video.get("avg_frame_rate", "24/1"))
    fps = max(1, min(120, round(source_fps)))
    total = max(1, round(duration*fps))
    boundaries = sorted({0, total, *(round(t*fps) for t in cuts if 0 < round(t*fps) < total)})
    timeline = {"schema_version":"1.0", "project_id":"reference-analysis", "fps":fps,
        "resolution":{"width":video["width"],"height":video["height"]}, "duration_frames":total,
        "scenes":[{"id":f"s{n:03}", "start_frame":a,"end_frame":b,"source":"external", "notes":"Candidato técnico; requer interpretação e importação autorizada da mídia."} for n,(a,b) in enumerate(zip(boundaries,boundaries[1:]),1)], "events":[]}
    schema_validate(timeline, "timeline")
    analysis = {"source_file": source.name,"source_sha256":digest(source),"metadata":metadata,"analyzed_duration_seconds":duration,
        "source_fps":str(source_fps),"timeline_fps":fps,"candidate_cut_times":cuts,"sample_frames":frames,
        "contact_sheet":"contact-sheet.jpg", "limitations":["Cortes por limiar não são detecção semântica e podem errar fades/movimento.",
            "FPS racional foi normalizado para inteiro na proposta; confira retiming.", "Tempos de frames extraídos são posições solicitadas ao decoder, sem garantia de correspondência exata em VFR.",
            "Não houve transcrição nem escuta: composição, easing, tipografia, marca, luz, voz, música e SFX exigem revisão do agente/humano.",
            "Timeline é proposta external não renderizável; importar mídia autorizada e mapear assets num projeto antes de usar."]}
    atomic_write(target / "analysis.json", json_text(analysis))
    atomic_write(target / "timeline.json", json_text(timeline))
    atomic_write(target / "STORYBOARD.md", "# Análise de referência — rascunho\n\nArquivo: " + source.name + "\n\n| Cena | Frames | Composição/câmera | Animação/curva | Tipografia/cor/luz | Voz/música/SFX | Evidência e interpretação |\n|---|---|---|---|---|---|---|\n" +
        "".join(f"| {s['id']} | {s['start_frame']}–{s['end_frame']} | A analisar | A analisar | A analisar | Não analisado | Confirmar corte proposto |\n" for s in timeline["scenes"]) +
        "\nEstudar princípios para produção original. Não presumir direito de reprodução da referência.\n")
    return {"output_dir":str(target),"sample_frames":len(frames),"candidate_cuts":len(cuts),"analysis":str(target / "analysis.json")}
