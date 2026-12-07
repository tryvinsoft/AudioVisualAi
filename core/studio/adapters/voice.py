"""Narração por roteiro em serviços pagos, com teto de custo, e em servidores de voz locais."""
import json
import math
import os
from pathlib import Path
import re
import subprocess
import urllib.parse

from . import services
from .services import AdapterError
from ..media import probe
from ..project import require_approval
from ..storage import atomic_write, digest, json_text, project_lock
from ..validation import validate_project

NAMES = ("voice-status", "voice-list", "voice-estimate", "voice-generate")
PRICES_CHECKED = "2026-12-07"
# Preço em US$ usado no teto. Fish cobra por milhão de bytes UTF-8; ElevenLabs por mil caracteres.
PROVIDERS = {
    "fish": {"key": "FISH_API_KEY", "voice": "FISH_VOICE_ID", "default": "s3-pro",
             "unit": "bytes_utf8", "per": 1_000_000,
             # Tabela oficial + US$ 15. Em 2026-12-07, com vozes licenciadas, o débito real foi
             # US$ 15/M no s3-pro-free (tabela 0) e US$ 30/M no s3-pro (tabela 15). Nos outros é precaução.
             "prices": {"s3-pro": 30.0, "s3-pro-free": 15.0, "drama-3": 65.0, "s2.1-pro": 30.0, "s2-pro": 30.0},
             "source": "https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits"},
    "elevenlabs": {"key": "ELEVENLABS_API_KEY", "voice": "ELEVENLABS_VOICE_ID", "default": "eleven_multilingual_v2",
                   "unit": "caracteres", "per": 1000,
                   "prices": {"eleven_multilingual_v2": .08, "eleven_v4": .08, "eleven_v3": .08,
                              "eleven_v4_turbo": .04, "eleven_flash_v2_5": .04},
                   "source": "https://elevenlabs.io/pricing/api"},
    # Locais: sem tarifa. Só entram modelos com licença dos pesos conferida na fonte.
    "voicestudio": {"url": "VOICESTUDIO_URL", "voice": "VOICESTUDIO_VOICE_ID", "default": "voxcpm2",
                    "unit": "caracteres", "per": 1, "prices": {"voxcpm2": 0.0, "omnivoice": 0.0},
                    "licenses": {"voxcpm2": "Apache-2.0", "omnivoice": "CC-BY-NC: proibido em uso comercial"},
                    "source": "https://github.com/VoiceStudio-Labs/VoiceStudio/blob/main/LICENSE-NOTICE.md"},
    "chatterbox": {"url": "CHATTERBOX_URL", "voice": "CHATTERBOX_VOICE_ID", "default": "chatterbox-pt-br",
                   "unit": "caracteres", "per": 1, "prices": {"chatterbox-pt-br": 0.0}, "max_chars": 300,
                   "licenses": {"chatterbox-pt-br": "MIT"},
                   "source": "https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br"},
}
LOCAL = {name for name, p in PROVIDERS.items() if "url" in p}
ENV_NAMES = {p[k] for p in PROVIDERS.values() for k in ("key", "voice", "url") if k in p}


def load_env(path):
    """Lê somente as variáveis de voz de um arquivo indicado; o ambiente tem precedência."""
    if path is None:
        return
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        name, sep, value = line.strip().removeprefix("export ").partition("=")
        name, value = name.strip(), value.strip()
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if sep and name in ENV_NAMES and value and not os.environ.get(name, "").strip():
            os.environ[name] = value


def _headers(provider):
    name = PROVIDERS[provider]["key"]
    key = os.environ.get(name, "").strip()
    if not key:
        raise AdapterError(f"Variável {name} ausente; preencha o .env local e use --env-file .env")
    if not re.fullmatch(r"[\x21-\x7e]+", key):
        raise AdapterError(f"Variável {name} contém espaços ou caracteres inválidos")
    return {"Authorization": f"Bearer {key}"} if provider == "fish" else {"xi-api-key": key}


def _local_voices(provider):
    url = services.local_url(provider)
    try:
        found = services._json_request(url + "/v1/audio/voices").get("voices") or []
    except AdapterError as exc:
        raise AdapterError(f"{provider} não respondeu em {url}; inicie o servidor local. {exc}") from None
    # Os nomes da OpenAI no VoiceStudio são apelidos da voz padrão, não vozes diferentes.
    return [{k: v.get(k) for k in ("voice_id", "name", "language")} for v in found if v.get("type") != "openai_alias"]


