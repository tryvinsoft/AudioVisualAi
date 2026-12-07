"""Câmera, profundidade, máscaras, tratamentos de imagem e transições."""
import math
import random
from .base import *


# Câmera --------------------------------------------------------------------

@effect("aproximacao", "Aproximação de câmera", "camera", "Zoom lento ou rápido para um ponto do quadro.",
        {"de": Param("number", 1.0, "Escala inicial", 1, 4), "para": Param("number", 1.18, "Escala final", 1, 4), "x": Param("number", .5, "Centro horizontal"), "y": Y(.4),
         "duracao_movimento": Param("number", 0, "Segundos do movimento; 0 usa o evento inteiro", 0, 60)},
        ["Ênfase na fala", "Variar plano fixo"], ["Recorte digital: perde nitidez acima da resolução da fonte."])
def push(image, ctx, p):
    q = ctx.ramp(0, p["duracao_movimento"]) if p["duracao_movimento"] else ctx.progress
    return zoom(image, lerp(p["de"], p["para"], q), (p["x"], p["y"]))


@effect("tremor", "Tremor de impacto", "camera", "Deslocamento curto que decai, para marcar um impacto.",
        {"forca": Param("number", .02, "Amplitude em fração da largura", 0, .1)}, ["Impacto com som", "Virada brusca"], ["Use em menos de meio segundo; pode incomodar pessoas sensíveis a movimento."], duration=.6)
def shake(image, ctx, p):
    decay = (1 - ctx.progress) ** 2
    x = math.sin(ctx.t * 71) * p["forca"] * decay
    y = math.cos(ctx.t * 89) * p["forca"] * decay
    scale = 1 + 2.2 * p["forca"]
    return zoom(image, scale, (.5 + x / scale, .5 + y / scale))


@effect("vertigem", "Vertigem", "camera", "O fundo se aproxima enquanto o sujeito mantém o tamanho.",
        {"escala": Param("number", 1.4, "Escala final do fundo", 1, 3)}, ["Percepção súbita", "Tensão"], ["Exige máscara e imagem do fundo sem o sujeito, com a mesma câmera."],
        needs_matte=True, needs_plate=True, inspired_by="Vertigem, de Fernando DS")
def vertigo(image, ctx, p):
    q = ctx.progress
    return in_front(zoom(ctx.plate, lerp(1, p["escala"], q * q * (3 - 2 * q)), (.5, .42)), image, ctx)


# Profundidade e máscaras -----------------------------------------------------

@effect("troca-de-foco", "Troca de foco", "profundidade", "O foco sai do sujeito e vai para o fundo, ou o contrário.",
        {"para": Param("choice", "fundo", "Plano que termina nítido", choices=("fundo", "sujeito")), "desfoque": Param("number", .02, "Raio em fração da largura", 0, .1), "duracao_troca": Param("number", .5, "Segundos", .05, 10)},
        ["Revelar contexto", "Isolar quem fala"], ["Exige máscara.", "Sem imagem do fundo limpo, pode haver halo na borda do sujeito."], needs_matte=True, inspired_by="Foco, de Fernando DS")
def rack_focus(image, ctx, p):
    q = ctx.ramp(0, p["duracao_troca"])
    if p["para"] == "sujeito":
        q = 1 - q
    radius = image.width * p["desfoque"]
    back = (ctx.plate or image).filter(ImageFilter.GaussianBlur(radius * (1 - q)))
    if q <= .01:
        return Image.composite(image, back, ctx.matte)
    blur = ImageFilter.GaussianBlur(radius * q)
    return Image.composite(image.filter(blur), back, ctx.matte.filter(blur))


@effect("clones", "Clones em fileira", "profundidade", "Cópias do sujeito abrem do centro para fora, menores e mais escuras.",
        {"copias": Param("integer", 3, "Cópias de cada lado", 1, 6), "passo": Param("number", .19, "Deslocamento por cópia", .02, .5)}, ["Repetição", "Equipe de um só"], ["Exige máscara."], needs_matte=True, inspired_by="Clones, de Fernando DS")
