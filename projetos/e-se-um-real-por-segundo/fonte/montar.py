"""Importa recursos e monta timeline.json. Uso: python montar.py PASTA_VOZ PASTA_AUDIO VIDEO REVISAO"""
import json, math, re, subprocess, sys, wave
from pathlib import Path
here = Path(__file__).resolve().parent; project = here.parent; root = project.parents[1]
voz, audio, video, rev = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
cfg = json.loads((here / "tempos.json").read_text()); caps = json.loads((here / "legendas.json").read_text())
FPS, C = cfg["fps"], cfg["cues"]
def frames(p):
    with wave.open(str(p)) as w: return math.floor(w.getnframes() / w.getframerate() * FPS)
def add(path, ident, kind, source, lic):
    r = subprocess.run([sys.executable, "-m", "studio", "add-asset", str(project), str(path), "--id", ident, "--kind", kind,
                        "--source", source, "--license", lic], cwd=root, text=True, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr or r.stdout)
for i, s in enumerate(cfg["scenes"], 1):  # antes de importar qualquer arquivo
    if s["voice"] + frames(voz / f"v{i}.wav") > s["dur"]: raise SystemExit(f"Fala {i} não cabe na cena {s['id']}; ajuste tempos.json e renderize de novo")
add(video, f"visual-{rev}", "video", "Three.js 0.187.0, fonte/cena.html e fonte/render.mjs", "Original do estúdio")
# voz.json vem de voice-generate; sem ele, as falas são do Piper local.
origem = ("Piper 1.9.0, pt_BR-faber-medium, length-scale 0.95", "Dados da voz CC0; modelo rhasspy/piper-voices")
if (voz / "voz.json").exists():
    v = json.loads((voz / "voz.json").read_text())
    origem = (f"{v['provider']}, modelo {v['model']}, voz {v['voice_id']}", f"Termos da conta {v['provider']} e da voz; confirmar antes de publicar")
scenes, events, cur = [], [], 0
def ev(ident, kind, a, b, params, asset=None):
    e = {"id": ident, "kind": kind, "start_frame": a, "end_frame": b, "params": params}
    if asset: e["asset_id"] = asset
    events.append(e)
for i, s in enumerate(cfg["scenes"], 1):
    scenes.append({"id": s["id"], "start_frame": cur, "end_frame": cur + s["dur"], "source": "video", "asset_id": f"visual-{rev}", "source_in_frame": cur})
    add(voz / f"v{i}.wav", f"voz-{i}-{rev}", "audio", *origem)
    ev(f"voz-{i}", "narration", cur + s["voice"], cur + s["voice"] + frames(voz / f"v{i}.wav"), {"gain_db": -1}, f"voz-{i}-{rev}")
    cur += s["dur"]
A = [s["start_frame"] for s in scenes]
sfx = [("vento", C["coin1"] - 34, -20), ("moeda", C["coin1"], -7), ("chuva", A[1] + 10, -19), ("baque", C["pizza"], -7), ("chuva", A[2] + 3, -13), ("pulo", C["jump"], -13), ("impacto", C["land"], -5),
       ("surge", C["land"] + 10, -14), ("surge", C["rise"] + 4, -14), ("surge", C["rise"] + 14, -16), ("confete", C["m1mi"], -8), ("pato", C["squeak"], -14), ("parada", C["stop"], -10),
       ("vento", C["tank"] - 14, -14), ("moeda", C["m1bi"], -12), ("moeda", C["coin2"], -6)]
f, step = C["wait"] + 4, 15.0
while f < C["m1bi"] - 4: sfx.append(("tique", round(f), -16)); f += step; step = max(4, step * .93)
for n in sorted({x[0] for x in sfx} | {"musica"}): add(audio / f"{n}.wav", f"{n}-{rev}", "audio", "Síntese original, fonte/audio.py", "Original do estúdio")
for n, (name, a, g) in enumerate(sfx, 1): ev(f"sfx-{n:02}-{name}", "sfx", a, min(cur, a + frames(audio / f"{name}.wav")), {"gain_db": g}, f"{name}-{rev}")
ev("musica", "music", 0, min(cur, frames(audio / "musica.wav")), {"gain_db": -9, "duck_db": -6}, f"musica-{rev}")
for n, c in enumerate(caps, 1): ev(f"legenda-{n:02}", "subtitle", c["a"], c["b"], {"text": re.sub("<[^>]+>", "", c["html"].replace("<br>", " ")), "burn_in": False})
(project / "timeline.json").write_text(json.dumps({"schema_version": "1.0", "project_id": project.name, "fps": FPS,
    "resolution": {"width": cfg["width"], "height": cfg["height"]}, "duration_frames": cur, "scenes": scenes, "events": events}, ensure_ascii=False, indent=2) + "\n")
