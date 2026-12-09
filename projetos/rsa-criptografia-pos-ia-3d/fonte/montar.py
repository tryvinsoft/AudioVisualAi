"""Importa recursos e monta timeline.json. Uso, na raiz: .venv/bin/python .../montar.py PASTA_VOZ MUSICA.wav VIDEO.mp4 REVISAO"""
import json, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent; project = here.parent; root = project.parents[1]
sys.path.insert(0, str(root / "core"))
from studio.sfx import LENGTHS, write_sfx
voz, musica, video, rev = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
T = json.loads((here / "tempos.json").read_text()); ident = json.loads((project / "identidade.json").read_text()); C = T["cenas"]; FPS, FIM = T["fps"], T["total"]
def add(path, name, kind, source, lic):
    r = subprocess.run([sys.executable, "-m", "studio", "add-asset", str(project), str(path), "--id", f"{name}-{rev}", "--kind", kind, "--source", source, "--license", lic], cwd=root, text=True, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr or r.stdout)
w = lambda i, s: next(p["a"] for p in C[i]["palavras"] if p["t"].lower().startswith(s))
add(video, "visual", "video", "Three.js no Chrome (WebGL), fonte/cena.html e fonte/render.mjs", "Original do estúdio; marca tryvinsoft fornecida pelo usuário; mascote e objetos 3D originais; citações em texto, sem logos ou capturas de terceiros")
add(musica, "musica", "audio", "Síntese original, fonte/audio.py", "Original do estúdio")
events = []
def ev(i, kind, a, b, params, asset=None): events.append({"id": i, "kind": kind, "start_frame": a, "end_frame": min(b, FIM), "params": params, **({"asset_id": f"{asset}-{rev}"} if asset else {})})
cores = lambda: {"fundo": ident["cores"]["fundo"], "destaque": ident["cores"]["destaque"], "fonte": ident["fontes"]["arquivo"], "texto_cor": ident["cores"]["texto"]}
origem = ("Piper 1.9.0, pt_BR-faber-medium, length-scale 0.86 (voz provisória)", "Dados da voz CC0; modelo rhasspy/piper-voices")
if (voz / "voz.json").exists():  # gravado por voice-generate
    v = json.loads((voz / "voz.json").read_text())
    origem = (f"{v['provider']}, modelo {v['model']}, voz {v['voice_id']}", f"Termos da conta {v['provider']} e da voz; confirmar antes de publicar")
GANHO_VOZ = 2.0 if (voz / "voz.json").exists() else 1.8  # medido em cada voz: pico perto de -1 dBFS
claro = {"texto_cor": ident["cores"]["fundo"], "destaque": ident["cores"]["apoio"], "contorno": ident["cores"]["texto"]}  # cena 5, sobre papel
for n, c in enumerate(C, 1):
    add(voz / f"v{n}.wav", f"voz-{n}", "audio", *origem)
    ev(f"voz-{n}", "narration", c["voz"], c["voz"] + c["voz_frames"], {"gain_db": GANHO_VOZ}, f"voz-{n}")
    a, p = c["voz"], c["palavras"]
    k = 0
    while k < len(p):  # SRT/VTT: frase inteira até oito palavras; acima disso, divide ao meio
        fim = next(q for q in range(k, len(p)) if p[q]["t"][-1] in ".?") + 1
        j = fim if fim - k <= 8 else k + -(-(fim - k) // 2)
        ev(f"texto-{n}-{k}", "subtitle", p[k]["a"], p[j]["a"] if j < len(p) else p[-1]["b"] + 6, {"text": " ".join(x["t"] for x in p[k:j]), "burn_in": False}); k = j
a = [c["inicio"] for c in C]
sfx = [("impacto", 4, -16), ("tecla", w(0, "não"), -16), ("impacto", w(0, "rsa") - 2, -9), ("whoosh", a[1] - 6, -15)]
sfx += [("ideia", w(1, "cadeado") - 4, -13)] + [("clique", w(1, k), -12) for k in ("site", "banco", "atualiza")]
sfx += [("whoosh", a[2] - 4, -16), ("clique", w(2, "dois"), -13), ("clique", w(2, "primos"), -13), ("impacto", w(2, "multiplic") - 2, -12), ("ideia", w(2, "pública") - 8, -12)]
sfx += [("whoosh", a[3] - 4, -16), ("corte", w(3, "eternidade"), -14), ("ideia", w(3, "privada") - 8, -11)]
sfx += [("whoosh", a[4] - 4, -14), ("impacto", w(4, "dia") - 1, -8), ("corte", w(4, "acelerar"), -15), ("clique", w(4, "empresas") - 4, -13)]
sfx += [("whoosh", a[5] - 4, -15), ("impacto", w(5, "rsa") - 2, -12), ("impacto", w(5, "curva") - 2, -13)]
sfx += [("whoosh", a[6] - 4, -15), ("clique", a[6] + 2, -13), ("whoosh", w(6, "respondeu") - 6, -17), ("whoosh", w(6, "garantiu") - 6, -17)]
sfx += [("whoosh", a[7] - 6, -12), ("clique", w(7, "prova") - 4, -12), ("clique", w(7, "governo") - 4, -12)]
sfx += [("whoosh", a[8] - 4, -15), ("clique", w(8, "você"), -13), ("clique", w(8, "empresas"), -13), ("whoosh", w(8, "antecipou"), -14), ("ideia", w(8, "antecipou") + 26, -12)]
sfx += [("whoosh", a[9] - 4, -16), ("impacto", w(9, "pós") - 2, -9), ("whoosh", C[9]["palavras"][-1]["b"] + 12, -14), ("impacto", C[9]["palavras"][-1]["b"] + 34, -10)]
with tempfile.TemporaryDirectory() as d:
    for s in sorted({x[0] for x in sfx}): write_sfx(s, Path(d) / f"{s}.wav"); add(Path(d) / f"{s}.wav", s, "audio", "Síntese original, core/studio/sfx.py", "Original do estúdio")
for n, (s, f, g) in enumerate(sfx, 1): ev(f"sfx-{n:02}-{s}", "sfx", f, f + int(LENGTHS[s] * FPS), {"gain_db": g + 1.8}, s)
ev("musica", "music", 0, FIM, {"gain_db": -8, "duck_db": -7}, "musica")
(project / "timeline.json").write_text(json.dumps({"schema_version": "1.0", "project_id": project.name, "fps": FPS, "resolution": {"width": T["width"], "height": T["height"]}, "duration_frames": FIM,
    "scenes": [{"id": c["id"], "start_frame": c["inicio"], "end_frame": c["inicio"] + c["dur"], "source": "video", "asset_id": f"visual-{rev}", "source_in_frame": c["inicio"]} for c in C], "events": events}, ensure_ascii=False, indent=2) + "\n")
