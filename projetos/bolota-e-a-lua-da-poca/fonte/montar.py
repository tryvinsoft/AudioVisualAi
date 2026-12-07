"""Importa recursos e monta timeline.json. Uso, na raiz: .venv/bin/python .../montar.py PASTA_VOZ PASTA_AUDIO VIDEO.mp4 REVISAO [GANHO_VOZ_DB]"""
import json, subprocess, sys, wave
from pathlib import Path
here = Path(__file__).resolve().parent; project = here.parent; root = project.parents[1]
voz, audio, video, rev = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]; ganho = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
T = json.loads((here / "tempos.json").read_text()); cenas, M, FPS, FIM, L = T["cenas"], T["marcos"], T["fps"], T["total"], T["falas"]; I = {c["n"]: c["inicio"] for c in cenas}
def frames(p):
    with wave.open(str(p)) as w: return int(w.getnframes() / w.getframerate() * FPS)
def add(path, nome, kind, source, lic):
    r = subprocess.run([sys.executable, "-m", "studio", "add-asset", str(project), str(path), "--id", f"{nome}-{rev}", "--kind", kind, "--source", source, "--license", lic], cwd=root, text=True, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr or r.stdout)
events = []
def ev(i, kind, a, b, params, asset=None): events.append({"id": i, "kind": kind, "start_frame": a, "end_frame": min(b, FIM), "params": params, **({"asset_id": f"{asset}-{rev}"} if asset else {})})
add(video, "visual", "video", "Three.js, fonte/cena.html e fonte/render.mjs", "Original do estúdio; fonte Lato, OFL")
origem = ("Piper 1.9.0, pt_BR-faber-medium, length-scale 1.12 (voz provisória)", "Dados da voz CC0; modelo rhasspy/piper-voices")
if (voz / "voz.json").exists(): v = json.loads((voz / "voz.json").read_text()); origem = (f"{v['provider']}, modelo {v['model']}, voz {v['voice_id']}" + (f"; {v['ajuste']}" if v.get('ajuste') else ''), f"Termos da conta {v['provider']} e da voz; conferir antes de publicar")
for k, f in L.items():
    cut = audio / f"fala-{k}.wav"  # sem o silêncio de borda: o começo do arquivo é o marco da animação
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(f["corte"]), "-i", voz / f"v{f['wav']}.wav", "-t", str((f["b"] - f["a"]) / FPS), "-ac", "1", "-ar", "48000", cut], check=True)
    add(cut, f"voz-{k}", "audio", *origem); ev(f"voz-{k}", "narration", f["a"], min(f["b"], f["a"] + frames(cut)), {"gain_db": ganho}, f"voz-{k}")
    p = f["texto"].split(); n = -(-len(p) // 9); q = -(-len(p) // n); u = f["b"] - f["a"]; c = [len(" ".join(p[:i * q])) / len(" ".join(p)) for i in range(n + 1)]
    for i in range(n): ev(f"texto-{k}-{i}", "subtitle", f["a"] + round(u * c[i]), f["a"] + round(u * c[i + 1]) + (4 if i == n - 1 else 0), {"text": " ".join(p[i * q:(i + 1) * q]), "burn_in": False})
w = I[9] - 20
sfx = [("pop", 12 + 3 * i, -22) for i in range(6)] + [("tap", f, -11) for f in M["passos"]] + [("susto", M["susto"], -15), ("enrola", M["bola"] - 6, -13), ("pop", L["4c"]["b"] - 8, -17), ("pop", I[5] + 3, -18)]
sfx += [("plim", M["plim"], -9), ("vuuu", M["ploft"] - 11, -15), ("ploft", M["ploft"], -8), *[("tap", f, -15) for f in range(I[7] + 9, L["7a"]["a"] + round((L["7a"]["b"] - L["7a"]["a"]) * .45), 9)], ("enrola", L["7a"]["a"] + round((L["7a"]["b"] - L["7a"]["a"]) * .45) + 8, -14), ("rola", M["tchibum"] - 40, -11), ("vuuu", M["tchibum"] - 14, -14), ("tchibum", M["tchibum"], -6)]
sfx += [("gotinha", f, -17) for f in (I[8] + 14, I[8] + 92, I[8] + 180)] + [("pe-de-jabota", f, -12) for f in range(w + 44, L["9b"]["a"] - 10, 22)]
for (a, b), (c, d) in zip(M["puxa"], M["solta"]): sfx += [("puxa", a, -19), ("solta", c, -19)]
sfx += [(f"peca-{i + 1:02}", f, -12) for i, f in enumerate(M["pecas"])] + [("enrola", M["enrola"] - 6, -16)] + [("pop", L["13c"]["b"] + 22 + 4 * i, -20) for i in range(3)]
for n in sorted({x[0] for x in sfx} | {"musica", "noite"}): add(audio / f"{n}.wav", n, "audio", "Síntese original, fonte/audio.py", "Original do estúdio")
for n, (s, f, g) in enumerate(sfx, 1): ev(f"sfx-{n:02}-{s}", "sfx", f, f + frames(audio / f"{s}.wav"), {"gain_db": g}, s)
ev("noite", "sfx", 0, FIM, {"gain_db": -20}, "noite"); ev("musica", "music", 0, FIM, {"gain_db": -5, "duck_db": -6}, "musica")
(project / "timeline.json").write_text(json.dumps({"schema_version": "1.0", "project_id": project.name, "fps": FPS, "resolution": {"width": T["width"], "height": T["height"]}, "duration_frames": FIM,
    "scenes": [{"id": c["id"], "start_frame": c["inicio"], "end_frame": c["inicio"] + c["dur"], "source": "video", "asset_id": f"visual-{rev}", "source_in_frame": c["inicio"]} for c in cenas], "events": events}, ensure_ascii=False, indent=2) + "\n")
