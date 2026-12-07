#!/usr/bin/env python3
"""Materializa somente o subset Real SFX auditado, por commit e SHA256; sem extras."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.install_essential_tools import ensure_download


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download",action="store_true",help="Baixar somente scripts/readmes fixados, cerca de1.2MB")
    args=parser.parse_args()
    lock=json.loads((ROOT/"ferramentas/real-sfx-source.lock.json").read_text())
    base=f"ferramentas/vendor/real-sfx-{lock['commit'][:12]}"
    results=[]
    for item in lock["files"]:
        results.append(ensure_download({"path":f"{base}/{item['path']}","url":f"https://raw.githubusercontent.com/Clipwing/skills/{lock['commit']}/skills/real-sfx/{item['path']}",
            "sha256":item["sha256"],"max_bytes":300000},args.download))
    print(json.dumps({"commit":lock["commit"],"files":len(results),"present":sum(x["installed"] for x in results),
        "bytes":sum(x.get("bytes",0) for x in results),"models_installed":False,"skill_discovery_installed":False},indent=2))


if __name__=="__main__":
    main()
