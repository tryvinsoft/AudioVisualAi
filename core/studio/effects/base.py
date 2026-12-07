"""Registro, contrato de parâmetros e primitivas dos efeitos reutilizáveis.

Um efeito é uma função pura `(imagem RGB, Ctx, opções) -> imagem RGB`. O tempo vem
do índice do frame, nunca do relógio, então o mesmo frame gera os mesmos pixels.
"""
from dataclasses import dataclass, field
from functools import lru_cache
import math
import re
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from ..motion.components import clamp, cubic_bezier, lerp

CATEGORIES = {
    "entrada-saida": "Animações de entrada e saída", "texto": "Efeitos de texto", "cards": "Cards animados",
    "tipografia": "Tipografia cinética", "profundidade": "Efeitos de profundidade", "mascaras": "Máscaras",
    "transicoes": "Transições", "interface": "Animações de interface", "camera": "Efeitos de câmera",
    "contadores": "Contadores", "graficos": "Gráficos", "sobreposicoes": "Sobreposições",
    "rastreamento": "Rastreamento de objetos", "fala": "Animações sincronizadas com a fala",
    "tratamento": "Tratamentos de imagem",
}
# Ordem de composição: imagem, câmera, componentes, transições, legenda.
LAYERS = {"tratamento": 0, "camera": 1, "profundidade": 2, "mascaras": 2, "sobreposicoes": 5,
          "transicoes": 6, "fala": 7}
FONTS = {
    "corpo": ("Lato-Bold.ttf", "DejaVuSans-Bold.ttf"), "leve": ("Lato-Regular.ttf", "DejaVuSans.ttf"),
    "destaque": ("Lato-Black.ttf", "DejaVuSans-Bold.ttf"),
    "serifa": ("LiberationSerif-BoldItalic.ttf", "DejaVuSerif-BoldItalic.ttf", "DejaVuSerif-Bold.ttf"),
    "mono": ("LiberationMono-Bold.ttf", "DejaVuSansMono-Bold.ttf"),
}
ENTRANCES = ("surgir", "deslizar-cima", "deslizar-baixo", "deslizar-esquerda", "deslizar-direita", "salto", "desfoque", "nenhuma")
REGISTRY = {}


@dataclass(frozen=True)
class Param:
    kind: str  # text, number, integer, color, choice, bool, texts, numbers, words, points, image, images
    default: object
    doc: str
    low: float = 0
    high: float = 1
    choices: tuple = ()


@dataclass(frozen=True)
class Effect:
    id: str
    name: str
    category: str
    description: str
    params: dict
    function: object
    examples: tuple
    limitations: tuple
    needs_matte: bool = False
    needs_plate: bool = False
    uses_matte: bool = False  # aproveita máscara quando houver, sem exigir
    duration: float = 2.0
    inspired_by: str = ""

    @property
    def layer(self):
        return LAYERS.get(self.category, 4)


COMMON = {
    "fundo": Param("color", "#14181f", "Cor de superfície, vinda da identidade"),
    "texto_cor": Param("color", "#f6f4ee", "Cor do texto, vinda da identidade"),
    "destaque": Param("color", "#f2b544", "Cor de destaque única, vinda da identidade"),
    "fonte": Param("text", "", "Arquivo TTF/OTF da identidade; vazio usa a fonte padrão"),
}


def effect(id, name, category, description, params=None, examples=(), limitations=(), **extra):
    if category not in CATEGORIES or id in REGISTRY:
        raise ValueError(f"Registro de efeito inválido: {id}")

    def register(function):
        REGISTRY[id] = Effect(id, name, category, description, {**COMMON, **(params or {})}, function,
                              tuple(examples), tuple(limitations), **extra)
        return function
    return register


