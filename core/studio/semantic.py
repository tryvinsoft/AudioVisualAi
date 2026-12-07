"""Liga o que é dito ao que aparece: regras locais em português e marcas do agente.

As regras só reconhecem menções explícitas. A interpretação do sentido é do agente,
que escreve marcas ancoradas no texto; este módulo resolve os tempos e os conflitos.
"""
import re
from .knowledge import _normal
from .effects import REGISTRY, normalize

UNITS = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13,
         "quatorze": 14, "catorze": 14, "quinze": 15, "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30, "quarenta": 40, "cinquenta": 50, "sessenta": 60,
         "setenta": 70, "oitenta": 80, "noventa": 90, "cem": 100, "cento": 100, "duzentos": 200, "duzentas": 200, "trezentos": 300, "trezentas": 300, "quatrocentos": 400, "quatrocentas": 400,
         "quinhentos": 500, "quinhentas": 500, "seiscentos": 600, "seiscentas": 600, "setecentos": 700, "setecentas": 700, "oitocentos": 800, "oitocentas": 800, "novecentos": 900, "novecentas": 900}
SCALES = {"mil": 1e3, "milhao": 1e6, "milhoes": 1e6, "bilhao": 1e9, "bilhoes": 1e9}
NEGATIONS = {"nao", "sem", "nunca", "nem", "jamais"}
FUNCTION_WORDS = {"de", "do", "da", "dos", "das", "e", "o", "a", "os", "as", "um", "uma", "que", "para", "pra", "por", "com", "em", "no", "na", "eu", "voce", "ele", "ela"}
CONCEPTS = ("comentario", "comparacao", "transformacao", "processo", "passo", "valor", "pasta", "aplicativo", "digitacao")
DEFAULTS = {"conceitos": list(CONCEPTS), "intervalo_minimo_s": .8, "maximo_por_minuto": 14, "antecipacao_s": .07, "duracao_minima_s": 1.2, "duracao_maxima_s": 3.5}


def _bare(word):
    return re.sub(r"[^\w%$.,-]", "", _normal(word["text"])).strip(".,-")


def _ends(word):
    return word["text"].rstrip("\"'”)")[-1:] in {".", "?", "!", ":", ";"}


