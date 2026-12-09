"""Trilha original sintetizada por código. Uso: ferramentas/vendor/piper-1.9.0/bin/python audio.py SAIDA.wav (requer numpy).
Ré menor e pulso de colcheias: tensão até o alerta (cenas 5 a 7), calma em Fá maior na cena 8, resolução na assinatura."""
import json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000; T = json.loads((Path(__file__).parent / "tempos.json").read_text()); FPS = T["fps"]
A = [c["inicio"] / FPS for c in T["cenas"]]; FIM = T["total"] / FPS; N = int(FIM * SR); m = np.zeros(N + 4 * SR); rng = np.random.default_rng(7)
fala = lambda i, k: T["cenas"][i]["palavras"][k]
t = lambda s: np.arange(int(s * SR)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
env = lambda x, a, d: np.minimum(1, x / a) * np.exp(-x / d)
def put(y, at, g):
    k = int(at * SR)
    if 0 <= k < N: m[k:k + len(y)] += y[:len(m) - k] * g
def pluck(n, d=.28): x = t(1.1); f = hz(n); return sum(np.sin(2*np.pi*f*h*x) * np.exp(-x*h*2.2) / h**1.5 for h in (1, 2, 3, 5)) * env(x, .003, d)
def bass(n, d=.14): x = t(.4); return np.tanh(1.8 * np.sin(2*np.pi*hz(n)*x)) * env(x, .004, d)
def kick(): x = t(.32); return np.sin(2*np.pi*np.cumsum(46 + 95*np.exp(-x/.03))/SR) * env(x, .002, .1)
def hat(d=.016): x = t(.08); y = rng.normal(size=len(x)); return np.diff(y, prepend=0) * env(x, .0005, d)
def pad(ns, s): x = t(s); return sum(np.sin(2*np.pi*hz(n)*x + n) + .5*np.sin(2*np.pi*hz(n)*1.004*x) for n in ns) * np.minimum(1, x/.6) * np.minimum(1, (s - x)/.6)
def riser(s): x = t(s); return np.diff(rng.normal(size=len(x)), prepend=0) * (x / s) ** 2 * .5
beat = 60 / 96
TENSO = [(50, (57, 62, 65)), (46, (58, 62, 65)), (43, (58, 62, 67)), (45, (57, 61, 64))]   # Dm Bb Gm A
CALMO = [(41, (57, 60, 65)), (48, (55, 60, 64)), (46, (58, 62, 65)), (48, (55, 60, 64))]  # F C Bb C
def trecho(ini, fim, prog, camadas):
    at, i = ini, 0
    while at < fim - .08:
        r, ac = prog[(i // 8) % 4]
        if i % 8 == 0: put(pad(ac, min(beat * 4, fim - at) + .3), at, .018)
        if "pulso" in camadas: put(bass(r, .12), at, .26 if i % 2 == 0 else .16)
        if "bumbo" in camadas and i % 4 == 0: put(kick(), at, .36)
        if "chimbal" in camadas and i % 2: put(hat(), at, .03)
        if "nota" in camadas and i % 4 == 2: put(pluck(ac[(i // 4) % 3] + 12, .22), at, .07)
        at += beat / 2; i += 1
# abertura: só a pulsação; a batida entra na explicação; o alerta acrescenta chimbal
put(pad((50, 57, 62), A[1] + .4), 0, .03)
trecho(.2, A[2], TENSO, {"pulso"})
trecho(A[2], A[4], TENSO, {"pulso", "nota", "bumbo"})
put(riser(1.2), A[4] - 1.2, .06)
trecho(A[4], A[7] - .15, TENSO, {"pulso", "bumbo", "chimbal", "nota"})
# "Calma": tudo para, sobra o acorde maior
put(pad((57, 60, 65, 69), A[8] - A[7] + .6), A[7], .03)
for k, n in enumerate((72, 77, 81)): put(pluck(n, .5), A[7] + .15 + k * .14, .1)
trecho(A[8], A[9] + 1.0, CALMO, {"pulso", "nota", "chimbal"})
# nome novo e assinatura
pos = fala(9, -1)["a"] / FPS
for k, n in enumerate((65, 69, 72, 77)): put(pluck(n + 12, .5), pos + k * .09, .12)
b = fala(9, -1)["b"] / FPS + 34 / FPS  # as três barras do símbolo
for k, n in enumerate((62, 65, 69)): put(pluck(n + 12, .5), b + k * 5 / FPS, .22)
put(bass(38, .5), b + 10 / FPS, .35); put(pad((50, 57, 62, 65), FIM - b - .2), b + .3, .035)
y = m[:N]; y[-int(.6*SR):] *= np.linspace(1, 0, int(.6*SR)); y *= .7 / np.abs(y).max()
with wave.open(sys.argv[1], "wb") as w: w.setparams((1, 2, SR, N, "NONE", "")); w.writeframes((y * 32767).astype("<i2").tobytes())