def clones(image, ctx, p):
    w, h = image.size
    subject = image.convert("RGBA")
    subject.putalpha(ctx.matte)
    original = image
    for k in range(p["copias"], 0, -1):
        start = .08 * (k - 1)
        q = (ctx.ramp(start, .3) if ctx.t >= start else 0) * (1 - ctx.leave())
        if q <= 0:
            continue
        shade = Image.blend(subject.convert("RGB"), Image.new("RGB", image.size), min(.8, .16 * k)).convert("RGBA")
        shade.putalpha(ctx.matte)
        scale = .86 ** k
        for side in (-1, 1):
            image = stamp(image, shade, (w * (.5 + side * p["passo"] * k * q), h * (1 - scale / 2)), q, scale)
    return in_front(image, original, ctx)


@effect("adesivo-congelado", "Adesivo congelado", "mascaras", "O vídeo congela num gesto, o fundo fica cinza e o sujeito vira um adesivo com nome.",
        {"nome": Param("text", "Seu nome", "Nome na etiqueta"), "apoio": Param("text", "o que você faz", "Linha de apoio"), "y": Y(.72)}, ["Apresentação", "Pausa cômica"],
        ["Exige máscara.", "O áudio continua: congele em trecho sem fala sincronizada."], needs_matte=True, inspired_by="Adesivo congelado, de Fernando DS")