def status(provider):
    """Consulta de leitura: confirma a chave e mostra saldo, sem sintetizar."""
    if provider in LOCAL:
        return {"provider": provider, "url": services.local_url(provider), "voices": len(_local_voices(provider)),
                "model_licenses": PROVIDERS[provider]["licenses"]}
    headers = _headers(provider)
    if provider == "fish":
        data = services._json_request("https://api.fish.audio/wallet/self/api-credit", headers)
        return {"provider": provider, **{k: data.get(k) for k in ("credit", "available_credit", "balance_status")}}
    data = services._json_request("https://api.elevenlabs.io/v1/user/subscription", headers)
    used, limit = data.get("character_count"), data.get("character_limit")
    return {"provider": provider, "tier": data.get("tier"), "status": data.get("status"),
            "character_count": used, "character_limit": limit,
            "remaining": limit - used if isinstance(used, int) and isinstance(limit, int) else None}


def voices(provider, search="", language="pt", limit=20, licensed=False):
    if licensed and provider != "fish":
        raise ValueError("--licensed existe somente na Fish Audio")
    if not 1 <= limit <= 100:
        raise ValueError("limit deve estar entre 1 e 100")
    if len(search) > 200 or not re.fullmatch(r"[A-Za-z-]{0,12}", language):
        raise ValueError("Busca ou idioma inválido")
    if provider in LOCAL:
        found = [v for v in _local_voices(provider) if search.lower() in (v["name"] or "").lower()]
        return {"provider": provider, "voices": found[:limit], "has_more": len(found) > limit,
                "note": "Clonagem só com autorização do titular da voz; guarde as amostras fora do Git."}
    # A busca pública da Fish responde sem chave; a da ElevenLabs pertence à conta.
    public = provider == "fish" and not os.environ.get("FISH_API_KEY", "").strip()
    headers = {} if public else _headers(provider)
    query = {"page_size": limit}
    if language:
        query["language"] = language
    if licensed:
        query["licensed"] = "true"
    if search:
        query["title" if provider == "fish" else "search"] = search
    base = "https://api.fish.audio/model?" if provider == "fish" else "https://api.elevenlabs.io/v2/voices?"
    data = services._json_request(base + urllib.parse.urlencode(query), headers)
    if provider == "fish":
        found = [{"voice_id": v.get("_id"), "name": v.get("title"), "languages": v.get("languages"),
                  "tags": v.get("tags"), "author": (v.get("author") or {}).get("nickname"),
                  "uses": v.get("task_count"), "licensed": v.get("licensed")} for v in data.get("items", []) if v.get("type") == "tts"]
    else:
        found = [{k: v.get(k) for k in ("voice_id", "name", "category", "labels", "description", "preview_url")}
                 for v in data.get("voices", [])]
    return {"provider": provider, "voices": found, "has_more": data.get("has_more"),
            "note": "Nome e popularidade não comprovam direitos: confirme a licença e evite vozes que imitem pessoas reais."}


def read_script(path):
    lines = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(lines, list) or not 1 <= len(lines) <= 100:
        raise ValueError("Roteiro deve ser uma lista JSON com 1 a 100 falas")
    for line in lines:
        services._text(line, 2000)
    return lines


def estimate(provider, lines, model=None):
    """Cálculo local; plano, câmbio e impostos ficam fora. Conferir o saldo depois."""
    info = PROVIDERS[provider]
    model = model or info["default"]
    if model not in info["prices"]:
        raise ValueError(f"Sem preço conferido para {model}; opções: {', '.join(info['prices'])}")
    max_chars = info.get("max_chars", 2000)
    for n, text in enumerate(lines, 1):
        if len(text) > max_chars:
            raise ValueError(f"Fala {n} passa de {max_chars} caracteres, limite de {provider}; divida em duas")
    units = sum(len(x.encode("utf-8")) if provider == "fish" else len(x) for x in lines)
    result = {"provider": provider, "model": model, "lines": len(lines), "units": units, "unit": info["unit"],
              "estimated_usd": round(units / info["per"] * info["prices"][model], 6),
              "price_source": info["source"], "price_checked": PRICES_CHECKED}
    if provider in LOCAL:
        result["model_license"] = info["licenses"][model]
    return result


def _to_wav(source, target):
    partial = target.with_name(target.stem + ".partial.wav")
    try:
        result = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(source), "-ac", "1", "-ar", "48000",
                                 "-c:a", "pcm_s16le", str(partial)], capture_output=True, timeout=120)
        if result.returncode:
            raise AdapterError(f"FFmpeg não decodificou {source.name}; o MP3 recebido foi preservado")
        partial.replace(target)
    except (OSError, subprocess.TimeoutExpired):
        raise AdapterError(f"Falha ao converter {source.name}; o MP3 recebido foi preservado") from None
    finally:
        partial.unlink(missing_ok=True)


