"""Importa recursos e monta timeline.json. Uso, na raiz: .venv/bin/python .../montar.py PASTA_VOZ PASTA_AUDIO VIDEO.mp4 REVISAO"""
import json, subprocess, sys, wave
from pathlib import Path
here = Path(__file__).resolve().parent; project = here.parent; root = project.parents[1]
voz, audio, video, rev = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
T = json.loads((here / "tempos.json").read_text()); cenas, M, FPS, FIM = T["cenas"], T["marcos"], T["fps"], T["total"]; A = [c["inicio"] for c in cenas]
def frames(p):
    with wave.open(str(p)) as w: return int(w.getnframes() / w.getframerate() * FPS)
def add(path, nome, kind, source, lic):
    r = subprocess.run([sys.executable, "-m", "studio", "add-asset", str(project), str(path), "--id", f"{nome}-{rev}", "--kind", kind, "--source", source, "--license", lic], cwd=root, text=True, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr or r.stdout)
events = []
def ev(i, kind, a, b, params, asset=None): events.append({"id": i, "kind": kind, "start_frame": a, "end_frame": min(b, FIM), "params": params, **({"asset_id": f"{asset}-{rev}"} if asset else {})})
add(video, "visual", "video", "Three.js, fonte/cena.html e fonte/render.mjs", "Original do estúdio; fonte Lato, OFL")
origem, ganho = ("Piper 1.9.0, pt_BR-faber-medium, length-scale 0.92 (voz provisória)", "Dados da voz CC0; modelo rhasspy/piper-voices"), 1.0
if (voz / "voz.json").exists():  # gravado por voice-generate; ganho medido nesta voz
    ganho = 3.0; v = json.loads((voz / "voz.json").read_text()); origem = (f"{v['provider']}, modelo {v['model']}, voz {v['voice_id']}" + (f"; {v['ajuste']}" if v.get("ajuste") else ""), f"Termos da conta {v['provider']} e da voz; direitos da voz não confirmados, não publicar")
for n, c in enumerate(cenas, 1):
    add(voz / f"v{n}.wav", f"voz-{n}", "audio", *origem); ev(f"voz-{n}", "narration", c["voz"], c["voz"] + c["voz_frames"], {"gain_db": ganho}, f"voz-{n}")
    p, k = c["palavras"], 0
    while k < len(p):  # SRT/VTT; a legenda visível é desenhada na cena
        fim = next(q for q in range(k, len(p)) if p[q]["t"][-1] in ".?!") + 1; j = fim if fim - k <= 8 else k + -(-(fim - k) // 2)
        ev(f"texto-{n}-{k}", "subtitle", p[k]["a"], max(p[k]["a"] + 1, p[j]["a"] if j < len(p) else p[-1]["b"] + 6), {"text": " ".join(x["t"] for x in p[k:j]), "burn_in": False}); k = j
sfx = [("passo", f, -17) for f in range(5, M["vira"], 10)] + [("passo", A[1] + f, -19) for f in range(3, M["compra"] - A[1] - 6, 10)]
sfx += [("hud", f, -17) for f in (14, A[1] + 6, A[2] + 6, A[4] + 8, A[5] + 4, A[6] + 3, M["menu"])]
sfx += [("caixa", M["compra"], -11), ("rangido", M["cai"], -9), ("tabuas", M["cai"] + 22, -11), ("neon", M["neon"], -15), ("corneta", M["larga"] - 4, -13), ("galope", M["larga"] + 2, -11), ("ronco", M["dorme"] + 6, -9), ("ronco", M["dorme"] + 42, -11),
        ("caixa", M["pila"], -10), ("caixa", M["pila"] + 16, -13), ("butias", M["butia"] - 6, -8), ("motor", A[4], -12), ("mola", M["carro"] + 5, -11), ("mola", M["carro"] + 24, -14), ("corrente", M["corrente"] - 4, -12), ("brilho", M["cromo"], -12),
        ("vento", M["frente"] - 8, -12), ("letreiro", M["del"], -7), ("sirene", M["del"] + 10, -21), *[("galope", f, -13) for f in range(A[6] + 2, M["parou"] - 20, 51)], ("freio", M["parou"], -13), ("mastiga", M["pasta"] - 2, -9), ("assobio", M["parou"] + 8, -15),
        ("carimbo", M["preso"] + 2, -6), ("grade", M["cela"] + 8, -8), ("mastiga", M["nem"] + 4, -14), ("hud", M["menu"] + 26, -13)]
for n in sorted({x[0] for x in sfx} | {"musica"}): add(audio / f"{n}.wav", n, "audio", "Síntese original, fonte/audio.py", "Original do estúdio")
for n, (s, f, g) in enumerate(sfx, 1): ev(f"sfx-{n:02}-{s}", "sfx", f, f + frames(audio / f"{s}.wav"), {"gain_db": g}, s)
ev("musica", "music", 0, FIM, {"gain_db": -9, "duck_db": -6}, "musica")
(project / "timeline.json").write_text(json.dumps({"schema_version": "1.0", "project_id": project.name, "fps": FPS, "resolution": {"width": T["width"], "height": T["height"]}, "duration_frames": FIM,
    "scenes": [{"id": c["id"], "start_frame": c["inicio"], "end_frame": c["inicio"] + c["dur"], "source": "video", "asset_id": f"visual-{rev}", "source_in_frame": c["inicio"]} for c in cenas], "events": events}, ensure_ascii=False, indent=2) + "\n")
