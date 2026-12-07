#!/usr/bin/env python3
"""Roda no PC com GPU os trechos de `refilm-plan --engine local`, usando o WanGP instalado lá.

Uso: python3 scripts/refilm_local.py PLANO PASTA_DO_WANGP [--only trecho-01] [--dry-run] [--python CAMINHO]

Só biblioteca padrão. Não instala nem baixa nada por conta própria, mas o WanGP baixa os
modelos na primeira geração (cerca de 35 GB). O áudio final é sempre o da gravação original.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("wangp", type=Path)
    parser.add_argument("--only", action="append", metavar="TRECHO")
    parser.add_argument("--dry-run", action="store_true", help="Só validar os ajustes no WanGP")
    parser.add_argument("--python", default=sys.executable, help="Python do ambiente do WanGP")
    args = parser.parse_args(argv)
    folder, wangp = args.plan.resolve(strict=True), args.wangp.resolve(strict=True)
    plan = json.loads((folder / "plano.json").read_text(encoding="utf-8"))
    if plan.get("tipo") != "refilmagem-local":
        raise SystemExit("Plano incompatível; gere com refilm-plan --engine local")
    if not (wangp / "wgp.py").is_file():
        raise SystemExit(f"wgp.py não encontrado em {wangp}")
    parts = [p for p in plan["trechos"] if not args.only or p["id"] in args.only]
    if not parts or args.only and len(parts) != len(set(args.only)):
        raise SystemExit("Trecho inexistente; disponíveis: " + ", ".join(p["id"] for p in plan["trechos"]))
    lora = json.loads((folder / parts[0]["ajustes"]).read_text(encoding="utf-8"))["activated_loras"][0]
    if not (wangp / "loras/ltx2" / lora).is_file():
        raise SystemExit(f"Baixe {lora} de https://huggingface.co/Cseti/LTX2.3-22B_IC-LoRA-CrossView-Prompt para {wangp / 'loras/ltx2'}")
    for part in parts:
        final = folder / f"{part['id']}-refilmado.mp4"
        if final.exists() and not args.dry_run:
            print(f"{final.name} já existe; pulado")
            continue
        with tempfile.TemporaryDirectory(prefix=".gerando-", dir=folder) as temp:
            work = Path(temp)
            settings = json.loads((folder / part["ajustes"]).read_text(encoding="utf-8"))
            settings["video_guide"] = str(folder / part["video"])
            (work / "ajustes.json").write_text(json.dumps(settings), encoding="utf-8")
            (work / "saida").mkdir()
            command = [args.python, "wgp.py", "--process", str(work / "ajustes.json"), "--output-dir", str(work / "saida")] + (["--dry-run"] if args.dry_run else [])
            if subprocess.run(command, cwd=wangp).returncode:
                raise SystemExit(f"O WanGP falhou em {part['id']}")
            if args.dry_run:
                continue
            made = sorted((work / "saida").rglob("*.mp4"), key=lambda p: p.stat().st_mtime)
            if not made:
                raise SystemExit(f"O WanGP terminou sem vídeo em {part['id']}")
            # Imagem gerada, voz original, na duração exata do trecho.
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(made[-1]), "-i", str(folder / part["video"]), "-map", "0:v:0", "-map", "1:a:0", "-t", str(part["duracao_util_s"]),
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(work / "final.mp4")], check=True)
            (work / "final.mp4").rename(final)
        print(f"{final.name} pronto, câmera {part['camera']}")


if __name__ == "__main__":
    main()
