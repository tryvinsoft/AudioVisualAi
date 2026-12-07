"""Quatro composições originais usando a mesma biblioteca de componentes."""
from functools import lru_cache
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from .components import (clamp,ease,lerp,parallax,counter,typed_text,text,
    kinetic_text,reveal_mask,cursor,polyline_progress,match_position)
from .geometry import draw_device

ROOT = Path(__file__).resolve().parents[3]


@lru_cache(maxsize=8)
def resource(relative, fallback_json):
    path = ROOT / "biblioteca" / relative
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else json.loads(fallback_json)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(tuple(round(x) for x in box),radius=max(1,round(radius)),fill=fill,outline=outline,width=max(1,round(width)))


@lru_cache(maxsize=8)
def textured_paper(width,height,color):
    base=tuple(int(color[i:i+2],16) for i in (1,3,5))
    pixels=bytearray(width*height*3)
    for y in range(height):
        for x in range(width):
            grain=((x*13+y*7+x*y*3)%7)-3
            offset=(y*width+x)*3
            pixels[offset:offset+3]=bytes(max(0,min(255,c+grain)) for c in base)
    return Image.frombytes("RGB",(width,height),bytes(pixels))


def background(width,height,palette,progress):
    return Image.new("RGB",(width,height),palette[0])


def header(image,spec,kicker):
    w,h=image.size
    small=max(7,min(w,h)*.026)
    text(image,(w*.075,h*.065),kicker,small,spec["palette"][2],True,max_width=w*.85)
    text(image,(w*.075,h*.12),spec["title"],min(w*.065,h*.065),spec["palette"][1],True,max_width=w*.85)


def footer(image,spec):
    w,h=image.size
    text(image,(w*.075,h*.94),"ESTUDO PROCEDURAL / RECURSOS SINTÉTICOS",max(6,min(w,h)*.022),spec["palette"][1],max_width=w*.85)
    if spec["claims"]:
        text(image,(w*.075,h*.87),spec["claims"][0]["text"],max(7,min(w,h)*.035),spec["palette"][1],max_width=w*.85)


