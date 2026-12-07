#!/usr/bin/env python3
"""Independent Portuguese phoneme/viseme fixture. No edits to productions."""
from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
import ctypes
import ctypes.util
import json
import math
from pathlib import Path
import subprocess
import sys
import wave

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from PIL import Image,ImageDraw
from scripts.build_demonstratives import encode,font,W,H,FPS
from core.studio.media import inspect_media


class Identifier(ctypes.Union):
    _fields_=[("number",ctypes.c_int),("name",ctypes.c_char_p),("string",ctypes.c_char*8)]


class Event(ctypes.Structure):
    _fields_=[("type",ctypes.c_int),("unique_identifier",ctypes.c_uint),
              ("text_position",ctypes.c_int),("length",ctypes.c_int),
              ("audio_position",ctypes.c_int),("sample",ctypes.c_int),
              ("user_data",ctypes.c_void_p),("id",Identifier)]


def phoneme_to_viseme(phoneme):
    """Explicit illustrative mapping, not a learned or language-complete rig."""
    plain=phoneme.strip("'.,%=:~0123456789")
    if not plain or plain.startswith("_"):return "rest"
    if plain in {"p","b","m"}:return "closed"
    if plain in {"f","v"}:return "labiodental"
    if plain in {"o","O","u","U","w"}:return "rounded"
    if plain in {"i","I","e","E","j"}:return "wide"
    if plain in {"a","A","6","V","@"}:return "open"
    return "narrow"


def capture(text,path):
    library=ctypes.util.find_library("espeak-ng")
    if not library:raise RuntimeError("Installed libespeak-ng and pt-br voice required")
    api=ctypes.CDLL(library)
    api.espeak_Initialize.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_char_p,ctypes.c_int]
    api.espeak_Initialize.restype=ctypes.c_int
    rate=api.espeak_Initialize(2,0,None,0x8000|1)  # synchronous retrieval + phoneme events
    if rate<=0:raise RuntimeError("eSpeak NG initialization failed")
    pcm=[];events=[]
    callback_type=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.POINTER(Event))
    def receive(samples,count,marks):
        if samples and count:pcm.append(ctypes.string_at(samples,count*2))
        if marks:
            for index in range(512):
                event=marks[index]
                if event.type==0:break
                if event.type==7:
                    label=bytes(event.id.string).split(b"\0",1)[0].decode("utf-8",errors="replace")
                    events.append({"time_ms":event.audio_position,"phoneme":label,"viseme":phoneme_to_viseme(label)})
        return 0
    callback=callback_type(receive)
    api.espeak_SetSynthCallback.argtypes=[callback_type];api.espeak_SetSynthCallback(callback)
    api.espeak_SetVoiceByName.argtypes=[ctypes.c_char_p]
    if api.espeak_SetVoiceByName(b"pt-br"):raise RuntimeError("pt-br voice missing")
    api.espeak_SetParameter.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_int]
    api.espeak_SetParameter(1,160,0);api.espeak_SetParameter(2,85,0)
    api.espeak_Synth.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint,ctypes.c_int,ctypes.c_uint,ctypes.c_uint,ctypes.c_void_p,ctypes.c_void_p]
    api.espeak_Synth.restype=ctypes.c_int
    data=ctypes.create_string_buffer(text.encode("utf-8"))
    if api.espeak_Synth(data,len(data),0,1,0,1,None,None):raise RuntimeError("Synthesis failed")
    signal=b"".join(pcm)
    if not signal or not events:raise RuntimeError("No PCM or phoneme landmarks returned")
    with wave.open(str(path),"wb") as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(rate);output.writeframes(signal)
    api.espeak_Terminate()
    return rate,array("h",signal),sorted(events,key=lambda e:e["time_ms"])


def selected_mark(marks,time_ms):
    index=bisect_right([event["time_ms"] for event in marks],time_ms)-1
    return index if index>=0 else None


def frame_schedule(marks,frames):
    indices=[selected_mark(marks,index/FPS*1000) for index in range(frames)]
    shown={index for index in indices if index is not None}
    errors=[math.ceil(e["time_ms"]*FPS/1000)/FPS*1000-e["time_ms"] for e in marks]
    return indices,{"fps":FPS,"frame_interval_ms":1000/FPS,
        "max_start_quantization_ms":max(errors,default=0),
        "phoneme_landmarks":len(marks),"landmarks_shown":len(shown),
        "landmarks_shorter_than_display_sampling":len(marks)-len(shown),
        "method":"A frame uses the last TTS phoneme whose audio_position is <= frame timestamp; future landmarks are never anticipated."}


def mouth(draw,center,viseme,energy):
    x,y=center;dark="#512f33";skin="#f1c7a3"
    if viseme in {"closed","rest"}:
        draw.line((x-18,y,x+18,y),fill=dark,width=4)
    elif viseme=="rounded":
        draw.ellipse((x-11,y-11,x+11,y+13),fill=dark,outline="#ca8f83",width=3)
    elif viseme=="labiodental":
        draw.rounded_rectangle((x-17,y-5,x+17,y+8),radius=4,fill=dark)
        draw.rectangle((x-15,y-4,x+15,y),fill="#fff3dc")
    else:
        width=27 if viseme=="wide" else 21
        height=9 if viseme=="wide" else 8 if viseme=="narrow" else 15
        height+=round(min(3,energy*40))
        draw.ellipse((x-width,y-height,x+width,y+height),fill=dark)
        draw.arc((x-width+3,y-height+1,x+width-3,y+height-1),195,345,fill="#fff3dc",width=3)


