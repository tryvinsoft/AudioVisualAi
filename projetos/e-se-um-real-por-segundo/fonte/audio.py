"""Trilha e efeitos originais, sintetizados por código. Uso: python audio.py PASTA (requer numpy)."""
import json, sys, wave
from pathlib import Path
import numpy as np

SR = 48000
here = Path(__file__).parent
cfg = json.loads((here / "tempos.json").read_text())
A = [sum(s["dur"] for s in cfg["scenes"][:i]) for i in range(len(cfg["scenes"]))]  # início das cenas
FPS, C = cfg["fps"], cfg["cues"]
TOTAL = sum(s["dur"] for s in cfg["scenes"])
rng = np.random.default_rng(7)
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)


def t(sec): return np.arange(int(sec * SR)) / SR
def env(x, a, d): return np.minimum(1, x / a) * np.exp(-x / d)
def lowpass(x, hz):
    f = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f / (1 + (w / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def save(name, x, peak=.8):
    x = x * peak / max(1e-9, np.abs(x).max())
    n = min(len(x) // 4, 480); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def coin(sec=1.0, f=1.0):
    x = t(sec); y = np.zeros_like(x)
    for r, a, d in ((2093, 1, .28), (3136, .7, .35), (5310, .35, .14), (7420, .2, .07)):
        y += a * np.sin(2 * np.pi * r * f * x) * env(x, .001, d)
    k = int(.07 * SR); z = y.copy(); z[k:] += .8 * np.interp(x[:-k] * 1.335, x, y); return z
def thud(sec=.5, f0=150, f1=48):
    x = t(sec); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-x / .04)) / SR
    return np.sin(ph) * env(x, .002, .12) + .35 * lowpass(rng.normal(size=len(x)), 900) * env(x, .001, .03)


save("moeda", coin())
save("baque", thud())
x = t(.45); save("pulo", np.sin(2 * np.pi * np.cumsum(260 + 620 * (x / .45) ** 1.5) / SR) * np.sin(np.pi * x / .45) ** .6)
x = t(1.5); save("impacto", thud(1.5, 190, 38) * 1.4 + .6 * lowpass(rng.normal(size=len(x)), 1800) * env(x, .002, .28))
x = t(.6); y = np.zeros_like(x)
for i, f in enumerate((523, 784, 1047)):
    k = int(i * .06 * SR); y[k:] += np.sin(2 * np.pi * f * x[:-k or None]) * env(x[:-k or None], .003, .16)
save("surge", y)
x = t(1.6); y = np.zeros_like(x)  # rolha e papel picado
y += highpass(rng.normal(size=len(x)), 900) * env(x, .001, .03) * 1.5 + thud(1.6, 420, 120)
y += .12 * highpass(rng.normal(size=len(x)), 3500) * env(x, .05, .5); save("confete", y)
x = t(.9); save("parada", sum(np.sin(2 * np.pi * np.cumsum(f * (1 - x / .9) ** 1.6) / SR) for f in (262, 330, 392)) * (1 - x / .9) ** .5)
x = t(.09); save("tique", highpass(rng.normal(size=len(x)), 1500) * env(x, .0005, .008) + np.sin(2 * np.pi * 1900 * x) * env(x, .0005, .012), .6)
sec = (C["m3600"] - A[2] - 3) / FPS; x = t(sec + .5); y = np.zeros_like(x)  # chuva de moedas
for i in range(48):
    k = int((i / 48) ** .7 * sec * SR); c = coin(.35, .85 + .5 * rng.random()); e = min(len(y), k + len(c)); y[k:e] += c[:e - k] * (.3 + .5 * rng.random())
save("chuva", y, .7)
x = t(1.2); y = lowpass(rng.normal(size=len(x)), 1400); save("vento", y * np.sin(np.pi * x / 1.2) ** 2)

x = t(.34); f = 900 + 700 * np.sin(np.pi * x / .34); y = np.sin(2 * np.pi * np.cumsum(f) / SR)  # patinho de borracha
save("pato", (y + .4 * np.sign(y)) * np.sin(np.pi * x / .34) ** .7, .6)

# Trilha: marimba, baixo e percussão; cresce por cena, silencia na virada.
N = int(TOTAL / FPS * SR); m = np.zeros(N + SR * 3)
def put(sig, at, g):
    k = int(at * SR)
    if 0 <= k < N: m[k:k + len(sig)] += sig * g
def mar(f, d=.22): x = t(.9); return (np.sin(2*np.pi*f*x) + .35*np.sin(2*np.pi*4*f*x)*np.exp(-x/.04)) * env(x, .002, d)
def bass(f): x = t(.45); return np.tanh(1.6 * np.sin(2*np.pi*f*x) + .3 * np.sin(4*np.pi*f*x)) * env(x, .006, .2)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
start, stop = C["coin1"] / FPS + .5, C["stop"] / FPS
land = C["land"] / FPS; beat = 60 / 126
chords = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)]
at, i = start, 0
while at < stop:
    ch = chords[(i // 8) % 4]; big = at >= land; note = (0, 2, 1, 2, 0, 1, 2, 1)[i % 8]
    put(mar(hz(ch[note] + 12)), at, .30)
    if big: put(mar(hz(ch[(note + 1) % 3] + 24), .15), at, .13)
    if i % 4 == 0: put(bass(hz(ch[0] - 24)), at, .34)
    if i % 4 == 3: put(bass(hz(ch[2] - 24)), at, .2)
    if at > A[2] / FPS:
        if i % 4 == 0: put(thud(.3, 130, 45), at, .42)
        if i % 2: h = t(.05); put(highpass(rng.normal(size=len(h)), 6000) * env(h, .0005, .012), at, .05)
        if big and i % 4 == 2: h = t(.16); put(highpass(rng.normal(size=len(h)), 1200) * env(h, .001, .045), at, .12)
    at += beat / 2; i += 1
m[int(stop * SR):] = 0
x = t((C["m1bi"] - C["tank"]) / FPS); pad = sum(np.sin(2*np.pi*hz(n)*x + n) for n in (45, 52, 57, 60)) * np.minimum(1, x / 1.2) * np.minimum(1, (x[-1] - x) / .8)
put(pad, C["tank"] / FPS, .035)
for j, n in enumerate((69, 72, 76, 72, 69, 67, 64, 67)): put(mar(hz(n), .4), C["wait"] / FPS + j * .46, .16)
for j, n in enumerate((72, 76, 79, 84)): put(mar(hz(n), .35), C["coin2"] / FPS + .45 + j * .11, .3)
save("musica", m[:N], .75)
