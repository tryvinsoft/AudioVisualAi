"""Cada efeito precisa rodar, mudar a imagem, ter ficha e entrar na timeline."""
from pathlib import Path
import shutil
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw, ImageStat

from core.studio.effects import CATEGORIES, REGISTRY, catalog, demo_frame, normalize, render_effect, track_video
from core.studio.effects.engine import apply_events, folder, footprint, read_frames, writer
from core.studio.storage import ROOT, read_json

W, H, FPS = 136, 240, 10


def difference(a, b):
    return ImageStat.Stat(ImageChops.difference(a, b).convert("L")).mean[0]


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg necessário")
class EffectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_every_effect_renders_and_changes_the_picture(self):
        for name in REGISTRY:
            with self.subTest(name):
                output = self.dir / f"{name}.mp4"
                result = render_effect(name, output, width=W, height=H, fps=FPS)
                frames = list(read_frames(output, W, H, FPS))
                self.assertEqual(len(frames), result["frames"])
                plain = [demo_frame(W, H, n / FPS)[0] for n in range(len(frames))]
                self.assertGreater(max(difference(a, b) for a, b in zip(frames, plain)), .8)

    def test_catalog_is_complete_and_published_files_match_the_code(self):
        cards = catalog()
        self.assertEqual({c["categoria"] for c in cards}, set(CATEGORIES))
        for card in cards:
            with self.subTest(card["id"]):
                for key in ("nome", "descricao", "parametros", "ferramentas", "exemplos", "limitacoes", "testes", "status"):
                    self.assertTrue(card[key], key)
                path, _, function = card["codigo"].partition("::")
                self.assertIn(f"def {function}(", (ROOT / path).read_text())
                self.assertTrue((ROOT / card["preview"]).is_file())
        published = [c for name in {folder(v) for v in REGISTRY.values()} for c in read_json(ROOT / name / "catalogo.json")["efeitos"]]
        self.assertEqual(sorted(published, key=lambda c: c["id"]), sorted(cards, key=lambda c: c["id"]))

    def test_options_are_validated(self):
        for name, options in (("contador", {"inexistente": 1}), ("contador", {"y": 3}), ("contador", {"ate": "muito"}), ("nada", {}), ("contador", {"destaque": "azul"})):
            with self.subTest(options), self.assertRaises(ValueError):
                normalize(name, options)

    def test_output_is_deterministic_and_never_overwritten(self):
        for name in ("a.mp4", "b.mp4"):
            render_effect("desintegrar", self.dir / name, width=W, height=H, fps=FPS)
        self.assertTrue(all(difference(a, b) == 0 for a, b in zip(read_frames(self.dir / "a.mp4", W, H, FPS), read_frames(self.dir / "b.mp4", W, H, FPS))))
        with self.assertRaises(FileExistsError):
            render_effect("contador", self.dir / "a.mp4")

    def test_effect_only_touches_its_interval(self):
        frames = [Image.new("RGB", (W, H), "#456") for _ in range(30)]
        event = {"id": "e", "start_frame": 10, "end_frame": 20, "params": {"effect": "titulo-fixo", "options": {"texto": "Olá"}}}
        result = list(apply_events(frames, [event], W, H, FPS, None))
        changed = [n for n, v in enumerate(result) if difference(v, frames[0])]
        self.assertTrue(changed and min(changed) >= 10 and max(changed) < 20)

    def test_subject_stays_in_front_of_text(self):
        person, mask, plate = demo_frame(W, H)
        mask.convert("RGB").save(self.dir / "m.png")
        event = {"id": "e", "start_frame": 0, "end_frame": 20, "params": {"effect": "texto-atras", "options": {"texto": "ATRÁS", "y": .4}, "matte_asset": "m"}}
        result = list(apply_events([person] * 20, [event], W, H, FPS, lambda _: self.dir / "m.png"))[10]
        inside = mask.convert("L").point(lambda v: 255 if v == 255 else 0)
        delta = ImageChops.difference(result, person).convert("L")
        self.assertLess(ImageStat.Stat(delta, inside).mean[0], 1)
        self.assertGreater(ImageStat.Stat(delta, ImageChops.invert(inside)).mean[0], 1)
        with self.assertRaisesRegex(ValueError, "matte_asset"):
            render_effect("texto-atras", self.dir / "x.mp4", source=self._moving(), width=W, height=H)

    def _moving(self):
        path = self.dir / "quadrado.mp4"
        if not path.exists():
            with writer(path, 320, 240, 10) as write:
                for n in range(20):
                    image = Image.new("RGB", (320, 240), "#203040")
                    draw = ImageDraw.Draw(image)
                    draw.rectangle((40 + 8 * n, 80, 90 + 8 * n, 130), fill="#e0c060")
                    draw.ellipse((55 + 8 * n, 95, 75 + 8 * n, 115), fill="#802020")
                    write(image)
        return path

    def test_tracking_follows_known_motion(self):
        result = track_video(self._moving(), [40 / 320, 80 / 240, 90 / 320, 130 / 240])
        points = next(v for k, v in result.items() if isinstance(v, list) and len(v) >= 19)
        last = points[-1]
        x = last["x"] if isinstance(last, dict) else last[0]
        self.assertAlmostEqual(x, (65 + 8 * 19) / 320, delta=.02)

    def test_footprint_finds_the_painted_band(self):
        event = {"id": "e", "start_frame": 0, "end_frame": 60, "params": {"effect": "contador", "options": {"ate": 30, "y": .2}}}
        top, bottom = footprint(event, 1080, 1920, 30, None)
        self.assertTrue(top < .2 < bottom < .35)
        self.assertIsNone(footprint({**event, "params": {"effect": "palavras-cineticas", "options": {"palavras": [{"text": "Oi", "start": 0, "end": 2}]}}}, 1080, 1920, 30, None))


if __name__ == "__main__":
    unittest.main()