def build(output_dir,text):
    output_dir.mkdir(parents=True,exist_ok=False)
    rate,pcm,marks=capture(text,output_dir/"guide.wav")
    audio_duration=len(pcm)/rate
    frames=math.ceil((audio_duration+.3)*FPS)
    schedule,metrics=frame_schedule(marks,frames)
    levels=[]
    for n in range(frames):
        samples=pcm[round(n/FPS*rate):round((n+1)/FPS*rate)]
        levels.append(math.sqrt(sum(v*v for v in samples)/max(1,len(samples)))/32768)
    def draw_frame(p,n):
        image=Image.new("RGB",(W,H),"#172b3b");d=ImageDraw.Draw(image)
        mark=marks[schedule[n]] if schedule[n] is not None else {"phoneme":"_","viseme":"rest"}
        viseme="rest" if n/FPS>audio_duration else mark["viseme"]
        d.text((28,19),"LIP SYNC / FONEMAS TTS / FIXTURE INDEPENDENTE",font=font(13,True),fill="#91c9cb")
        d.rounded_rectangle((187,210,353,310),radius=32,fill="#6e8fcb")
        bob=round(2*math.sin(n/FPS*2.2))
        d.ellipse((196,63+bob,344,238+bob),fill="#f1c7a3")
        d.pieslice((190,49+bob,350,168+bob),180,350,fill="#29384a")
        for x in (239,300):d.ellipse((x-6,135+bob,x+6,147+bob),fill="#273044")
        d.line((270,151+bob,265,172+bob,277,172+bob),fill="#bb8b72",width=3)
        mouth(d,(270,194+bob),viseme,levels[n])
        d.text((391,89),"Fonema: "+mark["phoneme"],font=font(19,True),fill="#f1e4c9")
        d.text((391,123),"Visema: "+viseme,font=font(17),fill="#d4e1df")
        d.text((391,158),f"Frame {n} / {n/FPS:.3f}s",font=font(14),fill="#9eb9bf")
        d.text((391,190),f"RMS: {levels[n]:.4f}",font=font(14),fill="#9eb9bf")
        d.text((28,270),text,font=font(20,True),fill="#f4e8cf")
        for i,level in enumerate(levels):
            x=28+round(i/max(1,frames-1)*583)
            h=min(20,round(level*180))
            d.line((x,326-h,x,326),fill="#8ebdc4" if i!=n else "#f3cb78",width=2)
        d.text((28,339),"Guia sintética PT / visemas ilustrativos / sem clone ou personagem real",font=font(10),fill="#92acb7")
        return image
    encode(output_dir/"silent.mp4",frames,draw_frame)
    subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-i",str(output_dir/"silent.mp4"),"-i",str(output_dir/"guide.wav"),
        "-af","apad","-t",str(frames/FPS),"-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output_dir/"fixture.mp4")],check=True)
    qc=inspect_media(output_dir/"fixture.mp4",frames,FPS,(W,H))
    if not qc["passed"]:raise RuntimeError("Fixture technical QC failed")
    bilabials=[e for e in marks if e["viseme"]=="closed"]
    report={"text":text,"voice":"espeak-ng pt-br local synthetic guide","audio_sample_rate":rate,
        "audio_duration_seconds":audio_duration,"frames":frames,"resolution":[W,H],"quantization":metrics,
        "bilabial_closures":len(bilabials),"visemes":sorted({e['viseme'] for e in marks}),
        "landmarks":marks,"qc_passed":qc["passed"],"output":str(output_dir/"fixture.mp4"),
        "limitations":["Landmarks originate from the same synthesizer as the PCM; this is not independent forced-alignment accuracy against a recording.",
            "Phoneme-to-viseme mapping is a documented approximation; no detailed jaw, tongue or coarticulation model.",
            "Quantization measures scheduling error only, not human perceptual lip-sync quality. Short events may be skipped at24fps.",
            "RMS is measured from PCM and modulates vowel aperture lightly; mouth shape selection uses phoneme events rather than random opening.",
            "No direct auditory quality assessment or human character-animation approval was performed. Existing production storyboards were not changed."]}
    (output_dir/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    (output_dir/"qc.json").write_text(json.dumps(qc,ensure_ascii=False,indent=2)+"\n")
    sheet=Image.new("RGB",(640,4*190),"#142531")
    for row,viseme in enumerate(("closed","open","rounded","labiodental")):
        index=next((i for i,j in enumerate(schedule) if j is not None and marks[j]["viseme"]==viseme),None)
        if index is None:continue
        frame=draw_frame(index/max(1,frames-1),index)
        frame.resize((320,180)).save(output_dir/f"{viseme}.png")
        sheet.paste(frame.resize((320,180)),(0,row*190))
        ImageDraw.Draw(sheet).text((338,row*190+52),f"{viseme}\nframe {index}\nt={index/FPS:.3f}s",font=font(15),fill="#ece6d3")
    sheet.save(output_dir/"contact-sheet.png")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    parser.add_argument("--text",default="Bia, meu mapa move a boca.")
    args=parser.parse_args()
    if not args.text.strip() or len(args.text)>100:raise SystemExit("Use 1–100 characters for the short fixture")
    report=build(args.output_dir,args.text)
    print(json.dumps({k:v for k,v in report.items() if k not in {'landmarks','limitations'}},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
