"""Cards, interfaces, contadores, gráficos e sobreposições. Dados sempre vêm das opções."""
import math
import random
from .base import *

TEXT = lambda default, doc="Texto exibido": Param("text", default, doc)


@effect("cartao-informativo", "Cartão informativo", "cards", "Cartão com título, apoio e filete de destaque.",
        {"titulo": TEXT("Ideia central"), "apoio": TEXT("Uma frase curta que completa a fala."), "y": Y(.72), "entrada": ENTRANCE},
        ["Definição", "Dado com fonte no apoio"], ["Título de até duas linhas; apoio de até três."])
def card(image, ctx, p):
    w = image.width
    head = text_layer(p["titulo"], w * .06, p["texto_cor"], w * .7, "destaque", p["fonte"], "left", False, max_lines=2)
    body = text_layer(p["apoio"], w * .042, p["texto_cor"], w * .7, "leve", p["fonte"], "left", False, max_lines=3) if p["apoio"] else None
    height = head.height + (body.height if body else 0) + w * .05
    layer, m = panel((w * .84, height), p["fundo"], w * .035)
    ImageDraw.Draw(layer).rounded_rectangle((m + w * .03, m + w * .04, m + w * .042, m + height - w * .04), w * .006, fill=p["destaque"])
    layer.alpha_composite(head, (round(m + w * .05), round(m + w * .025)))
    if body:
        layer.alpha_composite(faded(body, .85), (round(m + w * .055), round(m + w * .02 + head.height)))
    return animate(image, layer, (w / 2, image.height * p["y"]), ctx, p["entrada"])


@effect("cartoes-comparacao", "Cartões de comparação", "cards", "Dois cartões de vidro, um de cada lado; o segundo conta do valor anterior ao novo e mostra a variação.",
        {"rotulo_a": TEXT("antes"), "rotulo_b": TEXT("depois"), "valor_a": Param("number", 120, "Valor inicial real", -1e12, 1e12), "valor_b": Param("number", 480, "Valor final real", -1e12, 1e12),
         "unidade": TEXT("", "Sufixo, como %"), "y": Y(.42), "contagem": Param("number", .8, "Segundos da contagem", .05, 10)},
        ["Resultado medido", "Antes e depois de um processo"], ["Os valores precisam de fonte; nada é estimado.", "Sem máscara, os cartões ficam na frente do sujeito."],
        inspired_by="Cartões no ombro, de Fernando DS", uses_matte=True)
