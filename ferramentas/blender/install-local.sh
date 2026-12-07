#!/usr/bin/env bash
# Runtime para Ubuntu 22.04 amd64. Extrai pacotes autenticados pelo APT sem privilégios.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dest="$here/../vendor/blender-jammy"
mkdir -p "$dest"
cache=$(mktemp -d)
trap 'rm -rf -- "$cache"' EXIT
cd "$cache"
apt-get download blender=3.0.1+dfsg-7 blender-data=3.0.1+dfsg-7 libembree3-3=3.12.2+dfsg-1 libdcmtk16=3.6.6-5 libopencolorio1v5=1.1.1~dfsg0-7.1build1 liblog4cplus-2.0.5=2.0.5-3 libopenvdb8.1=8.1.0-3build1 libsquish0=1.15-1build1 libopenimageio2.2=2.2.18.0+dfsg-1ubuntu2 libosdcpu3.4.4=3.4.4-2ubuntu1
for deb in *.deb; do dpkg-deb -x "$deb" "$dest"; done
"$here/run" --version
