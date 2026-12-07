"""Efeitos sonoros próprios, sintetizados sem amostras de terceiros."""
from array import array
import math
from pathlib import Path
import random
import sys
import wave

RATE = 48000
LENGTHS = {"whoosh": .32, "clique": .06, "tecla": .05, "impacto": .55, "ideia": .6, "corte": .16}


def samples(name):
    if name not in LENGTHS:
        raise ValueError(f"Som desconhecido: {name}")
    rng, count = random.Random(name), round(LENGTHS[name] * RATE)
    result, low, band, phase = [], 0.0, 0.0, 0.0
    for n in range(count):
        t, q = n / RATE, n / count
        noise = rng.uniform(-1, 1)
        if name == "whoosh":
            # Filtro de estado variável: a frequência sobe e desce com a passagem.
            f = 2 * math.sin(math.pi * (300 + 2600 * math.sin(math.pi * q) ** 2) / RATE)
            low += f * band
            band += f * (noise - low - .7 * band)
            value = band * math.sin(math.pi * q) ** 2 * 1.3
        elif name == "clique":
            value = (math.sin(2 * math.pi * 2100 * t) * .7 + noise * .3) * math.exp(-t * 130)
        elif name == "tecla":
            value = (noise * .6 + math.sin(2 * math.pi * 320 * t) * .5) * math.exp(-t * 150)
        elif name == "impacto":
            phase += 2 * math.pi * (48 + 90 * math.exp(-t * 28)) / RATE
            value = math.sin(phase) * math.exp(-t * 8) + noise * .35 * math.exp(-t * 90)
        elif name == "ideia":
            value = sum(math.sin(2 * math.pi * f * max(0, t - d)) * math.exp(-max(0, t - d) * 9) * (t >= d) for f, d in ((880, 0), (1318.5, .09))) * .5
        else:
            value = noise * math.exp(-t * 30) * (.4 + .6 * math.sin(2 * math.pi * (5200 - 9000 * t) * t) ** 2)
        result.append(value * min(1, (count - n) / 240))
    peak = max(map(abs, result))
    return [v / peak * .7 for v in result]


def write_sfx(name, path):
    data = array("h", (round(v * 32767) for v in samples(name)))
    if sys.byteorder == "big":
        data.byteswap()
    with Path(path).open("xb") as stream, wave.open(stream, "wb") as output:
        output.setparams((1, 2, RATE, len(data), "NONE", "not compressed"))
        output.writeframes(data.tobytes())
    return LENGTHS[name]
