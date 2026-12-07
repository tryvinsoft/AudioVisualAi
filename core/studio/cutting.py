"""Cortes de fala por evidência: energia do áudio decide onde cortar, texto decide o quê.

Toda borda de corte cai em silêncio medido. Tempos de palavra do Whisper são
estimativas e servem para comparar tomadas, nunca para cortar no meio da fala.
"""
from array import array
from difflib import SequenceMatcher
import math
from pathlib import Path
import re
import subprocess
import sys
from .knowledge import _normal
from .media import probe

RATE, HOP = 16000, 0.01
HESITATIONS = {"eh", "ahn", "han", "hum", "hmm", "uh", "ah"}
RETAKE_MARKERS = {"errei", "corta", "perai", "de novo", "vamos de novo", "outra vez", "desculpa", "nao pera", "pera"}
DEFAULTS = {"pausa_maxima_s": .35, "folga_antes_s": .15, "folga_depois_s": .15, "pausa_dramatica_s": .3, "tomada_repetida": "ultima",
            "similaridade": .72, "remover_muletas": False, "alternar_enquadramento": True, "plano_minimo_s": 1.2, "plano_maximo_s": 6.0}


def tokens(value):
    return re.findall(r"[a-z0-9]+", _normal(value))


def envelope(source):
    """Nível RMS em dB a cada 10 ms do áudio mono."""
    result = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(Path(source).resolve(strict=True)), "-vn", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                            capture_output=True, timeout=300)
    if result.returncode or not result.stdout:
        raise ValueError("Não foi possível ler o áudio da gravação")
    samples = array("h", result.stdout[:len(result.stdout) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    size = round(RATE * HOP)
    levels = []
    for n in range(0, len(samples), size):
        block = samples[n:n + size]
        power = sum(v * v for v in block) / len(block)
        levels.append(10 * math.log10(power / 32768 ** 2) if power else -100.0)
    return levels


def speech_regions(levels, bridge=.12, shortest=.06):
    """Trechos com voz, por limiar relativo ao ruído e à voz desta gravação."""
    ordered = sorted(levels)
    noise, voice = ordered[len(ordered) // 10], ordered[min(len(ordered) - 1, len(ordered) * 95 // 100)]
    threshold = min(voice - 10, max(noise + .3 * (voice - noise), voice - 38))
    info = {"noise_db": round(noise, 1), "voice_db": round(voice, 1), "threshold_db": round(threshold, 1), "reliable": voice - noise >= 12 and voice > -60}
    regions = []
    for n, level in enumerate(levels):
        if level < threshold:
            continue
        if regions and n - regions[-1][1] <= bridge / HOP:
            regions[-1][1] = n + 1
        else:
            regions.append([n, n + 1])
    return [(a * HOP, b * HOP) for a, b in regions if (b - a) * HOP >= shortest], info


def _words(transcript):
    words = transcript.get("words") if isinstance(transcript, dict) else transcript
    if words is None:
        return []
    result = []
    for word in words:
        if not isinstance(word, dict) or not isinstance(word.get("text"), str) or any(isinstance(word.get(k), bool) or not isinstance(word.get(k), (int, float)) for k in ("start", "end")) or word["end"] < word["start"]:
            raise ValueError("Transcrição precisa de words com text, start e end")
        if word["text"].strip():
            result.append({"text": word["text"].strip(), "start": word["start"], "end": word["end"], "p": word.get("p", 1.0)})
    return sorted(result, key=lambda w: w["start"])


def _assign(phrases, words):
    """Frase de cada palavra, em ordem. Pontuação desempata tempos adiantados do Whisper."""
    if not phrases or not words:
        return []
    def distance(word, phrase):
        middle = (word["start"] + word["end"]) / 2
        return max((phrase["start"] - middle) / 2, middle - phrase["end"], 0)  # O Whisper erra para antes da fala.
    costs, back = [distance(words[0], p) for p in phrases], []
    for previous, word in zip(words, words[1:]):
        ended = previous["text"][-1:] in ".!?…"
        stay, move = (.6, 0) if ended else (0, .2 if previous["text"][-1:] in ",;:" else .6)
        row, origin, best = [], [], None
        for n, phrase in enumerate(phrases):
            options = [(costs[n] + stay, n)] + ([(costs[best] + move, best)] if best is not None else [])
            cost, source = min(options)
            row.append(cost + distance(word, phrase))
            origin.append(source)
            if best is None or costs[n] < costs[best]:
                best = n
        costs = row
        back.append(origin)
    at = min(range(len(phrases)), key=costs.__getitem__)
    path = [at]
    for origin in reversed(back):
        at = origin[at]
        path.append(at)
    return path[::-1]


def _fit(phrase):
    """Encaixa as palavras na fala medida, preservando a proporção estimada."""
    words = phrase["words"]
    if not words:
        return []
    # As pontas estimadas costumam incluir o silêncio vizinho.
    first, last = words[0]["start"], min(words[-1]["end"], words[-1]["start"] + .1 + .08 * len(words[-1]["text"]))
    if len(words) > 1:
        first = max(first, words[1]["start"] - .1 - .08 * len(words[0]["text"]))
    ratio = (phrase["end"] - phrase["start"]) / max(.01, last - first)
    if .6 <= ratio <= 1.6:
        starts = [phrase["start"] + max(0, w["start"] - first) * ratio for w in words]
    else:  # Tempos sem relação com a fala medida: distribui pelo tamanho das palavras.
        sizes = [len(w["text"]) + 1 + 3 * sum(c.isdigit() for c in w["text"]) + 7 * w["text"].count("%") for w in words]
        starts = [phrase["start"] + (phrase["end"] - phrase["start"]) * sum(sizes[:n]) / sum(sizes) for n in range(len(words))]
    step = min(.06, (phrase["end"] - phrase["start"]) / len(words))
    for n in range(1, len(starts)):
        starts[n] = max(starts[n], starts[n - 1] + step)
    limit = phrase["end"]
    for n in reversed(range(len(starts))):
        starts[n] = limit = min(starts[n], limit - step)
    return [{**w, "start": a, "end": b} for w, a, b in zip(words, starts, starts[1:] + [phrase["end"]])]


def _phrases(regions, words, gap):
    phrases = []
    for start, end in regions:
        if phrases and start - phrases[-1]["end"] < gap:
            phrases[-1]["end"] = end
        else:
            phrases.append({"start": start, "end": end, "words": []})
    for word, place in zip(words, _assign(phrases, words)):
        phrases[place]["words"].append(word)
    for phrase in phrases:
        phrase["words"] = _fit(phrase)
    for phrase in phrases:
        phrase["text"] = " ".join(w["text"] for w in phrase["words"])
        phrase["tokens"] = tokens(phrase["text"])
    return phrases


def _cut_word(phrase, following):
    """Última palavra interrompida: marcada na transcrição ou completada em seguida."""
    if not phrase["words"]:
        return False
    last = phrase["words"][-1]["text"]
    if re.search(r"\w(-|–|—)$", last):
        return True
    stem = tokens(last)
    return bool(stem and len(stem[0]) >= 2 and following and any(w != stem[0] and w.startswith(stem[0]) and len(w) - len(stem[0]) >= 2
                for w in following["tokens"][max(0, len(phrase["tokens"]) - 2):len(phrase["tokens"]) + 1]))


def _same_take(a, b, minimum):
    """Repetição da frase inteira ou começo abandonado que a próxima completa."""
    x, y = a["tokens"], b["tokens"]
    if len(x) < 3 or len(y) < 3:
        return False
    if SequenceMatcher(None, x, y, autojunk=False).ratio() >= minimum:
        return True
    head = x[:-1] if a["cut_word"] else x
    return len(y) >= len(x) and len(head) >= 2 and SequenceMatcher(None, head, y[:len(head)], autojunk=False).ratio() >= .85


def _score(phrase):
    hesitation = sum(t in HESITATIONS for t in phrase["tokens"])
    confidence = sum(w["p"] for w in phrase["words"]) / max(1, len(phrase["words"]))
    return (not phrase["cut_word"], len(set(phrase["tokens"])) - 2 * hesitation + confidence)


def visual_problems(source, duration):
    """Trechos congelados ou pretos, candidatos a cobertura por motion graphics.

    Em plano aberto, a pessoa ocupa poucos pixels: com -55 dB, fala normal parecia congelada.
    """
    result = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(source), "-an", "-vf", "scale=320:-2,freezedetect=n=-70dB:d=0.7,blackdetect=d=0.2:pix_th=0.08", "-f", "null", "-"],
                            capture_output=True, text=True, timeout=600)
    if result.returncode:
        raise ValueError("Inspeção de imagem falhou")
    problems = [{"kind": "preto", "start": float(a), "end": float(b)} for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", result.stderr)]
    starts = [float(v) for v in re.findall(r"freeze_start: ([\d.]+)", result.stderr)]
    ends = [float(v) for v in re.findall(r"freeze_end: ([\d.]+)", result.stderr)]
    problems += [{"kind": "congelado", "start": a, "end": b} for a, b in zip(starts, ends + [duration] * (len(starts) - len(ends)))]
    return sorted(problems, key=lambda p: p["start"])


def plan_cuts(levels, transcript, fps, rules=None, framings=None, problems=(), duration=None):
    """Plano revisável: o que fica, o que sai, por quê e o que precisa de ouvido humano."""
    rules = {**DEFAULTS, **(rules or {})}
    if set(rules) - set(DEFAULTS):
        raise ValueError("Regras de corte sem implementação: " + ", ".join(sorted(set(rules) - set(DEFAULTS))))
    duration = duration or len(levels) * HOP
    total = math.floor(duration * fps + 1e-6)
    words = _words(transcript)
    regions, audio = speech_regions(levels)
    warnings = []
    if not audio["reliable"]:
        warnings.append("Voz e ruído estão próximos demais; nenhuma pausa foi cortada. Trate o ruído ou corte manualmente.")
        regions = [(0.0, duration)]
    if not regions:
        raise ValueError("Nenhuma fala encontrada")
    if not words:
        warnings.append("Sem transcrição com palavras: tomadas repetidas e palavras incompletas não foram avaliadas.")
    phrases = _phrases(regions, words, rules["pausa_maxima_s"])
    words = [w for p in phrases for w in p["words"]]
    for n, phrase in enumerate(phrases):
        phrase["cut_word"] = _cut_word(phrase, phrases[n + 1] if n + 1 < len(phrases) else None)
        phrase["reason"] = None
    if rules["tomada_repetida"] != "manter":
        n = 0
        while n < len(phrases):
            group = [n]
            # Entre duas tomadas pode haver só um aviso curto, como "de novo".
            for m in range(n + 1, min(len(phrases), n + 6)):
                if _same_take(phrases[group[-1]], phrases[m], rules["similaridade"]):
                    group.append(m)
                elif _normal(phrases[m]["text"]).strip(" .,!?…") not in RETAKE_MARKERS:
                    break
            if len(group) > 1:
                keep = group[-1] if rules["tomada_repetida"] == "ultima" else max(group, key=lambda i: (_score(phrases[i]), i))
                for i in range(group[0], group[-1] + 1):
                    if i != keep:
                        phrases[i]["reason"] = "tomada-repetida" if i in group else "aviso-de-retomada"
                n = group[-1]
            n += 1
    review = []
    for n, phrase in enumerate(phrases):
        if phrase["reason"]:
            continue
        if phrase["tokens"] and all(t in HESITATIONS for t in phrase["tokens"]):
            if rules["remover_muletas"]:
                phrase["reason"] = "hesitacao-isolada"
                continue
            review.append({"kind": "hesitacao", "start": phrase["start"], "text": phrase["text"]})
        if phrase["cut_word"]:
            review.append({"kind": "palavra-incompleta", "start": phrase["words"][-1]["start"], "text": phrase["text"], "note": "Sem tomada completa equivalente; ouça antes de manter."})
        for a, b in zip(phrase["tokens"], phrase["tokens"][1:]):
            if a == b and a not in {"muito", "nao", "sim", "bem"}:
                review.append({"kind": "palavra-dobrada", "start": phrase["start"], "text": f"{a} {b}"})
        if phrase["words"] and sum(w["p"] for w in phrase["words"]) / len(phrase["words"]) < .5:
            review.append({"kind": "transcricao-incerta", "start": phrase["start"], "text": phrase["text"]})
    kept = [p for p in phrases if not p["reason"]]
    spans = []
    for phrase in kept:
        index = phrases.index(phrase)
        low = phrases[index - 1]["end"] if index else 0.0
        high = phrases[index + 1]["start"] if index + 1 < len(phrases) else duration
        after = rules["folga_depois_s"]
        if re.search(r"(\?|\.\.\.|…)$", phrase["text"]):
            after = max(after, rules["pausa_dramatica_s"])
        # A folga nunca entra na fala vizinha; arredonda para fora, em frames.
        a = max(phrase["start"] - rules["folga_antes_s"], (low + phrase["start"]) / 2 if index else 0)
        b = min(phrase["end"] + after, (high + phrase["end"]) / 2 if index + 1 < len(phrases) else duration)
        a, b = max(0, math.floor(a * fps + 1e-6)), min(total, math.ceil(b * fps - 1e-6))
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], b)
        elif b > a:
            spans.append([a, b])
    if not audio["reliable"]:
        spans = [[0, total]]
    segments, cursor = [], 0
    framings = framings or [{"nome": "original", "escala": 1.0, "x": .5, "y": .5}]
    turn, since = 0, 0
    for a, b in spans:
        for start, end in _shots(a, b, words, fps, rules):
            if segments and rules["alternar_enquadramento"] and since >= rules["plano_minimo_s"] * fps:
                turn, since = turn + 1, 0
            since += end - start
            segments.append({"id": f"c{len(segments) + 1:03}", "source_in": start, "source_out": end, "start_frame": cursor, "end_frame": cursor + end - start, "framing": framings[turn % len(framings)]})
            cursor += end - start
    removed, edge = [], 0
    for a, b in spans + [[total, total]]:
        if a > edge:
            inside = [p for p in phrases if p["reason"] and p["start"] * fps >= edge - 1 and p["end"] * fps <= a + 1]
            removed.append({"source_in": edge, "source_out": a, "reason": inside[0]["reason"] if inside else "pausa", "text": " / ".join(p["text"] for p in inside)})
        edge = max(edge, b)
    def place(second):
        frame = second * fps
        return next((s["start_frame"] + frame - s["source_in"] for s in segments if s["source_in"] <= frame < s["source_out"]), None)
    remapped = []
    for phrase in kept:
        for word in phrase["words"]:
            at = place(min(max((word["start"] + word["end"]) / 2, phrase["start"]), phrase["end"] - HOP))
            if at is not None:
                half = (word["end"] - word["start"]) / 2
                remapped.append({"text": word["text"], "start": round(max(0, at / fps - half), 3), "end": round(min(cursor / fps, at / fps + half), 3), "p": word["p"]})
    cover = []
    for problem in problems:
        for s in segments:
            a, b = max(s["source_in"], math.floor(problem["start"] * fps)), min(s["source_out"], math.ceil(problem["end"] * fps))
            if b - a >= max(1, fps // 6):
                cover.append({"kind": problem["kind"], "start_frame": s["start_frame"] + a - s["source_in"], "end_frame": s["start_frame"] + b - s["source_in"]})
    return {"fps": fps, "source_frames": total, "duration_frames": cursor, "rules": rules, "audio": audio, "segments": segments, "removed": removed, "review": review, "words": remapped, "cover": cover, "warnings": warnings,
            "limitations": ["Repetições são comparadas pelo texto transcrito; intenção e emoção exigem ouvir as tomadas.", "Tempos de palavra são estimados; bordas de corte usam a energia do áudio."]}


def _shots(a, b, words, fps, rules):
    """Divide plano longo entre palavras, só para trocar o enquadramento."""
    limit = rules["plano_maximo_s"] * fps
    while rules["alternar_enquadramento"] and b - a > limit:
        options = [(round((w["end"] + n["start"]) / 2 * fps), w["text"][-1:] in ".!?,;:", n["start"] - w["end"]) for w, n in zip(words, words[1:])]
        shortest = rules["plano_minimo_s"] * fps
        options = [v for v in options if a + max(shortest, limit * .5) <= v[0] <= min(a + limit, b - shortest)]
        if not options:
            break
        cut = max(options, key=lambda v: (v[1], v[2], v[0]))[0]
        yield a, cut
        a = cut
    yield a, b


def cut_plan(video, transcript=None, fps=30, rules=None, framings=None):
    """Analisa uma gravação local e devolve o plano, sem alterar o original."""
    info = probe(video)
    duration = float(info["format"]["duration"])
    if not 0 < duration <= 1800:
        raise ValueError("Gravação deve ter até 30 minutos; divida antes de planejar")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        raise ValueError("Gravação sem áudio")
    streams = [s for s in info["streams"] if s["codec_type"] == "video"]
    if streams:
        duration = min(duration, float(streams[0].get("duration", duration)))
    problems = visual_problems(video, duration) if streams else []
    return plan_cuts(envelope(video), transcript, fps, rules, framings, problems, duration)