def generate(project, provider, lines, voice_id, output_dir, *, model=None, max_usd=None, allow_paid=False):
    """Gera v1.mp3/v1.wav… e voz.json. Repetir o comando reaproveita falas já pagas."""
    cost = estimate(provider, lines, model)
    model = cost["model"]
    services._identifier(voice_id, "voice_id")
    local = provider in LOCAL
    if not local:
        if max_usd is None or not math.isfinite(max_usd) or max_usd < 0:
            raise ValueError("Informe --max-usd com o teto autorizado pelo usuário")
        if allow_paid is not True:
            raise AdapterError("Geração remota requer --allow-paid após o usuário autorizar custo, voz e texto")
        _headers(provider)
    out = Path(output_dir)
    with project_lock(project):
        validate_project(project)
        require_approval(project)
        out.mkdir(parents=True, exist_ok=True)
        record_path = out / "voz.json"
        record = {"provider": provider, "model": model, "voice_id": voice_id, "lines": {}}
        if local:
            record["model_license"] = cost["model_license"]
        if record_path.exists():
            old = json.loads(record_path.read_text(encoding="utf-8"))
            if any(old.get(k) != record[k] for k in ("provider", "model", "voice_id")):
                raise ValueError("A pasta contém outra voz ou modelo; use uma pasta nova")
            record = old
        pending = []
        for n, text in enumerate(lines, 1):
            mp3, saved = out / f"v{n}.mp3", record["lines"].get(str(n))
            if saved and saved["text"] == text and mp3.is_file() and digest(mp3) == saved["sha256"]:
                continue
            if saved or mp3.exists() or (out / f"v{n}.wav").exists():
                raise ValueError(f"Fala {n} já existe com outro conteúdo; use uma pasta nova")
            pending.append((n, text))
        cost = estimate(provider, [text for _, text in pending], model)
        if not local and cost["estimated_usd"] > max_usd:
            raise AdapterError(f"Estimativa de US$ {cost['estimated_usd']} excede o teto de US$ {max_usd}")
        for n, text in pending:
            mp3 = services.synthesize(provider, text, voice_id, out / f"v{n}.mp3", model=model,
                                      allow_paid=not local, timeout=600 if local else 60)
            # Registro antes da conversão: uma falha local não provoca nova cobrança.
            record["lines"][str(n)] = {"text": text, "sha256": digest(mp3)}
            atomic_write(record_path, json_text(record))
        durations = []
        for n in range(1, len(lines) + 1):
            wav = out / f"v{n}.wav"
            if not wav.exists():
                _to_wav(out / f"v{n}.mp3", wav)
            durations.append(round(float(probe(wav)["format"]["duration"]), 3))
    return {**cost, "generated": len(pending), "reused": len(lines) - len(pending), "output_dir": str(out),
            "durations_seconds": durations,
            "note": "Revisar a audição e a licença da voz; importar o áudio altera os assets e exige nova aprovação."}


def register(sub):
    def add(name, text, network=True):
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("--provider", choices=tuple(PROVIDERS), required=True)
        if network:
            cmd.add_argument("--env-file", type=Path, help="Arquivo local com chaves e vozes, por exemplo .env")
        return cmd
    add("voice-status", "Conferir chave e saldo, sem gerar áudio")
    cmd = add("voice-list", "Listar vozes disponíveis, sem gerar áudio")
    cmd.add_argument("--search", default="")
    cmd.add_argument("--language", default="pt")
    cmd.add_argument("--limit", type=int, default=20)
    cmd.add_argument("--licensed", action="store_true", help="Fish: só vozes com direitos obtidos do titular")
    cmd = add("voice-estimate", "Estimar o custo de um roteiro, sem rede", network=False)
    cmd.add_argument("--script", type=Path, required=True, help="Lista JSON de falas")
    cmd.add_argument("--model")
    cmd = add("voice-generate", "Gerar a narração de um projeto aprovado, com teto de custo")
    cmd.add_argument("project", type=Path)
    cmd.add_argument("--script", type=Path, required=True, help="Lista JSON de falas")
    cmd.add_argument("--voice-id", help="Padrão: variável *_VOICE_ID do provedor")
    cmd.add_argument("--model")
    cmd.add_argument("--output-dir", type=Path, required=True)
    cmd.add_argument("--max-usd", type=float, help="Teto autorizado pelo usuário; obrigatório nos serviços pagos")
    cmd.add_argument("--allow-paid", action="store_true", help="Somente após autorização de custo, voz e texto")


def execute(args):
    if args.command == "voice-estimate":
        return estimate(args.provider, read_script(args.script), args.model)
    load_env(args.env_file)
    if args.command == "voice-status":
        return status(args.provider)
    if args.command == "voice-list":
        return voices(args.provider, args.search, args.language, args.limit, args.licensed)
    voice_id = args.voice_id or os.environ.get(PROVIDERS[args.provider]["voice"], "").strip()
    return generate(args.project, args.provider, read_script(args.script), voice_id, args.output_dir,
                    model=args.model, max_usd=args.max_usd, allow_paid=args.allow_paid)
