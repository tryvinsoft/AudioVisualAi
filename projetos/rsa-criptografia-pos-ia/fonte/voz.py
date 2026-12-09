"""Gera as falas no Piper local e alinha as palavras com o Whisper local.
Uso, na raiz: .venv/bin/python projetos/rsa-criptografia-pos-ia/fonte/voz.py PASTA
Se a pasta já tiver v1.wav... (por exemplo, de voice-generate), só alinha. Grava fonte/tempos.json (cenas, falas e palavras em frames de 30 fps)."""
import difflib, json, math, re, subprocess, sys, wave
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parents[2]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
FPS = 30
# respiro antes e depois da fala, em frames
MARGEM = [(6, 12), (8, 10), (8, 14), (8, 14), (10, 12), (8, 12), (8, 14), (10, 12), (8, 12), (12, 75)]
limpa = lambda s: re.sub(r"\W", "", s.lower())
cenas, inicio = [], 0
for i, (fala, (antes, depois)) in enumerate(zip(json.loads((here / "narracao.json").read_text()), MARGEM), 1):
    txt, wav = out / f"v{i}.txt", out / f"v{i}.wav"
    if not wav.exists():
        txt.write_text(fala.get("piper", fala.get("voz", fala["texto"])))
        subprocess.run([root / "ferramentas/vendor/piper-1.9.0/bin/python", "-m", "piper", "-m", root / "ferramentas/models/piper/pt_BR-faber-medium.onnx",
                        "-i", txt, "-f", wav, "--length-scale", "0.86"], check=True)
    if not (out / f"t{i}").exists():
        subprocess.run([sys.executable, "-m", "studio", "transcribe", wav, out / f"t{i}"], cwd=root, check=True, stdout=subprocess.DEVNULL)
    ouvido = json.loads((out / f"t{i}" / "transcript.json").read_text())["words"]
    certo = fala["texto"].split()
    # O texto vem do roteiro; o Whisper só empresta os tempos das palavras que reconheceu.
    tempo = [None] * len(certo)
    for a, b, n in difflib.SequenceMatcher(None, [limpa(w) for w in certo], [limpa(w["text"]) for w in ouvido], False).get_matching_blocks():
        for k in range(n): tempo[a + k] = [ouvido[b + k]["start"], ouvido[b + k]["end"]]
    with wave.open(str(wav)) as w: dur = w.getnframes() / w.getframerate()
    k = 0
    while k < len(certo):
        if tempo[k]: k += 1; continue
        j = k
        while j < len(certo) and not tempo[j]: j += 1
        a = tempo[k - 1][1] if k else .03 if (out / "voz.json").exists() else .22  # o Piper começa com silêncio
        b = tempo[j][0] if j < len(certo) else dur - .28
        total = sum(len(w) + 1 for w in certo[k:j]); x = a
        for m in range(k, j): y = x + (b - a) * (len(certo[m]) + 1) / total; tempo[m] = [x, y]; x = y
    n = antes + math.ceil(dur * FPS) + depois
    cenas.append({"id": f"s{i:02}", "inicio": inicio, "dur": n, "voz": inicio + antes, "voz_frames": math.floor(dur * FPS),
                  "palavras": [{"t": w, "a": inicio + antes + round(x * FPS), "b": inicio + antes + round(y * FPS)} for w, (x, y) in zip(certo, tempo)]})
    inicio += n
(here / "tempos.json").write_text(json.dumps({"fps": FPS, "width": 1080, "height": 1920, "total": inicio, "cenas": cenas}, ensure_ascii=False, indent=1) + "\n")