def editorial(spec,w,h,p):
    palette=spec["palette"]
    image=textured_paper(w,h,palette[0]).copy()
    d=ImageDraw.Draw(image)
    header(image,spec,"01 / COLAGEM EDITORIAL")
    resource_map=resource("mapas-animados/synthetic-map.json",json.dumps({
        "label":"Mapa fictício", "polygon":[[.1,.4],[.25,.15],[.45,.24],[.68,.1],[.9,.4],[.74,.75],[.42,.9],[.18,.72]],
        "route":[[.2,.6],[.4,.35],[.6,.55],[.8,.3]]}))
    map_x,map_y=w*.08,h*.29
    map_w,map_h=w*.84,h*.47
    camera=(w*.03*math.sin(p*math.pi),h*.025*p)
    for gx in range(11):
        x=map_x+map_w*gx/10
        d.line((x,map_y,x,map_y+map_h),fill="#c5c1b6",width=1)
    for gy in range(7):
        y=map_y+map_h*gy/6
        d.line((map_x,y,map_x+map_w,y),fill="#c5c1b6",width=1)
    polygon=resource_map.get("polygon") or resource_map.get("polygons",[[[.1,.2],[.8,.2],[.7,.8]]])[0]
    points=[parallax(map_x+x*map_w,map_y+y*map_h,camera,.3) for x,y in polygon]
    d.polygon(points,fill="#ded8c9",outline=palette[1])
    layer=Image.new("RGBA",(w,h))
    ld=ImageDraw.Draw(layer)
    ld.polygon(points,fill=palette[2])
    image.paste(reveal_mask(layer,ease((p-.12)/.56)),(0,0),reveal_mask(layer,ease((p-.12)/.56)))
    d=ImageDraw.Draw(image)
    route=resource_map.get("route",[[.2,.6],[.4,.35],[.6,.55],[.8,.3]])
    route=[(map_x+x*map_w,map_y+y*map_h) for x,y in route]
    polyline_progress(d,route,ease((p-.28)/.5),palette[1],max(2,w//120))
    for i,(x,y) in enumerate(route):
        if p > .2+i*.12:
            r=max(3,w*.012)
            d.ellipse((x-r,y-r,x+r,y+r),fill=palette[1])
    # Colagem de ficha em primeiro plano, sombra e paralaxe em profundidade distinta.
    card_x,card_y=parallax(w*.65,h*.56,camera,1.6)
    entry=ease((p-.22)/.2)
    card_x+=w*.3*(1-entry)
    card_w,card_h=w*.26,h*.2
    rounded(d,(card_x+3,card_y+4,card_x+card_w+3,card_y+card_h+4),3,"#aaa79d")
    rounded(d,(card_x,card_y,card_x+card_w,card_y+card_h),3,"#fffdf5")
    d.ellipse((card_x+card_w*.32,card_y+card_h*.12,card_x+card_w*.68,card_y+card_h*.48),fill=palette[1])
    d.polygon([(card_x+card_w*.15,card_y+card_h*.82),(card_x+card_w*.5,card_y+card_h*.48),(card_x+card_w*.85,card_y+card_h*.82)],fill=palette[1])
    text(image,(w*.08,h*.79),"MAPA FICTÍCIO / SEM DADOS HISTÓRICOS",max(7,min(w,h)*.026),palette[1],max_width=w*.75)
    kinetic_text(image,(w*.08,h*.21),f"CAMADA {counter(1,3,p):02d}",p*4,min(w,h)*.065,palette[1],max_width=w*.8)
    footer(image,spec)
    return image


def package(draw,center,size,palette,opening=0):
    x,y=center
    r=size
    draw.polygon([(x-r,y-r*.45),(x,y-r*.9),(x+r,y-r*.45),(x,y)],fill=palette[2])
    draw.polygon([(x-r,y-r*.45),(x,y),(x,y+r),(x-r,y+r*.55)],fill="#b16c42")
    draw.polygon([(x,y),(x+r,y-r*.45),(x+r,y+r*.55),(x,y+r)],fill="#dfad73")
    draw.line((x,y-r*.8,x,y-r*.02),fill=palette[1],width=max(1,round(r*.07)))
    if opening:
        draw.polygon([(x-r,y-r*.45),(x-r*1.3,y-r*(.45+opening)),(x,y-r*(.9+opening)),(x,y-r*.9)],fill="#eac691")


def ecommerce(spec,w,h,p):
    palette=spec["palette"]
    image=background(w,h,palette,p)
    d=ImageDraw.Draw(image)
    header(image,spec,"02 / CONTINUIDADE DO OBJETO")
    route=[(w*.12,h*.66),(w*.35,h*.66),(w*.5,h*.48),(w*.7,h*.48),(w*.88,h*.66)]
    polyline_progress(d,route,ease((p-.25)/.5),palette[1],max(2,w//150))
    stage=clamp(p*3)
    if p < .3:
        for i in range(3):
            q=ease((p-i*.055)/.15)
            x=w*(.25+i*.25)
            y=h*.49+(1-q)*h*.6
            rounded(d,(x-w*.095,y-h*.15,x+w*.095,y+h*.15),w*.025,"#ffffff")
            d.ellipse((x-w*.04,y-h*.055,x+w*.04,y+h*.055),fill=palette[2])
        text(image,(w*.5,h*.76),"SELEÇÃO DEMONSTRATIVA",min(w,h)*.035,palette[1],anchor="mm",max_width=w*.8)
    else:
        x,y=match_position((w*.27,h*.53),(w*.76,h*.61),clamp((p-.3)/.48))
        # Um único pacote liga seleção, percurso e entrega conceitual.
        package(d,(x,y),min(w,h)*.16,palette,ease((p-.82)/.08)*.4)
        if p < .5:
            rounded(d,(w*.13,h*.3,w*.52,h*.73),w*.025,None,outline=palette[1],width=2)
            cursor(image,(w*.48,h*.7),min(w,h)*.08,palette[1],click=clamp(1-abs(p-.4)*20))
        if p > .7:
            d.line([(w*.67,h*.55),(w*.8,h*.37),(w*.94,h*.55)],fill=palette[1],width=max(2,w//100))
            text(image,(w*.5,h*.8),"OBJETO CONSISTENTE / SEM OFERTA REAL",min(w,h)*.032,palette[1],anchor="mm",max_width=w*.85)
    kinetic_text(image,(w*.08,h*.22),"ESCOLHA → PERCURSO → REVELAÇÃO",p*5,min(w,h)*.05,palette[1],max_width=w*.84)
    footer(image,spec)
    return image


def ui_texture(spec,size=(520,340),progress=1):
    image=Image.new("RGB",size,"#f6f7fb")
    d=ImageDraw.Draw(image)
    w,h=size
    palette=spec["palette"]
    board=resource("interfaces/task-board.json",json.dumps({"columns":["A fazer","Em execução","Concluído"],"cards":["Rascunho","Revisão","Estudo"]}))
    columns=board.get("columns",["A fazer","Em execução","Concluído"])
    columns=[c.get("label",c.get("name","Etapa")) if isinstance(c,dict) else c for c in columns]
    cards=board.get("cards",["Rascunho","Revisão","Estudo"])
    cards=[c.get("title",c.get("label","Estudo")) if isinstance(c,dict) else c for c in cards]
    text(image,(w*.06,h*.07),typed_text("Projeto demonstrativo",progress*2),h*.075,"#192335",True,max_width=w*.86)
    if progress < .5:
        x=w*.06+min(w*.78,h*.075*len(typed_text("Projeto demonstrativo",progress*2))*.6)
        d.line((x,h*.07,x,h*.15),fill=palette[2],width=2)
    for i,label in enumerate(columns[:3]):
        x=w*(.055+i*.305)
        rounded(d,(x,h*.24,x+w*.28,h*.88),8,"#e6e9f0")
        count="1" if i!=1 or progress<.7 else "0"
        if i==2 and progress>=.7:
            count="2"
        text(image,(x+w*.02,h*.28),f"{label}  {count}",h*.044,"#26344c",True,max_width=w*.25)
        if i!=1:
            rounded(d,(x+w*.015,h*.43,x+w*.265,h*.62),6,"#ffffff")
            text(image,(x+w*.03,h*.47),cards[i%len(cards)],h*.043,"#26344c",max_width=w*.22)
    moving=ease((progress-.48)/.24)
    x=w*(.36+.305*moving)
    y=h*(.43+.24*moving)
    rounded(d,(x,y,x+w*.25,y+h*.19),6,palette[2])
    text(image,(x+w*.02,y+h*.045),cards[1%len(cards)],h*.043,"#ffffff",True,max_width=w*.21)
    cx,cy=match_position((w*.7,h*.88),(x+w*.22,y+h*.14),progress)
    cursor(image,(cx,cy),h*.1,"#1f3556",click=clamp(1-abs(progress-.6)*12))
    text(image,(w*.06,h*.94),"INTERFACE DEMONSTRATIVA",h*.035,"#5e697c")
    return image


def software(spec,w,h,p):
    palette=spec["palette"]
    image=background(w,h,palette,p)
    d=ImageDraw.Draw(image)
    header(image,spec,"03 / COMPONENTES DE INTERFACE")
    if p < .25:
        for i in range(3):
            q=ease(p/.25)
            x,y=match_position((w*(.12+i*.3),h*(.35+i*.1)),(w*.5,h*.53),q)
            rounded(d,(x-w*.09,y-h*.09,x+w*.09,y+h*.09),6,palette[2] if i==1 else "#ffffff")
            text(image,(x,y),["RASCUNHO","REVISÃO","ESTUDO"][i],min(w,h)*.027,palette[1],True,anchor="mm",max_width=w*.16)
    elif p < .76:
        ui=ui_texture(spec,(max(180,round(w*.86)),max(120,round(h*.56))),clamp((p-.25)/.5))
        image.paste(ui,(round(w*.07),round(h*.28)))
    else:
        dims=device_dimensions("laptop")
        yaw=lerp(-.5,-.12,ease((p-.76)/.2))
        scale=min(w*.70/dims[0],h*.43/dims[1])
        draw_device(image,(dims[0],dims[1],dims[2]),(w*.52,h*.52),scale,yaw,.12,"#515c6c",ui_texture(spec))
        # Base física separada com perspectiva consistente e espessura real.
        draw_device(image,(dims[0],.08,1.1),(w*.52,h*.76),scale,yaw,.68,"#78818e")
    footer(image,spec)
    return image


def device_dimensions(kind):
    defaults={"card":{"width":2.5,"height":1.55,"depth":.08},"phone":{"width":1.35,"height":2.5,"depth":.14},"laptop":{"width":2.6,"height":1.65,"depth":.1}}
    value=resource("dispositivos-3d/device-meshes.json",json.dumps(defaults)).get(kind,defaults[kind])
    if isinstance(value,list):
        return tuple(value[:3])
    if "dimensions" in value:
        value=value["dimensions"]
        if isinstance(value,list):
            return tuple(value[:3])
    return tuple(value[k] for k in ("width","height","depth"))


def product_texture(spec,kind):
    if kind in ("phone","laptop"):
        return ui_texture(spec,progress=1)
    image=Image.new("RGB",(500,310),spec["palette"][2])
    d=ImageDraw.Draw(image)
    rounded(d,(35,108,110,172),12,"#d9bd74")
    for x in (58,84):
        d.line((x,110,x,170),fill="#967b38",width=2)
    d.line((36,139,108,139),fill="#967b38",width=2)
    text(image,(35,36),spec["product"]["label"],26,"#ffffff",True,max_width=430)
    text(image,(35,258),"PRODUTO CONCEITUAL / SEM MARCA",17,"#ffffff",max_width=430)
    return image


def product(spec,w,h,p):
    palette=spec["palette"]
    image=background(w,h,palette,p)
    d=ImageDraw.Draw(image)
    header(image,spec,"04 / GEOMETRIA 3D PROJETADA")
    kind=spec["product"]["kind"]
    dims=device_dimensions(kind)
    # Sombra gráfica de apresentação; não é sombra fisicamente calculada.
    shadow=Image.new("RGBA",(w,h))
    sd=ImageDraw.Draw(shadow)
    sd.ellipse((w*.2,h*.7,w*.85,h*.81),fill=(0,0,0,75))
    shadow=shadow.filter(ImageFilter.GaussianBlur(max(1,min(w,h)*.025)))
    image.paste(shadow,(0,0),shadow)
    settled=ease(p/.86)
    yaw=lerp(-.85,.35,settled)
    pitch=.18+math.sin(min(p,.86)*math.pi)*.16
    scale=min(w*.72/dims[0],h*.49/dims[1])*(1+.1*(1-ease(p/.3)))
    draw_device(image,dims,(w*.5,h*.54),scale,yaw,pitch,palette[2],product_texture(spec,kind))
    # Painéis permanecem componentes separados em profundidade de composição.
    for i in range(2):
        show=ease((p-.3-i*.07)/.2)*(1-ease((p-.72)/.16))
        if show<=0:
            continue
        x=w*(.16+i*.62)
        y=h*(.34+i*.24)
        rounded(d,(x-w*.07*show,y,x+w*.07*show,y+h*.09),4,"#ffffff")
        d.line((x-w*.04*show,y+h*.035,x+w*.04*show,y+h*.035),fill=palette[2],width=max(1,w//100))
    text(image,(w*.5,h*.83),"PERSPECTIVA • ESPESSURA • LUZ DIRECIONAL",min(w,h)*.03,palette[1],anchor="mm",max_width=w*.85)
    footer(image,spec)
    return image


SCENES={"editorial-documentary":editorial,"ecommerce-commercial":ecommerce,"software-advertisement":software,"product-3d":product}


def frame(spec,width,height,progress):
    # Quadro final estável nos últimos 10%; decisão de montagem explícita.
    return SCENES[spec["template"]](spec,width,height,min(clamp(progress),.9))
