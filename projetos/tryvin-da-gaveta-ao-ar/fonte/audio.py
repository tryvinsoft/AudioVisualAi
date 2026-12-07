"""Trilha original sintetizada por código. Uso: ferramentas/vendor/piper-1.9.0/bin/python audio.py SAIDA.wav (requer numpy)."""
import json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000; T = json.loads((Path(__file__).parent / "tempos.json").read_text()); FPS = T["fps"]
A = [c["inicio"] / FPS for c in T["cenas"]]; FIM = T["total"] / FPS; N = int(FIM * SR); m = np.zeros(N + 4 * SR); rng = np.random.default_rng(5)
t = lambda s: np.arange(int(s * SR)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
env = lambda x, a, d: np.minimum(1, x / a) * np.exp(-x / d)
def put(y, at, g):
    k = int(at * SR)
    if 0 <= k < N: m[k:k + len(y)] += y * g
def pluck(n, d=.28): x = t(1.1); f = hz(n); return sum(np.sin(2*np.pi*f*h*x) * np.exp(-x*h*2.2) / h**1.5 for h in (1, 2, 3, 5)) * env(x, .003, d)
def bass(n): x = t(.5); return np.tanh(1.5 * np.sin(2*np.pi*hz(n)*x)) * env(x, .008, .22)
def kick(): x = t(.32); return np.sin(2*np.pi*np.cumsum(46 + 95*np.exp(-x/.03))/SR) * env(x, .002, .1)
def hat(d=.016): x = t(.08); y = rng.normal(size=len(x)); return np.diff(y, prepend=0) * env(x, .0005, d)
def pad(ns, s): x = t(s); return sum(np.sin(2*np.pi*hz(n)*x + n) + .5*np.sin(2*np.pi*hz(n)*1.003*x) for n in ns) * np.minimum(1, x/.5) * np.minimum(1, (s - x)/.5)
# Ré maior; cada etapa acrescenta uma camada. A batida parte do início da cena 2.
beat = 60 / 104; ch = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61)]
put(pad((50, 57, 62), A[1] + .3), 0, .05)
for i, n in enumerate((74, 69, 66, 69)): put(pluck(n, .4), .35 + i * beat, .12)
at, i = A[1], 0
while at < A[5] - .12:
    c = ch[(i // 8) % 4]; q = (0, 2, 3, 2, 1, 3, 2, 3)[i % 8]
    put(pluck(c[q] + 12), at, .17)
    if i % 8 == 0: put(pad(c[1:], min(beat * 4, A[5] - at)), at, .022)
    if i % 4 == 0: put(bass(c[0] - 12), at, .3)
    if at >= A[2] - .05 and i % 2: put(hat(), at, .035)
    if at >= A[3] - .05 and i % 4 == 0: put(kick(), at, .4)
    if at >= A[4] - .05 and i % 2 == 0: put(pluck(c[(i // 2) % 4] + 24, .18), at, .08)
    at += beat / 2; i += 1
b = A[5] + 12 / FPS  # as três barras do símbolo e o acorde final
for k, n in enumerate((62, 66, 69)): put(pluck(n + 12, .5), b + k * 5 / FPS, .24)
put(bass(38), b + 10 / FPS, .35); put(pad((50, 57, 62, 66), FIM - b - .4), b + .33, .04)
for k, n in enumerate((74, 78, 81, 86)): put(pluck(n, .5), T["cenas"][5]["palavras"][4]["a"] / FPS + k * .12, .1)
y = m[:N]; y[-int(.6*SR):] *= np.linspace(1, 0, int(.6*SR)); y *= .7 / np.abs(y).max()
with wave.open(sys.argv[1], "wb") as w: w.setparams((1, 2, SR, N, "NONE", "")); w.writeframes((y * 32767).astype("<i2").tobytes())
