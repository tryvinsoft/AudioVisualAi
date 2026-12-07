"""Contratos HTTP restritos a fornecedores conhecidos; nenhum pedido ao importar."""

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


class AdapterError(RuntimeError):
    """Falha operacional sem corpo de resposta nem cabeçalhos secretos."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Credenciais nunca são reenviadas automaticamente a outro host.
        return None


def _open(request, timeout):
    if not isinstance(timeout, (int, float)) or not 0 < timeout <= 600:
        raise ValueError("timeout deve estar entre 0 e 600 segundos")
    try:
        return urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        hint = {401: ": chave inválida ou sem permissão", 402: ": saldo ou plano insuficiente",
                403: ": acesso negado", 429: ": limite de uso atingido"}.get(exc.code, "")
        raise AdapterError(f"Fornecedor recusou o pedido (HTTP {exc.code}){hint}") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise AdapterError("Falha de rede; nenhuma tentativa automática foi realizada") from None


def _identifier(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        raise ValueError(f"{field} inválido")
    return value


def _text(text, max_chars):
    if not isinstance(max_chars, int) or not 1 <= max_chars <= 10000:
        raise ValueError("max_chars deve estar entre 1 e 10000")
    if not isinstance(text, str) or not text.strip() or len(text) > max_chars:
        raise ValueError(f"Texto deve conter entre 1 e {max_chars} caracteres")


def fish_tts_spec(text, voice_id, model="s3-pro", *, max_chars=2000):
    """Plano JSON sem segredo, sem rede e sem autorização implícita de cobrança."""
    _text(text, max_chars)
    _identifier(voice_id, "voice_id")
    if model not in {"s1", "s2-pro", "s2.1-pro", "s2.1-pro-free", "drama-3", "s3-pro", "s3-pro-free"}:
        raise ValueError("Modelo Fish não reconhecido; confirme o contrato oficial")
    return {
        "provider": "fish", "method": "POST", "url": "https://api.fish.audio/v1/tts",
        "headers": {"Content-Type": "application/json", "model": model},
        "credential_env": "FISH_API_KEY",
        "body": {"text": text, "reference_id": voice_id, "format": "mp3"},
        "requires_paid_approval": True,
    }


def eleven_tts_spec(text, voice_id, model="eleven_multilingual_v2", *, max_chars=2000):
    """voice_id vem da conta/biblioteca; nomes de vozes não são identificadores."""
    _text(text, max_chars)
    _identifier(voice_id, "voice_id")
    _identifier(model, "model")
    return {
        "provider": "elevenlabs", "method": "POST",
        "url": f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        "headers": {"Content-Type": "application/json"},
        "credential_env": "ELEVENLABS_API_KEY",
        "body": {"text": text, "model_id": model}, "requires_paid_approval": True,
    }


def local_url(provider):
    """Servidor de voz neste computador. Outro PC entra por túnel SSH, nunca por endereço de rede."""
    name, default = {"voicestudio": ("VOICESTUDIO_URL", "http://127.0.0.1:3900"),
                     "chatterbox": ("CHATTERBOX_URL", "http://127.0.0.1:3901")}[provider]
    url = os.environ.get(name, "").strip() or default
    if not re.fullmatch(r"http://(127\.0\.0\.1|localhost)(:\d{1,5})?/?", url):
        raise ValueError(f"{name} deve apontar para este computador, como {default}")
    return url.rstrip("/")


def local_tts_spec(provider, text, voice_id, model, *, max_chars=2000):
    """Contrato /v1/audio/speech usado pelo VoiceStudio e por scripts/chatterbox_server.py."""
    _text(text, max_chars)
    _identifier(voice_id, "voice_id")
    _identifier(model, "model")
    return {
        "provider": provider, "method": "POST", "url": local_url(provider) + "/v1/audio/speech",
        "headers": {"Content-Type": "application/json"}, "credential_env": None,
        "body": {"model": model, "input": text, "voice": voice_id, "response_format": "mp3", "language": "pt"},
        "requires_paid_approval": False,
    }


def synthesize(provider, text, voice_id, output, *, model=None, allow_paid=False,
               max_chars=2000, timeout=60):
    """Sintetiza MP3 uma vez. Chamada exige aprovação/custo já resolvidos pelo caller.

    O limite de caracteres limita trabalho, não garante preço. Sem retry para
    impedir cobranças duplicadas. A saída é exclusiva e removida se incompleta.
    """
    if provider == "fish":
        spec = fish_tts_spec(text, voice_id, model or "s3-pro", max_chars=max_chars)
    elif provider == "elevenlabs":
        spec = eleven_tts_spec(text, voice_id, model or "eleven_multilingual_v2", max_chars=max_chars)
    elif provider in {"voicestudio", "chatterbox"}:
        spec = local_tts_spec(provider, text, voice_id, model, max_chars=max_chars)
    else:
        raise ValueError("provider deve ser fish, elevenlabs, voicestudio ou chatterbox")
    if spec["requires_paid_approval"] and allow_paid is not True:
        raise AdapterError("Geração remota requer allow_paid=True após aprovação de custo")
    key = os.environ.get(spec["credential_env"], "").strip() if spec["credential_env"] else None
    if spec["credential_env"] and not key:
        raise AdapterError(f"Variável {spec['credential_env']} ausente")
    target = Path(output)
    if target.suffix.lower() != ".mp3":
        raise ValueError("A saída deste adaptador deve usar extensão .mp3")
    headers = dict(spec["headers"])
    if key:
        headers["Authorization" if provider == "fish" else "xi-api-key"] = (
            f"Bearer {key}" if provider == "fish" else key
        )
    request = urllib.request.Request(
        spec["url"], data=json.dumps(spec["body"]).encode("utf-8"),
        headers=headers, method="POST",
    )
    # Reserva antes da chamada faturável: existência da saída falha sem rede.
    with target.open("xb") as stream:
        try:
            with _open(request, timeout) as response:
                mime = response.headers.get("Content-Type", "").split(";")[0].lower()
                if mime not in {"audio/mpeg", "audio/mp3", "application/octet-stream"}:
                    raise AdapterError("Fornecedor retornou conteúdo diferente de áudio MP3")
                count = 0
                while True:
                    chunk = response.read(65536)
                    if not chunk:
                        break
                    count += len(chunk)
                    if count > 50_000_000:
                        raise AdapterError("Resposta excedeu o limite local de 50 MB")
                    stream.write(chunk)
                if count == 0:
                    raise AdapterError("Fornecedor retornou áudio vazio")
        except Exception as exc:
            stream.close()
            target.unlink(missing_ok=True)
            if isinstance(exc, (AdapterError, ValueError)):
                raise
            raise AdapterError("Falha ao receber ou salvar áudio; saída incompleta removida") from None
    return target


def _json_request(url, headers=None, timeout=20):
    request = urllib.request.Request(url, headers=headers or {}, method="GET")
    try:
        with _open(request, timeout) as response:
            data = response.read(5_000_001)
    except AdapterError:
        raise
    except (TimeoutError, OSError):
        raise AdapterError("Falha ao receber resposta JSON") from None
    if len(data) > 5_000_000:
        raise AdapterError("Resposta JSON excedeu o limite local de 5 MB")
    try:
        result = json.loads(data)
    except (ValueError, UnicodeDecodeError):
        raise AdapterError("Fornecedor retornou JSON inválido") from None
    if not isinstance(result, dict):
        raise AdapterError("Fornecedor retornou formato inesperado")
    return result


def eleven_voices(search="", *, timeout=20):
    """Consulta a primeira página da conta, sem sintetizar nem selecionar voz."""
    if not isinstance(search, str) or len(search) > 200:
        raise ValueError("Busca de voz inválida")
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise AdapterError("Variável ELEVENLABS_API_KEY ausente")
    url = "https://api.elevenlabs.io/v2/voices?" + urllib.parse.urlencode({
        "search": search, "page_size": 100,
    })
    return _json_request(url, {"xi-api-key": key}, timeout)


def openverse_search(query, *, kind="audio", page_size=10, timeout=20):
    """Pesquisa metadados. Licença e origem retornadas exigem revisão antes de uso."""
    if kind not in {"audio", "image"}:
        raise ValueError("kind deve ser audio ou image")
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        raise ValueError("Busca Openverse inválida")
    if not isinstance(page_size, int) or not 1 <= page_size <= 20:
        raise ValueError("page_size anônimo deve estar entre 1 e 20")
    endpoint = "audio" if kind == "audio" else "images"
    url = f"https://api.openverse.org/v1/{endpoint}/?" + urllib.parse.urlencode({
        "q": query, "page_size": page_size,
    })
    return _json_request(url, {"User-Agent": "AI-Video-Studio/0.1"}, timeout)
