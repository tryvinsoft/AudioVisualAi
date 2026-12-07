#!/usr/bin/env bash
# Perfil CPU compatível com o PyTorch previamente instalado no host Linux.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
vendor="$here/../vendor"
mkdir -p "$vendor"
python_bin=${STUDIO_COMFY_PYTHON:-/usr/bin/python3}
"$python_bin" -c 'import torch, torchvision, numpy, scipy, PIL, aiohttp, yaml, tqdm, safetensors, psutil; assert torch.__version__.split("+")[0]=="2.7.1", "perfil testado requer PyTorch 2.7.1"'
commit=9aac21f894a122ddb8d825c57ad61c0db5e630db
destination="$vendor/comfyui-0.3.26"
if [[ ! -d "$destination" ]]; then
    work=$(mktemp -d "$vendor/.comfy-XXXXXX")
    trap 'rm -rf -- "$work"' EXIT
    curl --fail --silent --show-error --location "https://codeload.github.com/Comfy-Org/ComfyUI/tar.gz/$commit" --output "$work/source.tar.gz"
    (cd "$work" && echo '9e298ea612b659823789bf107adf533e76270baa2ebfe8cd7a2ca57c1230463f  source.tar.gz' | sha256sum --check --status)
    mkdir "$work/source"
    tar --extract --gzip --file="$work/source.tar.gz" --strip-components=1 --no-same-owner --no-same-permissions -C "$work/source"
    mv -T "$work/source" "$destination"
fi
if [[ ! -x "$vendor/comfy-venv/bin/python" ]]; then
    uv venv --system-site-packages --python "$python_bin" "$vendor/comfy-venv"
fi
uv pip install --python "$vendor/comfy-venv/bin/python" --only-binary=:all: --no-deps \
    transformers==4.49.0 tokenizers==0.21.1 einops==0.8.1 torchsde==0.2.6 trampoline==0.1.2 huggingface-hub==0.29.3 comfyui-frontend-package==1.16.9