def _number(value, spec, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not spec.low <= value <= spec.high:
        raise ValueError(f"{name}: número entre {spec.low} e {spec.high}")
    return value


def normalize(effect_id, options=None):
    """Completa padrões e recusa opções desconhecidas em vez de ignorá-las."""
    if effect_id not in REGISTRY:
        raise ValueError(f"Efeito desconhecido: {effect_id}")
    item = REGISTRY[effect_id]
    options = {} if options is None else options
    if not isinstance(options, dict) or set(options) - set(item.params):
        raise ValueError(f"{effect_id}: opções sem implementação: {sorted(set(options) - set(item.params)) if isinstance(options, dict) else options}")
    result = {}
    for name, spec in item.params.items():
        value = options.get(name, spec.default)
        label = f"{effect_id}.{name}"
        if spec.kind in ("text", "image"):
            if not isinstance(value, str) or len(value) > 600:
                raise ValueError(f"{label}: texto de até 600 caracteres")
        elif spec.kind == "number":
            _number(value, spec, label)
        elif spec.kind == "integer":
            if not isinstance(value, int):
                raise ValueError(f"{label}: inteiro obrigatório")
            _number(value, spec, label)
        elif spec.kind == "bool":
            if not isinstance(value, bool):
                raise ValueError(f"{label}: booleano obrigatório")
        elif spec.kind == "color":
            if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                raise ValueError(f"{label}: cor #RRGGBB")
        elif spec.kind == "choice":
            if value not in spec.choices:
                raise ValueError(f"{label}: use {', '.join(spec.choices)}")
        elif not isinstance(value, (list, tuple)) or len(value) > 5000:
            raise ValueError(f"{label}: lista obrigatória")
        elif spec.kind in ("texts", "images"):
            if any(not isinstance(v, str) or len(v) > 300 for v in value):
                raise ValueError(f"{label}: lista de textos")
        elif spec.kind == "numbers":
            for v in value:
                _number(v, spec, label)
        elif spec.kind == "words":
            for v in value:
                if not isinstance(v, dict) or set(v) != {"text", "start", "end"} or not isinstance(v["text"], str) \
                        or any(isinstance(v[k], bool) or not isinstance(v[k], (int, float)) for k in ("start", "end")) or v["end"] < v["start"]:
                    raise ValueError(f"{label}: palavras {{text,start,end}} em segundos do evento")
        elif spec.kind == "points":
            for v in value:
                if not isinstance(v, (list, tuple)) or len(v) != 2 or any(isinstance(n, bool) or not isinstance(n, (int, float)) for n in v):
                    raise ValueError(f"{label}: pontos [x, y] normalizados")
        result[name] = value
    return result


@dataclass
class Ctx:
    index: int
    frames: int
    fps: int
    matte: Image.Image | None = None   # L, branco no sujeito
    plate: Image.Image | None = None   # fundo sem o sujeito
    hold: Image.Image | None = None    # último frame antes do evento
    images: dict = field(default_factory=dict)

    @property
    def t(self):
        return self.index / self.fps

    @property
    def length(self):
        return self.frames / self.fps

    @property
    def progress(self):
        return self.index / max(1, self.frames - 1)

    def ramp(self, start=0.0, duration=0.35):
        """Progresso com desaceleração a partir de `start` segundos do evento."""
        return cubic_bezier(clamp((self.t + 1 / self.fps - start) / max(duration, 1e-6)), .16, .8, .3, 1)

    def leave(self, duration=0.25):
        """0 durante o efeito e 1 no último frame."""
        return cubic_bezier(clamp(1 - (self.frames - 1 - self.index) / max(1, duration * self.fps)), .5, 0, .9, .4)


@lru_cache(maxsize=512)
def font(size, role="corpo", path=""):
    for name in ((path,) if path else ()) + FONTS[role] + ("DejaVuSans.ttf",):
        try:
            return ImageFont.truetype(name, max(6, round(size)))
        except OSError:
            continue
    return ImageFont.load_default(size=max(6, round(size)))


def rgb(color, alpha=1.0):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5)) + (round(255 * clamp(alpha)),)


def mix(front, back, amount):
    """Cor opaca equivalente a `front` translúcida sobre `back`."""
    return tuple(round(lerp(b, f, clamp(amount))) for f, b in zip(rgb(front)[:3], rgb(back)[:3]))


def readable(color):
    """Preto ou branco com maior contraste sobre a cor."""
    r, g, b, _ = rgb(color)
    return "#101216" if .299 * r + .587 * g + .114 * b > 140 else "#ffffff"


def wrap(value, face, width):
    lines = []
    for paragraph in value.split("\n"):
        line = ""
        for word in paragraph.split():
            trial = (line + " " + word).strip()
            if line and face.getlength(trial) > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return lines


def text_layer(value, size, fill, width, role="corpo", path="", align="center", shadow=True, spacing=1.16, max_lines=12):
    """Bloco de texto RGBA; reduz a fonte até palavras longas e linhas caberem."""
    while True:
        face = font(size, role, path)
        lines = wrap(value, face, width)
        if size <= 8 or (len(lines) <= max_lines and max(map(face.getlength, lines)) <= width):
            break
        size *= .92
    step = size * spacing
    pad = round(size * .35) + 2
    content = math.ceil(max(map(face.getlength, lines)))
    layer = Image.new("RGBA", (content + 2 * pad, math.ceil(step * len(lines)) + 2 * pad))
    draw = ImageDraw.Draw(layer)
    for n, line in enumerate(lines):
        x = {"center": layer.width / 2, "left": pad, "right": layer.width - pad}[align]
        draw.text((x, pad + step * (n + .5)), line, font=face, fill=fill, anchor={"center": "mm", "left": "lm", "right": "rm"}[align])
    if shadow:
        alpha = layer.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, size * .07)))
        base = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        base.putalpha(alpha.point(lambda v: min(190, v)))
        layer = Image.alpha_composite(ImageChops.offset(base, 0, round(size * .04)), layer)
    return layer


def rounded_mask(size, radius):
    scale = 2
    mask = Image.new("L", (size[0] * scale, size[1] * scale))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius * scale, fill=255)
    return mask.resize(size, Image.Resampling.LANCZOS)


