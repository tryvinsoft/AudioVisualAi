"""Trilha de ninar, ambiência e efeitos originais, sintetizados a partir de tempos.json. Uso: python3 audio.py PASTA (requer numpy)."""
import json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000; T = json.loads((Path(__file__).parent / "tempos.json").read_text()); M, FPS, L = T["marcos"], T["fps"], T["falas"]
I = {c["n"]: c["inicio"] / FPS for c in T["cenas"]}; FIM = T["total"] / FPS; a = lambda k: L[k]["a"] / FPS; b = lambda k: L[k]["b"] / FPS; m = lambda k: M[k] / FPS
rng = np.random.default_rng(23); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
t = lambda s: np.arange(int(s * SR)) / SR
env = lambda x, at, d: np.minimum(1, x / at) * np.exp(-x / d)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
sen = lambda f, x: np.sin(2 * np.pi * (np.cumsum(f) / SR if np.ndim(f) else f * x))
def lp(x, c): return np.fft.irfft(np.fft.rfft(x) / (1 + (np.fft.rfftfreq(len(x), 1 / SR) / c) ** 4), len(x))
def hp(x, c): return x - lp(x, c)
ruido = lambda x: rng.normal(size=len(x))
def save(n, x, peak=.8):
    x = x * peak / max(1e-9, np.abs(x).max()); k = min(len(x) // 4, 960); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(str(out / f"{n}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
def soma(dur, partes):
    y = np.zeros(int(dur * SR))
    for at, s, g in partes:
        k = int(at * SR); e = min(len(y), k + len(s))
        if e > k >= 0: y[k:e] += s[:e - k] * g
    return y
# ---------- instrumentos
def kalimba(n, dur=1.6, d=.45): x = t(dur); f = hz(n); return (np.sin(2 * np.pi * f * x) * env(x, .004, d) + .22 * np.sin(2 * np.pi * f * 2 * x) * env(x, .003, d * .5) + .10 * np.sin(2 * np.pi * f * 5.4 * x) * env(x, .001, .05)) + .05 * lp(ruido(x), 1800) * env(x, .001, .012)
def pizz(n, dur=.5): x = t(dur); f = hz(n); return lp(sum(np.sin(2 * np.pi * f * k * x) / k ** 1.3 for k in range(1, 7)), 2200) * env(x, .003, .11)
def almofada(n, dur): x = t(dur); f = hz(n); return sum(np.sin(2 * np.pi * f * r * x + p) for r, p in ((.997, 0), (1.003, 1), (2.001, 2))) / 3 * np.minimum(1, x / .9) * np.minimum(1, (dur - x) / .9)
# ---------- efeitos, todos com ataque macio
x = t(.16); save("tap", lp(ruido(x), 700) * env(x, .004, .03) + .5 * sen(150 - 200 * x, x) * env(x, .004, .035), .6)
x = t(.22); save("pe-de-jabota", sen(95 - 60 * x, x) * env(x, .012, .07) + .3 * lp(ruido(x), 500) * env(x, .01, .05), .6)
x = t(.12); pop = sen(420 + 900 * x / .12, x) * env(x, .006, .035); save("pop", pop, .5)
x = t(.5); save("susto", sen(330 + 420 * np.sin(np.pi * np.minimum(1, x / .32) / 2) + 14 * np.sin(2 * np.pi * 9 * x), x) * np.minimum(1, x / .03) * np.exp(-x / .2), .5)
x = t(.35); save("enrola", (sen(520 - 900 * x, x) * .7 + .3 * lp(ruido(x), 1500)) * np.sin(np.pi * x / .35) ** 1.5, .5)
gota = lambda f, d=.18: (lambda x: sen(f * (1 + .9 * x / d), x) * env(x, .004, .04))(t(d))
save("plim", soma(1.8, [(0, kalimba(88, 1.7, .5), 1), (.07, kalimba(91, 1.6, .5), .7), (.15, kalimba(95, 1.5, .5), .5)] + [(.04 + .06 * i, gota(700 + 500 * rng.random()), .3) for i in range(6)]), .6)
x = t(.5); save("ploft", soma(1.2, [(0, lp(ruido(x), 1300) * env(x, .006, .07) + .8 * sen(170 - 160 * x, x) * env(x, .006, .09), 1)] + [(.1 + .05 * i, gota(450 + 600 * rng.random()), .35) for i in range(9)]), .65)
x = t(1.4); save("tchibum", soma(2.4, [(0, lp(ruido(x), 1500) * np.minimum(1, x / .03) * np.exp(-x / .28) + .8 * sen(130 * np.exp(-x * 1.5) + 45, x) * env(x, .01, .2), 1)] + [(.25 + .07 * i + .04 * rng.random(), gota(380 + 800 * rng.random()), .4 * (1 - i / 26)) for i in range(22)]), .7)
d = 27 / FPS + .1; x = t(d); save("rola", lp(ruido(x), 420) * (.55 + .45 * np.sin(2 * np.pi * (3 * x + 5 * x * x))) * np.minimum(1, x / .15) * np.minimum(1, (d - x) / .12), .6)
x = t(.45); save("vuuu", lp(ruido(x), 1100) * np.sin(np.pi * x / .45) ** 2, .5)
save("gotinha", soma(.5, [(0, gota(620), 1), (.13, gota(820), .4)]), .4)
escala = [60, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 96]  # uma nota por peça que volta
for i, n in enumerate(escala): save(f"peca-{i + 1:02}", kalimba(n, 1.5, .5), .55)
# respiração: sopro que cresce e solta, no mesmo tempo da roda de vaga-lumes
for nome, (p, q), f0, f1 in (("puxa", M["puxa"][0], 500, 1400), ("solta", M["solta"][0], 1200, 380)):
    d = (q - p) / FPS; x = t(d); lento, vivo = lp(ruido(x), f0), lp(ruido(x), f1); k = x / d; save(nome, (lento / lento.std() * (1 - k) + vivo / vivo.std() * k) * np.sin(np.pi * k) ** 1.4, .4)
# ---------- ambiência: grilos distantes e sapinho raro
N = int(FIM * SR); amb = np.zeros(N); xx = np.arange(N) / SR
for f, r, g, ph in ((4150, 2.1, .5, 0), (4620, 1.7, .35, 1.3), (3800, 1.3, .3, 2.2)):
    amb += g * np.sin(2 * np.pi * f * xx) * np.clip(np.sin(2 * np.pi * r * xx / 2 + ph), 0, 1) ** 3 * (.5 + .5 * np.sin(2 * np.pi * 27 * xx)) * (.6 + .4 * np.sin(2 * np.pi * .05 * xx + ph))
amb = amb * .12 + lp(rng.normal(size=N), 350) * .25
for at in np.arange(5, FIM - 4, 13.7):
    x = t(.3); s = lp(np.sign(np.sin(2 * np.pi * 150 * x)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 34 * x))), 900) * np.sin(np.pi * x / .3)
    for k, g in ((0, .14), (.42, .1)): i = int((at + k) * SR); amb[i:i + len(s)] += s * g
