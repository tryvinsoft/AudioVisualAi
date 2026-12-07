"""Consulta local dos guias de direção de terceiros fixados pelo estúdio."""
import json
from pathlib import Path

from .storage import ROOT


def guides(source, query):
    lock = json.loads((ROOT / "ferramentas/resources.lock.json").read_text())[source]
    directory = ROOT / "ferramentas/vendor" / lock["directory"]
    if not directory.is_dir():
        raise ValueError(f"Execute python3 scripts/install_studio_resources.py {source}")
    rows = []
    if source == "lemo":
        catalog = json.loads((directory / "styleboard/catalog.json").read_text())
        for item in catalog:
            file = directory / "styles" / item["slug"] / "STYLE.md"
            rows.append((file, item["en"], [item["slug"], item["cat_en"], *item.get("uses", [])]))
    else:
        for file in sorted((directory / "skills").glob("*/*.md")):
            rows.append((file, file.parent.name, [file.read_text(encoding="utf-8")]))
    words = query.casefold().split()
    matches = []
    for file, title, tags in rows:
        haystack = " ".join([title, *tags]).casefold()
        if file.is_file() and all(word in haystack for word in words):
            matches.append({"name":title, "guide":str(file.relative_to(ROOT))})
    return {"repository":lock["repository"], "commit":lock["commit"], "matches":matches,
            "license":str((directory / "LICENSE").relative_to(ROOT))}
