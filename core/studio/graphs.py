"""Global/local views over explicit Vault links, with offline HTML and JSON.

No semantic inference, network request, graph database or Obsidian workspace
mutation. The Markdown parser and link resolution are shared with knowledge.py.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
from urllib.parse import quote

from .knowledge import _graph, _scan, check_knowledge
from .storage import ROOT


def build_graph(vault):
    """Return directed note links and their reverse indexes from a valid Vault."""
    check = check_knowledge(vault)
    if not check["valid"]:
        first = check["errors"][0]
        raise ValueError(f"Vault inválido: {first.get('path', '')}: {first['message']}. Execute knowledge-check.")
    root, notes, _, errors = _scan(vault)
    links, link_errors = _graph(root, notes)
    if errors or link_errors:
        raise ValueError("Vault mudou durante leitura; execute knowledge-check e repita")
    by_path = {note["relative"]: note for note in notes}
    by_id = {note["metadata"]["id"]: note for note in notes}
    if len(by_id) != len(notes):
        raise ValueError("IDs duplicados no Vault")
    reverse = {path: set() for path in by_path}
    for source, destinations in links.items():
        for destination in destinations:
            if source != destination:
                reverse[destination].add(source)

    def reference(path):
        note = by_path[path]
        return {"id": note["metadata"]["id"], "title": note["metadata"]["titulo"], "file": path}

    nodes, edges = [], []
    for identifier, note in sorted(by_id.items()):
        meta, path = note["metadata"], note["relative"]
        outgoing = links[path] - {path}
        nodes.append({"id": identifier, "title": meta["titulo"], "file": path,
                      "category": meta["categoria"], "status": meta["status"],
                      "tags": meta["tags"], "description": meta["descricao"],
                      "outgoing": [reference(p) for p in sorted(outgoing)],
                      "backlinks": [reference(p) for p in sorted(reverse[path])],
                      "degree": len(outgoing | reverse[path])})
        for target in sorted(outgoing):
            edges.append({"source": identifier, "target": by_path[target]["metadata"]["id"]})
    return {"schema_version": "1.0", "mode": "global", "focus_id": None, "depth": None,
            "vault": str(root), "vault_name": root.name, "nodes": nodes, "edges": edges,
            "scope": "Explicit links between valid Markdown notes inside the Vault; templates, external files, tags as nodes and semantic inference excluded.",
            "direction": "Links are directed; local distance follows outgoing links and backlinks.",
            "rag_implemented": False}


def resolve_focus(graph, focus):
    """Resolve a stable ID or a Markdown file within this Vault, without escape."""
    if not isinstance(focus, str) or not focus.strip():
        raise ValueError("Informe o ID ou arquivo da nota central")
    for node in graph["nodes"]:
        if node["id"] == focus:
            return node["id"]
    root = Path(graph["vault"])
    candidate = Path(focus)
    candidate = candidate if candidate.is_absolute() else root / candidate
    if candidate.suffix == "":
        candidate = candidate.with_suffix(".md")
    candidate = candidate.resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Nota central escapa do Vault")
    relative = candidate.relative_to(root).as_posix()
    matches = [node["id"] for node in graph["nodes"] if node["file"] == relative]
    if not matches:
        raise ValueError(f"Nota central não encontrada no inventário: {focus}")
    return matches[0]


def local_graph(graph, focus, depth=1):
    """Induced subgraph at a bounded distance in either direction of a link."""
    if isinstance(depth, bool) or not isinstance(depth, int) or not 0 <= depth <= 8:
        raise ValueError("Profundidade deve ser inteiro entre 0 e 8")
    focus_id = resolve_focus(graph, focus)
    neighbours = {node["id"]: set() for node in graph["nodes"]}
    for edge in graph["edges"]:
        neighbours[edge["source"]].add(edge["target"])
        neighbours[edge["target"]].add(edge["source"])
    selected, frontier = {focus_id}, {focus_id}
    for _ in range(depth):
        frontier = set().union(*(neighbours[node] for node in frontier)) - selected if frontier else set()
        selected.update(frontier)
    value = deepcopy(graph)
    value.update(mode="local", focus_id=focus_id, depth=depth)
    value["nodes"] = [node for node in value["nodes"] if node["id"] in selected]
    value["edges"] = [edge for edge in value["edges"] if edge["source"] in selected and edge["target"] in selected]
    value["scope"] += " Outgoing/backlink lists retain references to notes beyond this local snapshot."
    return value


def _html(graph, view, output_file):
    payload = deepcopy(graph)
    root = Path(graph["vault"])
    for node in payload["nodes"]:
        path = root / node["file"]
        node["href"] = quote(Path(os.path.relpath(path, output_file.parent)).as_posix(), safe="/")
        node["obsidian_url"] = "obsidian://open?path=" + quote(str(path), safe="")
    payload["initial_view"] = {key: view[key] for key in ("mode", "focus_id", "depth")}
    # JSON inside a script data block must not terminate the element or inject
    # markup, even if a note title contains HTML from an untrusted reference.
    data = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    data = data.replace("<", "\\u003c").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    template = Path(__file__).with_name("graphs_template.html").read_text(encoding="utf-8")
    return template.replace("__GRAPH_DATA__", data)


def write_graph(graph, output_dir, *, focus=None, depth=1, overwrite=False):
    """Create two derived artifacts; never alter source notes or personal layout."""
    view = local_graph(graph, focus, depth) if focus is not None else deepcopy(graph)
    directory = Path(output_dir)
    if directory.is_symlink():
        raise ValueError("Diretório de grafos não pode ser link simbólico")
    directory = directory.resolve()
    stem = "global" if focus is None else f"local-{view['focus_id']}-depth-{depth}"
    html_file, json_file = directory / f"{stem}.html", directory / f"{stem}.json"
    for path in (html_file, json_file):
        if path.is_symlink() or path.exists() and not overwrite:
            raise ValueError(f"Artefato já existe ou é link simbólico: {path}. Use --overwrite apenas para regenerar derivados.")
        if path.exists() and not path.is_file():
            raise ValueError(f"Destino não é arquivo: {path}")
    html = _html(graph, view, html_file)
    json_value = json.dumps(view, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    directory.mkdir(parents=True, exist_ok=True)
    # Exclusive creation by default protects work generated by another session.
    for path, content in ((json_file, json_value), (html_file, html)):
        with path.open("w" if overwrite else "x", encoding="utf-8") as handle:
            handle.write(content)
    return {"mode": view["mode"], "focus_id": view["focus_id"], "depth": view["depth"],
            "nodes": len(view["nodes"]), "edges": len(view["edges"]),
            "html": str(html_file), "json": str(json_file), "offline": True,
            "source_notes_changed": False, "rag_implemented": False,
            "limitations": ["Links explícitos; não avalia semântica, causalidade ou validade do conteúdo.",
                            "HTML inclui o snapshot completo do Vault para navegar entre focos; JSON local contém apenas o recorte solicitado."]}


def register(subparsers):
    """Register both commands on the studio's existing argparse subparsers."""
    for name in ("graph-global", "graph-local"):
        command = subparsers.add_parser(name, help="Gerar grafo navegável offline de links do Vault")
        command.add_argument("--vault", type=Path, default=ROOT / "conhecimento")
        command.add_argument("--output-dir", type=Path, default=ROOT / "documentacao" / "grafos")
        command.add_argument("--overwrite", action="store_true", help="Regenerar somente os artefatos derivados de mesmo nome")
        if name == "graph-local":
            command.add_argument("focus", help="ID estável ou arquivo relativo ao Vault")
            command.add_argument("--depth", type=int, default=1, help="Distância por links e backlinks, entre0 e8")


def execute(args):
    if args.command not in {"graph-global", "graph-local"}:
        raise ValueError("Comando de grafo desconhecido")
    graph = build_graph(args.vault)
    return write_graph(graph, args.output_dir,
                       focus=args.focus if args.command == "graph-local" else None,
                       depth=args.depth if args.command == "graph-local" else 1,
                       overwrite=args.overwrite)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    register(parser.add_subparsers(dest="command", required=True))
    args = parser.parse_args(argv)
    try:
        print(json.dumps(execute(args), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Erro: {exc}\n")


if __name__ == "__main__":
    main()
