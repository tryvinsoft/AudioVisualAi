"""Cria e verifica uma cartela em ComfyUI local para importar na timeline."""
import argparse
import io
import json
from pathlib import Path
import time
import urllib.parse
import urllib.request
import uuid

from PIL import Image

def create_palette(port, target, color):
    if target.exists():
        raise FileExistsError(target)
    endpoint = f"http://127.0.0.1:{port}"
    def read(route, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(endpoint + route, data=data, headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.read()
    prefix = "studio-" + uuid.uuid4().hex
    workflow = json.loads(Path(__file__).with_name("palette.api.json").read_text())
    workflow["1"]["inputs"]["color"] = color
    workflow["2"]["inputs"]["filename_prefix"] = prefix
    job = json.loads(read("/prompt", {"prompt":workflow}))["prompt_id"]
    for _ in range(60):
        result = json.loads(read("/history/"+job)).get(job)
        if result:
            if result["status"]["status_str"] != "success":
                raise RuntimeError("ComfyUI não completou a cartela")
            image = result["outputs"]["2"]["images"][0]
            raw = read("/view?"+urllib.parse.urlencode(image))
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                rgb = tuple(color.to_bytes(3, "big"))
                if im.format != "PNG" or im.size != (320,180) or im.convert("RGB").getextrema() != tuple((v,v) for v in rgb):
                    raise ValueError("Cartela PNG divergente da solicitação")
            with target.open("xb") as dst:
                dst.write(raw)
            return {"job":job,"nodes":["EmptyImage","SaveImage"],"rgb":rgb,"size":[320,180],"output":str(target)}
        time.sleep(0.5)
    raise TimeoutError("Prazo de espera do ComfyUI excedido")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--port", type=int, default=8188)
    p.add_argument("--color", default="264d64")
    args = p.parse_args()
    print(json.dumps(create_palette(args.port, args.output, int(args.color,16)), ensure_ascii=False, indent=2))
