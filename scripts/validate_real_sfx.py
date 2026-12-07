#!/usr/bin/env python3
"""Experimento real de mixagem Real SFX com dois sons sintéticos autorais, sem modelos."""
import argparse
import array
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT=Path(__file__).resolve().parents[1]
UPSTREAM=ROOT/"ferramentas/vendor/real-sfx-edbefcbc3474"


def run(command,env=None):
    result=subprocess.run(command,env=env,capture_output=True,text=True,timeout=180)
    if result.returncode:
        raise RuntimeError(f"Processo falhou: {Path(command[0]).name}: {result.stderr[-1500:]}")
    return result.stdout


def validate(work):
    lock=json.loads((ROOT/"ferramentas/real-sfx-source.lock.json").read_text())
    for item in lock["files"]:
        path=UPSTREAM/item["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=item["sha256"]:
            raise ValueError("Source Real SFX ausente ou alterado; conferir lock e auditoria")
    private_ffmpeg=ROOT/"ferramentas/vendor/ffmpeg-imageio-0.6.0/bin/ffmpeg"
    if not private_ffmpeg.is_file():
        raise ValueError("Real SFX requer alimiter latency; instale FFmpeg7 privado com --tool ffmpeg-test")
    env=dict(os.environ,PATH=str(private_ffmpeg.parent)+os.pathsep+os.environ.get("PATH",""))
    version=run([str(private_ffmpeg),"-version"]).splitlines()[0]
    sound=work/"original-click.wav"
    # Ataque curto com decaimento exponencial, determinístico, sem som de terceiros.
    rate=48000
    samples=array.array("h",[round(10000*math.sin(2*math.pi*1300*i/rate)*math.exp(-i/(rate*.014))) for i in range(round(rate*.15))])
    with wave.open(str(sound),"wb") as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(rate);output.writeframes(samples.tobytes())
    video=work/"original-video.mp4"
    run(["ffmpeg","-v","error","-nostdin","-n","-f","lavfi","-i","color=c=0x192735:s=320x180:r=24",
        "-vf","drawbox=x=140:y=70:w=40:h=40:color=white:t=fill:enable='eq(n,12)+eq(n,36)'",
        "-t","2","-an","-c:v","libx264","-threads","2","-pix_fmt","yuv420p",str(video)],env)
    config=work/"config.json"
    config.write_text(json.dumps({"libraries":[],"uisfx":{"path":str(work/"no-uisfx"),"default_pack":"studio"},"index_path":str(work/"index.json")}))
    (work/"index.json").write_text(json.dumps({"count":0,"sounds":[]}))
    cue_file=work/"cues.json"
    cue_file.write_text(json.dumps({"video":str(video),"keep_audio":"no","cues":[
        {"t":.5,"label":"frame12","file":str(sound),"role":"click","anchor":"peak","gain_db":-6},
        {"t":1.5,"label":"frame36","file":str(sound),"role":"click","anchor":"peak","gain_db":-6}]}))
    env.update(REAL_SFX_CONFIG=str(config),REAL_SFX_INDEX=str(work/"index.json"),REAL_SFX_TASTE=str(work/"taste.json"))
    output=work/"result.mp4"
    log=run([sys.executable,str(UPSTREAM/"scripts/mix.py"),str(cue_file),"--out",str(output),
        "--no-tonal-fit","--no-match-layer","--no-loudnorm"],env)
    resolved=work/"result_resolved_cues.json"
    track=work/"result_sfx_track.wav"
    verification=json.loads(run([sys.executable,str(UPSTREAM/"scripts/verify.py"),str(resolved),str(track),"--json"],env))
    metadata=json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(output)]))
    kinds={stream["codec_type"] for stream in metadata["streams"]}
    if kinds!={"video","audio"} or verification["bad"]!=0:
        raise ValueError("Prova Real SFX falhou em streams ou sincronização")
    judged=[row for row in verification["rows"] if row.get("judged")]
    if len(judged)!=2 or not all(row.get("ok") for row in judged):
        raise ValueError("Dois eventos sonoros precisam ser mensuráveis e sincronizados")
    run(["ffmpeg","-v","error","-nostdin","-i",str(output),"-f","null","-"],env)
    return {"passed":True,"commit":lock["commit"],"ffmpeg":version,"source_subset_files":len(lock["files"]),
        "fixture":{"origin":"Sons e vídeo sintéticos autorais criados pelo script; não são gravações reais de Foley",
            "duration":2,"fps":24,"frames":48,"cue_frames":[12,36],"cue_seconds":[.5,1.5]},
        "verification":verification,"output_bytes":output.stat().st_size,"sfx_track_bytes":track.stat().st_size,
        "output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"runtime_log":log[-2500:],
        "limitations":["Valida motor de mixagem e alinhamento; não valida seleção de Foley real, naturalidade ou audição.",
            "Nenhuma biblioteca externa de SFX, uisfx, YAMNet, ONNX ou pacote opcional foi instalado.",
            "Subset scripts sem instalação da skill upstream (frontmatter YAML defeituoso); nenhuma modificação de source.",
            "Nenhum storyboard ou vídeo final de produção foi aprovado por esse teste."]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="studio-real-sfx-") as temp:
        result=validate(Path(temp))
    text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.report:
        with args.report.open("x",encoding="utf-8") as stream:
            stream.write(text)
    print(text,end="")


if __name__=="__main__":
    main()
