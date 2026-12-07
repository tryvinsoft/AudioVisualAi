"""Rasterização procedural CPU e codificação FFmpeg por pipe RGB, sem shell."""
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from PIL import Image
from . import scenes

ALIASES={"software-reference-ad":"software-advertisement","premium-product-3d":"product-3d"}
PALETTES={
    "editorial-documentary":["#eee9de","#20252b","#d29a36"],
    "ecommerce-commercial":["#f4ecd7","#242a35","#427b67"],
    "software-advertisement":["#e9edf4","#17253a","#396dcb"],
    "product-3d":["#e7ebee","#253448","#517294"],
}


def normalize_spec(spec):
    if not isinstance(spec,dict) or set(spec)-{"template","title","palette","motion_blur","product","claims","duration"}:
        raise ValueError("Spec motion inválida ou com campos sem implementação")
    template=ALIASES.get(spec.get("template"),spec.get("template"))
    if template not in PALETTES:
        raise ValueError("Template motion desconhecido")
    title=spec.get("title","Estudo de motion design")
    if not isinstance(title,str) or not title.strip() or len(title)>120:
        raise ValueError("title deve conter 1–120 caracteres")
    palette=spec.get("palette",PALETTES[template])
    import re
    if not isinstance(palette,list) or not 3<=len(palette)<=5 or any(not isinstance(c,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",c) for c in palette):
        raise ValueError("palette deve conter 3–5 cores #RRGGBB")
    blur=spec.get("motion_blur",1)
    if isinstance(blur,bool) or not isinstance(blur,int) or not 1<=blur<=4:
        raise ValueError("motion_blur deve ser 1–4 amostras temporais")
    product=spec.get("product",{"label":"Produto conceitual","kind":"card"})
    if not isinstance(product,dict) or set(product)-{"label","kind"}:
        raise ValueError("product aceita somente label e kind")
    product={"label":product.get("label","Produto conceitual"),"kind":product.get("kind","card")}
    if product["kind"] not in {"card","phone","laptop"} or not isinstance(product["label"],str) or not product["label"].strip() or len(product["label"])>60:
        raise ValueError("product requer label de até 60 caracteres e kind card/phone/laptop")
    claims=spec.get("claims",[])
    if not isinstance(claims,list) or len(claims)>1:
        raise ValueError("Preview aceita no máximo uma claim curta com fonte")
    for claim in claims:
        if not isinstance(claim,dict) or set(claim)!={"text","source"} or any(not isinstance(v,str) or not v.strip() for v in claim.values()) or len(claim["text"])>140:
            raise ValueError("claim requer text (até 140 caracteres) e source verificável")
    result={"template":template,"title":title,"palette":list(palette),"motion_blur":blur,
        "product":product,"claims":[dict(c) for c in claims]}
    if "duration" in spec:
        duration=spec["duration"]
        if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or not 0<duration<=30:
            raise ValueError("duration deve estar entre 0 e 30 segundos")
        result["duration"]=duration
    return result


def render_motion_frame(spec,width,height,index,frames):
    """Frame RGB reproduzível; útil para storyboard, inspeção e testes."""
    spec=normalize_spec(spec)
    if frames<1 or not 0<=index<frames:
        raise ValueError("Índice de frame fora do intervalo")
    samples=spec["motion_blur"]
    result=None
    for n in range(samples):
        offset=((n+.5)/samples-.5)*.65
        progress=max(0,min(frames-1,index+offset))/max(1,frames-1)
        item=scenes.frame(spec,width,height,progress).convert("RGB")
        result=item if result is None else Image.blend(result,item,1/(n+1))
    return result


def render_motion_clip(spec,output,width,height,fps,frames):
    """Cria MP4 silencioso; timeline principal é responsável por voz, SFX e mixagem.

    Sem overwrite, download, GPU, serviço pago ou processos de shell. Publica a
    saída somente após validar codec, resolução, FPS e quantidade de frames.
    """
    spec=normalize_spec(spec)
    values=(width,height,fps,frames)
    if any(isinstance(v,bool) or not isinstance(v,int) or v<1 for v in values):
        raise ValueError("Dimensões, FPS e frames devem ser inteiros positivos")
    if width%2 or height%2 or min(width,height)<32 or width*height>2_073_600 or fps>60 or frames/fps>30:
        raise ValueError("Motion CPU: dimensões pares >=32, até 1080p, 60fps e 30s por clip")
    if "duration" in spec and abs(spec["duration"]-frames/fps)>1/fps:
        raise ValueError("duration diverge da duração solicitada em frames")
    output=Path(output)
    if output.suffix.lower()!=".mp4":
        raise ValueError("Saída motion deve ser .mp4")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("Pasta de saída deve existir")
    ffmpeg,ffprobe=shutil.which("ffmpeg"),shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise ValueError("FFmpeg e FFprobe são obrigatórios")
    if shutil.disk_usage(output.parent).free<128*1024**2:
        raise ValueError("Menos de 128 MiB livres para o preview motion")
    timed_out=threading.Event()
    with tempfile.TemporaryDirectory(prefix=".motion-",dir=output.parent) as temp:
        target=Path(temp)/"clip.mp4"
        args=[ffmpeg,"-v","error","-nostdin","-n","-f","rawvideo","-pixel_format","rgb24",
            "-video_size",f"{width}x{height}","-framerate",str(fps),"-i","pipe:0","-an",
            "-frames:v",str(frames),"-c:v","libx264","-threads","2","-preset","ultrafast",
            "-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(target)]
        with tempfile.TemporaryFile() as log:
            process=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
            def expire():
                timed_out.set()
                if process.poll() is None:
                    process.kill()
            timer=threading.Timer(180,expire)
            timer.daemon=True
            timer.start()
            try:
                for i in range(frames):
                    if timed_out.is_set():
                        raise ValueError("Motion excedeu timeout de 180s")
                    process.stdin.write(render_motion_frame(spec,width,height,i,frames).tobytes())
                process.stdin.close()
                process.wait(timeout=180)
                if timed_out.is_set():
                    raise ValueError("Motion excedeu timeout de 180s")
                if process.returncode:
                    raise ValueError("FFmpeg recusou os frames motion")
            except (BrokenPipeError,subprocess.TimeoutExpired):
                raise ValueError("Codificação motion interrompida ou timeout excedido") from None
            finally:
                timer.cancel()
                if process.stdin and not process.stdin.closed:
                    try:
                        process.stdin.close()
                    except BrokenPipeError:
                        pass
                if process.poll() is None:
                    process.kill()
                process.wait()
        result=subprocess.run([ffprobe,"-v","error","-show_streams","-of","json",str(target)],capture_output=True,text=True,timeout=30,check=True)
        streams=json.loads(result.stdout)["streams"]
        video=next((s for s in streams if s["codec_type"]=="video"),{})
        if (video.get("width"),video.get("height"),video.get("codec_name"),int(video.get("nb_frames",-1)),Fraction(video.get("avg_frame_rate","0/1")))!=(width,height,"h264",frames,Fraction(fps)):
            raise ValueError("Clip motion falhou na inspeção técnica")
        subprocess.run([ffmpeg,"-v","error","-nostdin","-i",str(target),"-f","null","-"],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60,check=True)
        # Hardlink publica atomicamente e recusa arquivo criado por outro processo.
        os.link(target,output)
    hashes={str(i):hashlib.sha256(render_motion_frame(spec,width,height,i,frames).tobytes()).hexdigest() for i in sorted({0,frames//2,frames-1})}
    return {"output":str(output),"template":spec["template"],"frames":frames,"fps":fps,
        "resolution":{"width":width,"height":height},"silent":True,"frame_sha256":hashes,
        "spec_sha256":hashlib.sha256(json.dumps(spec,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        "limitations":["Preview procedural com recursos sintéticos; não é campanha aprovada.",
            "Geometria 3D com projeção perspectiva e shading Lambert; sem PBR, ray tracing ou DOF física.",
            "Narração, música e SFX devem ser adicionados como eventos da timeline."]}
