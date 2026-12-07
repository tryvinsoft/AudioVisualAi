"""Uma câmera parada com cara de várias: perspectiva, mão, seguimento, luz e cenário."""
from functools import lru_cache
import math
from PIL import ImageEnhance, ImageStat
from .base import *

ARTICLE = "Um take, vários ângulos, de Gabriel Adamuchi (https://app.kairogen.ai/blog/video-parado-vira-dinamico-varios-angulos); lá a imagem é refeita por IA, aqui é tratada localmente"


@lru_cache(maxsize=512)
def _perspective(width, height, yaw, pitch):
    """Coeficientes saída→entrada do quadro girado, já ampliado até não sobrar borda."""
    a, b = math.radians(yaw), math.radians(pitch)
    f = 1.6 * max(width, height)
    # Plano girado em torno do centro: lado para onde a câmera foi fica mais perto.
    m = (math.cos(a), 0, 0, math.sin(a) * math.sin(b), math.cos(b), 0, -math.sin(a) * math.cos(b) / f, math.sin(b) / f, 1)
    c = [m[4] * m[8] - m[5] * m[7], m[2] * m[7] - m[1] * m[8], m[1] * m[5] - m[2] * m[4],
         m[5] * m[6] - m[3] * m[8], m[0] * m[8] - m[2] * m[6], m[2] * m[3] - m[0] * m[5],
         m[3] * m[7] - m[4] * m[6], m[1] * m[6] - m[0] * m[7], m[0] * m[4] - m[1] * m[3]]
    cx, cy = width / 2, height / 2

    def inside(scale):
        for u, v in ((-cx, -cy), (cx, -cy), (-cx, cy), (cx, cy)):
            u, v = u / scale, v / scale
            d = c[6] * u + c[7] * v + c[8]
            if d <= 0 or abs((c[0] * u + c[1] * v + c[2]) / d) > cx or abs((c[3] * u + c[4] * v + c[5]) / d) > cy:
                return False
        return True
    low, high = 1.0, 4.0
    if inside(low):
        high = low
    for _ in range(24):
        middle = (low + high) / 2
        low, high = (low, middle) if inside(middle) else (middle, high)
    s = high
    # Origem no canto, como o Pillow espera.
    g, h = c[6] / s, c[7] / s
    i = c[8] - g * cx - h * cy
    rows = []
    for row, center in ((c[0:3], cx), (c[3:6], cy)):
        p, q = row[0] / s, row[1] / s
        rows += [p + center * g, q + center * h, row[2] - p * cx - q * cy + center * i]
    return tuple(v / i for v in rows + [g, h])


def tilt(image, yaw, pitch):
    if abs(yaw) < .01 and abs(pitch) < .01:
        return image
    return image.transform(image.size, Image.Transform.PERSPECTIVE, _perspective(*image.size, round(yaw, 3), round(pitch, 3)), Image.Resampling.BICUBIC)


@effect("angulo-virtual", "Ângulo virtual", "camera", "Gira a perspectiva do quadro para sugerir câmera de lado, de cima ou de baixo, parada ou em arco.",
        {"giro": Param("number", 9, "Graus; positivo leva a câmera para a direita do quadro", -15, 15), "inclinacao": Param("number", 0, "Graus; positivo põe a câmera acima", -15, 15),
         "giro_inicial": Param("number", -9, "Giro no início do arco", -15, 15), "arco": Param("bool", True, "Mover do giro inicial ao final; falso mantém parado")},
        ["Segundo ângulo de uma fala", "Arco lento numa frase importante"],
        ["O quadro gira como uma fotografia plana: não revela o lado do rosto nem o que estava escondido.", "Acima de 10 graus, rosto e linhas retas deformam.", "Recorta as bordas para não mostrar vazio."], inspired_by=ARTICLE)
def virtual_angle(image, ctx, p):
    q = ctx.progress * ctx.progress * (3 - 2 * ctx.progress) if p["arco"] else 1
    return tilt(image, lerp(p["giro_inicial"], p["giro"], q), p["inclinacao"])


@effect("camera-na-mao", "Câmera na mão", "camera", "Balanço lento e irregular que tira a rigidez do tripé.",
        {"forca": Param("number", .008, "Amplitude em fração do quadro", 0, .03), "ritmo": Param("number", 1, "Velocidade do balanço", .2, 3), "semente": Param("integer", 1, "Muda o desenho do movimento", 0, 999)},
        ["Conversa informal", "Dar vida a um plano fixo"], ["Não cria paralaxe.", "Não use sobre captura de tela ou texto que precisa ser lido."], duration=3.0)
