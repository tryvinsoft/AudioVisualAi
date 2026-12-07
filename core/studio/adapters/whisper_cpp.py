"""Transcrição CPU leve via whisper.cpp fixado; sem PyTorch ou downloads implícitos."""
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
from .local_tools import ROOT, _tool, _run
from .services import AdapterError

TINY_MODEL = ROOT / "ferramentas/models/whisper/ggml-tiny.bin"
TINY_SHA256 = "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21"


def _words(transcription,duration):
    """Junta tokens em palavras com tempo estimado e confiança média."""
    words=[]
    for segment in transcription:
        fresh=True
        for token in segment.get("tokens",[]):
            text=token["text"]
            if text.startswith("[_") or not text:
                continue
            start,end=token["offsets"]["from"]/1000,token["offsets"]["to"]/1000
            if fresh or text.startswith(" ") or not words:
                words.append({"text":text,"start":start,"end":end,"p":[token.get("p",0)]})
            else:
                words[-1]["text"]+=text
                # Pontuação herda silêncio; não deve alongar a palavra.
                if re.search(r"\w",text) or "\udc80"<=text[:1]<="\udcff":
                    words[-1]["end"]=end
                    words[-1]["p"].append(token.get("p",0))
            fresh=False
    result=[]
    for word in words:
        text=word["text"].encode("utf-8","surrogateescape").decode("utf-8","replace").strip()
        if text:
            start=min(word["start"],duration)
            result.append({"text":text,"start":start,"end":min(duration,max(start,word["end"])),"p":round(sum(word["p"])/len(word["p"]),3)})
    return result


def whisper_cpp_transcribe(audio, output_dir, *, model_path=None, language="pt", threads=2, timeout=300):
    """JSON normalizado, TXT, SRT, VTT e JSON bruto em diretório novo exclusivo.

    O modelo padrão multilíngue tiny deve ter sido instalado explicitamente pelo
    instalador versionado. Caminhos de modelos customizados nunca são baixados.
    Timestamps de segmentos são estimativas; revisão de legenda é necessária.
    """
    source=Path(audio).resolve(strict=True)
    model=Path(model_path).resolve(strict=True) if model_path else TINY_MODEL
    if not source.is_file() or source.stat().st_size>100*1024**2:
        raise ValueError("Áudio deve ser arquivo local de até 100 MiB")
    if not model.is_file() or model.suffix!=".bin":
        raise AdapterError("Modelo ggml .bin local ausente; execute instalação explícita")
    if model_path is None:
        h=hashlib.sha256()
        with model.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""):
                h.update(chunk)
        if h.hexdigest()!=TINY_SHA256:
            raise AdapterError("Checksum do modelo tiny divergente")
    if not isinstance(language,str) or not re.fullmatch(r"[a-z]{2,3}|auto",language):
        raise ValueError("Use código de idioma, por exemplo pt")
    if ".en." in model.name and language!="en":
        raise ValueError("Modelo .en não serve para transcrição em português")
    if isinstance(threads,bool) or not isinstance(threads,int) or not 1<=threads<=4:
        raise ValueError("Use entre 1 e 4 threads")
    if isinstance(timeout,bool) or not isinstance(timeout,(int,float)) or not 0<timeout<=600:
        raise ValueError("timeout deve estar entre 0 e 600 segundos")
    executable=_tool("whisper-cli")
    ffmpeg=_tool("ffmpeg")
    ffprobe=_tool("ffprobe")
    info=json.loads(_run([ffprobe,"-v","error","-show_format","-of","json",str(source)],30))
    duration=float(info.get("format",{}).get("duration",0))
    if not math.isfinite(duration) or not 0<duration<=600:
        raise ValueError("Áudio deve ter duração conhecida de até 600 segundos")
    target=Path(output_dir).resolve()
    target.mkdir(parents=True,exist_ok=False)
    prefix=target/"transcription"
    with tempfile.TemporaryDirectory(prefix=".whisper-",dir=target) as temp:
        prepared=Path(temp)/"input.wav"
        _run([ffmpeg,"-v","error","-nostdin","-n","-i",str(source),"-ar","16000","-ac","1","-c:a","pcm_s16le",str(prepared)],60)
        _run([executable,"-m",str(model),"-f",str(prepared),"-l",language,"-t",str(threads),
            "-ng","-otxt","-osrt","-ovtt","-ojf","-of",str(prefix)],timeout)
    raw=prefix.with_suffix(".json")
    try:
        # Um token pode conter só parte de um caractere UTF-8; a palavra junta recompõe.
        value=json.loads(raw.read_text(encoding="utf-8",errors="surrogateescape"))
        segments=[]
        previous_end=0.0
        for index,item in enumerate(value["transcription"]):
            start,end=item["offsets"]["from"]/1000,item["offsets"]["to"]/1000
            if not 0<=start<end<=duration+1 or start<previous_end:
                raise ValueError("Timestamps inconsistentes")
            segments.append({"id":index,"start":start,"end":end,"text":item["text"].strip()})
            previous_end=end
        if not segments or not any(s["text"] for s in segments):
            raise ValueError("Transcrição vazia")
        words=_words(value["transcription"],duration)
        normalized={"backend":"whisper.cpp","language":value["result"]["language"],
            "text":" ".join(s["text"] for s in segments),"segments":segments,"words":words,"duration":duration,
            "raw_json":raw.name,"model":model.name,"timestamps":"estimated_words"}
        for extension in ("txt","srt","vtt"):
            if not prefix.with_suffix("."+extension).is_file():
                raise ValueError("Formato de saída ausente")
    except (OSError,ValueError,KeyError,TypeError) as exc:
        raise AdapterError("Whisper.cpp não gerou transcrição/timestamps válidos") from None
    output=target/"transcript.json"
    with output.open("x",encoding="utf-8") as stream:
        json.dump(normalized,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    return output
