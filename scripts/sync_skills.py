#!/usr/bin/env python3
"""Expose the studio's single skill source to Codex and Claude Code.

Only missing symlinks are created. Existing content is never replaced.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from typing import Any


AGENT_PATHS = {"codex": Path(".agents/skills"), "claude": Path(".claude/skills")}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def skill_source(root: Path, skill: dict[str, Any]) -> Path:
    """Locate a skill; optional `source` keeps third-party bundles in their own layout."""
    base = root / "shared-skills"
    relative = Path(skill.get("source", skill["name"]))
    if relative.is_absolute() or ".." in relative.parts or relative.name != skill["name"]:
        raise ValueError(f"Origem de skill inválida: {relative}")
    folder = base / relative
    if folder.resolve() != base.resolve() / relative:
        raise ValueError(f"Origem de skill não pode passar por symlink: {relative}")
    return folder


def load_skills(root: Path) -> list[dict[str, Any]]:
    """Validate the portable entrypoints before installing any link."""
    source = root / "shared-skills"
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    skills = manifest["skills"]
    if not isinstance(skills, list) or not skills:
        raise ValueError("shared-skills/manifest.json deve listar skills")
    seen: set[str] = set()
    for skill in skills:
        name = skill["name"]
        if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name) or len(name) > 64:
            raise ValueError(f"Nome de skill inválido: {name!r}")
        if name in seen or name in {"synced", "anthropic-skills"}:
            raise ValueError(f"Nome duplicado ou reservado: {name}")
        seen.add(name)
        folder = skill_source(root, skill)
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"Fonte da skill deve ser diretório local: {folder}")
        entrypoint = folder / "SKILL.md"
        if entrypoint.is_symlink():
            raise ValueError(f"SKILL.md deve pertencer à fonte compartilhada: {entrypoint}")
        content = entrypoint.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError(f"Frontmatter ausente: {entrypoint}")
        fields = {}
        for line in parts[1].splitlines():
            key, separator, value = line.partition(":")
            if separator:
                fields[key.strip()] = value.strip().strip('"').strip("'")
        if fields.get("name") != name or not fields.get("description") or not parts[2].strip():
            raise ValueError(f"Frontmatter/instruções inválidos: {entrypoint}")
        agents = skill.get("compatible_agents", [])
        if not agents or not set(agents) <= set(AGENT_PATHS):
            raise ValueError(f"Agente desconhecido em {name}")
    return skills


def sync_skills(
    root: Path,
    target_dirs: dict[str, Path] | None = None,
    *,
    check: bool = False,
) -> dict[str, Any]:
    """Return a per-agent report, including partial installs on restricted mounts."""
    root = root.resolve()
    skills = load_skills(root)
    targets = target_dirs if target_dirs is not None else {
        agent: root / relative for agent, relative in AGENT_PATHS.items()
    }
    results = []
    for agent, target in targets.items():
        if agent not in AGENT_PATHS:
            raise ValueError(f"Agente desconhecido: {agent}")
        target = Path(target).expanduser().absolute()
        applicable = [skill for skill in skills if agent in skill["compatible_agents"]]
        directory_error = None
        if target.is_symlink() or any(parent.is_symlink() for parent in target.parents):
            directory_error = "Diretório de instalação é symlink; escolha o destino real explicitamente"
        elif target.exists() and not target.is_dir():
            directory_error = "Destino de instalação existe e não é diretório"
        elif not check:
            try:
                target.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                directory_error = f"{type(exc).__name__}: {exc}"

        for skill in applicable:
            name = skill["name"]
            source = skill_source(root, skill)
            link = target / name
            row = {"agent": agent, "skill": name, "path": str(link)}
            if directory_error:
                row.update(status="unavailable", detail=directory_error)
            elif link.is_symlink():
                try:
                    correct = link.resolve() == source
                except (OSError, RuntimeError):
                    correct = False
                if correct:
                    row["status"] = "ready"
                else:
                    row.update(status="conflict", detail="Symlink existente aponta para outra fonte; preservado")
            elif link.exists():
                row.update(status="conflict", detail="Arquivo ou diretório existente preservado")
            elif check:
                row["status"] = "missing"
            else:
                try:
                    link.symlink_to(os.path.relpath(source, start=target), target_is_directory=True)
                    row["status"] = "created"
                except OSError as exc:
                    row.update(status="unavailable", detail=f"{type(exc).__name__}: {exc}")
            results.append(row)

    successful = sum(row["status"] in {"ready", "created"} for row in results)
    return {
        "mode": "check" if check else "install",
        "status": "complete" if successful == len(results) else "partial" if successful else "incomplete",
        "source": str(root / "shared-skills"),
        "results": results,
        "note": "Links validados; descoberta dentro dos clientes requer verificação na sessão de cada agente",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--agent", choices=["all", *AGENT_PATHS], default="all")
    parser.add_argument("--check", action="store_true", help="Inspeciona sem criar diretórios ou links")
    parser.add_argument("--codex-dir", type=Path, help="Destino Codex explícito; padrão .agents/skills")
    parser.add_argument("--claude-dir", type=Path, help="Destino Claude explícito; padrão .claude/skills")
    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    targets = {
        agent: root / relative
        for agent, relative in AGENT_PATHS.items()
        if args.agent in {"all", agent}
    }
    if args.codex_dir is not None and "codex" in targets:
        targets["codex"] = args.codex_dir
    if args.claude_dir is not None and "claude" in targets:
        targets["claude"] = args.claude_dir
    try:
        report = sync_skills(root, targets, check=args.check)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
