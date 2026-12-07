#!/usr/bin/env python3
"""Servidor local do Chatterbox pt-BR para voice-generate --provider chatterbox.

Roda no ambiente próprio do Chatterbox, não no .venv do estúdio. Só baixa pesos
com --download. Instalação e limites: documentacao/INTEGRACOES.md.
"""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODEL = "chatterbox-pt-br"
MAX_CHARS = 300  # limite usado na demonstração oficial
# Revisões consultadas em 2026-12-07.
WEIGHTS = {
    "ResembleAI/Chatterbox-Multilingual-pt-br": (
        "b3952f18bc2eaa72b9bd7c17d2c4653bcad4770d",
        ["t3_pt_br.safetensors", "s3gen_v3.pt", "grapheme_mtl_merged_expanded_v1.json"]),
    "ResembleAI/chatterbox": ("5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18", ["ve.pt", "conds.pt"]),
}


def voice_files(folder):
    """Cada WAV autorizado vira uma voz com o nome do arquivo."""
    files = sorted(folder.glob("*.wav")) if folder else []
    return {p.stem: p for p in files if re.fullmatch(r"[A-Za-z0-9_-]{1,128}", p.stem) and p.stem != "default"}


def download(folder):
    from huggingface_hub import snapshot_download
    for repo, (revision, names) in WEIGHTS.items():
        snapshot_download(repo, revision=revision, allow_patterns=names, local_dir=folder)


def load_engine(folder, device):
    """Mesma montagem da demonstração oficial: T3 pt-BR, S3Gen v3 e codificador do modelo base."""
    missing = [n for _, names in WEIGHTS.values() for n in names if not (folder / n).is_file()]
    if missing:
        raise SystemExit(f"Faltam pesos em {folder}: {', '.join(missing)}. Use --download após autorizar cerca de 3,2 GB.")
    import torch
    from safetensors.torch import load_file
    from chatterbox.mtl_tts import (ChatterboxMultilingualTTS, Conditionals, MTLTokenizer, S3Gen, T3, T3Config,
                                    VoiceEncoder)

    def weights(name):
        return torch.load(folder / name, map_location="cpu", weights_only=True)
    encoder, t3, s3gen = VoiceEncoder(), T3(T3Config.multilingual()), S3Gen()
    encoder.load_state_dict(weights("ve.pt"))
    t3.load_state_dict(load_file(folder / "t3_pt_br.safetensors"))
    s3gen.load_state_dict(weights("s3gen_v3.pt"), strict=False)
    for part in (encoder, t3, s3gen):
        part.to(device).eval()
    tokenizer = MTLTokenizer(str(folder / "grapheme_mtl_merged_expanded_v1.json"))

    def default_voice():
        return Conditionals.load(folder / "conds.pt").to(device)
    model = ChatterboxMultilingualTTS(t3, s3gen, encoder, tokenizer, device, conds=default_voice())

    def speak(text, reference):
        if reference is None:
            model.conds = default_voice()
        wav = model.generate(text, language_id="pt", audio_prompt_path=str(reference) if reference else None)
        return wav.squeeze(0).cpu().numpy().astype("float32").tobytes(), model.sr
    return speak


def to_mp3(samples, rate):
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp) / "fala.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
                        "-b:a", "192k", str(out)], input=samples, check=True, timeout=120)
        return out.read_bytes()


def make_server(speak, voices_dir, port):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, mime="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def local_host(self):
            # Impede que uma página aberta no navegador use o servidor por outro nome de host.
            return self.headers.get("Host", "").split(":")[0] in {"127.0.0.1", "localhost"}

        def do_GET(self):
            if not self.local_host() or self.path != "/v1/audio/voices":
                return self.reply(404, {"error": "não encontrado"})
            names = ["default", *voice_files(voices_dir)]
            self.reply(200, {"voices": [{"voice_id": n, "name": n, "language": "pt"} for n in names]})

        def do_POST(self):
            if not self.local_host() or self.path != "/v1/audio/speech":
                return self.reply(404, {"error": "não encontrado"})
            try:
                size = int(self.headers.get("Content-Length", 0))
                if self.headers.get("Content-Type") != "application/json" or not 0 < size <= 20_000:
                    raise ValueError("pedido inválido")
                body = json.loads(self.rfile.read(size))
                text, voice = body["input"], body.get("voice", "default")
                if body.get("model") != MODEL or body.get("response_format") != "mp3":
                    raise ValueError(f"use model {MODEL} e response_format mp3")
                if not isinstance(text, str) or not text.strip() or len(text) > MAX_CHARS:
                    raise ValueError(f"texto deve ter de 1 a {MAX_CHARS} caracteres")
                reference = None if voice == "default" else voice_files(voices_dir)[voice]
            except (ValueError, KeyError, TypeError, AttributeError) as exc:
                return self.reply(400, {"error": str(exc)})
            try:
                audio = to_mp3(*speak(text, reference))
            except Exception as exc:  # o servidor segue ativo; o detalhe fica no terminal local
                print(f"Falha na síntese: {exc!r}")
                return self.reply(500, {"error": "falha na síntese"})
            self.reply(200, audio, "audio/mpeg")
    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models-dir", type=Path, default=ROOT / "ferramentas/models/chatterbox-pt-br")
    parser.add_argument("--voices-dir", type=Path, default=os.environ.get("STUDIO_PRIVATE_VOICES_DIR") or None,
                        help="Pasta fora do Git com WAVs de vozes autorizadas")
    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--port", type=int, default=3901)
    parser.add_argument("--download", action="store_true", help="Baixar cerca de 3,2 GB de pesos, após autorização")
    args = parser.parse_args()
    if args.download:
        download(args.models_dir)
    server = make_server(load_engine(args.models_dir, args.device), args.voices_dir, args.port)
    print(f"Chatterbox pt-BR em http://127.0.0.1:{args.port} (Ctrl+C encerra)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
