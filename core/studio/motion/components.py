"""Primitivas determinísticas em tempo normalizado; independentes de templates."""
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFont


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def ease(value):
    value = clamp(value)
    return value * value * (3 - 2 * value)


def cubic_bezier(value, x1=0.22, y1=0.0, x2=0.18, y2=1.0):
    """Resolve x(t) por bisseção e retorna y(t), em vez de confundir x com t."""
    if not 0 <= x1 <= 1 or not 0 <= x2 <= 1:
        raise ValueError("Controles x devem estar entre 0 e 1")
    value = clamp(value)
    if value in (0.0, 1.0):
        return value
    def curve(t, a, b):
        return 3 * (1-t)**2 * t * a + 3 * (1-t) * t*t * b + t**3
    lo, hi = 0.0, 1.0
    for _ in range(25):
        t = (lo + hi) / 2
        if curve(t, x1, x2) < value:
            lo = t
        else:
            hi = t
    return curve((lo + hi) / 2, y1, y2)


def lerp(a, b, progress):
    return a + (b-a) * progress


def parallax(x, y, camera, depth):
    return x - camera[0] * depth, y - camera[1] * depth


def counter(start, end, progress):
    return round(lerp(start, end, ease(progress)))


def typed_text(text, progress):
    return text[:round(len(text) * clamp(progress))]


@lru_cache(maxsize=128)
def font(size, bold=False):
    size = max(6, round(size))
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def fit_text(text, max_width, size, bold=False):
    """Fonte ajustada ao componente, preservando o conteúdo fornecido."""
    while size > 6 and font(size, bold).getlength(text) > max_width:
        size -= 1
    return font(size, bold)


def text(image, position, value, size, fill, bold=False, anchor="la", max_width=None):
    draw = ImageDraw.Draw(image)
    selected = fit_text(value, max_width, size, bold) if max_width else font(size, bold)
    draw.text(position, value, font=selected, fill=fill, anchor=anchor)


def kinetic_text(image, position, value, progress, size, fill, max_width=None):
    """Entrada com deslocamento e máscara, incluindo atraso por palavra."""
    layer = Image.new("RGBA", image.size)
    p = cubic_bezier(progress)
    text(layer, (position[0], position[1] + (1-p)*size*1.2), value,
         size, fill, bold=True, max_width=max_width)
    mask = Image.new("L", image.size)
    d = ImageDraw.Draw(mask)
    d.rectangle((0, 0, image.width, round(position[1]+size*1.4)), fill=round(255*p))
    image.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", image.size), mask))


def reveal_mask(image, progress, axis="x"):
    """Recorte direcional de camada RGBA para transições e gráficos."""
    result = image.copy().convert("RGBA")
    mask = Image.new("L", result.size)
    d = ImageDraw.Draw(mask)
    p = clamp(progress)
    box = (0, 0, round(result.width*p), result.height) if axis == "x" else (0, 0, result.width, round(result.height*p))
    d.rectangle(box, fill=255)
    # Preserva a transparência da camada, inclusive fora dos elementos.
    from PIL import ImageChops
    result.putalpha(ImageChops.multiply(result.getchannel("A"), mask))
    return result


def cursor(image, xy, scale, color="#152030", click=0.0):
    d = ImageDraw.Draw(image)
    x, y = xy
    d.polygon([(x,y),(x+scale*.3,y+scale),(x+scale*.48,y+scale*.67),(x+scale*.8,y+scale*.8)], fill=color, outline="white")
    if click > 0:
        r = scale*(.7+click)
        d.ellipse((x-r,y-r,x+r,y+r), outline=color, width=max(1,round(scale*.07)))


def polyline_progress(draw, points, progress, fill, width):
    """Revela uma rota por comprimento, sem inventar geometria intermediária."""
    lengths = [math.dist(a,b) for a,b in zip(points,points[1:])]
    remaining = sum(lengths)*clamp(progress)
    for a,b,length in zip(points,points[1:],lengths):
        if remaining <= 0:
            break
        q = min(1, remaining/max(length, 1e-9))
        draw.line([a,(lerp(a[0],b[0],q),lerp(a[1],b[1],q))], fill=fill, width=width)
        remaining -= length


def match_position(a, b, progress):
    """O mesmo objeto cruza duas composições sem corte de identidade."""
    p = cubic_bezier(progress)
    return lerp(a[0], b[0], p), lerp(a[1], b[1], p)