amb[:SR] *= np.linspace(0, 1, SR); amb[-2 * SR:] *= np.linspace(1, 0, 2 * SR); save("noite", amb, .5)
# ---------- trilha em compasso de três, tema próprio
mus = np.zeros(N + 4 * SR)
def put(s, at, g):
    k = int(at * SR)
    if 0 <= k < len(mus): e = min(len(mus), k + len(s)); mus[k:e] += s[:e - k] * g
TEMA = [(67, 72, 76), (74, None, 72), (69, 72, 77), (76, None, None), (67, 71, 74), (77, None, 74), (72, 76, 79), (72, None, None)]
BAIXO = [(48, 64, 67), (48, 64, 67), (53, 65, 69), (53, 65, 69), (43, 62, 65), (43, 62, 65), (48, 64, 67), (48, 64, 67)]
def ninar(ini, fim, bpm, g=1, mel=True, alm=True, freia=0, oit=0):
    at, i = ini, 0; s = 60 / bpm
    while at < fim - .3:
        c = (i // 3) % 8; k = i % 3; r = BAIXO[c]; passo = s * (1 + freia * (at - ini) / (fim - ini))
        if k == 0:
            put(kalimba(r[0], 2, .7), at, .3 * g)
            if alm and i % 6 == 0: [put(almofada(n, passo * 6.6), at, .05 * g) for n in (r[0], *r[1:])]
        else: put(kalimba(r[k], 1, .3), at, .1 * g)
        if mel and TEMA[c][k]: put(kalimba(TEMA[c][k] + oit, 2, .6), at, .24 * g)
        at += passo; i += 1
def travesso(ini, fim, bpm, tom=0):  # pizzicato nas tentativas
    s = 30 / bpm; at, i = ini, 0; seq = [48, None, 55, 60, None, 55, 52, None, 53, None, 57, 60, 59, None, 55, None]
    while at < fim - .1:
        n = seq[i % 16]
        if n: put(pizz(n + tom), at, .3); (i % 4 == 2) and put(pizz(n + tom + 16), at, .12)
        at += s; i += 1
ninar(.5, I[3] - .2, 92); ninar(I[3] + .1, a("3b") - .1, 100, .9, alm=False)
[put(almofada(n, I[4] + 1.9 - a("3b")), a("3b"), .05) for n in (53, 60, 64, 71)]  # suspensão até "Era a lua!"
travesso(b("5a") - .2, m("plim") - .15, 100); travesso(I[6] + .2, m("ploft") - .15, 108, 2); travesso(I[7] + .1, m("tchibum") - 1.4, 120, 4)
for at, n in ((.6, 69), (1.5, 67), (2.4, 64), (3.6, 62), (4.8, 60), (6.1, 57)): put(kalimba(n, 2.4, .9), I[8] + at, .18)  # vazio depois do mergulho
[put(almofada(n, I[9] - I[8] - .6), I[8] + .6, .04) for n in (45, 57, 60)]
for k in range(int((a("9b") - I[9]) / .733)): put(pizz((36, 43, 40, 43)[k % 4] + 5, .6), I[9] + k * .733, .3); (k % 2) and put(kalimba((69, 65, 67, 64)[k // 2 % 4], 1.5), I[9] + k * .733, .1)
for (p, q), (r, s), ac in zip(M["puxa"], M["solta"], ((48, 55, 64, 71), (53, 60, 64, 69))):  # a harmonia respira junto
    d = (s - p) / FPS + .6; x = t(d); e = np.where(x < (q - p) / FPS, np.sin(np.pi / 2 * np.minimum(1, x * FPS / (q - p))) ** 2, np.cos(np.pi / 2 * np.clip((x - (q - p) / FPS) / (d - (q - p) / FPS), 0, 1)) ** 2)
    put(sum(np.sin(2 * np.pi * hz(n) * v * x) for n in ac for v in (.998, 1.002)) * e, p / FPS, .055)
[put(almofada(n, I[12] - I[11]), I[11], .05) for n in (48, 55, 64)]
ninar(b("12a") + .25, I[13], 92, 1.15, oit=12); ninar(I[13] + .05, b("13c") + .5, 80, .8, freia=.35); [put(kalimba(n, 3.4, .8), b("13c") + .7 + i * .14, .24) for i, n in enumerate((60, 67, 72, 76, 84))]
mus = mus[:N]; k = int(1.3 * SR); mus[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2  # o último acorde morre antes do corte
save("musica", mus, .75)
