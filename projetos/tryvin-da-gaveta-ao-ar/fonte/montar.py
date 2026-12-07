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
add(video, "visual", "video", "Canvas 2D no Chrome, fonte/cena.html e fonte/render.mjs", "Original do estúdio; marca tryvinsoft fornecida pelo usuário")
add(musica, "musica", "audio", "Síntese original, fonte/audio.py", "Original do estúdio")
events = []
def ev(i, kind, a, b, params, asset=None): events.append({"id": i, "kind": kind, "start_frame": a, "end_frame": min(b, FIM), "params": params, **({"asset_id": f"{asset}-{rev}"} if asset else {})})
cores = lambda: {"fundo": ident["cores"]["fundo"], "destaque": ident["cores"]["destaque"], "fonte": ident["fontes"]["arquivo"], "texto_cor": ident["cores"]["texto"]}
origem = ("Piper 1.9.0, pt_BR-faber-medium, length-scale 1.02", "Dados da voz CC0; modelo rhasspy/piper-voices")
if (voz / "voz.json").exists():  # gravado por voice-generate
    v = json.loads((voz / "voz.json").read_text())
    origem = (f"{v['provider']}, modelo {v['model']}, voz {v['voice_id']}", f"Termos da conta {v['provider']} e da voz; confirmar antes de publicar")
GANHO_VOZ = 2.0 if (voz / "voz.json").exists() else 1.8  # medido em cada voz: pico perto de -1 dBFS
claro = {"texto_cor": ident["cores"]["fundo"], "destaque": ident["cores"]["apoio"], "contorno": ident["cores"]["texto"]}  # cena 5, sobre papel
for n, c in enumerate(C, 1):
    add(voz / f"v{n}.wav", f"voz-{n}", "audio", *origem)
    ev(f"voz-{n}", "narration", c["voz"], c["voz"] + c["voz_frames"], {"gain_db": GANHO_VOZ}, f"voz-{n}")
    a, p = c["voz"], c["palavras"]
    if n < 6:  # na assinatura a frase já é o título
        ev(f"legenda-{n}", "motion-graphic", a, min(c["inicio"] + c["dur"], p[-1]["b"] + 12),
           {"effect": "legenda-palavra", "options": {**cores(), **(claro if n == 5 else {}), "palavras": [{"text": x["t"], "start": round((x["a"] - a) / FPS, 3), "end": round((x["b"] - a) / FPS, 3)} for x in p], "por_grupo": 3, "y": .8, "tamanho": .062}})
    k = 0
    while k < len(p):  # SRT/VTT: frase inteira até oito palavras; acima disso, divide ao meio
        fim = next(q for q in range(k, len(p)) if p[q]["t"][-1] in ".?") + 1
        j = fim if fim - k <= 8 else k + -(-(fim - k) // 2)
        ev(f"texto-{n}-{k}", "subtitle", p[k]["a"], p[j]["a"] if j < len(p) else p[-1]["b"] + 6, {"text": " ".join(x["t"] for x in p[k:j]), "burn_in": False}); k = j
ev("iris-entrega", "transition", C[4]["inicio"], C[4]["inicio"] + 16, {"effect": "transicao-iris", "options": {"x": .33, "y": .672}})
ev("painel-marca", "transition", C[5]["inicio"], C[5]["inicio"] + 18, {"effect": "transicao-painel", "options": {**cores(), "destaque": ident["cores"]["apoio"], "faixas": 3}})
a = [c["inicio"] for c in C]
sfx = [("whoosh", 0, -17), ("impacto", 8, -17), ("whoosh", a[1] - 14, -15)]
sfx += [("ideia" if n % 2 else "clique", f, -19 if n % 2 else -13) for n, f in enumerate((w(1, "conversa") - 10, w(1, "entende") - 2, w(1, "precisa"), w(1, "existir") + 5))]
sfx += [("whoosh", w(2, "vira") + 4, -14), ("clique", w(2, "valida"), -8), ("ideia", w(2, "telas"), -14), ("whoosh", a[3] - 2, -17)]
sfx += [("tecla", a[3] + 10 + k * 4, -19 - k % 3) for k in range(24)]
sfx += [("clique", f, -11) for f in (a[3] + 42, w(3, "ciclos") + 22, w(3, "acomp") + 16)]
sfx += [("whoosh", a[4] - 2, -11), ("clique", w(4, "produto") + 3, -8), ("ideia", w(4, "no"), -12), ("clique", w(4, "suporte"), -13), ("clique", w(4, "continuar"), -13), ("whoosh", a[5] - 3, -11), ("impacto", a[5] + 23, -10), ("clique", w(5, "manda"), -11)]
with tempfile.TemporaryDirectory() as d:
    for s in sorted({x[0] for x in sfx}): write_sfx(s, Path(d) / f"{s}.wav"); add(Path(d) / f"{s}.wav", s, "audio", "Síntese original, core/studio/sfx.py", "Original do estúdio")
for n, (s, f, g) in enumerate(sfx, 1): ev(f"sfx-{n:02}-{s}", "sfx", f, f + int(LENGTHS[s] * FPS), {"gain_db": g + 1.8}, s)
ev("musica", "music", 0, FIM, {"gain_db": -7.2, "duck_db": -7}, "musica")
(project / "timeline.json").write_text(json.dumps({"schema_version": "1.0", "project_id": project.name, "fps": FPS, "resolution": {"width": T["width"], "height": T["height"]}, "duration_frames": FIM,
    "scenes": [{"id": c["id"], "start_frame": c["inicio"], "end_frame": c["inicio"] + c["dur"], "source": "video", "asset_id": f"visual-{rev}", "source_in_frame": c["inicio"]} for c in C], "events": events}, ensure_ascii=False, indent=2) + "\n")
