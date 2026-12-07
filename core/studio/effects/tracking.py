"""Rastreamento de uma região por casamento de blocos, só com Pillow."""
from PIL import Image, ImageChops, ImageStat
from .base import *

WIDTH = 240  # A busca é feita em baixa resolução; o ponto volta normalizado.


def track(frames, box, search=14, lost=38.0):
    """Segue `box` [x0,y0,x1,y1] normalizada e devolve o centro por frame.

    O modelo é atualizado aos poucos para tolerar mudança de luz. Quando o erro
    médio passa de `lost`, o ponto anterior é mantido e o frame é sinalizado.
    """
    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        raise ValueError("Região deve ser x0,y0,x1,y1 entre 0 e 1")
    points, errors, flagged = [], [], []
    template = position = None
    velocity = (0, 0)
    for index, frame in enumerate(frames):
        gray = frame.convert("L").resize((WIDTH, max(8, round(frame.height * WIDTH / frame.width))), Image.Resampling.BOX)
        if template is None:
            x, y = round(box[0] * gray.width), round(box[1] * gray.height)
            size = max(4, round((box[2] - box[0]) * gray.width)), max(4, round((box[3] - box[1]) * gray.height))
            position, template = (x, y), gray.crop((x, y, x + size[0], y + size[1]))
            if ImageStat.Stat(template).stddev[0] < 4:
                raise ValueError("Região sem textura suficiente para rastrear")
            best = 0.0
        else:
            def cost(at):
                x, y = at
                if not (0 <= x <= gray.width - size[0] and 0 <= y <= gray.height - size[1]):
                    return 999.0
                return ImageStat.Stat(ImageChops.difference(template, gray.crop((x, y, x + size[0], y + size[1])))).mean[0]
            guess = position[0] + velocity[0], position[1] + velocity[1]
            coarse = [(guess[0] + dx, guess[1] + dy) for dx in range(-search, search + 1, 2) for dy in range(-search, search + 1, 2)] + [position]
            center = min(coarse, key=cost)
            found = min(((center[0] + dx, center[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)), key=cost)
            best = cost(found)
            if best > lost:
                flagged.append(index)
                velocity = (0, 0)
            else:
                velocity = found[0] - position[0], found[1] - position[1]
                position = found
                fresh = gray.crop((*position, position[0] + size[0], position[1] + size[1]))
                if best < lost / 3:
                    template = Image.blend(template, fresh, .12)
        points.append([round((position[0] + size[0] / 2) / gray.width, 5), round((position[1] + size[1] / 2) / gray.height, 5)])
        errors.append(round(best, 2))
    if not points:
        raise ValueError("Nenhum frame para rastrear")
    return {"points": points, "errors": errors, "lost_frames": flagged}


@effect("rotulo-rastreado", "Rótulo rastreado", "rastreamento", "Anel e etiqueta acompanham um objeto em movimento.",
        {"texto": Param("text", "este aqui", "Etiqueta"), "pontos": Param("points", [[.3, .4], [.7, .5]], "Um ponto por frame, gerado por track-object; menos pontos são interpolados"), "raio": Param("number", .09, "Raio do anel", .01, .5)},
        ["Apontar produto na mão", "Identificar peça"], ["Rastreia translação, não rotação nem mudança grande de escala.", "Frames perdidos são informados e precisam de revisão."])
def tracked_label(image, ctx, p):
    w, h = image.size
    points = p["pontos"]
    if not points:
        raise ValueError("rotulo-rastreado: informe pontos")
    at = ctx.index if len(points) >= ctx.frames else ctx.progress * (len(points) - 1)
    a, b = points[int(at)], points[min(len(points) - 1, int(at) + 1)]
    x, y = w * lerp(a[0], b[0], at % 1), h * lerp(a[1], b[1], at % 1)
    layer = Image.new("RGBA", image.size)
    d = ImageDraw.Draw(layer)
    r = w * p["raio"] * (1.5 - .5 * ctx.ramp(0, .3))
    line = max(2, round(w * .008))
    d.ellipse((x - r, y - r, x + r, y + r), outline=p["destaque"], width=line)
    if p["texto"]:
        side = 1 if x < w * .55 else -1
        face = font(w * .045, "corpo", p["fonte"])
        length = face.getlength(p["texto"]) + w * .04
        start = (x + side * r * .72, y - r * .72)
        corner = (x + side * r * 1.3, y - r * 1.4)
        d.line((start, corner), fill=p["destaque"], width=line)
        left = min(max(w * .02, corner[0] if side > 0 else corner[0] - length), w * .98 - length)
        d.rounded_rectangle((left, corner[1] - w * .075, left + length, corner[1]), w * .015, fill=p["fundo"])
        d.text((left + length / 2, corner[1] - w * .0375), p["texto"], font=face, fill=p["texto_cor"], anchor="mm")
    return stamp(image, layer, (w / 2, h / 2), ctx.ramp(0, .2) * (1 - ctx.leave()))
