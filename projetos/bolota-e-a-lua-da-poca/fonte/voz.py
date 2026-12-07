"""Gera as falas no Piper (provisórias) ou mede as já geradas e grava tempos.json, em frames de 30 fps.
Uso, na raiz: .venv/bin/python projetos/bolota-e-a-lua-da-poca/fonte/voz.py PASTA
Cada momento da coreografia começa numa fala própria: o começo do WAV é o marco, sem depender de transcrição."""
import json, math, struct, subprocess, sys, wave
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parents[2]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
FPS = 30
def som(p, lim=.02):
    """Início e fim audíveis, em segundos: silêncio de borda não pode deslocar o marco."""
    with wave.open(str(p)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes(); x = struct.unpack(f"<{n * ch}h", w.readframes(n))[::ch]
    q = sr // 100; e = [max(map(abs, x[i:i + q])) / 32768 for i in range(0, len(x) - q, q)]; v = [i for i, a in enumerate(e) if a > lim]
    return max(0, v[0] - 3) / 100, min(len(e), v[-1] + 8) / 100
cenas, falas, t = [], {}, 0
for n, f in enumerate(json.loads((here / "narracao.json").read_text()), 1):
    wav = out / f"v{n}.wav"
    if not wav.exists():
        if (out / "voz.json").exists(): raise SystemExit(f"Falta {wav}: não misturar voz paga com provisória.")
        (out / f"v{n}.txt").write_text(f["texto"])
        subprocess.run([root / "ferramentas/vendor/piper-1.9.0/bin/python", "-m", "piper", "-m", root / "ferramentas/models/piper/pt_BR-faber-medium.onnx", "-i", out / f"v{n}.txt", "-f", wav, "--length-scale", "1.12"], check=True)
    if not cenas or cenas[-1]["n"] != f["cena"]: cenas.append({"n": f["cena"], "id": f"s{f['cena']:02}", "inicio": t})
    a, b = som(wav); t += f["antes"]; d = math.ceil((b - a) * FPS)
    falas[f["id"]] = {"wav": n, "a": t, "b": t + d, "corte": round(a, 3), "cena": f["cena"], "texto": f["texto"]}
    t += d + f["depois"]; cenas[-1]["dur"] = t - cenas[-1]["inicio"]
a = {k: v["a"] for k, v in falas.items()}; b = {k: v["b"] for k, v in falas.items()}; ini = {c["n"]: c["inicio"] for c in cenas}
# marcos comuns à animação e ao som
PECAS = 16; p0, p1 = a["11a"] + 24, b["11b"] - 4
m = {"plim": a["5c"], "ploft": a["6b"], "tchibum": a["7b"], "susto": a["4b"], "bola": a["4c"] + 20,
     "passos": list(range(ini[3] + 9, a["3b"] + 1, 9)), "pecas": [round(p0 + (p1 - p0) * k / (PECAS - 1)) for k in range(PECAS)],
     "puxa": [[a["10a"], a["10b"]], [b["10c"] - 22, a["10d"]]], "solta": [[a["10b"], b["10b"] + 56], [a["10d"], b["10d"] + 56]], "enrola": a["13a"] + round((b["13a"] - a["13a"]) * .62)}
(here / "tempos.json").write_text(json.dumps({"fps": FPS, "width": 1920, "height": 1080, "total": t, "marcos": m, "cenas": cenas, "falas": falas}, ensure_ascii=False, indent=1) + "\n")
print(t, round(t / FPS, 1), "s"); [print(c) for c in cenas]
