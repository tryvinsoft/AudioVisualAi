"""Verifica descoberta de skills nos dois CLIs por suas interfaces de controle."""
import json
from pathlib import Path
import selectors
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def request(command, messages, predicate):
    with subprocess.Popen(command, cwd=ROOT, text=True, bufsize=1, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            for message in messages:
                proc.stdin.write(json.dumps(message) + "\n")
            proc.stdin.flush()
            end = time.monotonic() + 35
            with selectors.DefaultSelector() as selector:
                selector.register(proc.stdout, selectors.EVENT_READ)
                while time.monotonic() < end and selector.select(max(0, end - time.monotonic())):
                    line = proc.stdout.readline()
                    if not line:
                        break
                    payload = json.loads(line)
                    if predicate(payload):
                        return payload
            raise RuntimeError(f"Sem resposta de descoberta do cliente {command[0]}")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()


def check():
    expected = {item["name"] for item in json.loads((ROOT / "shared-skills/manifest.json").read_text())["skills"]}
    codex = request(["codex","app-server"], [
        {"id":1,"method":"initialize","params":{"clientInfo":{"name":"studio","version":"1.0.0"}}},
        {"method":"initialized"},
        {"id":2,"method":"skills/list","params":{"cwds":[str(ROOT)],"forceReload":True}},
    ], lambda p: p.get("id") == 2)
    codex_skills = {s["name"] for row in codex["result"]["data"] for s in row["skills"]
                    if s.get("enabled", True) and Path(s["path"]).resolve().is_relative_to(ROOT/"shared-skills")}
    claude = request(["claude","-p","--verbose","--input-format","stream-json","--output-format","stream-json"], [
        {"type":"control_request","request_id":"studio-skills","request":{"subtype":"initialize"}},
    ], lambda p: p.get("type") == "control_response" and p["response"].get("request_id") == "studio-skills")
    commands = claude["response"]["response"]["commands"]
    claude_skills = {item["name"] for item in commands} & expected
    return {"method":"Codex app-server skills/list e Claude Code initialize, sem enviar prompt a modelos",
            "codex":sorted(codex_skills),"claude":sorted(claude_skills),
            "passed":codex_skills == claude_skills == expected}


if __name__ == "__main__":
    result = check()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result["passed"] else 1)
