"""Render real e pequeno; pulado quando o Blender isolado não está instalado."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "ferramentas/blender/run"
RUNTIME = ROOT / "ferramentas/vendor/blender-jammy/usr/bin/blender"
SCENE = ROOT / "biblioteca/iluminacao-de-estudio/blender_product_scene.py"


@unittest.skipUnless(RUNTIME.is_file(), "Blender isolado não instalado")
class BlenderSceneTests(unittest.TestCase):
    def blender(self, *args):
        return subprocess.run([str(RUNNER), "--background", "--factory-startup", "--python-exit-code", "1", *args],
                              capture_output=True, text=True, timeout=120)

    def test_product_frame_is_not_black(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.blender("--python", str(SCENE), "--", "--output", f"{folder}/card.blend",
                                  "--frames", "48", "--fps", "24", "--width", "160", "--height", "90",
                                  "--samples", "8", "--render-frame", "14")
            self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-2000:])
            with Image.open(f"{folder}/card-frame-14.png") as image:
                low, high = image.convert("L").getextrema()
            self.assertGreater(high - low, 60)

    def test_black_frame_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            black = Path(folder) / "black.png"
            Image.new("RGB", (16, 16)).save(black)
            code = (f"import bpy,runpy; runpy.run_path({str(SCENE)!r}, run_name='scene')"
                    f"['check_visible'](bpy, {str(black)!r})")
            result = self.blender("--python-expr", code)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("black or flat", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
