"""Inventário sem instalar ferramentas nem ler segredos."""
import importlib.metadata
import os
from pathlib import Path
import platform
import shutil
import subprocess
from .storage import now


def command(args):
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=10)
        return {"returncode": proc.returncode, "output": (proc.stdout + proc.stderr).strip()[:4000]}
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return {"error": type(exc).__name__}


def doctor(base):
    memory = {}
    if Path("/proc/meminfo").exists():
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            if key in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
                memory[key + "_bytes"] = int(value.strip().split()[0]) * 1024
    disk = shutil.disk_usage(base)
    versions = {}
    for name, flag in (("ffmpeg", "-version"), ("ffprobe", "-version"), ("yt-dlp", "--version"),
                       ("python3", "--version"), ("node", "--version"), ("npm", "--version"),
                       ("uv", "--version"), ("blender", "--version"), ("claude", "--version")):
        binary = shutil.which(name)
        result = command([binary, flag]) if binary else {"available": False}
        if "output" in result:
            result["output"] = result["output"].splitlines()[0] if result["output"] else ""
        versions[name] = {"path": binary, **result}
    versions["codex"] = {"path": shutil.which("codex"), "note": "Existência do binário não valida o runtime; executar --version manualmente."}
    versions["whisper"] = {"path": shutil.which("whisper")}
    cgroups = {}
    for name in ("memory.max", "cpu.max"):
        path = Path("/sys/fs/cgroup") / name
        if path.exists():
            cgroups[name] = path.read_text().strip()
    return {"captured_at": now(), "os": platform.platform(), "python": platform.python_version(),
        "cpu": command(["lscpu"]), "logical_cpus": os.cpu_count(), "memory": memory,
        "cgroups": cgroups, "disk": {"total_bytes": disk.total, "free_bytes": disk.free, "used_bytes": disk.used},
        "gpu_pci": command(["lspci", "-nn"]), "nvidia": command(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"]),
        "tools": versions, "dependencies": {name: importlib.metadata.version(name) for name in ("jsonschema", "Pillow", "PyYAML")},
        "note": "VRAM desconhecida quando nvidia-smi falha. Nenhum serviço pago ou download de modelos foi acionado."}
