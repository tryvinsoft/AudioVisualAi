"""Trilha e efeitos originais, sintetizados por código a partir de tempos.json. Uso: python audio.py PASTA (requer numpy)."""
import json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000
T = json.loads((Path(__file__).parent / "tempos.json").read_text()); C, FPS = T["marcos"], T["fps"]; A = [c["inicio"] / FPS for c in T["cenas"]]; FIM = T["total"] / FPS
rng = np.random.default_rng(51); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
t = lambda s: np.arange(int(s * SR)) / SR
env = lambda x, a, d: np.minimum(1, x / a) * np.exp(-x / d)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
sen = lambda f, x: np.sin(2 * np.pi * (np.cumsum(f) / SR if np.ndim(f) else f * x))
def lp(x, c): return np.fft.irfft(np.fft.rfft(x) / (1 + (np.fft.rfftfreq(len(x), 1 / SR) / c) ** 4), len(x))
def hp(x, c): return x - lp(x, c)
ruido = lambda x: rng.normal(size=len(x))
def save(n, x, peak=.8):
    x = x * peak / max(1e-9, np.abs(x).max()); k = min(len(x) // 4, 480); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(str(out / f"{n}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
def soma(dur, partes):
    y = np.zeros(int(dur * SR))
    for at, s, g in partes:
        k = int(at * SR); e = min(len(y), k + len(s))
        if e > k: y[k:e] += s[:e - k] * g
    return y
def baque(d=.5, f0=150, f1=48): x = t(d); return sen(f1 + (f0 - f1) * np.exp(-x / .04), x) * env(x, .002, .12) + .35 * lp(ruido(x), 900) * env(x, .001, .03)
def sino(f, d=.3, dur=.9): x = t(dur); return sum(a * np.sin(2 * np.pi * f * m * x) * env(x, .001, d * q) for m, a, q in ((1, 1, 1), (2.76, .5, .6), (5.4, .25, .3)))
def ferro(dur=1.4): x = t(dur); return sum(np.sin(2 * np.pi * f * x + f) * env(x, .001, q) for f, q in ((311, .5), (523, .4), (847, .35), (1290, .25), (2110, .15), (3370, .08)))
# ---------- efeitos
x = t(.12); save("passo", lp(ruido(x), 1100) * env(x, .002, .022))
save("hud", soma(.25, [(0, sino(988, .07, .2), 1), (.06, sino(1319, .08, .2), 1)]), .6)
save("caixa", soma(1.1, [(0, baque(.2, 300, 120), .5), (.07, sino(2093, .3), 1), (.13, sino(2637, .4), 1)]))
x = t(.35); save("rangido", soma(.6, [(0, (sen(180 + 260 * x / .35 + 40 * np.sin(2 * np.pi * 31 * x), x) * .5 + .2 * hp(ruido(x), 1500)) * np.sin(np.pi * x / .35), .5), (.3, baque(.3, 260, 90), 1)]))
save("tabuas", soma(.9, [(0, baque(.4, 320, 110), 1), (.1, baque(.4, 380, 140), .8), (.19, baque(.4, 250, 95), .6)]))
x = t(.9); save("neon", (np.sign(np.sin(2 * np.pi * 120 * x)) * .3 + hp(ruido(x), 3000) * .3) * np.where((x < .1) | (x > .22), 1, 0) * np.exp(-x / .4))
x = t(.75); save("corneta", lp(sum(np.sign(np.sin(2 * np.pi * f * x)) for f in (349, 440, 523)), 2600) * np.minimum(1, x / .02) * np.minimum(1, (.75 - x) / .1), .6)
save("galope", soma(1.7, [(i * .169 + d, baque(.16, 190, 75), g * (.7 + .3 * rng.random())) for i in range(10) for d, g in ((0, 1), (.055, .7))]), .7)
x = t(1.3); save("ronco", lp(ruido(x), 500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 27 * x))) * np.sin(np.pi * x / 1.3) ** 2 + .25 * sen(95 + 25 * np.sin(np.pi * x / 1.3), x) * np.sin(np.pi * x / 1.3) ** 2, .7)
x = t(.2); bolha = lambda f: sen(f * (1 + 1.3 * x / .2), x) * env(x, .003, .045)
save("butias", soma(1.6, [(i * .045 + .02 * rng.random(), bolha(320 + 380 * rng.random()), .5 + .5 * rng.random()) for i in range(30)]), .75)
x = t(1.5); r = 70 + 60 * np.minimum(1, x / .9); save("motor", lp(np.sign(sen(r, x)) + .6 * np.sign(sen(r * 1.5, x)) + .4 * ruido(x), 700) * np.minimum(1, x / .5) * np.minimum(1, (1.5 - x) / .4), .7)
x = t(.4); save("mola", hp(ruido(x), 2500) * env(x, .01, .09) * .5 + sen(90 + 70 * np.sin(np.pi * x / .4), x) * np.sin(np.pi * x / .4) * .5, .6)
save("corrente", soma(.6, [(i * .035, sino(2600 + 1800 * rng.random(), .05, .2), .4 + .6 * rng.random()) for i in range(12)]), .6)
save("brilho", soma(1, [(i * .05, sino(hz(88 + n), .25, .7), 1) for i, n in enumerate((0, 4, 7, 12))]), .6)
x = t(.5); save("vento", lp(ruido(x), 1600) * np.sin(np.pi * x / .5) ** 2)
save("letreiro", soma(1.2, [(0, baque(1, 170, 42), 1.3), (0, ferro(1.1), .22)]))
d = C["parou"] / FPS + .25 - (C["del"] + 10) / FPS; x = t(d); f = 720 + 330 * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * .9 * x))
save("sirene", lp(sen(f, x) + .35 * sen(2 * f, x), 2600) * np.minimum(1, x / .15) * np.minimum(1, (d - x) / .35), .6)
x = t(.75); save("freio", (sen(1150 - 260 * x / .75 + 25 * np.sin(2 * np.pi * 47 * x), x) * .6 + hp(lp(ruido(x), 4000), 900) * .5) * np.minimum(1, x / .03) * (1 - x / .75), .6)
x = t(.1); save("mastiga", soma(1.5, [(i * .23, hp(lp(ruido(x), 3200), 500) * env(x, .004, .028), 1 - .3 * (i % 2)) for i in range(6)]), .6)
x = t(.3); save("assobio", soma(.75, [(0, sen(1500 + 900 * x / .3, x) * np.sin(np.pi * x / .3), 1), (.36, sen(1700 + 1000 * x / .3, x) * np.sin(np.pi * x / .3), .8)]), .5)
save("carimbo", soma(.8, [(0, baque(.7, 210, 45), 1.4), (0, lp(ruido(t(.1)), 2500) * env(t(.1), .001, .02), .5)]))
save("grade", soma(1.8, [(0, baque(.8, 150, 40), 1), (0, ferro(1.7), .45), (.09, ferro(1.2), .18)]))
# ---------- trilha: vanera original com gaita sintetizada, baixo e percussão
def gaita(n, d, tr=0):  # palhetas levemente desafinadas
    x = t(d + .06); y = sum(g * (2 * ((hz(n) * r * x + p) % 1) - 1) for r, g, p in ((.9965, .5, .1), (1.0035, .5, .6), (2.002, .25, .3)))
    return lp(y, 3000) * np.minimum(1, x / .018) * np.minimum(1, (d + .06 - x) / .05) * (1 + tr * np.sin(2 * np.pi * 5.5 * x))
