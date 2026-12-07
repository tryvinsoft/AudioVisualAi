"""Instala recursos de direção fixados pelo lock, sem executar código upstream."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "ferramentas/resources.lock.json"


def install(group):
    target = ROOT / "ferramentas/vendor" / group["directory"]

    def fetch(entry):
        name = entry["path"]
        dest = target / name
        size = entry["size"]

        def valid(data):
            header = f"blob {len(data)}\0".encode()
            return len(data) == size and hashlib.sha1(header + data).hexdigest() == entry["blob"]

        if dest.exists():
            if valid(dest.read_bytes()):
                return
            raise ValueError(f"Arquivo modificado no destino: {dest}")
        url = f"https://raw.githubusercontent.com/{group['repository']}/{group['commit']}/{name}"
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read(size + 1)
        if not valid(data):
            raise ValueError(f"Conteúdo divergente do commit: {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as handle:
            temp = Path(handle.name)
            handle.write(data)
        try:
            dest.hardlink_to(temp)
        except FileExistsError:
            if not valid(dest.read_bytes()):
                raise ValueError(f"Conflito durante instalação: {dest}")
        finally:
            temp.unlink()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, group["files"]))
    print(target)


if __name__ == "__main__":
    lock = json.loads(LOCK.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=sorted(lock))
    for name in parser.parse_args().groups:
        install(lock[name])
