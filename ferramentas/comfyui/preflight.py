"""Compara workflow API em JSON com nós e modelos anunciados pelo servidor local."""
import argparse
import json
from pathlib import Path
import urllib.request


def check(workflow, registry):
    if not isinstance(workflow, dict) or not workflow:
        raise ValueError("Forneça um workflow no formato de API do ComfyUI, com IDs no topo.")
    missing = []
    for node_id, node in workflow.items():
        if not isinstance(node, dict) or not isinstance(node.get("class_type"), str):
            raise ValueError(f"Nó inválido em {node_id}")
        kind = node["class_type"]
        if kind not in registry:
            missing.append({"node":node_id, "class_type":kind})
            continue
        inputs = registry[kind].get("input", {})
        for group in ("required", "optional"):
            for name, spec in inputs.get(group, {}).items():
                value = node.get("inputs", {}).get(name)
                if value is None and group == "required":
                    missing.append({"node":node_id, "missing_input":name})
                elif isinstance(value, list) and len(value) == 2:
                    if str(value[0]) not in workflow:
                        missing.append({"node":node_id, "unresolved_connection":value})
                elif spec and isinstance(spec[0], list) and value is not None and value not in spec[0]:
                    missing.append({"node":node_id, "input":name, "unavailable_choice":value})
    return {"nodes":len(workflow),"ready_for_submission":not missing,"missing":missing,
            "scope":"Classes, entradas, conexões e listas de escolhas anunciadas. Inferência e memória exigem um job real."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workflow", type=Path)
    p.add_argument("--port", type=int, default=8188)
    args = p.parse_args()
    with urllib.request.urlopen(f"http://127.0.0.1:{args.port}/object_info", timeout=20) as r:
        result = check(json.loads(args.workflow.read_text()), json.load(r))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ready_for_submission"] else 1)