def baixo(n, d=.3): x = t(d); return np.tanh(1.5 * np.sin(2 * np.pi * hz(n) * x)) * env(x, .006, .17)
def chim(d=.05): x = t(d); return hp(ruido(x), 6500) * env(x, .001, .014)
def caixa(d=.16): x = t(d); return hp(ruido(x), 1300) * env(x, .001, .04) + .4 * np.sin(2 * np.pi * 190 * x) * env(x, .001, .03)
m = np.zeros(int((FIM + 3) * SR))
def put(s, at, g):
    k = int(at * SR)
    if k >= 0: m[k:k + len(s)] += s[:max(0, len(m) - k)] * g
ACORDES = [(43, (59, 62, 67)), (43, (59, 62, 67)), (48, (60, 64, 67)), (50, (60, 62, 66))]
MEL = [(71, 74, 79, 74, 76, 74, 71, None), (67, 71, 74, 71, 69, 71, 67, None), (72, 76, 79, 76, 81, 79, 76, None), (78, 76, 74, 72, 69, 66, 67, None)]
def vanera(ini, fim, bpm, tom=0, menor=False, mel=True):
    s = 30 / bpm; i = 0; at = ini
    while at < fim - .02:
        r, ac = ACORDES[(i // 8) % 4]; k = i % 8; dim = (lambda n: n - 1 if menor and (n + 0) % 12 in (11, 4) else n)
        if k in (0, 3, 4): put(baixo((r if k != 4 else r + 7 if r < 48 else r - 5) + tom), at, .42)
        if k in (2, 3, 6, 7) and k != 3: [put(gaita(dim(n) + tom, s * .55), at, .035) for n in ac]
        n = MEL[(i // 8) % 4][k]
        if mel and n: put(gaita(dim(n) + tom, s * .8), at, .075)
        if k % 4 == 0: put(baque(.25, 130, 46), at, .42)
        if k % 4 == 2: put(caixa(), at, .12)
        put(chim(), at, .06 if k % 2 else .035); at += s; i += 1
f = lambda n: C[n] / FPS
vanera(0, A[3], 132); vanera(A[3], A[4], 140, 2); vanera(A[4], f("del") - .12, 126, -2)  # a vanera cala na palavra "delegacia"
vanera(A[6], f("parou"), 168, -3, True)
for k, n in enumerate((67, 66, 65, 64)): put(gaita(n - 5, .24 if k < 3 else 1.0, .25), f("preso") + .35 + k * .2, .1)  # queda cômica
for at, d, n in ((.5, .7, 62), (1.2, .35, 67), (1.55, .9, 66), (2.6, .6, 64), (3.2, 1.3, 62)): put(gaita(n, d, .12), A[8] + at, .06); put(gaita(n - 15 if n != 67 else 55, d, .1), A[8] + at, .03)
fm = f("menu") + .9; [put(gaita(n, .13), fm + .05 + i * .14, .1) for i, n in enumerate((74, 74, 79))]; put(baixo(43, .5), fm + .33, .4); put(baque(.25, 130, 46), fm + .33, .4)
save("musica", m[:int(FIM * SR)], .75)
