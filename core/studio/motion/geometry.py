"""Malhas e projeção perspectiva CPU. Rasterização painter, sem ray tracing/PBR."""
import math
from PIL import Image, ImageDraw


def rotate(point, yaw, pitch=0):
    x,y,z = point
    x,z = x*math.cos(yaw)+z*math.sin(yaw), -x*math.sin(yaw)+z*math.cos(yaw)
    y,z = y*math.cos(pitch)-z*math.sin(pitch), y*math.sin(pitch)+z*math.cos(pitch)
    return x,y,z


def project(point, center, scale, distance=6.0):
    x,y,z = point
    k = scale * distance / max(.1, distance-z)
    return center[0]+x*k, center[1]-y*k


def cuboid(width, height, depth):
    """8 vértices reais e 6 faces fechadas; frente aponta para +z."""
    x,y,z = width/2,height/2,depth/2
    vertices = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2)]
    return vertices, faces


def _solve(matrix, values):
    rows = [list(row)+[value] for row,value in zip(matrix,values)]
    for col in range(len(values)):
        pivot = max(range(col,len(values)),key=lambda i:abs(rows[i][col]))
        rows[col],rows[pivot] = rows[pivot],rows[col]
        div = rows[col][col]
        if abs(div) < 1e-10:
            raise ValueError("Plano projetado degenerado")
        rows[col] = [v/div for v in rows[col]]
        for row in range(len(values)):
            if row != col:
                factor = rows[row][col]
                rows[row] = [a-factor*b for a,b in zip(rows[row],rows[col])]
    return [row[-1] for row in rows]


def texture_plane(canvas, texture, corners):
    """Homografia inversa: pixels de destino mapeados ao plano da textura."""
    matrix, values = [], []
    source = [(0,texture.height),(texture.width,texture.height),(texture.width,0),(0,0)]
    for (x,y),(u,v) in zip(corners,source):
        matrix.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        values.extend([u,v])
    try:
        coefficients = _solve(matrix,values)
    except ValueError:
        return
    layer = texture.convert("RGBA").transform(canvas.size, Image.Transform.PERSPECTIVE, coefficients,
        resample=Image.Resampling.BICUBIC)
    mask = Image.new("L",canvas.size)
    ImageDraw.Draw(mask).polygon(corners,fill=255)
    canvas.paste(layer,(0,0),mask)


def draw_device(canvas, dimensions, center, scale, yaw, pitch, color, texture=None):
    """Objeto sólido com câmera orbital equivalente a rotação inversa da malha."""
    vertices,faces = cuboid(*dimensions)
    transformed = [rotate(v,yaw,pitch) for v in vertices]
    projected = [project(v,center,scale) for v in transformed]
    base = tuple(int(color[i:i+2],16) for i in (1,3,5))
    d = ImageDraw.Draw(canvas)
    for index in sorted(range(6),key=lambda i:sum(transformed[v][2] for v in faces[i])/4):
        face = faces[index]
        a,b,c = (transformed[v] for v in face[:3])
        u,v = tuple(b[i]-a[i] for i in range(3)), tuple(c[i]-a[i] for i in range(3))
        normal = (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        norm = math.sqrt(sum(x*x for x in normal)) or 1
        normal = tuple(x/norm for x in normal)
        # Luz direcional e ambiente: shading Lambert simples, não material PBR.
        diffuse = max(0,sum(x*y for x,y in zip(normal,(-.4,.6,.7))))
        intensity = .38+.62*diffuse
        shade = tuple(min(255,round(v*intensity+8)) for v in base)
        polygon = [projected[v] for v in face]
        d.polygon(polygon, fill=shade)
        d.line(polygon+[polygon[0]],fill=tuple(min(255,v+16) for v in shade),width=1)
        if index == 1 and normal[2] > .08 and texture is not None:
            texture_plane(canvas,texture,polygon)
    return {"vertices": transformed, "projected": projected}