def handheld(image, ctx, p):
    def drift(k):
        return sum(math.sin(ctx.t * p["ritmo"] * speed * (1 + .13 * k) + p["semente"] * 1.7 + k * 2.1) * weight for speed, weight in ((1.1, .55), (2.3, .3), (4.1, .15)))
    scale = 1 + 2.4 * p["forca"]
    return zoom(image, scale, (.5 + drift(0) * p["forca"], .5 + drift(1) * p["forca"]))


@effect("camera-segue", "Câmera que segue", "camera", "O recorte acompanha a pessoa ou o objeto, com atraso suave de operador.",
        {"pontos": Param("points", [[.3, .4], [.7, .45]], "Um ponto por frame, gerado por track-object; menos pontos são interpolados"), "escala": Param("number", 1.5, "Aproximação", 1.05, 4), "suavidade": Param("number", .5, "Segundos da média do movimento", 0, 3)},
        ["Pessoa que anda num plano aberto", "Mostrar o que a mão faz"], ["Recorte digital: perde nitidez acima da resolução da fonte.", "Depende do rastreamento; confira os frames perdidos."], inspired_by=ARTICLE)
def follow(image, ctx, p):
    points = p["pontos"]
    if not points:
        raise ValueError("camera-segue: informe pontos")

    def at(frame):
        frame = clamp(frame, 0, ctx.frames - 1)
        place = min(frame, len(points) - 1) if len(points) >= ctx.frames else frame / max(1, ctx.frames - 1) * (len(points) - 1)
        a, b = points[int(place)], points[min(len(points) - 1, int(place) + 1)]
        return lerp(a[0], b[0], place % 1), lerp(a[1], b[1], place % 1)
    reach = round(p["suavidade"] * ctx.fps / 2)
    near = [at(ctx.index + n) for n in range(-reach, reach + 1)]
    return zoom(image, p["escala"], tuple(sum(v[k] for v in near) / len(near) for k in (0, 1)))


# Ganho por canal, gama, saturação e foco de luz (cor, x, y, raio, força).
LIGHTS = {
    "original": ((1, 1, 1), 1, 1, None),
    "noite": ((.42, .56, .86), 1.25, .6, ("#8fb4ff", .12, .2, .75, .22)),
    "penumbra": ((.16, .19, .26), 1.3, .5, None),
    "lampada": ((.72, .5, .36), 1.15, .95, ("#ff9a3c", .85, .22, .7, .6)),
    "azul-frio": ((.5, .72, 1.1), 1.1, .7, ("#58a6ff", .9, .15, .9, .25)),
    "por-do-sol": ((1.06, .82, .62), 1.05, 1.1, ("#ffb066", .05, .3, .9, .35)),
}


