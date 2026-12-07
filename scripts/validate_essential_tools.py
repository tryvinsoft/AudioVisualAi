#!/usr/bin/env python3
"""Prova real reproduzível: Whisper PT CC0 + yt-dlp em HTTP exclusivamente local."""
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from core.studio.adapters import whisper_cpp_transcribe,ytdlp_metadata,ytdlp_download,installed_tools


def normalized_words(value):
    text="".join(c for c in unicodedata.normalize("NFD",value.lower()) if unicodedata.category(c)!="Mn")
    return re.findall(r"[a-z0-9]+",text)


def word_error_rate(expected,actual):
    a,b=normalized_words(expected),normalized_words(actual)
    previous=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        current=[i]
        for j,y in enumerate(b,1):
            current.append(min(previous[j]+1,current[j-1]+1,previous[j-1]+(x!=y)))
        previous=current
    return previous[-1]/max(1,len(a))


def fixture(download=False):
    metadata=json.loads((ROOT/"ferramentas/fixtures.json").read_text())["portuguese_human_cc0"]
    path=ROOT/metadata["path"]
    if not path.exists():
        if not download:
            raise ValueError("Fixture CC0 ausente; habilite --download-cc0 para baixar apenas 40 KB")
        path.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(metadata["url"],headers={"User-Agent":"AI-Video-Studio/0.1"}),timeout=30) as response:
            data=response.read(100_001)
        if len(data)!=metadata["bytes"] or hashlib.sha1(data).hexdigest()!=metadata["sha1_from_source"] or hashlib.sha256(data).hexdigest()!=metadata["sha256"]:
            raise ValueError("Fixture diverge da origem CC0 fixada")
        with path.open("xb") as stream:
            stream.write(data)
    if path.stat().st_size!=metadata["bytes"] or hashlib.sha1(path.read_bytes()).hexdigest()!=metadata["sha1_from_source"] or hashlib.sha256(path.read_bytes()).hexdigest()!=metadata["sha256"]:
        raise ValueError("Fixture local alterada")
    return path,metadata


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,format,*args):
        pass


def validate_ytdlp(work):
    source=work/"source"
    source.mkdir()
    media=source/"studio-original.mp4"
    subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-f","lavfi","-i","testsrc2=s=160x90:r=24",
        "-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","1","-c:v","libx264","-threads","2",
        "-pix_fmt","yuv420p","-c:a","aac",str(media)],check=True,timeout=30)
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=str(source)))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        url=f"http://127.0.0.1:{server.server_port}/{media.name}"
        metadata=ytdlp_metadata(url,allow_loopback=True)
        download=ytdlp_download(url,work/"download",authorized=True,allow_loopback=True,max_filesize="1M")
        copied=Path(download["files"][0])
        original_sha=hashlib.sha256(media.read_bytes()).hexdigest()
        downloaded_sha=hashlib.sha256(copied.read_bytes()).hexdigest()
        if original_sha!=downloaded_sha:
            raise ValueError("Download local não preservou os bytes")
        return {"passed":True,"extractor":metadata.get("extractor"),"id":metadata.get("id"),
            "source":"Fixture audiovisual sintética autoral via 127.0.0.1; nenhuma plataforma externa",
            "bytes":media.stat().st_size,"sha256_original":original_sha,"sha256_downloaded":downloaded_sha,
            "limitations":["Não valida YouTube/TikTok/Instagram nem autenticação/cookies/DRM/extractors remotos."]}
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def validate_whisper(work,speech):
    audio,metadata=speech
    start=time.perf_counter()
    output=whisper_cpp_transcribe(audio,work/"transcription",threads=2)
    elapsed=time.perf_counter()-start
    value=json.loads(output.read_text())
    wer=word_error_rate(metadata["expected_text"],value["text"])
    if wer!=0 or value["language"]!="pt":
        raise ValueError("Fixture humana PT não foi reconhecida exatamente após normalizar pontuação")
    return {"passed":True,"backend":"whisper.cpp1.9.6/tiny-multilingual/CPU2threads",
        "expected_text":metadata["expected_text"],"actual_text":value["text"],"normalized_wer":wer,
        "reference_word_count":len(normalized_words(metadata["expected_text"])),
        "seconds":round(elapsed,3),"duration":value["duration"],"segments":value["segments"],
        "formats":["transcript.json","transcription.json","transcription.txt","transcription.srt","transcription.vtt"],
        "fixture":metadata,"limitations":["Duas palavras não validam acurácia geral, diarização ou alinhamento por palavra.",
            "Tiny falhou num experimento separado com eSpeak PT de 11,6s; não indicado como transcrição automática sem revisão.",
            "Áudio não foi escutado pelo agente; comparação textual/temporal objetiva."]}


def main():
    import argparse
    from datetime import datetime,timezone
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-cc0",action="store_true")
    parser.add_argument("--report",type=Path,help="Novo JSON de evidência, sem sobrescrever")
    args=parser.parse_args()
    speech=fixture(args.download_cc0)
    with tempfile.TemporaryDirectory(prefix="studio-essential-validation-") as temp:
        work=Path(temp)
        results={"tested_at":datetime.now(timezone.utc).isoformat(),"runtime":installed_tools(),
            "whisper":validate_whisper(work,speech),"yt_dlp":validate_ytdlp(work)}
    text=json.dumps(results,ensure_ascii=False,indent=2)+"\n"
    if args.report:
        with args.report.open("x",encoding="utf-8") as stream:
            stream.write(text)
    print(text,end="")


if __name__=="__main__":
    main()