def comparison(image, ctx, p):
    w, h = image.size
    original = image
    alpha = ctx.ramp(0, .4) * (1 - ctx.leave())
    value = lerp(p["valor_a"], p["valor_b"], ctx.ramp(.35, p["contagem"]) if ctx.t >= .35 else 0)
    decimals = 0 if all(float(v).is_integer() for v in (p["valor_a"], p["valor_b"])) else 1
    composed = image
    for x, label, number in ((.17, p["rotulo_a"], p["valor_a"]), (.83, p["rotulo_b"], value)):
        cx, cy = w * x, h * p["y"] + w * .15 * (1 - ctx.ramp(0, .4))
        composed = glass(composed, (cx - w * .15, cy - w * .14, cx + w * .15, cy + w * .14), w * .03, p["fundo"], .55)
        composed = stamp(composed, text_layer(label, w * .036, p["texto_cor"], w * .26, "leve", p["fonte"], max_lines=1), (cx, cy - w * .08))
        composed = stamp(composed, text_layer(format_number(number, decimals) + p["unidade"], w * .075, p["texto_cor"], w * .25, "destaque", p["fonte"], max_lines=1), (cx, cy))
    if p["valor_a"] and ctx.t > .35 + p["contagem"]:
        change = (p["valor_b"] - p["valor_a"]) / abs(p["valor_a"]) * 100
        pill, _ = panel((w * .2, w * .06), p["destaque"], w * .03)
        label = text_layer(f"{change:+.0f}%", w * .038, readable(p["destaque"]), w * .2, "corpo", p["fonte"], shadow=False)
        pill.alpha_composite(label, ((pill.width - label.width) // 2, (pill.height - label.height) // 2))
        composed = stamp(composed, pill, (w * .83, h * p["y"] + w * .085), ctx.ramp(.35 + p["contagem"], .2))
    image = Image.blend(image, composed, clamp(alpha))
    return in_front(image, original, ctx) if ctx.matte else image


@effect("etiquetas-empilhadas", "Etiquetas empilhadas", "cards", "Etiquetas entram voando com rastro, pousam tortas e empilham.",
        {"itens": Param("texts", ["roteiro", "corte", "som"], "Até oito nomes"), "x": Param("number", .5, "Centro da pilha"), "y": Y(.2), "intervalo": Param("number", .12, "Segundos entre pousos", .02, 2)},
        ["Acúmulo de tarefas", "Lista rápida"], ["Posição manual; confira se não cobre o rosto."], inspired_by="Cabeça empilhada, de Fernando DS")
def labels(image, ctx, p):
    if not 1 <= len(p["itens"]) <= 8:
        raise ValueError("etiquetas-empilhadas: de 1 a 8 itens")
    w, h = image.size
    rng = random.Random(7)
    for n, item in enumerate(p["itens"]):
        angle, side = rng.uniform(-6, 6), rng.choice((-1, 1))
        start = n * p["intervalo"]
        if ctx.t + 1e-9 < start:
            continue
        away = 1 - ctx.ramp(start, .28) + ctx.leave(.28)
        label = text_layer(item, w * .046, p["fundo"], w * .5, "corpo", p["fonte"], shadow=False, max_lines=1)
        layer, m = panel((label.width + w * .02, w * .075), p["texto_cor"], w * .014)
        layer.alpha_composite(label, ((layer.width - label.width) // 2, (layer.height - label.height) // 2))
        if away > .02:
            layer = layer.filter(ImageFilter.GaussianBlur(away * w * .013))
        image = stamp(image, layer, (w * p["x"] + side * away * w * .8, h * p["y"] - n * w * .068 - away * w * .3), 1, 1, angle + away * 50 * side)
    return image


@effect("colagem-de-imagens", "Colagem de imagens", "cards", "Prints e fotos reais entram um a um, levemente tortos e com sombra.",
        {"imagens": Param("images", [], "Assets de imagem autorizados"), "tempos": Param("numbers", [], "Segundo de entrada de cada imagem", 0, 600), "largura": Param("number", .62, "Largura em fração do quadro", .1, 1), "y": Y(.68)},
        ["Prova com print", "Referências visuais"], ["Remova dados pessoais de terceiros antes de usar.", "Até cinco imagens."], inspired_by="Colagem de prints, de Fernando DS")
def collage(image, ctx, p):
    if len(p["imagens"]) != len(p["tempos"]) or not 1 <= len(p["imagens"]) <= 5:
        raise ValueError("colagem-de-imagens: de 1 a 5 imagens, com um tempo para cada")
    w, h = image.size
    for n, (name, start) in enumerate(zip(p["imagens"], p["tempos"])):
        if ctx.t + 1e-9 < start:
            continue
        picture = ctx.images[name]
        size = (round(w * p["largura"]), max(2, round(w * p["largura"] * picture.height / picture.width)))
        layer, m = panel(size, "#ffffff", w * .02)
        layer.paste(picture.resize(size, Image.Resampling.LANCZOS), (m, m), rounded_mask(size, round(w * .02)))
        image = animate(image, layer, (w / 2 + (n % 2 * 2 - 1) * w * .02, h * p["y"] + (n - (len(p["imagens"]) - 1) / 2) * w * .16), ctx, "salto", start, .3, .25, (-1.5, 1.2, -.6, 1.8, -1)[n])
    return image


# Interface ---------------------------------------------------------------

def _folder(size, color, opening, paper="#ffffff"):
    """Pasta genérica em três planos: aba, folha e frente que se inclina."""
    layer = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(layer)
    dark = "#" + "".join(f"{round(v * .78):02x}" for v in rgb(color)[:3])
    d.rounded_rectangle((size * .08, size * .2, size * .48, size * .5), size * .05, fill=dark)
    d.rounded_rectangle((size * .08, size * .28, size * .92, size * .84), size * .05, fill=dark)
    lift = size * .2 * opening
    for n, shade in enumerate((.86, 1)):
        d.rounded_rectangle((size * (.17 + .03 * n), size * (.3 + .03 * n) - lift, size * (.83 - .03 * n), size * .78), size * .02,
                            fill=tuple(round(v * shade) for v in rgb(paper)[:3]))
    tilt = size * .07 * opening
    d.polygon([(size * .08 - tilt, size * .42 + tilt), (size * .92 + tilt, size * .42 + tilt), (size * .92, size * .86), (size * .08, size * .86)], fill=color)
    return layer


@effect("pasta-animada", "Pasta animada", "interface", "Uma pasta abre e mostra folhas com o nome citado na fala.",
        {"nome": TEXT("Projeto", "Nome da pasta"), "cor": Param("color", "#4a9fe8", "Cor da pasta"), "y": Y(.74), "tamanho": Param("number", .5, "Largura da pasta", .1, .9)},
        ["Organização de arquivos", "Entrega de material"], ["Representação genérica, não a interface de um sistema real."], inspired_by="Regra do objeto nomeado, de Fernando DS")
def folder(image, ctx, p):
    w = image.width
    size = round(w * p["tamanho"])
    layer = _folder(size, p["cor"], ctx.ramp(.3, .5) if ctx.t >= .3 else 0)
    label = text_layer(p["nome"], w * .055, p["texto_cor"], w * .8, "corpo", p["fonte"], max_lines=1)
    full = Image.new("RGBA", (max(size, label.width), size + label.height))
    full.alpha_composite(layer, ((full.width - size) // 2, 0))
    full.alpha_composite(label, ((full.width - label.width) // 2, round(size * .9)))
    return animate(image, full, (w / 2, image.height * p["y"]), ctx, "salto")


@effect("janela-de-app", "Janela de aplicativo", "interface", "Janela com barra de título e captura real da interface; aproxima uma região quando pedido.",
        {"titulo": TEXT("Aplicativo", "Nome do aplicativo"), "captura": Param("image", "", "Asset com captura autorizada da interface"), "foco_x": Param("number", .5, "Centro da aproximação"), "foco_y": Param("number", .5, "Centro da aproximação"),
         "aproximacao": Param("number", 1.0, "Zoom final dentro da janela", 1, 4), "y": Y(.72)},
        ["Aplicativo citado na fala", "Tutorial de software"], ["Sem captura, mostra um esqueleto identificado como ilustrativo.", "Não reproduz logotipos."])
def app_window(image, ctx, p):
    w = image.width
    width = round(w * .86)
    picture = ctx.images.get(p["captura"]) if p["captura"] else None
    height = round(min(width * (picture.height / picture.width if picture else .62), image.height * .6))
    bar = round(w * .07)
    layer, m = panel((width, height + bar), p["fundo"], w * .025)
    d = ImageDraw.Draw(layer)
    for n in range(3):
        d.ellipse((m + w * (.03 + .035 * n), m + bar * .35, m + w * (.03 + .035 * n) + bar * .3, m + bar * .65), fill=mix(p["texto_cor"], p["fundo"], .35))
    d.text((m + width / 2, m + bar / 2), p["titulo"], font=font(w * .036, "corpo", p["fonte"]), fill=p["texto_cor"], anchor="mm")
    if picture:
        content = zoom(picture.resize((width, height), Image.Resampling.LANCZOS), lerp(1, p["aproximacao"], ctx.ramp(.6, .7) if ctx.t > .6 else 0), (p["foco_x"], p["foco_y"]))
        layer.paste(content, (m, m + bar), rounded_mask((width, height), round(w * .012)))
    else:
        d.rectangle((m, m + bar, m + width * .26, m + bar + height - w * .03), fill=mix(p["texto_cor"], p["fundo"], .09))
        for n in range(5):
            q = ctx.ramp(.15 + n * .08, .3) if ctx.t > .15 + n * .08 else 0
            y = m + bar + height * (.1 + .15 * n)
            d.rounded_rectangle((m + width * .04, y, m + width * .2, y + w * .016), w * .008, fill=mix(p["texto_cor"], p["fundo"], .3 * q))
            d.rounded_rectangle((m + width * .31, y, m + width * (.31 + (.6 - .07 * (n % 3)) * max(.02, q)), y + w * .03), w * .01, fill=mix(p["destaque"] if n == 0 else p["texto_cor"], p["fundo"], (.9 if n == 0 else .25) * q))
        d.text((m + width * .97, m + bar + height - w * .03), "interface ilustrativa", font=font(w * .024, "leve"), fill=mix(p["texto_cor"], p["fundo"], .6), anchor="rm")
    return animate(image, layer, (w / 2, image.height * p["y"]), ctx, "deslizar-cima")


@effect("cursor-selecao", "Caixa de seleção com cursor", "interface", "Um cursor arrasta a alça e abre uma caixa de seleção com medidas.",
        {"rotulo": TEXT("edição", "Nome ao lado do cursor"), "x0": Param("number", .22, "Esquerda"), "y0": Param("number", .16, "Topo"), "x1": Param("number", .78, "Direita"), "y1": Param("number", .52, "Base"),
         "arraste": Param("number", .9, "Segundos do arraste", .1, 5)},
        ["Apontar uma região", "Mostrar edição em andamento"], ["A medida é a da caixa em pixels do vídeo."], inspired_by="Cursor, de Fernando DS")
def selection(image, ctx, p):
    w, h = image.size
    q = ctx.ramp(.1, p["arraste"]) if ctx.t > .1 else 0
    x0, y0 = w * p["x0"], h * p["y0"]
    x1, y1 = lerp(x0 + w * .12, w * p["x1"], q), lerp(y0 + w * .12, h * p["y1"], q)
    layer = Image.new("RGBA", image.size)
    d = ImageDraw.Draw(layer)
    line = max(1, round(w * .004))
    d.rectangle((x0, y0, x1, y1), outline="#ffffff", width=line)
    r = w * .011
    for x in (x0, (x0 + x1) / 2, x1):
        for y in (y0, (y0 + y1) / 2, y1):
            if (x, y) != ((x0 + x1) / 2, (y0 + y1) / 2):
                d.rectangle((x - r, y - r, x + r, y + r), fill="#ffffff", outline=p["destaque"], width=line)
    size = f"{round(x1 - x0)} × {round(y1 - y0)}"
    face = font(w * .03, "corpo")
    half = face.getlength(size) / 2 + w * .015
    d.rounded_rectangle(((x0 + x1) / 2 - half, y1 + w * .02, (x0 + x1) / 2 + half, y1 + w * .065), w * .01, fill=p["destaque"])
    d.text(((x0 + x1) / 2, y1 + w * .0425), size, font=face, fill=readable(p["destaque"]), anchor="mm")
    from ..motion.components import cursor
    cursor(layer, (x1, y1), w * .05, "#14181f")
    if p["rotulo"]:
        length = font(w * .032, "corpo").getlength(p["rotulo"])
        d.rounded_rectangle((x1 + w * .045, y1 + w * .035, x1 + w * .075 + length, y1 + w * .085), w * .012, fill=p["fundo"])
        d.text((x1 + w * .06, y1 + w * .06), p["rotulo"], font=font(w * .032, "corpo"), fill=p["texto_cor"], anchor="lm")
    return stamp(image, layer, (w / 2, h / 2), ctx.ramp(0, .15) * (1 - ctx.leave(.15)))


@effect("teclado", "Teclado digitando", "interface", "Teclado de celular sobe, acende cada tecla e digita a palavra.",
        {"texto": TEXT("editar", "Palavra digitada"), "por_letra": Param("number", .09, "Segundos por letra", .03, 1)},
        ["Pesquisa", "Palavra-chave do CTA"], ["Letras do teclado básico; acentos aparecem no campo e acendem a letra sem acento."], inspired_by="Teclado, de Fernando DS")
def keyboard(image, ctx, p):
    import unicodedata
    w = image.width
    width, height = round(w * .96), round(w * .66)
    layer, m = panel((width, height), "#d4d7de", w * .03)
    d = ImageDraw.Draw(layer)
    typed = max(0, math.floor((ctx.t - .35) / p["por_letra"]) + 1) if ctx.t >= .35 else 0
    current = unicodedata.normalize("NFD", p["texto"][typed - 1])[0].lower() if 0 < typed <= len(p["texto"]) else None
    d.rounded_rectangle((m + w * .03, m + w * .03, m + width - w * .03, m + w * .13), w * .02, fill="#ffffff")
    d.text((m + w * .06, m + w * .08), p["texto"][:typed] + ("|" if int(ctx.t * 4) % 2 == 0 else ""), font=font(w * .052, "corpo"), fill="#14181f", anchor="lm")
    for row, keys in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
        key = width * .092
        left = m + (width - key * len(keys)) / 2
        for n, char in enumerate(keys):
            x, y = left + n * key, m + w * (.165 + .118 * row)
            active = char == current
            d.rounded_rectangle((x + key * .06, y, x + key * .94, y + w * .1), w * .012, fill=p["destaque"] if active else "#ffffff")
            d.text((x + key / 2, y + w * .05), char, font=font(w * .046, "leve"), fill=readable(p["destaque"]) if active else "#14181f", anchor="mm")
    d.rounded_rectangle((m + width * .25, m + w * .525, m + width * .75, m + w * .615), w * .012, fill=p["destaque"] if current == " " else "#ffffff")
    return animate(image, layer, (w / 2, image.height - height / 2 - image.height * .06), ctx, "deslizar-cima", 0, .3)


@effect("barra-de-comentario", "Barra de comentário", "interface", "A palavra do CTA é digitada numa barra de comentário e a resposta chega.",
        {"palavra": TEXT("GUIA", "Palavra-chave"), "resposta": TEXT("Enviamos o material para você.", "Resposta; vazio para omitir"), "y": Y(.16)},
        ["CTA de comentário"], ["Só use se a resposta prometida existir de verdade.", "Interface genérica, sem marca de rede social."], inspired_by="Comentário, de Fernando DS")
def comment(image, ctx, p):
    w = image.width
    typed = p["palavra"][:max(0, math.ceil((ctx.t - .25) / .08))] if ctx.t > .25 else ""
    layer, m = panel((w * .88, w * .12), p["fundo"], w * .06)
    d = ImageDraw.Draw(layer)
    middle = layer.height / 2
    d.ellipse((m + w * .02, middle - w * .04, m + w * .1, middle + w * .04), fill=mix(p["texto_cor"], p["fundo"], .3))
    d.text((m + w * .13, middle), typed or "Adicione um comentário…", font=font(w * .046, "corpo", p["fonte"]), fill=p["texto_cor"] if typed else mix(p["texto_cor"], p["fundo"], .5), anchor="lm")
    done = .25 + .08 * len(p["palavra"])
    press = max(0, 1 - abs(ctx.t - done - .15) / .1)
    r = w * (.042 - .008 * press)
    x = m + w * .82
    d.ellipse((x - r, middle - r, x + r, middle + r), fill=p["destaque"])
    d.polygon([(x, middle - r * .5), (x - r * .45, middle + r * .1), (x + r * .45, middle + r * .1)], fill=readable(p["destaque"]))
    d.rectangle((x - r * .12, middle, x + r * .12, middle + r * .5), fill=readable(p["destaque"]))
    image = animate(image, layer, (w / 2, image.height * p["y"]), ctx, "deslizar-baixo")
    if p["resposta"] and ctx.t > done + .3:
        answer = text_layer(p["resposta"], w * .04, p["texto_cor"], w * .64, "leve", p["fonte"], "left", False, max_lines=2)
        box, m = panel((answer.width + w * .03, answer.height + w * .01), p["fundo"], w * .03)
        box.alpha_composite(answer, (round(m + w * .015), round(m + w * .005)))
        image = animate(image, box, (w * .54, image.height * p["y"] + w * .17), ctx, "salto", done + .3)
    return image


@effect("audio-mensagem", "Mensagem de áudio", "interface", "Pílula de áudio com onda que é preenchida enquanto toca.",
        {"niveis": Param("numbers", [.3, .6, .9, .5, .7, .4, .8, .6, .3, .5, .9, .7, .4, .6, .8, .3, .5, .7, .4, .6], "Níveis medidos do áudio, de 0 a 1"), "y": Y(.14)},
        ["Citar um áudio", "Depoimento autorizado"], ["Use níveis medidos; o padrão é só demonstrativo."], inspired_by="Áudio, de Fernando DS")
def audio_message(image, ctx, p):
    w = image.width
    layer, m = panel((w * .8, w * .14), p["texto_cor"], w * .07)
    d = ImageDraw.Draw(layer)
    middle = layer.height / 2
    d.ellipse((m + w * .02, middle - w * .05, m + w * .12, middle + w * .05), fill=p["fundo"])
    for x in (.055, .075):
        d.rectangle((m + w * x, middle - w * .02, m + w * (x + .01), middle + w * .02), fill=p["texto_cor"])
    levels = p["niveis"][:60]
    for n, level in enumerate(levels):
        x = m + w * (.15 + .5 * n / max(1, len(levels)))
        r = w * .004 + w * .045 * level
        d.rounded_rectangle((x, middle - r, x + max(1, w * .25 / max(1, len(levels))), middle + r), w * .003, fill=p["fundo"] if n / len(levels) <= ctx.progress else mix(p["fundo"], p["texto_cor"], .3))
    d.text((m + w * .77, middle), f"{int(ctx.t) // 60}:{int(ctx.t) % 60:02}", font=font(w * .036, "corpo"), fill=p["fundo"], anchor="rm")
    return animate(image, layer, (w / 2, image.height * p["y"]), ctx, "deslizar-baixo")


# Números e gráficos --------------------------------------------------------

@effect("contador", "Contador", "contadores", "Número conta até o valor falado, desacelera e assenta.",
        {"de": Param("number", 0, "Valor inicial", -1e12, 1e12), "ate": Param("number", 3600, "Valor final citado", -1e12, 1e12), "prefixo": TEXT("", "Como R$ "), "sufixo": TEXT("", "Como %"), "rotulo": TEXT("", "O que está sendo contado"),
         "casas": Param("integer", 0, "Casas decimais", 0, 4), "duracao_contagem": Param("number", .9, "Segundos até o valor", .05, 30), "y": Y(.16), "tamanho": SIZE(.19)},
        ["Valor citado na fala", "Resultado"], ["A curva é visual; não representa evolução real no tempo."])
def count(image, ctx, p):
    w = image.width
    value = lerp(p["de"], p["ate"], ctx.ramp(0, p["duracao_contagem"]))
    if ctx.t + 1 / ctx.fps >= p["duracao_contagem"]:
        value = p["ate"]
    # A largura é reservada pelo valor final, para o número não tremer.
    final = p["prefixo"] + format_number(max(abs(p["ate"]), abs(p["de"])), p["casas"]) + p["sufixo"]
    size = w * p["tamanho"]
    size = min(size, size * w * .86 / font(size, "destaque", p["fonte"]).getlength(final))
    layer = text_layer(p["prefixo"] + format_number(value, p["casas"]) + p["sufixo"], size, p["texto_cor"], w, "destaque", p["fonte"], max_lines=1)
    image = animate(image, layer, (w / 2, image.height * p["y"]), ctx, "surgir", duration=.2)
    if p["rotulo"]:
        image = animate(image, text_layer(p["rotulo"], w * .048, p["texto_cor"], w * .8, "corpo", p["fonte"], max_lines=2), (w / 2, image.height * p["y"] + size * .8), ctx, "deslizar-cima", .15)
    return image


def _series(p, low, high):
    if len(p["rotulos"]) != len(p["valores"]) or not low <= len(p["valores"]) <= high:
        raise ValueError(f"Gráfico: de {low} a {high} valores, com um rótulo para cada")
    if min(p["valores"]) < 0:
        raise ValueError("Gráfico: use valores não negativos; a base é sempre zero")


SERIES = {"titulo": TEXT("Horas por etapa", "Título com período ou unidade"), "rotulos": Param("texts", ["Roteiro", "Corte", "Som", "Revisão"], "Nome de cada valor"),
          "valores": Param("numbers", [3, 5, 2, 4], "Valores reais", 0, 1e12), "fonte_dados": TEXT("dados ilustrativos", "Origem dos números"), "y": Y(.7)}


def _chart(image, p, height):
    w = image.width
    top = image.height * p["y"] - w * height / 2
    image = glass(image, (w * .07, top, w * .93, top + w * height), w * .035, p["fundo"], .6)
    d = ImageDraw.Draw(image)
    d.text((w * .12, top + w * .06), p["titulo"], font=font(min(w * .044, w * .044 * w * .76 / max(1, font(w * .044).getlength(p["titulo"]))), "corpo", p["fonte"]), fill=p["texto_cor"], anchor="lm")
    d.text((w * .88, top + w * (height - .03)), p["fonte_dados"], font=font(w * .024, "leve"), fill=p["texto_cor"], anchor="rm")
    return image, top


@effect("grafico-barras", "Gráfico de barras em vidro", "graficos", "Barras sobem em sequência a partir do zero dentro de um painel fosco.", SERIES,
        ["Comparar categorias", "Métricas de um print"], ["De 2 a 8 barras; base sempre zero."], inspired_by="Gráfico de vidro, de Fernando DS", duration=2.5)
def bars(image, ctx, p):
    _series(p, 2, 8)
    w = image.width
    base = image
    image, top = _chart(image, p, .62)
    d = ImageDraw.Draw(image)
    slot = w * .76 / len(p["valores"])
    peak = max(p["valores"]) or 1
    for n, (label, value) in enumerate(zip(p["rotulos"], p["valores"])):
        q = ctx.ramp(.2 + .12 * n, .45) if ctx.t >= .2 + .12 * n else 0
        x, floor = w * .12 + slot * n, top + w * .49
        height = w * .33 * value / peak * q
        if height >= 1:
            d.rectangle((x + slot * .12, floor - height, x + slot * .88, floor), fill=p["destaque"] if value == peak else p["texto_cor"])
            d.text((x + slot / 2, floor - height - w * .022), format_number(value * q, 0 if float(value).is_integer() else 1), font=font(w * .032, "corpo"), fill=p["texto_cor"], anchor="mm")
        size = w * .031
        size = min(size, size * slot * .95 / max(1, font(size, "leve").getlength(label)))
        d.text((x + slot / 2, floor + w * .03), label, font=font(size, "leve"), fill=p["texto_cor"], anchor="mm")
    return Image.blend(base, image, clamp(ctx.ramp(0, .25) * (1 - ctx.leave())))


@effect("grafico-linha", "Gráfico de linha", "graficos", "A linha é traçada pela ordem dos dados e termina no valor final.", {**SERIES, "rotulos": Param("texts", ["S1", "S2", "S3", "S4"], "Nome de cada ponto")},
        ["Evolução no tempo"], ["De 2 a 24 pontos em intervalos iguais; base sempre zero."], duration=2.5)
def line_chart(image, ctx, p):
    _series(p, 2, 24)
    from ..motion.components import polyline_progress
    w = image.width
    base = image
    image, top = _chart(image, p, .62)
    d = ImageDraw.Draw(image)
    peak = max(p["valores"]) or 1
    points = [(w * (.14 + .72 * n / (len(p["valores"]) - 1)), top + w * (.48 - .33 * v / peak)) for n, v in enumerate(p["valores"])]
    d.line((w * .12, top + w * .48, w * .88, top + w * .48), fill=p["texto_cor"], width=max(1, round(w * .002)))
    q = ctx.ramp(.2, 1.0) if ctx.t >= .2 else 0
    polyline_progress(d, points, q, p["destaque"], max(2, round(w * .01)))
    for n in {0, len(points) - 1}:
        d.text((points[n][0], top + w * .51), p["rotulos"][n], font=font(w * .03, "leve"), fill=p["texto_cor"], anchor="mm")
    if q > .98:
        x, y = points[-1]
        d.ellipse((x - w * .014, y - w * .014, x + w * .014, y + w * .014), fill=p["destaque"])
        d.text((x, y - w * .04), format_number(p["valores"][-1], 0 if float(p["valores"][-1]).is_integer() else 1), font=font(w * .04, "destaque"), fill=p["texto_cor"], anchor="mm")
    return Image.blend(base, image, clamp(ctx.ramp(0, .25) * (1 - ctx.leave())))


@effect("ranking", "Ranking em faixas", "graficos", "Itens entram nas faixas S a D, do pior para o melhor.",
        {"itens": Param("texts", ["S:Roteiro", "A:Som", "B:Cor", "C:Filtro"], "Faixa e nome, como S:Roteiro"), "intervalo": Param("number", .25, "Segundos entre itens", .05, 3), "y": Y(.7)},
        ["Opinião comparativa", "Lista de ferramentas"], ["Ranking é opinião de quem fala; informe o critério.", "Texto no lugar de logotipos."], inspired_by="Ranking, de Fernando DS", duration=2.5)
def ranking(image, ctx, p):
    tiers = "SABCD"
    parsed = [v.split(":", 1) for v in p["itens"]]
    if not 1 <= len(parsed) <= 15 or any(len(v) != 2 or v[0] not in tiers for v in parsed):
        raise ValueError("ranking: até 15 itens no formato S:Nome, com faixas S, A, B, C ou D")
    w = image.width
    base = image
    top = image.height * p["y"] - w * .32
    image = glass(image, (w * .07, top, w * .93, top + w * .64), w * .03, p["fundo"], .7)
    d = ImageDraw.Draw(image)
    for n, (tier, color) in enumerate(zip(tiers, ("#e8635a", "#f0a04b", "#ecd04f", "#6fbf73", "#5b8def"))):
        y = top + w * (.03 + .118 * n)
        d.rounded_rectangle((w * .1, y, w * .2, y + w * .1), w * .015, fill=color)
        d.text((w * .15, y + w * .05), tier, font=font(w * .055, "destaque"), fill="#101216", anchor="mm")
    offsets = dict.fromkeys(tiers, w * .22)
    for n, (tier, name) in enumerate(sorted(parsed, key=lambda v: -tiers.index(v[0]))):
        start = .3 + n * p["intervalo"]
        face = font(w * .035, "corpo", p["fonte"])
        width = face.getlength(name) + w * .04
        x, y = offsets[tier], top + w * (.04 + .118 * tiers.index(tier))
        offsets[tier] += width + w * .015
        if ctx.t < start:
            continue
        x += (1 - ctx.ramp(start, .3)) * w * .6
        d.rounded_rectangle((x, y, x + width, y + w * .08), w * .015, fill=p["texto_cor"])
        d.text((x + width / 2, y + w * .04), name, font=face, fill=p["fundo"], anchor="mm")
    return Image.blend(base, image, clamp(ctx.ramp(0, .25) * (1 - ctx.leave())))


@effect("fluxograma", "Fluxograma animado", "graficos", "Cada etapa do processo surge na hora da fala e a seta liga à próxima.",
        {"etapas": Param("texts", ["gravar", "cortar", "revisar"], "De 2 a 6 etapas"), "tempos": Param("numbers", [0, .6, 1.2], "Segundo de cada etapa", 0, 600), "y": Y(.72), "cobrir": Param("bool", False, "Cobrir o vídeo com a cor de fundo")},
        ["Processo falado", "Resumo antes do CTA"], ["Fluxo linear; bifurcações exigem composição própria."], duration=2.5)
def flow(image, ctx, p):
    steps = p["etapas"]
    if not 2 <= len(steps) <= 6 or len(steps) != len(p["tempos"]):
        raise ValueError("fluxograma: de 2 a 6 etapas, com um tempo para cada")
    w, h = image.size
    if p["cobrir"]:
        image = Image.new("RGB", image.size, rgb(p["fundo"])[:3])
    gap = min(w * .23, h * .8 / len(steps))
    top = h * p["y"] - gap * (len(steps) - 1) / 2
    for n, (label, start) in enumerate(zip(steps, p["tempos"])):
        if ctx.t + 1e-9 < start:
            continue
        y = top + gap * n
        if n:
            q = ctx.ramp(start, .25) * (1 - ctx.leave())
            arrow = Image.new("RGBA", image.size)
            d = ImageDraw.Draw(arrow)
            a, b = y - gap + gap * .3, y - gap * .33
            end = lerp(a, b, q)
            d.line((w / 2, a, w / 2, end), fill=p["destaque"], width=max(2, round(w * .009)))
            d.polygon([(w / 2 - w * .02, end - w * .005), (w / 2 + w * .02, end - w * .005), (w / 2, end + w * .022)], fill=p["destaque"])
            image = stamp(image, arrow, (w / 2, h / 2), q)
        text = text_layer(f"{n + 1}. {label}", w * .055, p["fundo"], w * .62, "corpo", p["fonte"], shadow=False, max_lines=2)
        box, _ = panel((w * .7, gap * .56), p["texto_cor"], w * .025)
        if text.height > box.height:
            text = text.resize((round(text.width * box.height / text.height), box.height))
        box.alpha_composite(text, ((box.width - text.width) // 2, (box.height - text.height) // 2))
        image = animate(image, box, (w / 2, y), ctx, "salto", start, .3)
    return image


@effect("transformacao", "Transformação", "mascaras", "O estado inicial é varrido e vira o estado final, no mesmo lugar.",
        {"de": TEXT("bagunça", "Estado inicial"), "para": TEXT("sistema", "Estado final"), "momento": Param("number", .8, "Segundo da mudança", .05, 600), "y": Y(.74)},
        ["De X para Y", "Antes e depois conceitual"], ["Representa a ideia falada, não uma medição."])
def transformation(image, ctx, p):
    w = image.width
    def side(value, back, fore):
        layer, m = panel((w * .74, w * .26), back, w * .04)
        label = text_layer(value, w * .1, fore, w * .66, "destaque", p["fonte"], shadow=False, max_lines=2)
        if label.height > w * .24:
            label = label.resize((round(label.width * w * .24 / label.height), round(w * .24)))
        layer.alpha_composite(label, ((layer.width - label.width) // 2, (layer.height - label.height) // 2))
        return layer
    old, new = side(p["de"], p["fundo"], p["texto_cor"]), side(p["para"], p["destaque"], readable(p["destaque"]))
    q = ctx.ramp(p["momento"], .45) if ctx.t >= p["momento"] else 0
    edge = round(old.width * q)
    if edge:
        old.paste(new.crop((0, 0, edge, new.height)), (0, 0))
        if edge < old.width:
            ImageDraw.Draw(old).rectangle((edge - w * .006, 0, edge + w * .006, old.height), fill="#ffffff")
    return animate(image, old, (w / 2, image.height * p["y"]), ctx, "salto")


# Sobreposições -------------------------------------------------------------

@effect("barra-de-progresso", "Barra de progresso", "sobreposicoes", "Linha fina mostra quanto falta do trecho, com marcas por capítulo.",
        {"marcas": Param("numbers", [.33, .66], "Posições dos capítulos, de 0 a 1"), "y": Y(.02)}, ["Tutorial em passos", "Lista numerada"], ["Aplique ao vídeo inteiro para não mentir sobre a duração."])
def progress_bar(image, ctx, p):
    w, h = image.size
    image = image.copy()
    d = ImageDraw.Draw(image)
    y, r = h * p["y"], max(2, w * .006)
    d.rounded_rectangle((w * .05, y - r, w * .95, y + r), r, fill=p["fundo"])
    d.rounded_rectangle((w * .05, y - r, w * .05 + max(2 * r, w * .9 * ctx.progress), y + r), r, fill=p["destaque"])
    for mark in p["marcas"]:
        d.rectangle((w * (.05 + .9 * mark) - 1, y - r, w * (.05 + .9 * mark) + 1, y + r), fill=p["texto_cor"])
    return image


@effect("vinheta-e-grao", "Vinheta e grão", "sobreposicoes", "Escurece as bordas e adiciona grão determinístico.",
        {"vinheta": Param("number", .45, "Força da vinheta"), "grao": Param("number", .06, "Força do grão")}, ["Cinematográfico", "Documentário"], ["Grão forte aumenta o tamanho do arquivo e cria blocos na compressão."])
def vignette(image, ctx, p):
    w, h = image.size
    if p["vinheta"]:
        mask = Image.radial_gradient("L").resize((w, h)).point(lambda v: round(max(0, v - 90) / 165 * 255 * p["vinheta"]))
        image = Image.composite(Image.new("RGB", image.size), image, mask)
    if p["grao"]:
        rng = random.Random(ctx.index)
        noise = Image.frombytes("L", (w // 2 or 1, h // 2 or 1), rng.randbytes((w // 2 or 1) * (h // 2 or 1))).resize((w, h))
        image = Image.blend(image, ImageChops.overlay(image, Image.merge("RGB", [noise] * 3)), p["grao"])
    return image