def _lit(image, name, strength, matte):
    gains, gamma, saturation, lamp = LIGHTS[name]
    if name == "original" or not strength:
        return image
    toned = ImageEnhance.Color(image).enhance(saturation)
    table = [min(255, round(255 * (v / 255) ** gamma * gain)) for gain in gains for v in range(256)]
    toned = toned.point(table)
    if lamp:
        color, x, y, radius, power = lamp
        w, h = image.size
        size = max(2, round(2 * radius * max(w, h)))
        glow = Image.new("L", image.size)
        # radial_gradient é preto no centro; invertido, vira um foco que decai.
        disk = ImageChops.invert(Image.radial_gradient("L")).resize((size, size), Image.Resampling.BICUBIC).point([round(255 * max(0, (v - 75) / 180) ** 1.5 * power) for v in range(256)])
        glow.paste(disk, (round(w * x - size / 2), round(h * y - size / 2)))
        if matte:  # A fonte fica atrás: o sujeito recebe só parte da luz.
            glow = ImageChops.multiply(glow, matte.point(lambda v: 255 - v * 6 // 10))
        # A luz multiplica a cena original, em vez de pintar uma névoa por cima.
        light = ImageChops.screen(toned, ImageChops.multiply(image, Image.new("RGB", image.size, color)))
        light = Image.blend(light, Image.new("RGB", image.size, color), .18)
        toned = Image.composite(light, toned, glow)
    return Image.blend(image, toned, strength)


@effect("mudanca-de-luz", "Mudança de luz", "tratamento", "A mesma gravação passa de dia para noite, lâmpada ou azul frio nos tempos marcados.",
        {"estados": Param("texts", ["original", "noite", "lampada", "azul-frio", "original"], "Sequência entre: " + ", ".join(LIGHTS)), "tempos": Param("numbers", [0, .6, 1.4, 2.2, 3.1], "Início de cada estado, em segundos do evento", 0, 3600),
         "troca": Param("number", .35, "Segundos de passagem entre estados", 0, 5), "forca": Param("number", 1, "Intensidade do tratamento")},
        ["Marcar mudança de assunto", "Passagem de tempo", "Dar clima sem refletores"],
        ["Tinge e escurece; não recalcula sombras nem a direção da luz no rosto.", "Janela clara continua clara: disfarce ou evite no quadro.", "Com máscara, a lâmpada fica atrás da pessoa; sem ela, ilumina tudo."], uses_matte=True, duration=3.8, inspired_by=ARTICLE)
def relight(image, ctx, p):
    states, times = p["estados"], p["tempos"]
    if not states or len(states) != len(times) or set(states) - set(LIGHTS) or times[0] != 0 or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("mudanca-de-luz: um tempo crescente por estado, começando em 0; estados: " + ", ".join(LIGHTS))
    now = max(n for n, t in enumerate(times) if ctx.t + 1e-9 >= t)
    current = _lit(image, states[now], p["forca"], ctx.matte)
    q = clamp((ctx.t - times[now]) / p["troca"]) if p["troca"] else 1
    if not now or q >= 1:
        return current
    return Image.blend(_lit(image, states[now - 1], p["forca"], ctx.matte), current, q * q * (3 - 2 * q))


def _mountain(size):
    """Cenário próprio de demonstração, usado quando não há imagem."""
    w, h = size
    back = Image.linear_gradient("L").resize(size)
    back = Image.merge("RGB", [back.point([round(a + (b - a) * v / 255) for v in range(256)]) for a, b in ((70, 226), (130, 236), (196, 244))])
    d = ImageDraw.Draw(back)
    for base, color, peaks in ((.62, "#8fa9c4", ((.1, .38), (.42, .26), (.8, .34))), (.74, "#dfe9f2", ((-.05, .5), (.3, .46), (.68, .42), (1.05, .5)))):
        for x, y in peaks:
            d.polygon([(w * (x - .42), h * base), (w * x, h * y), (w * (x + .42), h * base)], fill=color)
        d.rectangle((0, h * base - 1, w, h), fill=color)
    return back


@effect("troca-de-cenario", "Troca de cenário", "mascaras", "O ambiente atrás da pessoa é trocado por outro, revelado em onda a partir dela.",
        {"imagem": Param("image", "", "Novo cenário; vazio usa uma montanha desenhada, só para teste"), "revelacao": Param("number", .7, "Segundos da troca; 0 troca no primeiro frame", 0, 10),
         "ajuste_de_luz": Param("number", .35, "Quanto a pessoa recebe o tom do novo cenário"), "desfoque": Param("number", .004, "Desfoque do cenário em fração da largura", 0, .05)},
        ["Levar a fala para outro lugar", "Ilustrar uma viagem ou hipótese"],
        ["Exige máscara da pessoa; o estúdio não a gera.", "Câmera precisa ficar parada: o cenário é uma imagem fixa.", "Roupa, sombra no chão e objetos na mão não mudam."], needs_matte=True, inspired_by=ARTICLE)
def change_place(image, ctx, p):
    w, h = image.size
    key = "_cenario"
    if key not in ctx.images:
        source = ctx.images.get(p["imagem"]) or _mountain(image.size)
        ratio = max(w / source.width, h / source.height)
        cw, ch = w / ratio, h / ratio
        x, y = (source.width - cw) / 2, (source.height - ch) / 2
        ctx.images[key] = source.resize((w, h), Image.Resampling.LANCZOS, box=(x, y, x + cw, y + ch)).filter(ImageFilter.GaussianBlur(w * p["desfoque"]))
    place = ctx.images[key]
    person = image
    if p["ajuste_de_luz"]:
        target, own = ImageStat.Stat(place).mean, ImageStat.Stat(image, ctx.matte).mean if ctx.matte.getbbox() else ImageStat.Stat(image).mean
        level = (sum(target) / 3) / max(1, sum(own) / 3)
        gains = [1 + p["ajuste_de_luz"] * (clamp(t / max(1, sum(target) / 3) * level ** .3, .5, 1.6) - 1) for t in target]
        person = image.point([min(255, round(v * gain)) for gain in gains for v in range(256)])
    # Máscara um pouco recolhida para não levar a borda do cenário antigo.
    edge = ctx.matte.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(max(.6, w * .0012)))
    result = Image.composite(person, place, edge)
    q = clamp((ctx.t + 1 / ctx.fps) / p["revelacao"]) if p["revelacao"] else 1
    if q >= 1:
        return result
    r = math.hypot(w, h) * (q * q * (3 - 2 * q)) * .8
    wave = Image.new("L", image.size)
    ImageDraw.Draw(wave).ellipse((w / 2 - r, h * .45 - r, w / 2 + r, h * .45 + r), fill=255)
    return Image.composite(result, image, wave.filter(ImageFilter.GaussianBlur(w * .04)))