def panel(size, color, radius, alpha=1.0, border=None):
    """Superfície arredondada com sombra; devolve camada e margem da sombra."""
    size = tuple(max(2, round(v)) for v in size)
    margin = max(4, round(min(size) * .09))
    mask = rounded_mask(size, round(radius))
    layer = Image.new("RGBA", (size[0] + 2 * margin, size[1] + 2 * margin))
    shadow = Image.new("L", layer.size)
    shadow.paste(mask.point(lambda v: v * 90 // 255), (margin, margin + margin // 3))
    layer.putalpha(shadow.filter(ImageFilter.GaussianBlur(margin * .4)))
    face = Image.new("RGBA", size, rgb(color))
    face.putalpha(mask.point(lambda v: round(v * alpha)))
    if border:
        ImageDraw.Draw(face).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), round(radius), outline=rgb(border, .5), width=max(1, round(min(size) * .008)))
    layer.alpha_composite(face, (margin, margin)) if alpha >= 1 else layer.paste(face, (margin, margin), mask)
    return layer, margin


def glass(image, box, radius, tint="#14181f", strength=.45):
    """Vidro fosco: desfoca o que está sob a caixa e aplica uma película."""
    x0, y0, x1, y1 = (round(v) for v in box)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(image.width, x1), min(image.height, y1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return image
    region = image.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(image.width * .02))
    region = Image.blend(region, Image.new("RGB", region.size, rgb(tint)[:3]), strength)
    result = image.copy()
    result.paste(region, (x0, y0), rounded_mask(region.size, round(radius)))
    ImageDraw.Draw(result).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), round(radius), outline=tuple(min(255, v + 70) for v in rgb(tint)[:3]), width=max(1, round(image.width * .002)))
    return result


def faded(layer, alpha):
    if alpha >= 1:
        return layer
    layer = layer.copy()
    layer.putalpha(layer.getchannel("A").point(lambda v: round(v * clamp(alpha))))
    return layer


def stamp(image, layer, center, alpha=1.0, scale=1.0, angle=0.0):
    """Cola uma camada RGBA centrada, com corte seguro nas bordas."""
    if alpha <= 0 or scale <= .01:
        return image
    if scale != 1:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.Resampling.BICUBIC)
    if angle:
        layer = layer.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    layer = faded(layer, alpha)
    result = image.copy()
    result.paste(layer.convert("RGB"), (round(center[0] - layer.width / 2), round(center[1] - layer.height / 2)), layer.getchannel("A"))
    return result


def animate(image, layer, center, ctx, entrance="deslizar-cima", delay=0.0, duration=.35, leaving=.25, angle=0.0):
    """Entrada escolhida e saída simétrica, usadas por todos os componentes."""
    p = 1.0 if entrance == "nenhuma" else ctx.ramp(delay, duration)
    if entrance != "nenhuma" and ctx.t + 1e-9 < delay:
        return image
    q = ctx.leave(leaving) if leaving else 0.0
    visible = p * (1 - q)
    x, y = center
    scale = 1.0
    shift = image.width * .12
    for amount, sign in ((1 - p, 1), (q, -1)):
        if entrance == "deslizar-cima": y += sign * shift * amount
        elif entrance == "deslizar-baixo": y -= sign * shift * amount
        elif entrance == "deslizar-esquerda": x += sign * shift * amount
        elif entrance == "deslizar-direita": x -= sign * shift * amount
    if entrance == "salto":
        raw = clamp((ctx.t + 1 / ctx.fps - delay) / duration)
        scale = (1 + 2.2 * (raw - 1) ** 3 + 1.2 * (raw - 1) ** 2) * (1 - .3 * q)
    elif entrance == "desfoque" and visible < 1:
        layer = layer.filter(ImageFilter.GaussianBlur((1 - visible) * image.width * .02))
    return stamp(image, layer, (x, y), min(1, visible * 1.4), max(.02, scale), angle)


def zoom(image, scale, center=(.5, .5)):
    if scale <= 1.0001:
        return image
    w, h = image.size
    cw, ch = w / scale, h / scale
    x, y = clamp(center[0] * w - cw / 2, 0, w - cw), clamp(center[1] * h - ch / 2, 0, h - ch)
    return image.resize((w, h), Image.Resampling.BICUBIC, box=(x, y, x + cw, y + ch))


def in_front(image, original, ctx):
    """Recoloca o sujeito do frame original sobre a composição."""
    return Image.composite(original, image, ctx.matte)


def format_number(value, decimals=0):
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "§").replace(".", ",").replace("§", ".")


ENTRANCE = Param("choice", "deslizar-cima", "Animação de entrada; a saída é simétrica", choices=ENTRANCES)
Y = lambda default: Param("number", default, "Centro vertical, de 0 (topo) a 1 (base)")
SIZE = lambda default: Param("number", default, "Corpo da fonte em fração da largura", .01, .5)
__all__ = [name for name in dir() if not name.startswith("_")]
