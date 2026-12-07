"""Texto, tipografia cinética e legendas ligadas aos tempos da fala."""
import math
from .base import *


@effect("titulo-fixo", "Título fixo com entrada e saída", "entrada-saida",
        "Promessa do vídeo em até três linhas, com sete entradas possíveis e saída simétrica.",
        {"texto": Param("text", "Três passos para editar melhor", "Frase completa"), "entrada": ENTRANCE, "y": Y(.14), "tamanho": SIZE(.068)},
        ["Gancho de tutorial", "Nome de capítulo"], ["Não detecta rosto; confira a posição nos frames."], duration=2.0)
def title(image, ctx, p):
    layer = text_layer(p["texto"], image.width * p["tamanho"], p["texto_cor"], image.width * .84, "destaque", p["fonte"], max_lines=3)
    return animate(image, layer, (image.width / 2, image.height * p["y"]), ctx, p["entrada"])


@effect("passo-numerado", "Passo numerado", "texto", "Número do passo em destaque e o nome do passo ao lado.",
        {"numero": Param("integer", 1, "Número do passo", 0, 99), "texto": Param("text", "Monte a pasta", "Nome do passo"), "y": Y(.12)},
        ["Tutorial em passos", "Demonstração de software"], ["Nome curto, de até uma linha."],
        inspired_by="Passo numerado da folha de tutorial de Fernando DS")
