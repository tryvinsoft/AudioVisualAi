"""Persistência local, transações recuperáveis e proteção contra sobrescrita."""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def json_text(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def atomic_write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".studio-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def local_path(project, relative):
    root = Path(project).resolve()
    if Path(relative).is_absolute():
        raise ValueError("Caminho deve ser relativo ao projeto")
    result = (root / relative).resolve()
    if not result.is_relative_to(root) or result == root:
        raise ValueError("Caminho escapa do projeto")
    return result


@contextmanager
def project_lock(project):
    path = Path(project) / ".studio.lock"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("Projeto em uso; se houve falha, confira o PID em .studio.lock antes de removê-lo") from exc
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(str(os.getpid()))
        yield
    finally:
        path.unlink(missing_ok=True)


def transaction(project, files):
    """Caller deve manter lock. Journal preserva atualização entre vários arquivos."""
    project = Path(project)
    journal = project / ".studio-pending.json"
    if journal.exists():
        raise ValueError("Transação pendente: execute recover antes de continuar")
    for name in files:
        local_path(project, name)
        if name in {"manifest.json", "timeline.json", "assets.json", "approvals.json"}:
            from .validation import schema_validate
            schema_validate(json.loads(files[name]), Path(name).stem)
    atomic_write(journal, json_text(files))
    for name, text in files.items():
        atomic_write(local_path(project, name), text)
    journal.unlink()


def recover(project):
    with project_lock(project):
        journal = Path(project) / ".studio-pending.json"
        files = read_json(journal)
        for name, text in files.items():
            local_path(project, name)
            if not isinstance(text, str):
                raise ValueError("Journal inválido")
        for name, text in files.items():
            atomic_write(local_path(project, name), text)
        journal.unlink()


def digest(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def artifact_digest(project):
    root = Path(project)
    version = hashlib.sha256("".join(digest(root / name) for name in
        ("storyboard/STORYBOARD.md", "timeline.json", "assets.json")).encode())
    for file in sorted((root / "storyboard").rglob("*")):
        if file.is_symlink():
            raise ValueError("O storyboard aprovado deve conter arquivos locais")
        if file.is_file() and file != root / "storyboard/STORYBOARD.md":
            version.update(file.relative_to(root).as_posix().encode() + b"\0" + digest(file).encode())
    return version.hexdigest()
