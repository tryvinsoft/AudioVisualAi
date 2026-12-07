#!/usr/bin/env python3
"""Build four original, unapproved animatics using local lightweight resources.

Run with the repository's Python environment. No network, model download,
approval registration or final export. Existing projects are never replaced.
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import textwrap
import uuid
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.studio.motion.geometry import draw_device

W, H, FPS = 640, 360, 24
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, size)


def ease(p):
    p = max(0, min(1, p))
    return p*p*(3-2*p)


def cli(*args):
    result = subprocess.run([sys.executable, "-m", "studio", *map(str,args)], cwd=ROOT,
                            text=True, capture_output=True, timeout=240)
    if result.returncode:
        raise RuntimeError(f"studio {args}: {result.stderr or result.stdout}")
    return json.loads(result.stdout)


class GuideVoice:
    """Synchronous retrieval via the installed eSpeak NG C API (not playback).

    ABI confirmed against official src/include/espeak-ng/speak_lib.h.
    espeak_AUDIO_OUTPUT_SYNCHRONOUS=2; UTF8=1; RATE=1; VOLUME=2.
    """
    def __init__(self):
        library = ctypes.util.find_library("espeak-ng")
        if not library:
            raise RuntimeError("libespeak-ng is required for the local Portuguese guide voice")
        self.api = ctypes.CDLL(library)
        self.api.espeak_Initialize.argtypes = [ctypes.c_int,ctypes.c_int,ctypes.c_char_p,ctypes.c_int]
        self.api.espeak_Initialize.restype = ctypes.c_int
        self.rate = self.api.espeak_Initialize(2, 0, None, 0x8000)
        if self.rate <= 0:
            raise RuntimeError("eSpeak NG data could not be initialized")
        self.callback_type = ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
        self.chunks = []
        def receive(samples, count, events):
            if samples and count:
                self.chunks.append(ctypes.string_at(samples, count*2))
            return 0
        self.callback = self.callback_type(receive)
        self.api.espeak_SetSynthCallback.argtypes = [self.callback_type]
        self.api.espeak_SetSynthCallback(self.callback)
        self.api.espeak_SetVoiceByName.argtypes = [ctypes.c_char_p]
        if self.api.espeak_SetVoiceByName(b"pt-br"):
            raise RuntimeError("Portuguese pt-br guide voice unavailable")
        self.api.espeak_SetParameter.argtypes = [ctypes.c_int,ctypes.c_int,ctypes.c_int]
        self.api.espeak_SetParameter(1,165,0)
        self.api.espeak_SetParameter(2,88,0)
        self.api.espeak_Synth.argtypes = [ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint,ctypes.c_int,
                                         ctypes.c_uint,ctypes.c_uint,ctypes.c_void_p,ctypes.c_void_p]
        self.api.espeak_Synth.restype = ctypes.c_int

    def write(self, text, path):
        self.chunks = []
        data = ctypes.create_string_buffer(text.encode("utf-8"))
        if self.api.espeak_Synth(data,len(data),0,1,0,1,None,None):
            raise RuntimeError("Guide synthesis failed")
        pcm = b"".join(self.chunks)
        if not pcm:
            raise RuntimeError("Guide synthesis produced no samples")
        with wave.open(str(path),"wb") as output:
            output.setnchannels(1); output.setsampwidth(2); output.setframerate(self.rate)
            output.writeframes(pcm)
        return len(pcm)/2/self.rate


def audio_signal(path, seconds, style):
    import array
    rate=48000
    rng=random.Random(73)
    values=array.array("h")
    for n in range(round(seconds*rate)):
        t=n/rate
        if style=="bed":
            envelope=min(1,t/.4,(seconds-t)/.8)
            value=.018*envelope*sum(math.sin(math.tau*f*t) for f in (196,246.94,293.66))
        else:
            envelope=math.exp(-18*t)*(1-t/seconds)
            value=.15*envelope*(.65*math.sin(math.tau*110*t)+.35*rng.uniform(-1,1))
        values.append(round(max(-1,min(1,value))*32767))
    with wave.open(str(path),"wb") as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(rate)
        output.writeframes(values.tobytes())


def encode(path, frames, draw_frame):
    args=["ffmpeg","-v","error","-nostdin","-n","-f","rawvideo","-pixel_format","rgb24",
          "-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0","-frames:v",str(frames),
          "-an","-c:v","libx264","-threads","2","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p",str(path)]
    with tempfile.TemporaryFile() as log:
        process=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
        try:
            for n in range(frames):
                process.stdin.write(draw_frame(n/max(1,frames-1),n).convert("RGB").tobytes())
            process.stdin.close()
            result=process.wait(timeout=120)
        except BaseException:
            process.kill();process.wait();raise
        if result:
            log.seek(0);raise RuntimeError(log.read().decode()[-2000:])


def label(image, title, tag):
    d=ImageDraw.Draw(image)
    d.text((28,18),tag,font=font(11,True),fill="#74c9ca")
    d.text((28,37),title,font=font(23,True),fill="#f3eee0")
    d.text((28,H-18),"ANIMATIC ORIGINAL / VOZ-GUIA / NÃO APROVADO",font=font(9),fill="#b7c2c8")


def character(d, x, y, p, floating=False):
    offset=-26*math.sin(math.pi*p) if floating else 5*math.sin(math.tau*p)
    y+=offset
    spread=22+22*math.sin(math.pi*p)
    d.ellipse((x-28,y+72,x+34,y+84),fill="#304753")
    # Jointed arms and legs: figure reacts to the changing weight.
    d.line([(x-8,y+13),(x-spread,y-5),(x-spread-8,y-30*math.sin(math.pi*p))],fill="#ffcdad",width=9)
    d.line([(x+8,y+13),(x+spread,y-5),(x+spread+8,y-30*math.sin(math.pi*p))],fill="#ffcdad",width=9)
    d.line([(x-9,y+42),(x-18-8*p,y+61),(x-23,y+77)],fill="#f6c86e",width=10)
    d.line([(x+9,y+42),(x+18+8*p,y+61),(x+26,y+77)],fill="#f6c86e",width=10)
    d.rounded_rectangle((x-18,y-1,x+18,y+45),radius=10,fill="#547ec4")
    d.ellipse((x-20,y-41,x+20,y-2),fill="#ffcdad")
    d.pieslice((x-21,y-46,x+21,y-7),180,345,fill="#263443")
    eye=2.5+2*math.sin(math.pi*p)
    for ex in (x-7,x+7):d.ellipse((ex-eye,y-27-eye,ex+eye,y-27+eye),fill="#1c2932")
    d.arc((x-8,y-24,x+8,y-10),10,165,fill="#783c34",width=2)


def gravity_frame(shot,p,n):
    image=Image.new("RGB",(W,H),"#152b39");d=ImageDraw.Draw(image)
    d.rectangle((0,225,W,H),fill="#b68b68")
    d.polygon([(0,225),(260,180),(640,220),(640,225)],fill="#314e5a")
    d.rounded_rectangle((456,94,600,192),radius=7,fill="#81b6c4")
    d.line((528,94,528,192),fill="#355b6b",width=5)
    d.line((456,145,600,145),fill="#355b6b",width=5)
    d.rectangle((345,207,540,219),fill="#e2b277")
    d.line((362,219,354,270),fill="#6c5144",width=8)
    d.line((524,219,533,270),fill="#6c5144",width=8)
    if shot==0:
        mug_y=190-70*ease(p);char_p=p
        counter="00:00 → PAUSA"
    elif shot==1:
        mug_y=120-12*math.sin(math.tau*p);char_p=p
        minute,second=divmod(round(p*60),60)
        counter=f"{minute:02d}:{second:02d} / FICÇÃO"
        for i in range(5):
            x=66+i*111;y=145+25*math.sin(p*math.tau+i)
            d.rounded_rectangle((x,y,x+26,y+14),radius=3,fill=["#d68778","#e9ca7a","#93bca1"][i%3])
        d.ellipse((289,256,351,267),fill="#726c61")
    else:
        mug_y=120+70*ease(min(1,p/.72));char_p=1-p
        if p>.72:
            r=8+35*(p-.72);d.ellipse((422-r,201-r/4,422+r,201+r/4),outline="#f6d58e",width=2)
        counter="PESO DE VOLTA"
    character(d,273,177,char_p,shot==1)
    d.rounded_rectangle((410,mug_y,438,mug_y+22),radius=4,fill="#eee4c7")
    d.arc((433,mug_y+4,447,mug_y+17),-80,90,fill="#eee4c7",width=4)
    d.text((68,100),counter,font=font(16,True),fill="#efd6a5")
    label(image,["E se a gravidade fizesse uma pausa?","Sessenta segundos fora do chão","Até o café pede licença"][shot],"01 / E SE? / FÁBULA VISUAL")
    return image


def pov_frame(shot,p,n):
    image=Image.new("RGB",(W,H),"#152b34");d=ImageDraw.Draw(image)
    camz=[-5+2.6*ease(p),-2.4+1.5*ease(p),-.9+2.6*ease(p)][shot]
    camy=1.6+.025*math.sin(p*math.tau*3)*(shot!=1)
    yaw=.018*math.sin(p*math.tau)
    def project(v):
        x,y,z=v; z-=camz
        x,z=x*math.cos(yaw)-z*math.sin(yaw),x*math.sin(yaw)+z*math.cos(yaw)
        z=max(.15,z)
        return (W/2+260*x/z,H*.49-260*(y-camy)/z)
    d.rectangle((0,174,W,H),fill="#263c41")
    # A fixed world-space grid makes camera displacement observable.
    for z in range(0,17,2):d.line([project((-3,0,z)),project((3,0,z))],fill="#466366",width=2)
    for x in (-3,-1,1,3):d.line([project((x,0,0)),project((x,0,16))],fill="#426066",width=2)
    for side in (-1,1):
        wall=[project((side*3,0,0)),project((side*3,3,0)),project((side*3,3,16)),project((side*3,0,16))]
        d.polygon(wall,fill="#29444a" if side<0 else "#213c43")
        for z in range(1,16,3):d.line([project((side*2.98,.1,z)),project((side*2.98,2.8,z))],fill="#547777",width=3)
    # Door leaves slide in world space to reveal the greenhouse.
    opening=0 if shot==0 else ease((p-.4)/.5) if shot==1 else 1
    for side in (-1,1):
        x0=side*(.05+1.4*opening)
        x1=x0+side*1.25
        points=[project((x0,0,1.7)),project((x1,0,1.7)),project((x1,2.7,1.7)),project((x0,2.7,1.7))]
        d.polygon(points,fill="#598076");d.line(points+[points[0]],fill="#9fb9a5",width=3)
    # Plants remain attached to stable locations beyond the doorway.
    for x,z in [(-1.7,5),(1.5,6),(-1.2,9),(1.6,11)]:
        center=project((x,.65,z));base=project((x,0,z));r=max(5,45/(z-camz))
        d.rectangle((center[0]-r,center[1],center[0]+r,base[1]),fill="#b7865c")
        for a in (-1,0,1):
            leaf=project((x+a*.35,1.3+abs(a)*.12,z))
            d.line([center,leaf],fill="#73a57b",width=max(2,round(r/3)))
            d.ellipse((leaf[0]-r*.7,leaf[1]-r*.5,leaf[0]+r*.7,leaf[1]+r*.5),fill="#76b582")
    control=project((1.6,1.1,1.65))
    if shot<2:
        bx,by=control
        d.rounded_rectangle((bx-11,by-16,bx+11,by+16),radius=4,fill="#25403e",outline="#b1c6a9",width=2)
        d.ellipse((bx-5,by-5,bx+5,by+5),fill="#f5d897" if shot==1 and p>=.4 else "#78b89c")
    if shot==1:
        reach=math.sin(math.pi*min(1,p/.8))
        hx=612+(control[0]+14-612)*reach;hy=338+(control[1]+34-338)*reach
        d.line((641,360,hx,hy),fill="#ecbca0",width=31)
        d.ellipse((hx-17,hy-18,hx+16,hy+17),fill="#f1c4a6")
        d.line((hx-4,hy-5,hx-14,hy-34),fill="#f1c4a6",width=11)
    if shot==2:
        glow=Image.new("RGB",image.size,"#deb565")
        image=Image.blend(image,glow,.14*ease(p))
    label(image,["POV: uma porta esquecida","A luz responde ao seu toque","O lugar volta a respirar"][shot],"02 / POV / ESTUFA DA AURORA")
    return image


def product_frame(shot,p,n,raw=False):
    image=Image.new("RGB",(W,H),"#172533");d=ImageDraw.Draw(image)
    if raw:
        d.rectangle((0,208,W,H),fill="#776d63")
        for x in range(-50,700,80):d.line((x,208,x+35,H),fill="#8b8075",width=2)
    else:
        for y in range(H):
            shade=round(22+13*(y/H));d.line((0,y,W,y),fill=(shade,shade+12,shade+22))
    if shot==0:center=(360,184);scale=71;yaw=-.5+.7*ease(p)
    elif shot==1:center=(405,177);scale=96;yaw=.2+.4*ease(p)
    else:center=(370,186);scale=72;yaw=.55-.35*ease(p)
    if raw and shot==1:center=(425,177);scale=145
    d.ellipse((center[0]-110,246,center[0]+110,264),fill="#101c25")
    texture=Image.new("RGB",(140,210),"#e2b45e");td=ImageDraw.Draw(texture)
    td.rounded_rectangle((18,17,122,90),radius=13,fill="#fff0b4")
    td.text((20,151),"LUME" if not raw else "ESTUDO",font=font(21,True),fill="#433c38")
    draw_device(image,(1.3,1.95,.38),center,scale,yaw,-.07,"#d3a654",texture)
    d=ImageDraw.Draw(image)
    if not raw:
        phrases=["Um ponto de luz.","Uma ideia acende outra.","Imagine a sua versão."]
        reveal=ease(min(1,p/.35))
        d.multiline_text((32,115+round(18*(1-reveal))),textwrap.fill(phrases[shot],16),font=font(24,True),fill="#ece7d5",spacing=8)
        if shot==1:
            for i in range(3):
                x=72+i*80;y=228+10*math.sin(math.pi*p+i)
                d.ellipse((x-4,y-4,x+4,y+4),fill="#e3bc76")
                if i:d.line((x-72,y,x-8,y),fill="#4c6d7c",width=2)
        d.text((32,274),"MARCA FICTÍCIA / CONCEITO, SEM OFERTA",font=font(10),fill="#c7bca5")
        label(image,"LUME / um estudo de luz","03 / COMERCIAL / DIREÇÃO ORIGINAL")
    else:
        d.text((22,18),"BRUTO SINTÉTICO ORIGINAL / BANCADA",font=font(12,True),fill="#fff2d6")
        d.text((22,40),f"TOMADA {shot+1} / câmera virtual",font=font(10),fill="#fff2d6")
    return image


DEFINITIONS=[
 {"slug":"proposta-e-se-gravidade","title":"E se a gravidade fizesse uma pausa?","kind":"what-if",
  "idea":"Fábula visual original: Bia vê café e objetos flutuarem por sessenta segundos. Comédia de reação, não simulação científica.",
  "narration":["E se a gravidade tirasse uma folga?","Por um minuto, tudo ganha leveza.","Até o café pede licença para voltar."],
  "shots":["Plano médio: Bia percebe a caneca subindo e abre os braços.","Plano aberto: objetos flutuam, Bia ergue os pés e o contador avança.","Retorno: caneca pousa na mesa; Bia acomoda o corpo e sorri."],
  "camera":["Câmera frontal fixa para ler a surpresa.","Plano aberto contínuo com objetos em camadas.","Retorno ao eixo inicial; pausa para a reação."],
  "bible":"Bia: cabelo escuro curto, blusa azul, calça ocre e pele pêssego; silhueta e roupa iguais nas três cenas. Quarto azul, mesa de madeira e caneca creme. Regra fantástica: flutuação controlada durante uma pausa imaginária da gravidade; não contém afirmação científica. Narração fora de quadro; personagem não fala, logo não há lip sync fictício.",
  "remaining":"Anatomia e atuação refinadas, rig de personagem, gestos com peso, câmera e iluminação de entrega; substituir voz-guia por narração aprovada e revisar sincronização por palavra.",
  "reference":"https://www.youtube.com/watch?v=EqkRVbaBxtg"},
 {"slug":"proposta-pov-estufa","title":"POV: a estufa da aurora","kind":"pov",
  "idea":"Uma caminhada em primeira pessoa encontra uma estufa esquecida. O toque abre a porta e devolve luz ao lugar; tom curioso e acolhedor, sem terror.",
  "narration":["Você encontrou uma estufa esquecida.","A luz responde ao seu toque.","E o lugar volta a respirar."],
  "shots":["Caminhada: grade do chão e paredes se aproximam em perspectiva.","Interação: mão alcança o controle; as folhas da porta se abrem.","Revelação: câmera atravessa a entrada e encontra plantas ao amanhecer."],
  "camera":["Perspectiva a 1,6 unidades de altura, avanço e pequeno bob de caminhada.","Avanço reduzido; mão em primeiro plano e câmera concentra na porta.","Travelling para dentro com aumento gradual de luz quente."],
  "bible":"Cenário procedural: corredor verde escuro, porta dupla, vasos terracota e folhas verdes. Coordenadas em unidades arbitrárias; câmera a 1,6 unidades, perspectiva projetada por CPU. Mão estilizada em overlay 2D; plantas são formas orientadas no espaço. O mesh e a câmera são protótipos, sem PBR, DOF ou colisão física.",
  "remaining":"Cenário e mãos com geometria detalhada, interação física, abertura mais natural, luz volumétrica, foley real e revisão de imersão. Preservar o formato POV acolhedor.",
  "reference":"https://vimeo.com/829120770"},
 {"slug":"proposta-comercial-lume","title":"Lume — uma ideia acende outra","kind":"commercial",
  "idea":"Comercial conceitual original de uma pequena luminária fictícia Lume; produto procedural e mensagens sem preço, prazo ou função comercial comprovada.",
  "narration":["Toda ideia começa com um ponto de luz.","Lume. Uma ideia acende outra.","Imagine a sua versão."],
  "shots":["Revelação do volume e janela luminosa; tipografia entra com acomodação.","Produto em maior escala; pontos e linhas conectam a mensagem.","Hero shot com movimento mais lento e chamada conceitual legível."],
  "camera":["Rotação de malha equivalente a pequeno movimento orbital.","Mudança de escala para detalhe e continuidade do mesmo produto.","Retorno a composição aberta com texto e produto em equilíbrio."],
  "bible":"Lume é marca e produto fictícios criados para este animatic. Cuboide ocre com área creme e nome LUME; mesma proporção e textura nos três planos. Paleta azul petróleo, ocre e creme; tipografia DejaVu Sans. Não é produto disponível para compra, não há oferta nem promessa técnica. Sombreado Lambert/projeção CPU não são material PBR.",
  "remaining":"Definir marca/produto reais com evidências, melhorar modelagem e materiais, luz/reflexos físicos, desenho sonoro e direção de voz profissional. CTA atual é conceitual, não comercial.",
  "reference":"https://www.youtube.com/channel/UCoSvlWS5XcwaSzIcbuJ-Ysg"},
 {"slug":"proposta-edicao-bancada","title":"Bancada — do bruto ao detalhe","kind":"raw-edit",
  "idea":"Edição de material bruto sintético original: três tomadas de uma peça geométrica numa bancada; seleção de trechos, reenquadramento pré-produzido, continuidade, voz e legendas.",
  "narration":["Primeiro, encontre o gesto.","Depois, aproxime o olhar.","Termine no detalhe que fica."],
  "shots":["Selecionar o trecho estável da tomada geral, removendo a preparação inicial.","Corte para detalhe do mesmo objeto, usando tomada mais próxima.","Encerrar em plano de conjunto com uma pausa para leitura."],
  "camera":["Plano geral da bancada; entrada em 1s do bruto.","Detalhe; entrada em 7s do bruto.","Hero aberto; entrada em 14s do bruto."],
  "bible":"Objeto ocre com frente creme e inscrição ESTUDO, sempre o mesmo ID e proporções. Bancada cinza quente, câmera virtual e luz ilustrativa. Bruto gerado pelo script local, não captado por câmera nem fornecido por cliente. O arquivo bruto completo permanece no catálogo e nunca é sobrescrito pela edição.",
  "remaining":"Receber vídeo bruto real para demonstrar transcrição, seleção semântica, remoção de silêncio, cor de câmera e tratamento de fala. Este teste demonstra montagem real sobre um original sintético, sem alegar análise de uma filmagem inexistente.",
  "reference":"https://helpx.adobe.com/premiere-pro/using/trimming-clips1.html"}
]


def build(definition, base, voice):
    project=Path(cli("init",definition["slug"],"--base",base,"--title",definition["title"],"--idea",definition["idea"])["project"])
    records=[]
    with tempfile.TemporaryDirectory(prefix="studio-demo-assets-") as temp:
        work=Path(temp)
        durations=[]
        for index,text in enumerate(definition["narration"],1):
            path=work/f"voice-{index}.wav"
            seconds=voice.write(text,path)
            count=max(72,math.ceil((seconds+.45)*FPS))
            durations.append(count)
            records.append(cli("add-asset",project,path,"--id",f"voice-{index}","--kind","audio",
                "--source","synthetic: eSpeak NG pt-br, local guide voice, scripts/build_demonstratives.py",
                "--license","Synthetic guide; no cloned voice; review before commercial use"))
        total=sum(durations)
        bed=work/"bed.wav";audio_signal(bed,total/FPS,"bed")
        cli("add-asset",project,bed,"--id","music-guide","--kind","audio","--source","procedural original sine chord; scripts/build_demonstratives.py","--license","Original studio demonstration signal")
        hit=work/"hit.wav";audio_signal(hit,.22,"hit")
        cli("add-asset",project,hit,"--id","sfx-guide","--kind","audio","--source","procedural original decaying pulse; scripts/build_demonstratives.py","--license","Original studio demonstration signal")
        if definition["kind"]=="raw-edit":
            raw=work/"raw-bancada.mp4"
            def draw_raw(p,n):
                second=n/FPS
                shot=0 if second<6 else 1 if second<13 else 2
                local=(second-[0,6,13][shot])/[6,7,7][shot]
                image=product_frame(shot,local,n,raw=True)
                if second<1:ImageDraw.Draw(image).text((210,160),"PREPARAÇÃO",font=font(26,True),fill="#ffffff")
                return image
            encode(raw,FPS*20,draw_raw)
            cli("add-asset",project,raw,"--id","raw-bancada","--kind","video","--source","procedural original unedited 20s take, generated locally by scripts/build_demonstratives.py","--license","Original studio synthetic source; no third-party footage")
        scenes=[];events=[];cursor=0
        for index,count in enumerate(durations):
            identifier=f"s{index+1:02}"
            if definition["kind"]=="raw-edit":
                asset="raw-bancada";source_in=[24,168,336][index]
                if source_in+count>FPS*20:raise ValueError("Guide voice exceeds raw source handle")
            else:
                path=work/f"{identifier}.mp4"
                frame=gravity_frame if definition["kind"]=="what-if" else pov_frame if definition["kind"]=="pov" else product_frame
                encode(path,count,lambda p,n,i=index,frame=frame:frame(i,p,n))
                asset=f"visual-{index+1}";source_in=0
                cli("add-asset",project,path,"--id",asset,"--kind","video","--source",f"procedural original {definition['kind']} animatic scene {identifier}; scripts/build_demonstratives.py","--license","Original studio synthetic demonstration")
            scenes.append({"id":identifier,"start_frame":cursor,"end_frame":cursor+count,"source":"video","asset_id":asset,"source_in_frame":source_in})
            cue_progress=(.72 if index==2 else .5) if definition["kind"]=="what-if" else .4 if definition["kind"]=="pov" and index==1 else .35 if definition["kind"]=="commercial" else .5
            cue_frame=cursor+math.ceil((count-1)*cue_progress)
            events.extend([
                {"id":f"voice-{index+1}","kind":"narration","start_frame":cursor+3,"end_frame":cursor+count-3,"scene_id":identifier,"asset_id":f"voice-{index+1}","params":{"gain_db":-3}},
                {"id":f"caption-{index+1}","kind":"subtitle","start_frame":cursor,"end_frame":cursor+count,"scene_id":identifier,"params":{"text":textwrap.fill(definition['narration'][index],43)}},
                {"id":f"cue-{index+1}","kind":"sfx","start_frame":cue_frame,"end_frame":cue_frame+5,"scene_id":identifier,"asset_id":"sfx-guide","params":{"gain_db":-12}}
            ])
            cursor+=count
        # Speech event is limited to actual guide samples, without stretching.
        for i,record in enumerate(records):
            meta=cli("probe",project/record["path"])
            speechframes=math.floor(float(meta["format"]["duration"])*FPS)
            events[3*i]["end_frame"]=events[3*i]["start_frame"]+speechframes
        events.append({"id":"music-guide","kind":"music","start_frame":0,"end_frame":total,"asset_id":"music-guide","params":{"gain_db":-10}})
        timeline={"schema_version":"1.0","project_id":definition["slug"],"fps":FPS,"resolution":{"width":W,"height":H},"duration_frames":total,"scenes":scenes,"events":events}
        (project/"timeline.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+"\n")
    (project/"SCRIPT.md").write_text("# Roteiro proposto — não aprovado\n\n"+"\n\n".join(f"## {i+1}. {definition['shots'][i]}\n\nNarração-guia fora de quadro: {text}\n\nCâmera: {definition['camera'][i]}" for i,text in enumerate(definition["narration"]))+"\n")
    (project/"STORY_BIBLE.md").write_text("# Story Bible — proposta\n\n"+definition["bible"]+"\n\nRegras comuns: preservar IDs, proporções e paleta. Voz-guia sintética pt-br, sem clonagem; música e cues originais de engenharia. Áudio não foi avaliado por audição direta nesta sessão.\n")
    with (project/"PROJECT.md").open("a") as output:
        output.write(f"\n## Briefing proposto\n\nObjetivo: revisar uma proposta original do formato {definition['kind']} antes da produção definitiva. Público: usuário e revisores do estúdio; plataforma de entrega final ainda a decidir. Preview horizontal {W}×{H}, {FPS}fps, {total/FPS:.2f}s. Mensagem: {definition['idea']}\n\nOrçamento de serviço: nenhum serviço pago. Recursos locais CPU, Pillow, FFmpeg e biblioteca eSpeak NG instalada. Qualidade: animatic, sem alegação de acabamento final.\n\n## Pendências para final\n\n{definition['remaining']}\n")
    (project/"REFERENCES.md").write_text(f"# Pesquisa e limites\n\nConsulta em 2026-12-07. Candidato externo localizado: {definition['reference']}. A consulta confirmou somente metadados ou página de referência; não houve download, medição de retenção, inspeção quadro a quadro ou audição do vídeo. Não declarar alto desempenho sem dados.\n\nReferências operacionais consultadas: conhecimento/motion-design/TECNICAS.md, conhecimento/product-animation/GEOMETRIA-E-LUZ.md e STUDIO.md. Os estudos creditados em MOTION_GRAPHICS_PROMPTS.md orientam técnica sem copiar assets, marcas ou sequências.\n\nNão há três a cinco vídeos com análise audiovisual completa nesta proposta; essa pesquisa permanece pendente antes da produção definitiva. Todos os visuais, texto, movimentos e sinais usados aqui são originais e procedurais. Nenhuma mídia externa foi incorporada.\n")
    (project/"DECISIONS.md").write_text("# Decisões da proposta\n\n- 2026-12-07 [codex]: produzir animatic original leve para revisão, sem aprovação ou exportação final.\n- Voz antes de animação: duração de cada plano vem da duração real da guia sintetizada, com margem; texto e legenda preservados.\n- eSpeak NG via biblioteca C instalada; CLI ausente. Usar guia pt-br sem alegar voz natural ou clonagem. API conferida em https://github.com/espeak-ng/espeak-ng/blob/master/src/include/espeak-ng/speak_lib.h.\n- Guardar fonte reprodutível em scripts/build_demonstratives.py; catálogo com origem/licença/checksum; vídeo bruto sintético permanece intacto quando aplicável.\n- Recursos 3D CPU usam perspectiva e malhas simples, sem afirmar PBR/DOF ou render Blender.\n")
    (project/"TASKS.md").write_text("# Revisão pendente\n\n- [x] Briefing, roteiro e Story Bible propostos\n- [x] Fonte original, voz-guia, mixagem e legendas de animatic\n- [x] Storyboard visual e preview técnico\n- [ ] Completar análise de 3–5 referências acessíveis e definir destino/público final\n- [ ] Revisão visual em resolução de entrega e audição humana\n- [ ] Aprovação explícita do usuário sobre o storyboard atual\n- [ ] Melhorias de atuação, materiais, voz e som descritas em PROJECT\n- [ ] Produção definitiva e QC de entrega após aprovação\n")
    return finish(project,definition)


def finish(project,definition):
    """Publish a fresh preview; original media and prior render versions survive."""
    timeline=json.loads((project/"timeline.json").read_text())
    total=timeline["duration_frames"];scenes=timeline["scenes"];events=timeline["events"]
    cli("validate",project)
    rendered=cli("render",project)
    source=Path(rendered["output"])
    stable=project/"previews/animatic.mp4";shutil.copyfile(source,stable)
    for extension in ("qc.json","srt","vtt"):
        shutil.copyfile(source.with_suffix("."+extension),stable.with_suffix("."+extension))
    keydir=project/"storyboard/keyframes";keydir.mkdir(exist_ok=True)
    sheet=Image.new("RGB",(W,3*220),"#111d27");sd=ImageDraw.Draw(sheet)
    for index,scene in enumerate(scenes):
        frame=scene["start_frame"]+round((scene["end_frame"]-scene["start_frame"])*.58)
        key=keydir/f"{scene['id']}.png"
        temporary_key=project/"previews"/f"key-{uuid.uuid4().hex}.png"
        subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-ss",str(frame/FPS),"-i",str(stable),"-frames:v","1","-vf","scale=320:180","-threads","1",str(temporary_key)],check=True)
        temporary_key.replace(key)
        with Image.open(key) as original:sheet.paste(original,(12,index*220+23))
        sd.text((348,index*220+34),scene["id"]+f" / frame {frame}",font=font(15,True),fill="#f4e7ce")
        sd.multiline_text((348,index*220+67),textwrap.fill(definition["narration"][index],27),font=font(13),fill="#d7e3e9",spacing=5)
        sd.text((12,index*220+5),f"[{scene['start_frame']}, {scene['end_frame']}) / {FPS}fps",font=font(11),fill="#94b9c1")
    sheet.save(project/"storyboard/CONTACT_SHEET.png")
    rows=[]
    for i,s in enumerate(scenes):
        rows.append(f"| {s['id']} | [{s['start_frame']}, {s['end_frame']}) | {definition['shots'][i]} | {definition['camera'][i]} | {definition['narration'][i]} | cue sintético no frame {events[i*3+2]['start_frame']}; música baixa | ![{s['id']}](keyframes/{s['id']}.png) |")
    (project/"storyboard/STORYBOARD.md").write_text("# Storyboard para revisão — NÃO APROVADO\n\n"+definition["title"]+f" · {total/FPS:.2f}s · {W}×{H} · {FPS}fps.\n\n[Assistir animatic](../previews/animatic.mp4) · [Contact sheet](CONTACT_SHEET.png) · [Roteiro](../SCRIPT.md) · [Story Bible](../STORY_BIBLE.md)\n\n| Cena | Frames | Ação/expressão/ambiente | Enquadramento/câmera | Narração e legenda | Som | Keyframe |\n|---|---|---|---|---|---|---|\n"+"\n".join(rows)+"\n\n## Direção e revisão\n\n"+definition["bible"]+"\n\nTransições: cortes motivados pela progressão; luz e objetos mantêm a identidade descrita. Os keyframes vieram do vídeo renderizado, não são imagens de uma campanha externa. Voz-guia e sinais sintéticos servem para tempo; audição e atuação final permanecem pendentes.\n\n## Para aprovação humana\n\nRevisar a ideia, ordem das cenas, intenção de câmera, textos e duração. Registrar ajustes desejados. Nenhuma autorização foi recebida ou registrada. "+definition["remaining"]+"\n")
    cli("checkpoint",project,"--agent","codex","--stage","preview","--summary",f"Proposta original com3 cenas, roteiro, Story Bible, keyframes e animatic narrado de{total/FPS:.2f}s; QC técnico passou. Sem revisão auditiva nem aprovação.","--next","Apresentar storyboard e animatic ao usuário, coletar ajustes; completar referências e só então registrar aprovação humana se recebida.")
    valid=cli("validate",project);qc=cli("qc",stable)
    if not valid["valid"] or not qc["passed"]:raise RuntimeError("Final technical check failed")
    if json.loads((project/"approvals.json").read_text())["approvals"]:raise RuntimeError("Unexpected approval")
    record={"project":str(project),"preview":str(stable),"storyboard":str(project/"storyboard/STORYBOARD.md"),"duration_frames":total,"fps":FPS,"resolution":[W,H],"qc_passed":qc["passed"],"approval":"pending","source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (project/"DEMO_RESULT.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(record,ensure_ascii=False),flush=True)
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=ROOT/"projetos")
    parser.add_argument("--only",choices=[d["kind"] for d in DEFINITIONS])
    args=parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFmpeg and FFprobe required")
    chosen=[d for d in DEFINITIONS if not args.only or d["kind"]==args.only]
    if any((args.base/d["slug"]).exists() for d in chosen):
        raise SystemExit("A destination project already exists; choose a new --base. Existing work is preserved.")
    voice=GuideVoice()
    for definition in chosen:build(definition,args.base,voice)


if __name__=="__main__":
    main()
