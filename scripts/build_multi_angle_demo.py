"""Demonstração reproduzível: um take aberto desenhado vira uma edição com vários ângulos.

Uso: .venv/bin/python scripts/build_multi_angle_demo.py PASTA_NOVA
Requer o Piper local descrito em documentacao/INTEGRACOES.md. Nada é enviado.
"""
import math
from pathlib import Path
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageDraw, ImageFilter
from core.studio.angles import angle_plan, refilm_plan
from core.studio.editing import init_edit
from core.studio.effects.engine import writer
from core.studio.render import render_project
from core.studio.storage import json_text

W, H, FPS = 2160, 3840, 30
LINES = ["Esta gravação tem uma câmera só, parada, com o corpo inteiro no quadro.", "Quando a frase pede atenção, o plano fecha no rosto.",
         "Se eu mostro alguma coisa, a câmera vai para as mãos.", "A fala continua a mesma. Só o ponto de vista muda."]


def voice(folder):
    """Falas do Piper com pausas conhecidas e tempos de palavra proporcionais às letras."""
    words, samples, rate = [], b"", 22050
    for n, line in enumerate(LINES):
        target = folder / f"fala{n}.wav"
        subprocess.run([ROOT / "ferramentas/vendor/piper-1.9.0/bin/python", "-m", "piper", "-m", ROOT / "ferramentas/models/piper/pt_BR-faber-medium.onnx", "-f", target, "--", line], check=True, capture_output=True)
        with wave.open(str(target)) as source:
            rate, data = source.getframerate(), source.readframes(source.getnframes())
        start, length = len(samples) / 2 / rate, len(data) / 2 / rate
        letters, seen = sum(len(w) + 1 for w in line.split()), 0
        for word in line.split():
            words.append({"text": word, "start": round(start + length * seen / letters, 3), "end": round(start + length * (seen + len(word)) / letters, 3)})
            seen += len(word) + 1
        samples += data + bytes(2 * round(rate * .7))
    with wave.open(str(folder / "voz.wav"), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", ""))
        out.writeframes(samples)
    return {"words": words}, len(samples) / 2 / rate


def room():
    image = Image.linear_gradient("L").resize((W, H))
    image = Image.merge("RGB", [image.point([round(a + (b - a) * v / 255) for v in range(256)]) for a, b in ((214, 168), (205, 150), (190, 134))])
    d = ImageDraw.Draw(image)
    d.rectangle((0, 2950, W, H), fill="#8a6547")
    for x in range(-400, W + 400, 270):
        d.line((x, 2950, x + (x - W / 2) * .5, H), fill="#785539", width=8)
    d.rectangle((180, 520, 800, 1400), fill="#f4f1e8")
    d.rectangle((215, 555, 765, 1365), fill="#a9cfe4")
    d.line((490, 555, 490, 1365), fill="#f4f1e8", width=26)
    d.rectangle((1420, 900, 2020, 935), fill="#6d4a31")
    for n, color in enumerate(("#b5483a", "#2f6f73", "#e0b04c", "#44506b", "#b5483a", "#7d8f69")):
        d.rectangle((1450 + n * 78, 900 - 190 - n % 3 * 30, 1515 + n * 78, 900), fill=color)
    d.rounded_rectangle((1640, 2330, 2080, 2370), 14, fill="#6d4a31")
    d.line((1860, 2370, 1860, 3060), fill="#6d4a31", width=34)
    d.polygon([(1740, 1960), (1980, 1960), (2040, 2180), (1680, 2180)], fill="#f2dfae")
    d.line((1860, 2180, 1860, 2330), fill="#44506b", width=22)
    d.rounded_rectangle((520, 1960, 1640, 3080), 150, fill="#3f5c4c")
    d.rounded_rectangle((430, 2420, 680, 3120), 90, fill="#365042")
    d.rounded_rectangle((1480, 2420, 1730, 3120), 90, fill="#365042")
    return image.filter(ImageFilter.GaussianBlur(3))


def person(base, t, talking, show):
    """Pessoa sentada; `show` levanta as mãos com uma caneca."""
    image = base.copy()
    d = ImageDraw.Draw(image)
    x, y = 1080 + 14 * math.sin(t * 1.1), 1640 + 8 * math.sin(t * 1.9)
    skin, dark, shirt = "#b97f5c", "#a36c4b", "#2d5f8b"
    for side in (-1, 1):
        d.line([(1080 + side * 150, 2760), (1080 + side * 260, 2900), (1080 + side * 250, 3460)], fill="#2b3142", width=190, joint="curve")
        d.rounded_rectangle((1080 + side * 250 - 130, 3430, 1080 + side * 250 + 130, 3560), 60, fill="#e9e4d8")
    d.rounded_rectangle((x - 330, y + 290, x + 330, 2840), 190, fill=shirt)
    d.rectangle((x - 70, y + 150, x + 70, y + 330), fill=dark)
    d.ellipse((x - 190, y - 265, x + 190, y + 150), fill="#2a1d18")
    d.ellipse((x - 168, y - 205, x + 168, y + 225), fill=skin)
    d.pieslice((x - 178, y - 235, x + 178, y + 60), 185, 355, fill="#2a1d18")
    blink = t % 3.3 < .12
    for side in (-1, 1):
        ex = x + side * 68
        if blink:
            d.line((ex - 24, y + 2, ex + 24, y + 2), fill="#2a1d18", width=7)
        else:
            d.ellipse((ex - 25, y - 18, ex + 25, y + 18), fill="#ffffff")
            d.ellipse((ex - 12, y - 13, ex + 14, y + 13), fill="#2a1d18")
        d.ellipse((ex - 46, y - 44, ex + 46, y + 44), outline="#1c1f26", width=9)
        d.line((ex - 34, y - 64, ex + 34, y - 68), fill="#2a1d18", width=12)
    d.line((x - 22, y - 4, x + 22, y - 4), fill="#1c1f26", width=9)
    d.line([(x, y + 10), (x - 16, y + 68), (x + 12, y + 72)], fill=dark, width=9, joint="curve")
    gap = (14 + 16 * abs(math.sin(t * 11)) if talking else 3)
    d.ellipse((x - 52, y + 122 - gap, x + 52, y + 126 + gap), fill="#6b2f2a")
    for side in (-1, 1):
        wave_ = math.sin(t * 3.1 + side) * 45 * (1 - show)
        hx, hy = 1080 + side * (235 - 130 * show) , 2560 - 190 * show + wave_
        d.line([(x + side * 285, y + 420), (x + side * 400, y + 790), (hx, hy)], fill="#27527a", width=140, joint="curve")
        if side > 0 and show > .02:
            d.rounded_rectangle((1015, hy - 130, 1150, hy + 60), 22, fill="#e0b04c")
        d.ellipse((hx - 75, hy - 70, hx + 75, hy + 70), fill=skin)
        for k in range(4):
            fx = hx - side * (20 + k * 6)
            d.line((hx + side * 20, hy - 42 + k * 28, fx - side * 55, hy - 46 + k * 28), fill=dark if k % 2 else skin, width=26)
    return image


def main(folder):
    folder.mkdir()
    transcript, seconds = voice(folder)
    (folder / "transcript.json").write_text(json_text(transcript))
    words, base = transcript["words"], room()
    third = next(w["start"] for w in words if w["text"] == "mostro")
    fourth = next(w["start"] for w in words if w["text"] == "A")
    # Desenha só 15 poses por segundo, como animação em dois frames.
    with writer(folder / "mudo.mp4", W, H, FPS) as write:
        for n in range(round(seconds * FPS)):
            if n % 2 == 0:
                t = n / FPS
                show = min(1, max(0, (t - third) / .5)) * min(1, max(0, (fourth + .3 - t) / .4))
                frame = person(base, t, any(w["start"] - .03 <= t <= w["end"] + .03 for w in words), show * show * (3 - 2 * show))
            write(frame)
    take = folder / "take.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-i", folder / "mudo.mp4", "-i", folder / "voz.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", take], check=True)
    plan = angle_plan(take, [.415, .36, .585, .485], [.36, .56, .64, .7], at=0, sheet=folder / "angulos.jpg")
    plan["marcas"] = [{"ancora": "pede atenção", "plano": "close", "motivo": "A fala descreve o plano fechado"}, {"ancora": "mostro", "plano": "maos", "motivo": "As mãos erguem a caneca"}]
    (folder / "angulos.json").write_text(json_text(plan))
    result = init_edit(folder, "varios-angulos", "Uma câmera, vários ângulos", take, transcript, "Cena desenhada pelo estúdio, voz Piper pt_BR-faber-medium", "Criação própria; dados da voz CC0", "talking-head", changes=["corte.plano_maximo_s=3.5", "corte.plano_minimo_s=1.2"], angles=plan)
    preview = render_project(Path(result["project"]))
    refilm = refilm_plan(take, folder / "refilmagem", transcript, actions=[[round(third, 1), "raises a yellow mug with both hands"]])
    print(json_text({"angulos": [(s["nome"], s["ampliacao"]) for s in plan["enquadramentos"]], "descartados": plan["descartados"], "avisos": plan["warnings"], "preview": preview, "trechos": len(refilm["trechos"])}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
