#!/usr/bin/env python3
"""Instalação opt-in versionada de runtimes leves, sem sudo/pip/shell."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
LOCK=ROOT/"ferramentas/essential-tools.lock.json"
FLAGS=["-G","Ninja","-DCMAKE_BUILD_TYPE=Release","-DWHISPER_BUILD_TESTS=OFF",
    "-DWHISPER_BUILD_SERVER=OFF","-DWHISPER_CURL=OFF","-DWHISPER_BUILD_IS_DEV=OFF",
    "-DGGML_CUDA=OFF","-DGGML_OPENMP=OFF","-DGGML_OPENMP_FETCH=OFF",
    "-DGGML_NATIVE=OFF","-DGGML_CCACHE=OFF","-DBUILD_SHARED_LIBS=OFF"]


def sha(path):
    result=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            result.update(chunk)
    return result.hexdigest()


def ensure_download(item,download):
    path=ROOT/item["path"]
    if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
        raise ValueError("Destino não pode escapar do repositório")
    if not path.exists():
        if not download:
            return {"path":item["path"],"installed":False}
        if shutil.disk_usage(ROOT).free<512*1024**2:
            raise ValueError("Requer pelo menos 512 MiB livres antes de instalar")
        path.parent.mkdir(parents=True,exist_ok=True)
        fd,temp=tempfile.mkstemp(prefix=".download-",dir=path.parent)
        try:
            count=0
            with os.fdopen(fd,"wb") as output,urllib.request.urlopen(item["url"],timeout=60) as response:
                while chunk:=response.read(1024*1024):
                    count+=len(chunk)
                    if count>item["max_bytes"]:
                        raise ValueError("Download excede orçamento de bytes do lock")
                    output.write(chunk)
            if sha(Path(temp))!=item["sha256"]:
                raise ValueError("Checksum do download diverge do lock")
            os.link(temp,path)
        finally:
            Path(temp).unlink(missing_ok=True)
    if sha(path)!=item["sha256"]:
        raise ValueError(f"Checksum divergente: {item['path']}; preservar para inspeção")
    return {"path":item["path"],"installed":True,"bytes":path.stat().st_size,"sha256":item["sha256"]}


def build_whisper(archive):
    source=archive.parent/"source"
    build=archive.parent/"build"
    if not source.exists():
        source.mkdir()
        with tarfile.open(archive) as tar:
            for member in tar.getmembers():
                relative=Path(*Path(member.name).parts[1:])
                if not relative.parts:
                    continue
                if not (member.isfile() or member.isdir()) or relative.is_absolute() or ".." in relative.parts:
                    raise ValueError("Membro de archive inseguro")
                member.name=str(relative)
                tar.extract(member,source)
    if source.is_symlink() or build.is_symlink():
        raise ValueError("Pastas de source/build não podem ser symlinks")
    for name in ("cmake","ninja","cc","c++"):
        if not shutil.which(name):
            raise ValueError(f"Dependência de build ausente: {name}")
    subprocess.run(["cmake","-S",str(source),"-B",str(build),*FLAGS],check=True,timeout=120)
    subprocess.run(["cmake","--build",str(build),"--target","whisper-cli","-j","2"],check=True,timeout=600)
    return str(build/"bin/whisper-cli")


def extract_ffmpeg(wheel):
    target=wheel.parent/"bin/ffmpeg"
    if target.is_symlink() or not target.resolve().is_relative_to(ROOT):
        raise ValueError("Destino FFmpeg inválido")
    with zipfile.ZipFile(wheel) as archive:
        names=[n for n in archive.namelist() if "/binaries/ffmpeg-linux-x86_64" in n]
        if len(names)!=1 or archive.getinfo(names[0]).file_size>100_000_000:
            raise ValueError("Wheel não contém o binário esperado")
        target.parent.mkdir(exist_ok=True)
        data=archive.read(names[0])
        if target.exists():
            if sha(target)!=hashlib.sha256(data).hexdigest():
                raise ValueError("Binário FFmpeg existente alterado")
        else:
            with target.open("xb") as stream:
                stream.write(data)
        for name in archive.namelist():
            if "LICENSE" in name or "METADATA" in name:
                (wheel.parent/Path(name).name).write_bytes(archive.read(name))
    target.chmod(0o755)
    return str(target)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool",choices=["all","whisper-cpp","yt-dlp","ffmpeg-test"],default="all")
    parser.add_argument("--download",action="store_true",help="Baixar artefatos ausentes com checksums fixos")
    parser.add_argument("--build",action="store_true",help="Compilar CPU após revisão dos CMakeLists da versão fixada")
    args=parser.parse_args()
    lock=json.loads(LOCK.read_text())
    groups={"all":["whisper_cpp","tiny_model","yt_dlp","ffmpeg_fixture"],"whisper-cpp":["whisper_cpp","tiny_model"],"yt-dlp":["yt_dlp"],"ffmpeg-test":["ffmpeg_fixture"]}
    names=groups[args.tool]
    results={name:ensure_download(lock[name],args.download) for name in names}
    if "yt_dlp" in results and results["yt_dlp"]["installed"]:
        (ROOT/lock["yt_dlp"]["path"]).chmod(0o755)
    if "ffmpeg_fixture" in results and results["ffmpeg_fixture"]["installed"]:
        results["ffmpeg_fixture"]["executable"]=extract_ffmpeg(ROOT/lock["ffmpeg_fixture"]["path"])
    if args.build and "whisper_cpp" in results:
        if not results["whisper_cpp"]["installed"]:
            raise ValueError("Source ausente; use --download antes de --build")
        results["whisper_cpp"]["executable"]=build_whisper(ROOT/lock["whisper_cpp"]["path"])
    print(json.dumps(results,indent=2))


if __name__=="__main__":
    main()