def _digits(value):
    value = value.replace("r$", "").replace("$", "").replace("%", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", value):
        return float(value.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+([.,]\d+)?", value):
        return float(value.replace(",", "."))
    return None


def read_number(words, start):
    """Lê número por extenso, em algarismos ou misto. Devolve (valor, próximo índice)."""
    total = group = 0.0
    n, found, last = start, False, None
    while n < len(words):
        token = _bare(words[n])
        if token == "e" and found and n + 1 < len(words) and (_bare(words[n + 1]) in UNITS or _digits(_bare(words[n + 1])) is not None) and not _ends(words[n - 1]):
            n += 1
            continue
        value = UNITS.get(token, _digits(token))
        if value is not None:
            # "sessenta trinta" são dois números; "cento e trinta" é um.
            if last is not None and value >= last:
                break
            group, last, found = group + value, (value if value >= 10 else 0), True
        elif token in SCALES and (found or token == "mil"):
            total += (group or 1) * SCALES[token]
            group, last, found = 0.0, None, True
        else:
            break
        n += 1
        if words[n - 1]["text"][-1:] in ",;:.?!":
            break
    return (total + group, n) if found else (None, start)


def _phrase_end(words, index):
    while index + 1 < len(words) and not _ends(words[index]) and words[index + 1]["start"] - words[index]["end"] < .5:
        index += 1
    return index


def _label(words, index, limit=3):
    """Rótulo literal da fala, sem conectivos soltos nas pontas."""
    result = []
    for word in words[index:index + limit + 2]:
        result.append(word)
        if word["text"][-1:] in ",;:.?!" or len(result) >= limit and _bare(word) not in FUNCTION_WORDS:
            break
    while result and _bare(result[-1]) in FUNCTION_WORDS:
        result.pop()
    while result and _bare(result[0]) in {"e", "voce", "eu", "que", "a", "o", "ai"}:
        result.pop(0)
    return " ".join(w["text"] for w in result).strip(" ,;:.?!")


def _negated(words, index):
    for n in range(index - 1, max(-1, index - 4), -1):
        if words[n]["text"][-1:] in ",;:.?!":
            return False
        if _bare(words[n]) in NEGATIONS:
            return True
    return False


def _value(words, index):
    value, after = read_number(words, index)
    if value is None:
        return None
    first, last = words[index]["text"], words[after - 1]["text"]
    following = [_bare(w) for w in words[after:after + 2]]
    closed = last[-1:] in ",;:.?!"
    prefix = "R$ " if first.lower().startswith("r$") or (not closed and (following[:1] in (["reais"], ["real"], ["conto"]) or following == ["de", "reais"])) else ""
    suffix = "%" if "%" in last or (not closed and following == ["por", "cento"]) else ""
    label = ""
    if not prefix and not suffix and not closed and following and following[0] not in FUNCTION_WORDS and not following[0].isdigit():
        label = words[after]["text"].strip(" ,;:.?!")
    return {"value": value, "after": after, "prefix": prefix, "suffix": suffix, "label": label}


def detect(words, apps=None):
    """Menções explícitas, cada uma com trecho, motivo e opções do efeito."""
    apps = {_normal(k): v for k, v in (apps or {}).items()}
    bare = [_bare(w) for w in words]
    found = []
    def add(concept, start, end, effect, options, reason, at=None):
        found.append({"conceito": concept, "inicio": start, "fim": end, "efeito": effect, "opcoes": options, "motivo": reason, "negado": _negated(words, start), "entrada": start if at is None else at})
    skip = set()
    for n, token in enumerate(bare):
        if token in {"comenta", "comente", "comentem", "comentar"} and n + 1 < len(words):
            at = n + 1
            while at < len(words) - 1 and bare[at] in {"a", "aqui", "palavra", "ai", "embaixo", "abaixo"}:
                at += 1
            word = words[at]["text"].strip(" ,;:.?!\"'“”")
            if word and bare[at] not in FUNCTION_WORDS:
                add("comentario", n, at, "barra-de-comentario", {"palavra": word.upper(), "resposta": ""}, f"CTA pede para comentar “{word}”")
        if token == "de" and n not in skip:
            first = _value(words, n + 1)
            if first and first["after"] < len(words) and bare[first["after"]] in {"para", "pra", "a"} | {"reais"}:
                middle = first["after"] + (bare[first["after"]] == "reais")
                second = _value(words, middle + 1) if middle < len(words) and bare[middle] in {"para", "pra", "a"} else None
                if second:
                    skip.update(range(n, second["after"]))
                    unit = first["suffix"] or second["suffix"]
                    add("comparacao", n, second["after"] - 1, "cartoes-comparacao", {"valor_a": first["value"], "valor_b": second["value"], "unidade": unit}, "Fala compara dois valores", n)
        if token in {"virou", "vira", "virar"} and 0 < n < len(words) - 1:
            begin = n - 1
            while begin > 0 and bare[begin] in FUNCTION_WORDS | NEGATIONS:
                begin -= 1
            target = _label(words, n + 1, 1)
            source = words[begin]["text"].strip(" ,;:.?!")
            if target and source and words[n - 1]["text"][-1:] not in ".?!":
                add("transformacao", begin, n + 1, "transformacao", {"de": source, "para": target, "momento": max(.05, round(words[n]["start"] - words[begin]["start"], 2))}, f"“{source}” vira “{target}”")
        if token == "passo" and n + 1 < len(words):
            value, after = read_number(words, n + 1)
            if value is not None and 0 < value <= 99 and float(value).is_integer():
                skip.update(range(n, after))
                label = _label(words, after, 3) if after < len(words) else ""
                add("passo", n, max(n, after - 1), "passo-numerado", {"numero": int(value), "texto": label or "passo"}, f"Fala anuncia o passo {int(value)}")
        if token in {"pasta", "pastas", "diretorio"}:
            name = ""
            if n + 2 < len(words) and bare[n + 1] in {"chamada", "chamado"}:
                name = _label(words, n + 2, 2)
            add("pasta", n, n, "pasta-animada", {"nome": name or words[n]["text"].strip(" ,;:.?!")}, "Fala cita uma pasta")
        name = next((k for k in apps if " ".join(bare[n:n + len(k.split())]) == k), None)
        if name:
            add("aplicativo", n, n + len(name.split()) - 1, "janela-de-app", {"titulo": " ".join(w["text"].strip(" ,;:.?!") for w in words[n:n + len(name.split())]), "captura": apps[name]}, f"Fala cita {name}, com captura fornecida")
        elif token in {"aplicativo", "app", "interface"}:
            add("aplicativo", n, n, "janela-de-app", {"titulo": words[n]["text"].strip(" ,;:.?!")}, "Fala cita um aplicativo; sem captura, a interface é ilustrativa")
        if token in {"digita", "digite", "pesquisa", "pesquise"} and n + 1 < len(words):
            typed = _label(words, n + 1, 2)
            if typed:
                add("digitacao", n, n + 1, "teclado", {"texto": typed.lower()[:24]}, f"Fala manda digitar “{typed}”")
    n = 0
    while n < len(words):
        item = _value(words, n) if n not in skip else None
        if item is None:
            n += 1
            continue
        if item["value"] >= 10 or item["prefix"] or item["suffix"]:
            whole = float(item["value"]).is_integer()
            add("valor", n, item["after"] - 1, "contador", {"ate": item["value"], "prefixo": item["prefix"], "sufixo": item["suffix"], "rotulo": item["label"], "casas": 0 if whole else 1}, f"Fala cita o valor {item['value']:g}")
        n = item["after"]
    order = [[v] for v in range(len(words)) if bare[v] in {"primeiro", "primeira", "depois", "segundo", "terceiro", "finalmente"} or (bare[v] == "fim" and v and bare[v - 1] == "por")]
    chain = []
    for (v,) in order + [[None]]:
        starts = v is not None and bare[v] in {"primeiro", "primeira"}
        if v is None or starts or (chain and words[v]["start"] - words[chain[-1]]["end"] > 12):
            if len(chain) >= 2:
                labels = [_label(words, i + 1, 4) for i in chain[:6]]
                if all(labels):
                    times = [round(words[i]["start"] - words[chain[0]]["start"], 2) for i in chain[:6]]
                    add("processo", chain[0], _phrase_end(words, chain[:6][-1]), "fluxograma", {"etapas": labels, "tempos": times}, f"Fala descreve {len(labels)} etapas em ordem")
            chain = [v] if starts else []
        elif chain:
            chain.append(v)
    return found


def _find(words, text, occurrence=1):
    target = re.findall(r"[\w%$]+", _normal(text))
    spoken = [(n, t) for n, w in enumerate(words) for t in re.findall(r"[\w%$]+", _normal(w["text"]))]
    if not target:
        raise ValueError("Âncora vazia")
    hits = [n for n in range(len(spoken) - len(target) + 1) if [t for _, t in spoken[n:n + len(target)]] == target]
    if len(hits) < occurrence or occurrence < 1:
        raise ValueError(f"Âncora não encontrada na fala: {text!r} (ocorrência {occurrence})")
    at = hits[occurrence - 1]
    return spoken[at][0], spoken[at + len(target) - 1][0]


def resolve_cues(words, cues):
    """Marcas do agente: âncora literal na fala, efeito, opções e motivo."""
    if not isinstance(cues, list):
        raise ValueError("Marcas devem ser uma lista")
    result = []
    for cue in cues:
        if not isinstance(cue, dict) or set(cue) - {"ancora", "ocorrencia", "ate", "efeito", "opcoes", "motivo", "matte_asset", "plate_asset"} or not cue.get("ancora") or not cue.get("motivo") or cue.get("efeito") not in REGISTRY:
            raise ValueError("Marca requer ancora, efeito existente e motivo; ate, ocorrencia e opcoes são opcionais")
        start, end = _find(words, cue["ancora"], cue.get("ocorrencia", 1))
        if cue.get("ate"):
            stop = next((e for s, e in (_find(words, cue["ate"], k) for k in range(1, 99)) if e >= end), None)
            end = stop
        options = dict(cue.get("opcoes") or {})
        if any(isinstance(v, str) for v in options.get("tempos", [])):
            # Cada item entra quando a própria palavra é dita, depois da âncora.
            origin, cursor, times = words[start]["start"], start, []
            for text in options["tempos"]:
                at = _find(words[cursor:], text)[0] + cursor
                times.append(round(words[at]["start"] - origin, 2))
                cursor = at
                end = max(end, at)
            options["tempos"] = times
        result.append({"conceito": "agente", "inicio": start, "fim": end, "entrada": start, "efeito": cue["efeito"], "opcoes": options, "motivo": cue["motivo"], "negado": False, "fixo": bool(cue.get("ate")),
                       **{k: cue[k] for k in ("matte_asset", "plate_asset") if cue.get(k)}})
    return result


def plan_visuals(words, fps, duration_frames, rules=None, cues=None, apps=None, style=None):
    """Seleciona poucas inserções com motivo, sem sobreposição, e explica os descartes."""
    rules = {**DEFAULTS, **(rules or {})}
    if set(rules) - set(DEFAULTS) or set(rules["conceitos"]) - set(CONCEPTS):
        raise ValueError("Regras semânticas desconhecidas")
    chosen, dropped = [], []
    candidates = resolve_cues(words, cues or []) + sorted(detect(words, apps), key=lambda c: (CONCEPTS.index(c["conceito"]), c["inicio"]))
    budget = max(1, round(rules["maximo_por_minuto"] * duration_frames / fps / 60))
    for item in candidates:
        agent = item["conceito"] == "agente"
        start = max(0, round((words[item["entrada"]]["start"] - rules["antecipacao_s"]) * fps))
        last = item["fim"] if agent and item["fixo"] else max(item["fim"], _phrase_end(words, item["fim"]))
        need = max(rules["duracao_minima_s"], max(item["opcoes"].get("tempos") or [0]) + .9, item["opcoes"].get("momento", 0) + .9)
        seconds = words[last]["end"] - words[item["entrada"]]["start"] + .15
        seconds = max(need, seconds if agent and item["fixo"] else min(seconds, max(need, rules["duracao_maxima_s"])))
        end = min(duration_frames, start + round(seconds * fps))
        why = None
        if item["negado"]:
            why = "menção negada na fala"
        elif not agent and item["conceito"] not in rules["conceitos"]:
            why = "conceito desligado na folha de estilo"
        elif end - start < fps // 2:
            why = "sem tempo de leitura até o fim"
        else:
            gap, readable = rules["intervalo_minimo_s"] * fps, rules["duracao_minima_s"] * fps
            shorten = []
            for clash in [c for c in chosen if start < c["end_frame"] and end > c["start_frame"]]:
                if start >= clash["start_frame"] + readable and not clash["opcoes"].get("tempos") and not clash["fixo"]:
                    shorten.append(clash)  # A nova ideia encerra a anterior, já lida.
                elif clash["start_frame"] - start >= readable and not item["opcoes"].get("tempos"):
                    end = min(end, clash["start_frame"])
                else:
                    why = f"disputa o mesmo instante com {clash['efeito']}"
            if not why and not agent:
                if any(c["efeito"] == item["efeito"] and abs(c["start_frame"] - start) < gap + rules["duracao_minima_s"] * fps and c["conceito"] != "passo" for c in chosen):
                    why = "repetiria o mesmo efeito em seguida"
                elif len(chosen) >= budget:
                    why = "limite de inserções por minuto da folha"
        record = {"conceito": item["conceito"], "efeito": item["efeito"], "motivo": item["motivo"], "fala": " ".join(w["text"] for w in words[item["inicio"]:item["fim"] + 1])}
        if why:
            dropped.append({**record, "descartado_por": why})
            continue
        for clash in shorten:
            clash["end_frame"] = start
        allowed = REGISTRY[item["efeito"]].params
        options = {**{k: v for k, v in (style or {}).items() if k in allowed}, **item["opcoes"]}
        normalize(item["efeito"], options)
        chosen.append({**record, "start_frame": start, "end_frame": end, "opcoes": options, "fixo": item.get("fixo", False), **{k: item[k] for k in ("matte_asset", "plate_asset") if k in item}})
    chosen.sort(key=lambda c: c["start_frame"])
    return {"fps": fps, "insercoes": chosen, "descartadas": dropped,
            "limitations": ["Regras reconhecem menções explícitas, não ironia nem sentido figurado; o agente revisa cada motivo.", "Números são os transcritos: confira com a fonte antes de exportar."]}
