"""Execução explícita de ferramentas opcionais já instaladas, sempre sem shell."""

import importlib.metadata
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

from .services import AdapterError

ROOT = Path(__file__).resolve().parents[3]
PINNED_BINARIES = {
    "yt-dlp": ROOT / "ferramentas/vendor/yt-dlp-2026.12.06/yt-dlp_linux",
    "whisper-cli": ROOT / "ferramentas/vendor/whisper.cpp-v1.9.6/build/bin/whisper-cli",
}
ENV_BINARIES = {"yt-dlp": "YT_DLP_BIN", "whisper-cli": "WHISPER_CPP_BIN"}


def _tool(name):
    override = os.environ.get(ENV_BINARIES.get(name, ""))
    if override:
        path = str(Path(override).resolve())
        if not Path(path).is_file() or not os.access(path, os.X_OK):
            raise AdapterError(f"Executável configurado para {name} indisponível")
        return path
    pinned = PINNED_BINARIES.get(name)
    path = str(pinned) if pinned and pinned.is_file() else shutil.which(name)
    if path is None:
        raise AdapterError(f"Ferramenta {name} ausente; nenhuma instalação automática")
    return path


def _run(command, timeout):
    if not isinstance(timeout, (float, int)) or not 0 < timeout <= 3600:
        raise ValueError("timeout deve estar entre 0 e 3600 segundos")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        raise AdapterError("Ferramenta excedeu o timeout; processo encerrado") from None
    except OSError:
        raise AdapterError("Não foi possível executar a ferramenta") from None
    if result.returncode:
        # stderr pode conter URLs privadas, tokens ou dados do áudio.
        raise AdapterError(f"Ferramenta falhou (código {result.returncode}); saída não foi registrada")
    return result.stdout


def _url(url, allow_loopback=False):
    parsed = urlparse(url)
    local_http = allow_loopback is True and parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "::1", "localhost"}
    if (parsed.scheme != "https" and not local_http) or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Forneça URL HTTPS explícita, sem usuário/senha embutidos")
    return url


def installed_tools():
    """Diagnóstico leve: não importa torch e não carrega pesos de modelos."""
    result = {}
    for name in ("yt-dlp", "whisper", "whisper-cli"):
        try:
            executable = _tool(name)
        except AdapterError:
            executable = None
        item = {"installed": executable is not None, "executable": executable, "version": None}
        if executable and name in {"yt-dlp", "whisper-cli"}:
            try:
                item["version"] = _run([executable, "--version"], 10).strip()
            except AdapterError:
                item["version"] = "unavailable"
        if name == "whisper":
            try:
                item["version"] = importlib.metadata.version("openai-whisper")
            except importlib.metadata.PackageNotFoundError:
                pass
        result[name] = item
    return result


def ytdlp_metadata(url, *, timeout=30, allow_loopback=False):
    """Consulta metadados de uma URL; não baixa mídia nem usa configuração pessoal."""
    _url(url, allow_loopback)
    data = _run([
        _tool("yt-dlp"), "--ignore-config", "--no-playlist", "--skip-download",
        "--dump-single-json", "--no-warnings", "--socket-timeout", "15", "--", url,
    ], timeout)
    try:
        result = json.loads(data)
    except ValueError:
        raise AdapterError("yt-dlp retornou JSON inválido") from None
    if not isinstance(result, dict):
        raise AdapterError("yt-dlp retornou formato inesperado")
    return result


def ytdlp_download(url, output_dir, *, authorized=False, timeout=120, max_filesize="50M", allow_loopback=False):
    """Baixa uma referência explicitamente autorizada em diretório novo exclusivo.

    max_filesize depende do tamanho anunciado pelo servidor; o timeout limita
    execução, mas não é uma quota rígida de bytes para streams sem tamanho.
    """
    _url(url, allow_loopback)
    if authorized is not True:
        raise AdapterError("Download exige authorized=True e direito de uso confirmado")
    if not isinstance(max_filesize, str) or not re.fullmatch(r"[1-9][0-9]{0,8}[KMG]?", max_filesize):
        raise ValueError("max_filesize inválido (exemplo: 50M)")
    executable = _tool("yt-dlp")
    target = Path(output_dir).resolve()
    target.mkdir(parents=True, exist_ok=False)
    _run([
        executable, "--ignore-config", "--no-playlist", "--no-overwrites",
        "--restrict-filenames", "--max-filesize", max_filesize,
        "--socket-timeout", "15", "--retries", "0", "--fragment-retries", "0",
        "--output", str(target / "%(id)s.%(ext)s"), "--", url,
    ], timeout)
    files = [str(path) for path in sorted(target.iterdir()) if path.is_file() and path.suffix != ".part"]
    if not files:
        raise AdapterError("Nenhuma mídia foi obtida; verifique tamanho, autorização e fonte")
    return {"output_dir": str(target), "files": files, "max_filesize": max_filesize}


def whisper_transcribe(audio, model_path, output_dir, *, language="pt", timeout=600):
    """Whisper local em CPU, checkpoint existente obrigatório, sem baixar pesos.

    Só use checkpoints confiáveis e compatíveis com a versão instalada do
    openai-whisper. Este wrapper não converte pesos de terceiros.
    """
    source = Path(audio).resolve()
    model = Path(model_path).resolve()
    if not source.is_file():
        raise ValueError("Áudio de entrada inexistente")
    if not model.is_file() or model.suffix != ".pt":
        raise ValueError("Forneça um checkpoint .pt local existente; download automático desativado")
    if not isinstance(language, str) or not re.fullmatch(r"[a-z]{2,3}", language):
        raise ValueError("Use um código de idioma, por exemplo pt")
    executable = _tool("whisper")
    target = Path(output_dir).resolve()
    target.mkdir(parents=True, exist_ok=False)
    _run([
        executable, str(source), "--model", str(model), "--device", "cpu",
        "--fp16", "False", "--threads", "2", "--language", language,
        "--task", "transcribe", "--output_format", "all", "--output_dir", str(target),
    ], timeout)
    result = target / f"{source.stem}.json"
    # O CLI oficial pode capturar erro internamente e ainda retornar código zero.
    if not result.is_file():
        raise AdapterError("Whisper não produziu a transcrição JSON esperada")
    return result