def step(image, ctx, p):
    w = image.width
    badge, _ = panel((w * .17, w * .17), p["destaque"], w * .05)
    number = text_layer(str(p["numero"]), w * .1, readable(p["destaque"]), w * .2, "destaque", p["fonte"], shadow=False)
    badge.alpha_composite(number, ((badge.width - number.width) // 2, (badge.height - number.height) // 2))
    label = text_layer(p["texto"], w * .06, p["texto_cor"], w * .62, "corpo", p["fonte"], "left", max_lines=2)
    total = badge.width + label.width
    x = (w - total) / 2
    image = animate(image, badge, (x + badge.width / 2, image.height * p["y"]), ctx, "salto")
    return animate(image, label, (x + badge.width + label.width / 2, image.height * p["y"]), ctx, "deslizar-esquerda", .12)


@effect("maquina-de-escrever", "Máquina de escrever", "texto", "Texto digitado letra por letra, com cursor e painel legível.",
        {"texto": Param("text", "Organize estes arquivos por data", "Texto inteiro"), "duracao_digitacao": Param("number", 1.0, "Segundos para digitar", .05, 60), "y": Y(.74)},
        ["Mostrar um comando", "Citação curta"], ["Velocidade uniforme; pausas devem virar eventos separados."])
def typewriter(image, ctx, p):
    w = image.width
    face = font(w * .05, "mono")
    lines = wrap(p["texto"], face, w * .74)
    shown = round(sum(map(len, lines)) * clamp(ctx.t / p["duracao_digitacao"]))
    box, margin = panel((w * .86, w * (.1 + .068 * len(lines))), p["fundo"], w * .03)
    draw = ImageDraw.Draw(box)
    x = y = 0
    remaining = shown
    for n, line in enumerate(lines):
        part = line[:max(0, remaining)]
        if remaining > 0 or n == 0:
            x, y = margin + w * .06 + face.getlength(part), margin + w * .085 + n * w * .068
            draw.text((margin + w * .06, y), part, font=face, fill=p["texto_cor"], anchor="lm")
        remaining -= len(line)
    if int(ctx.t * 4) % 2 == 0 or ctx.t < p["duracao_digitacao"]:
        draw.rectangle((x + w * .006, y - w * .027, x + w * .016, y + w * .027), fill=p["destaque"])
    return animate(image, box, (w / 2, image.height * p["y"]), ctx, "surgir", duration=.15)


@effect("marca-texto", "Marca-texto", "texto", "Uma faixa de destaque atravessa a frase na velocidade da leitura.",
        {"texto": Param("text", "o detalhe que muda tudo", "Frase curta"), "y": Y(.74), "tamanho": SIZE(.075), "atraso": Param("number", .3, "Segundos até a marca", 0, 10)},
        ["Reforçar conclusão", "Citação de documento"], ["Uma linha; textos longos reduzem de tamanho."])
def highlight(image, ctx, p):
    w = image.width
    size = w * p["tamanho"]
    while size > 8 and font(size, "destaque", p["fonte"]).getlength(p["texto"]) > w * .84:
        size *= .94
    face = font(size, "destaque", p["fonte"])
    length = face.getlength(p["texto"])
    pad = round(size * .3)
    layer = Image.new("RGBA", (round(length) + 2 * pad, round(size * 1.6)))
    draw = ImageDraw.Draw(layer)
    middle = layer.height / 2
    draw.text((pad, middle), p["texto"], font=face, fill=p["texto_cor"], anchor="lm")
    q = ctx.ramp(p["atraso"], .55)
    if q > 0 and ctx.t >= p["atraso"]:
        marked = Image.new("RGBA", layer.size, rgb(p["destaque"]))
        ImageDraw.Draw(marked).text((pad, middle), p["texto"], font=face, fill=readable(p["destaque"]), anchor="lm")
        edge = round(layer.width * q)
        if edge:
            layer.paste(marked.crop((0, 0, edge, layer.height)), (0, 0))
    return animate(image, layer, (w / 2, image.height * p["y"]), ctx, "surgir", duration=.2)


@effect("lista-progressiva", "Lista progressiva", "fala", "Cada item aparece no instante em que é falado e fica até o fim.",
        {"itens": Param("texts", ["o medo", "a dúvida", "a decisão"], "Itens em ordem"), "tempos": Param("numbers", [0, .7, 1.4], "Segundo de entrada de cada item", 0, 600),
         "x": Param("number", .08, "Margem esquerda"), "y": Y(.1), "tamanho": SIZE(.065)},
        ["Enumeração falada", "Checklist"], ["Um tempo por item; até oito itens curtos."], inspired_by="Lista à mão, de Fernando DS", duration=2.5)
def progressive_list(image, ctx, p):
    if len(p["itens"]) != len(p["tempos"]) or len(p["itens"]) > 8:
        raise ValueError("lista-progressiva: um tempo por item e até 8 itens")
    w = image.width
    for n, (item, start) in enumerate(zip(p["itens"], p["tempos"])):
        if ctx.t + 1e-9 < start:
            continue
        shown = item[:max(1, math.ceil(len(item) * clamp((ctx.t - start + 1 / ctx.fps) / .35)))]
        layer = text_layer("• " + shown, w * p["tamanho"], p["texto_cor"], w * .8, "serifa", p["fonte"], "left", max_lines=1)
        image = animate(image, layer, (w * p["x"] + layer.width / 2, image.height * p["y"] + n * w * p["tamanho"] * 1.5), ctx, "nenhuma")
    return image


def _groups(words, size, gap=.6):
    """Agrupa palavras sem atravessar pausas nem fim de frase."""
    groups = []
    for word in words:
        if groups and len(groups[-1]) < size and word["start"] - groups[-1][-1]["end"] <= gap and groups[-1][-1]["text"][-1:] not in ".?!,:;":
            groups[-1].append(word)
        else:
            groups.append([word])
    return groups


@effect("legenda-palavra", "Legenda palavra a palavra", "fala", "Grupos de uma a quatro palavras, com a palavra falada em evidência.",
        {"palavras": Param("words", [{"text": "Cada", "start": .0, "end": .3}, {"text": "palavra", "start": .3, "end": .8}, {"text": "entra", "start": .9, "end": 1.2}, {"text": "na hora", "start": 1.2, "end": 1.8}], "Transcrição com tempos relativos ao evento"),
         "por_grupo": Param("integer", 3, "Palavras por grupo", 1, 6), "y": Y(.66), "tamanho": SIZE(.065), "realce": Param("bool", True, "Colorir a palavra atual"),
         "contorno": Param("color", "#0b0d10", "Cor do contorno; em fundo claro use a cor do fundo"),
         "maiusculas": Param("bool", False, "Converter para maiúsculas")},
        ["Talking head", "Reels", "Cortes de podcast"], ["A precisão é a da transcrição; revise texto e tempos.", "Grupos largos reduzem a fonte."],
        inspired_by="Legenda de 1 a 3 palavras da folha de tutorial de Fernando DS")
def captions(image, ctx, p):
    w = image.width
    groups = _groups([v for v in p["palavras"] if v["text"].strip()], p["por_grupo"])
    for n, group in enumerate(groups):
        end = min(group[-1]["end"] + .25, groups[n + 1][0]["start"] if n + 1 < len(groups) else math.inf)
        if not group[0]["start"] - 1e-9 <= ctx.t < end:
            continue
        texts = [v["text"].strip().upper() if p["maiusculas"] else v["text"].strip() for v in group]
        size = w * p["tamanho"]
        while size > 8 and font(size, "destaque", p["fonte"]).getlength(" ".join(texts)) > w * .88:
            size *= .94
        face = font(size, "destaque", p["fonte"])
        result = image.copy()
        draw = ImageDraw.Draw(result)
        x = (w - face.getlength(" ".join(texts))) / 2
        for text, word in zip(texts, group):
            active = p["realce"] and word["start"] - 1e-9 <= ctx.t < max(word["end"], word["start"] + 1 / ctx.fps)
            draw.text((x, image.height * p["y"]), text, font=face, fill=p["destaque"] if active else p["texto_cor"], anchor="lm",
                      stroke_width=max(1, round(size * .07)), stroke_fill=p["contorno"])
            x += face.getlength(text + " ")
        return result
    return image


@effect("palavras-cineticas", "Palavras cinéticas", "tipografia", "Palavras em tela cheia, empilhadas e escaladas pela ênfase.",
        {"palavras": Param("words", [{"text": "menos", "start": 0, "end": .4}, {"text": "cortes", "start": .4, "end": .9}, {"text": "MAIS RITMO", "start": .9, "end": 1.8}], "Palavras com tempos relativos ao evento"),
         "cobrir": Param("bool", True, "Cobrir o vídeo com a cor de fundo")},
        ["Frase de impacto", "Cobrir problema de imagem"], ["Até seis blocos por evento para manter leitura."])
def kinetic(image, ctx, p):
    words = p["palavras"]
    if not 1 <= len(words) <= 6:
        raise ValueError("palavras-cineticas: de 1 a 6 blocos")
    w, h = image.size
    if p["cobrir"]:
        image = Image.new("RGB", image.size, rgb(p["fundo"])[:3])
    layers = []
    for n, word in enumerate(words):
        size = w * .3
        face = font(size, "destaque", p["fonte"])
        size = min(size, size * w * .84 / max(1, face.getlength(word["text"])), h * .7 / len(words))
        layers.append(text_layer(word["text"], size, p["destaque"] if n == len(words) - 1 else p["texto_cor"], w * .96, "destaque", p["fonte"], shadow=False, spacing=1.0, max_lines=1))
    y = (h - sum(v.height for v in layers) * .84) / 2
    for n, (word, layer) in enumerate(zip(words, layers)):
        image = animate(image, layer, (w / 2, y + layer.height * .42), ctx, "deslizar-cima" if n % 2 else "salto", word["start"], .28, 0)
        y += layer.height * .84
    return image


@effect("janela-de-letras", "Vídeo dentro das letras", "mascaras", "Papel cobre a tela e o vídeo aparece só dentro da palavra; no fim a câmera atravessa a letra.",
        {"texto": Param("text", "FOCO", "Palavra curta"), "mergulho": Param("number", .5, "Segundos do mergulho final", .1, 3)},
        ["Abertura de capítulo", "Palavra-tema"], ["De 3 a 8 letras; fontes finas escondem o vídeo."], inspired_by="Letras, de Fernando DS")
def letter_window(image, ctx, p):
    w, h = image.size
    size = w * .5
    size = min(size, size * w * .9 / max(1, font(size, "destaque", p["fonte"]).getlength(p["texto"])))
    dive = clamp(1 - (ctx.frames - 1 - ctx.index) / max(1, p["mergulho"] * ctx.fps))
    scale = lerp(1.12, 1, ctx.ramp(0, .4)) * math.exp(dive ** 2 * math.log(60))
    face = font(min(size * scale, w * 12), "destaque", p["fonte"])
    mask = Image.new("L", image.size)
    # Mira o traço vertical esquerdo da primeira letra para o mergulho terminar dentro dela.
    length = face.getlength(p["texto"])
    box = face.getbbox(p["texto"][:1], anchor="lm")
    target = box[0] + (box[2] - box[0]) * .13
    x = lerp((w - length) / 2, w / 2 - target, dive ** .5)
    ImageDraw.Draw(mask).text((x, h / 2), p["texto"], font=face, fill=255, anchor="lm")
    if dive > .8:
        mask = Image.blend(mask, Image.new("L", mask.size, 255), clamp((dive - .8) / .2))
    return Image.composite(image, Image.new("RGB", image.size, rgb(p["texto_cor"])[:3]), mask)


@effect("texto-atras", "Texto atrás da pessoa", "profundidade", "Palavra ou número gigante entre o fundo e o sujeito, subindo letra por letra.",
        {"texto": Param("text", "10K", "De 2 a 6 caracteres"), "y": Y(.22), "subida": Param("number", .5, "Segundos da entrada", .05, 3)},
        ["Número de resultado real", "Palavra-tema"], ["Exige máscara do sujeito alinhada ao vídeo.", "Confira se cada letra fica pelo menos 70% visível."],
        needs_matte=True, inspired_by="Texto atrás e Número atrás, de Fernando DS")
def text_behind(image, ctx, p):
    w, h = image.size
    size = w * .5
    size = min(size, size * w * .92 / max(1, font(size, "destaque", p["fonte"]).getlength(p["texto"])))
    face = font(size, "destaque", p["fonte"])
    original, result = image, image.copy()
    draw = ImageDraw.Draw(result)
    x = (w - face.getlength(p["texto"])) / 2
    gone = ctx.leave()
    for n, char in enumerate(p["texto"]):
        delay = p["subida"] * .6 * n / max(1, len(p["texto"]) - 1)
        q = ctx.ramp(delay, p["subida"] * .4 + .05) if ctx.t >= delay else 0
        if q > 0 and gone < 1:
            draw.text((x, h * p["y"] + (1 - q + gone) * size * 1.1), char, font=face, fill=p["texto_cor"], anchor="lm")
        x += face.getlength(char)
    return in_front(result, original, ctx)


@effect("orbita-de-letras", "Órbita de letras", "profundidade", "Letras giram num anel que passa na frente e atrás do sujeito.",
        {"texto": Param("text", "EM VOLTA DA IDEIA · ", "Texto do anel"), "y": Y(.5), "raio": Param("number", .36, "Raio horizontal em fração da largura", .1, .6), "voltas": Param("number", .5, "Voltas durante o efeito", -4, 4)},
        ["Apresentar conceito", "Assinatura visual"], ["Exige máscara do sujeito.", "Leitura parcial: repita a mensagem na fala."], needs_matte=True, inspired_by="Órbita, de Fernando DS")
def orbit(image, ctx, p):
    w, h = image.size
    original = image
    items = []
    for n, char in enumerate(p["texto"]):
        angle = 2 * math.pi * (n / len(p["texto"]) - ctx.progress * p["voltas"]) + math.pi / 2
        items.append((math.sin(angle), -math.cos(angle), char))
    alpha = ctx.ramp(0, .3) * (1 - ctx.leave())
    for front in (False, True):
        for depth, side, char in sorted(items):
            if (depth >= 0) != front or not char.strip():
                continue
            layer = text_layer(char, w * (.075 + .03 * depth), p["texto_cor"], w, "serifa", p["fonte"])
            layer = layer.resize((max(1, round(layer.width * max(.25, abs(depth)))), layer.height))
            image = stamp(image, layer, (w * (.5 + p["raio"] * side), h * p["y"] + w * .08 * depth), alpha * (1 if front else .7))
        if not front:
            image = in_front(image, original, ctx)
    return image