def sticker(image, ctx, p):
    w, h = image.size
    still = ctx.images.setdefault("_still", (image, ctx.matte))
    frozen, matte = still
    back = Image.blend(frozen.convert("L").convert("RGB").filter(ImageFilter.GaussianBlur(w * .012)), Image.new("RGB", image.size, "#8d9096"), .35)
    # Dilatação em baixa resolução: contorno grosso sem custo quadrático.
    small = matte.resize((max(1, w // 4), max(1, h // 4))).filter(ImageFilter.MaxFilter(max(3, round(w * .008 / 2) * 2 + 1)))
    outline = small.resize((w, h), Image.Resampling.BICUBIC).point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(1))
    layer = Image.new("RGBA", image.size, "#ffffff")
    layer.putalpha(outline)
    layer.paste(frozen, (0, 0), matte)
    q = ctx.ramp(0, .25) * (1 - ctx.leave(.2))
    result = stamp(Image.blend(image, back, q), layer, (w / 2, h / 2), 1, 1 + .05 * q, -2.5 * q) if q > 0 else image
    if p["nome"]:
        label = text_layer(p["nome"], w * .07, readable(p["destaque"]), w * .6, "destaque", p["fonte"], shadow=False, max_lines=1)
        tag, _ = panel((label.width + w * .03, label.height), p["destaque"], w * .02)
        tag.alpha_composite(label, ((tag.width - label.width) // 2, (tag.height - label.height) // 2))
        result = animate(result, tag, (w / 2, h * p["y"]), ctx, "salto", .15, .25, .2, 2)
        if p["apoio"]:
            result = animate(result, text_layer(p["apoio"], w * .042, "#ffffff", w * .7, "corpo", p["fonte"], max_lines=1), (w / 2, h * p["y"] + w * .1), ctx, "surgir", .25, .2, .2)
    flash = max(0, 1 - ctx.t / .12)
    return Image.blend(result, Image.new("RGB", image.size, "#ffffff"), flash * .9) if flash else result


@effect("antes-depois", "Régua de antes e depois", "mascaras", "Uma linha atravessa o quadro e revela a versão tratada.",
        {"saturacao": Param("number", 1.45, "Saturação do depois", 0, 3), "contraste": Param("number", 1.15, "Contraste do depois", 0, 3), "base_cinza": Param("bool", False, "Mostrar o antes em preto e branco"),
         "travessia": Param("number", 1.1, "Segundos da linha", .1, 10), "rotulos": Param("bool", True, "Mostrar antes e depois")},
        ["Correção de cor", "Comparar versões"], ["Com base cinza, identifique que o antes foi alterado: não é a gravação original."], inspired_by="Antes e depois da cor, de Fernando DS")
def before_after(image, ctx, p):
    from PIL import ImageEnhance
    w, h = image.size
    after = ImageEnhance.Contrast(ImageEnhance.Color(image).enhance(p["saturacao"])).enhance(p["contraste"])
    before = image.convert("L").convert("RGB") if p["base_cinza"] else image.copy()
    q = clamp(ctx.t / p["travessia"])
    x = round(w * q * q * (3 - 2 * q))
    if x:
        before.paste(after.crop((0, 0, x, h)), (0, 0))
    d = ImageDraw.Draw(before)
    if 0 < x < w:
        d.rectangle((x - w * .003, 0, x + w * .003, h), fill="#ffffff")
        d.ellipse((x - w * .035, h * .55 - w * .035, x + w * .035, h * .55 + w * .035), fill="#ffffff")
    if p["rotulos"]:
        for label, left, visible in (("depois", .05, x > w * .25), ("antes", .78, x < w * .75)):
            if visible:
                d.rounded_rectangle((w * left, h * .05, w * (left + .17), h * .05 + w * .06), w * .012, fill="#101216")
                d.text((w * (left + .085), h * .05 + w * .03), label, font=font(w * .034), fill="#ffffff", anchor="mm")
    return before


# Tratamentos -----------------------------------------------------------------

def _tint(gray, ink, paper):
    a, b = rgb(ink), rgb(paper)
    return Image.merge("RGB", [gray.point([round(a[c] + (b[c] - a[c]) * v / 255) for v in range(256)]) for c in range(3)])


@effect("gravura", "Gravura em linhas", "tratamento", "A imagem vira linhas horizontais que engrossam nas sombras, como em papel impresso.",
        {"passo": Param("number", .0075, "Distância entre linhas em fração da largura; mínimo de 6 px", .003, .05), "papel": Param("color", "#efe9da", "Cor do papel"), "tinta": Param("color", "#1c1a17", "Cor da tinta")},
        ["Documentário", "Retrato de jornal"], ["Linhas finas demais somem na compressão; confira em tela pequena."], inspired_by="Cédula e Manchete, de Fernando DS")
def engraving(image, ctx, p):
    w, h = image.size
    step = max(6, round(w * p["passo"]))
    column = Image.new("L", (1, h))
    column.putdata([round(255 * abs((y % step) / (step - 1) * 2 - 1)) for y in range(h)])
    gray = image.convert("L").filter(ImageFilter.GaussianBlur(step * .3))
    # Cada pixel fica claro quando a luz supera o limiar daquela altura da linha.
    diff = ImageChops.subtract(gray, column.resize((w, h)), 1, 128)
    return _tint(diff.point(lambda v: round(255 * clamp((v - 128) / 60 + .5))), p["tinta"], p["papel"])


@effect("gibi", "Quadro de gibi", "tratamento", "Sombras chapadas, contorno e raios atrás da cabeça, com uma onomatopeia.",
        {"texto": Param("text", "POW!", "Onomatopeia; vazio para omitir"), "papel": Param("color", "#f3ecd8", "Cor do papel"), "limiar": Param("integer", 96, "Corte entre luz e sombra", 20, 235), "y": Y(.74)},
        ["Exagero cômico", "Pausa de impacto"], ["Sem máscara, trata o quadro inteiro e não desenha os raios."], inspired_by="Gibi, de Fernando DS", uses_matte=True)
def comic(image, ctx, p):
    w, h = image.size
    gray = image.convert("L").filter(ImageFilter.MedianFilter(5))
    flat = gray.point(lambda v: 0 if v < p["limiar"] else 255)
    edges = gray.filter(ImageFilter.FIND_EDGES).point(lambda v: 0 if v > 26 else 255)
    result = _tint(ImageChops.darker(flat, edges).filter(ImageFilter.GaussianBlur(.6)), "#12100d", p["papel"])
    if ctx.matte:
        back = Image.new("RGB", image.size, p["papel"])
        d = ImageDraw.Draw(back)
        rng = random.Random(ctx.index // 2)
        for n in range(40):
            a = (n + rng.uniform(-.2, .2)) / 40 * 2 * math.pi
            d.polygon([(w / 2 + math.cos(a) * w * .38, h * .35 + math.sin(a) * w * .38)] + [(w / 2 + math.cos(a + s) * h * 1.2, h * .35 + math.sin(a + s) * h * 1.2) for s in (-.035, .035)], fill="#12100d")
        result = Image.composite(result, back, ctx.matte)
    if p["texto"]:
        size = w * .24
        size = min(size, size * w * .85 / font(size, "destaque").getlength(p["texto"]))
        layer = Image.new("RGBA", (round(w * .98), round(size * 1.8)))
        ImageDraw.Draw(layer).text((layer.width / 2, layer.height / 2), p["texto"], font=font(size, "destaque", p["fonte"]), fill="#12100d", anchor="mm", stroke_width=round(size * .07), stroke_fill=p["papel"])
        result = stamp(result, layer, (w / 2, h * p["y"]), 1, lerp(2.2, 1, ctx.ramp(0, .18)), 6)
    return result


@effect("retrato-de-codigo", "Retrato em código", "tratamento", "A imagem é redesenhada com caracteres, mais claros onde há luz.",
        {"texto": Param("text", "def editar(video): cortar(); sonorizar(); revisar() ", "Texto usado como textura"), "colunas": Param("integer", 70, "Caracteres por linha", 20, 160)},
        ["Assunto de programação", "Automação"], ["Rosto só é reconhecível com contraste e pelo menos 60 colunas."], inspired_by="Matrix, de Fernando DS", uses_matte=True)
def code_portrait(image, ctx, p):
    w, h = image.size
    source = p["texto"] or "01"
    cols = p["colunas"]
    cell = w / cols
    rows = math.ceil(h / (cell * 1.6))
    small = image.resize((cols, rows), Image.Resampling.BOX)
    inside = ctx.matte.resize((cols, rows), Image.Resampling.BOX) if ctx.matte else None
    result = Image.new("RGB", image.size, "#07090b")
    d = ImageDraw.Draw(result)
    face = font(cell * 1.45, "mono")
    for row in range(rows):
        for col in range(cols):
            r, g, b = small.getpixel((col, row))
            light = (r * 299 + g * 587 + b * 114) / 255000
            gain = 1.35 if inside is None or inside.getpixel((col, row)) > 127 else .25
            char = "." if light < .12 else ":" if light < .22 else source[(row * 31 + col + ctx.index // 3) % len(source)]
            d.text(((col + .5) * cell, (row + .5) * cell * 1.6), char, font=face, fill=tuple(min(255, round(v * gain + 14)) for v in (r, g, b)), anchor="mm")
    alpha = ctx.ramp(0, .12) * (1 - ctx.leave(.12))
    return Image.blend(image, result, clamp(alpha))


@effect("lamina", "Corte de lâmina", "tratamento", "Um risco diagonal divide o quadro e a parte de cima escorrega.",
        {"y": Y(.45), "inclinacao": Param("number", -.18, "Inclinação do risco", -1, 1), "deslize": Param("number", .06, "Deslocamento em fração da largura", 0, .4)}, ["Interrupção", "Palavra corte"], ["Curto, com som de corte no mesmo frame."], inspired_by="Lâminas, de Fernando DS", duration=1.2)
def blade(image, ctx, p):
    w, h = image.size
    a, b = h * p["y"] - w * p["inclinacao"] / 2, h * p["y"] + w * p["inclinacao"] / 2
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon([(0, 0), (w, 0), (w, b), (0, a)], fill=255)
    q = (ctx.ramp(.12, .16) if ctx.t >= .12 else 0) * (1 - ctx.leave(.16))
    dx = round(w * p["deslize"] * q)
    dy = round(dx * p["inclinacao"])
    moved = image.transform(image.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.Resampling.BICUBIC)
    # A faixa descoberta na borda mantém o plano original, sem vão preto.
    moved_mask = Image.new("L", image.size, 255).transform(image.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy))
    result = Image.composite(moved, image, ImageChops.darker(mask, moved_mask))
    reach = clamp((ctx.t + 1 / ctx.fps) / .12)
    ImageDraw.Draw(result).line((0, a, w * reach, lerp(a, b, reach)), fill="#0b0d10", width=max(2, round(w * .007 * (1 - ctx.leave(.16)))))
    return result


@effect("desintegrar", "Desintegração", "tratamento", "O sujeito vira partículas com as próprias cores e some, deixando o fundo.",
        {"grao": Param("number", .008, "Tamanho da partícula em fração da largura", .003, .03), "vento": Param("number", .5, "Distância percorrida", 0, 2)}, ["Remover um elemento", "Fim de ideia"],
        ["Exige máscara e imagem do fundo sem o sujeito.", "Depois do evento, a próxima cena precisa manter o sujeito ausente."], needs_matte=True, needs_plate=True, inspired_by="Thanos, de Fernando DS")
def dust(image, ctx, p):
    w, h = image.size
    cell = max(2, round(w * p["grao"]))
    cols, rows = math.ceil(w / cell), math.ceil(h / cell)
    still, matte = ctx.images.setdefault("_still", (image, ctx.matte))
    if "_order" not in ctx.images:
        rng = random.Random(11)
        rough = Image.frombytes("L", (12, 20), rng.randbytes(240)).resize((cols, rows), Image.Resampling.BICUBIC)
        ctx.images["_order"] = ([(col / cols * .45 + (1 - row / rows) * .15 + rough.getpixel((col, row)) / 255 * .4) for row in range(rows) for col in range(cols)],
                                [rng.random() for _ in range(rows * cols)], still.resize((cols, rows), Image.Resampling.BOX), matte.resize((cols, rows), Image.Resampling.BOX))
    order, noise, colors, inside = ctx.images["_order"]
    front = ctx.progress * 1.5
    keep = Image.new("L", (cols, rows))
    keep.putdata([255 if v > front else 0 for v in order])
    body = ImageChops.darker(ctx.matte, keep.resize((w, h), Image.Resampling.BICUBIC).point(lambda v: 255 if v > 127 else 0))
    result = Image.composite(image, ctx.plate, body)
    d = ImageDraw.Draw(result, "RGBA")
    for n, value in enumerate(order):
        age = (front - value) / .5
        col, row = n % cols, n // cols
        if 0 < age < 1 and inside.getpixel((col, row)) > 127:
            x = (col + age * age * p["vento"] * cols * (.4 + .6 * noise[n])) * cell
            y = (row - age * p["vento"] * cols * .35 * noise[n]) * cell
            size = cell * (1 - .6 * age) * .8
            d.rectangle((x, y, x + size, y + size), fill=colors.getpixel((col, row)) + (round(255 * (1 - age)),))
    return result


# Transições: o evento começa no frame do corte e usa o último frame anterior. ----

def _previous(image, ctx):
    return ctx.hold or image


@effect("transicao-clarao", "Clarão", "transicoes", "Clarão curto que esconde o corte e decai.", {"cor": Param("color", "#ffffff", "Cor do clarão"), "forca": Param("number", .9, "Opacidade inicial")},
        ["Foto", "Mudança de energia"], ["Evite repetir em sequência: flashes podem afetar pessoas fotossensíveis."], duration=.35)
def flash(image, ctx, p):
    return Image.blend(image, Image.new("RGB", image.size, p["cor"]), p["forca"] * (1 - ctx.progress) ** 2)


@effect("transicao-empurrar", "Empurrar", "transicoes", "O plano novo empurra o anterior para fora.", {"direcao": Param("choice", "esquerda", "Para onde o plano antigo sai", choices=("esquerda", "direita", "cima", "baixo"))},
        ["Próximo passo", "Comparação lado a lado"], ["Plano anterior fica congelado durante o movimento."], duration=.4)
def slide(image, ctx, p):
    w, h = image.size
    q = cubic_bezier((ctx.index + 1) / ctx.frames, .7, 0, .2, 1)
    dx, dy = {"esquerda": (-1, 0), "direita": (1, 0), "cima": (0, -1), "baixo": (0, 1)}[p["direcao"]]
    result = Image.new("RGB", image.size)
    x, y = round(dx * q * w), round(dy * q * h)
    result.paste(_previous(image, ctx), (x, y))
    result.paste(image, (x - dx * w, y - dy * h))
    return result


@effect("transicao-chicote", "Chicote", "transicoes", "Arrasto horizontal borrado que liga dois planos.", {"forca": Param("number", .25, "Comprimento do borrão", .02, .6)},
        ["Troca rápida de assunto"], ["Precisa de whoosh no mesmo instante para parecer intencional."], duration=.35)
def whip(image, ctx, p):
    w, h = image.size
    q = (ctx.index + 1) / ctx.frames
    source = _previous(image, ctx) if q < .4 else image
    energy = 1 - abs(q - .4) / (.4 if q < .4 else .6)
    narrow = max(2, round(w * (1 - energy) ** 2 + 2 / max(p["forca"], .01)))
    blurred = source.resize((min(w, narrow), h), Image.Resampling.BOX).resize((w, h), Image.Resampling.BICUBIC)
    return blurred if energy > .02 else image


@effect("transicao-painel", "Painel de cor", "transicoes", "Faixas na cor da identidade cobrem o corte e saem.", {"faixas": Param("integer", 3, "Quantidade de faixas", 1, 8)},
        ["Abertura de capítulo", "Apresentação institucional"], ["Começa coberto no frame do corte."], duration=.5)
def bands(image, ctx, p):
    w, h = image.size
    result = image.copy()
    d = ImageDraw.Draw(result)
    for n in range(p["faixas"]):
        q = cubic_bezier(clamp((ctx.progress - .25 * n / p["faixas"]) / .75), .7, 0, .2, 1)
        if q < 1:
            d.rectangle((w * q, h * n / p["faixas"], w, h * (n + 1) / p["faixas"]), fill=p["destaque"] if n % 2 == 0 else p["fundo"])
    return result


@effect("transicao-iris", "Íris", "transicoes", "Um círculo abre a partir do objeto de interesse e revela o plano novo.", {"x": Param("number", .5, "Centro horizontal"), "y": Y(.45)},
        ["Revelar a partir de um objeto"], ["O centro é manual; alinhe com o objeto."], duration=.5)
def iris(image, ctx, p):
    w, h = image.size
    q = cubic_bezier((ctx.index + 1) / ctx.frames, .5, 0, .3, 1)
    r = math.hypot(w, h) * q
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).ellipse((w * p["x"] - r, h * p["y"] - r, w * p["x"] + r, h * p["y"] + r), fill=255)
    return Image.composite(image, _previous(image, ctx), mask)


@effect("transicao-atravessar", "Atravessar", "transicoes", "A câmera avança pelo plano antigo e chega ao novo.", {"escala": Param("number", 2.2, "Ampliação do plano antigo", 1.05, 6)},
        ["Aprofundar um assunto", "Entrar numa tela"], ["Ampliação grande mostra pixels; mantenha abaixo de meio segundo."], duration=.45)
def through(image, ctx, p):
    q = (ctx.index + 1) / ctx.frames
    old = zoom(_previous(image, ctx), lerp(1, p["escala"], q * q))
    new = zoom(image, lerp(1.25, 1, cubic_bezier(q, .2, .7, .2, 1)))
    return Image.blend(old, new, clamp((q - .25) / .5))


@effect("transicao-papel-rasgado", "Papel rasgado", "transicoes", "O plano anterior rasga ao meio numa linha irregular e cai para os lados.", {"semente": Param("integer", 3, "Formato do rasgo", 0, 9999)},
        ["Quebrar uma crença", "Sair de jornal ou documento"], ["Plano anterior fica congelado."], inspired_by="Papel rasgado, de Fernando DS", duration=.6)
def torn(image, ctx, p):
    w, h = image.size
    rng = random.Random(p["semente"])
    points, y = [], 0
    while y < h:
        points.append((w * (.5 + rng.uniform(-.055, .055)), y))
        y += h * rng.uniform(.02, .05)
    points.append((w * .5, h))
    q = cubic_bezier((ctx.index + 1) / ctx.frames, .45, 0, .8, .6)
    old = _previous(image, ctx).convert("RGBA")
    for side in (-1, 1):
        edge = w * .012
        paper, mask = Image.new("L", image.size), Image.new("L", image.size)
        border = 0 if side < 0 else w
        ImageDraw.Draw(paper).polygon([(border, 0)] + [(x - side * edge, y) for x, y in points] + [(border, h)], fill=255)
        ImageDraw.Draw(mask).polygon([(border, 0)] + points + [(border, h)], fill=255)
        half = Image.new("RGBA", image.size, "#f5f1e6")
        half.putalpha(paper)
        half.paste(old, (0, 0), mask)
        image = stamp(image, half, (w * (.5 + side * .75 * q), h * (.5 + .14 * q)), 1, 1, -side * 9 * q)
    return image
