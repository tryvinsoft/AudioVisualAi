"""FFmpeg/FFprobe com argumentos explícitos, sem comandos de shell."""
import json
from pathlib import Path
import shutil
import subprocess


def run(args, timeout=120, cwd=None):
    try:
        result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    except FileNotFoundError as exc:
        raise ValueError(f"Executável ausente: {args[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"Tempo limite excedido: {args[0]}") from exc
    if result.returncode:
        raise ValueError(f"{args[0]} falhou: {result.stderr[-2500:]}")
    return result.stdout


def probe(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Informe um arquivo local")
    return json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)], timeout=30))


def inspect_media(path, expected_frames=None, expected_fps=None, expected_size=None):
    data = probe(path)
    streams = data.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    errors = []
    if not video or not audio:
        errors.append("Streams de vídeo/áudio ausentes")
    if video:
        if expected_frames is not None and int(video.get("nb_frames", -1)) != expected_frames:
            errors.append("Contagem de frames divergente")
        if expected_fps is not None:
            from fractions import Fraction
            if Fraction(video["avg_frame_rate"]) != expected_fps:
                errors.append("FPS divergente")
        if expected_size and (video["width"], video["height"]) != tuple(expected_size):
            errors.append("Resolução divergente")
        if video["codec_name"] != "h264":
            errors.append("Codec de vídeo não é H.264")
    # Decodificar também detecta arquivos truncados que só FFprobe pode não perceber.
    run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(Path(path).resolve()), "-f", "null", "-"], timeout=120)
    volume = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(Path(path).resolve()),
        "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, timeout=120)
    if volume.returncode:
        errors.append("Análise de volume falhou")
    return {"passed": not errors, "errors": errors, "probe": data,
            "volume_analysis": volume.stderr[-2000:],
            "limitations": ["Métricas não aprovam narrativa, naturalidade, inteligibilidade, lip sync ou qualidade artística.",
                            "Áudio não foi escutado por este teste; revisão perceptual humana continua necessária."]}


def require_tools():
    for name in ("ffmpeg", "ffprobe"):
        if not shutil.which(name):
            raise ValueError(f"Instale {name} antes de renderizar")
