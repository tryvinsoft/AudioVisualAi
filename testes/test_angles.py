"""Ângulos por recorte, perspectiva, luz, cenário e preparo de refilmagem."""
from array import array
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

from core.studio.angles import CROSSVIEW, CROSSVIEW_LORA, angle_plan, apply_marks, check_angles, crossview_plan, crossview_settings, framings, prompt, refilm_plan, split_take
from core.studio.editing import init_edit
from core.studio.effects import REGISTRY, Ctx, demo_frame, normalize
from core.studio.effects.camera import tilt
from core.studio.effects.engine import read_frames, writer
from core.studio.media import probe
from core.studio.render import render_project
from core.studio.storage import ROOT, read_json

FACE, HANDS = [.42, .3, .58, .42], [.35, .55, .65, .68]


def apply(name, image, index=0, frames=30, matte=None, **options):
    return REGISTRY[name].function(image, Ctx(index, frames, 10, matte), normalize(name, options))


class FramingTests(unittest.TestCase):
    def test_crops_stay_inside_keep_ratio_and_contain_the_face(self):
        for source in ((2160, 3840), (3840, 2160)):
            face = FACE if source[0] < source[1] else [.47, .3, .53, .42]
            shots, _ = framings(source, (1080, 1920), face)
            self.assertGreaterEqual(len(shots), 3)
            for shot in shots:
                with self.subTest(source=source, shot=shot["nome"]):
                    l, t, r, b = shot["recorte"]
                    self.assertTrue(0 <= l < r <= source[0] and 0 <= t < b <= source[1])
                    self.assertAlmostEqual((r - l) / (b - t), 1080 / 1920, delta=.01)
                    self.assertEqual(shot["rosto_fora"], 0)
                    # Mesma conta do filtro crop do renderizador.
                    width = min(source[0], source[1] * 1080 / 1920) / shot["escala"]
                    self.assertAlmostEqual((source[0] - width) * shot["x"], l, delta=2)

    def test_low_resolution_drops_soft_shots_instead_of_hiding_the_loss(self):
        shots, dropped = framings((1080, 1920), (1080, 1920), FACE)
        self.assertTrue(all(s["ampliacao"] <= 2 for s in shots))
        self.assertIn("close", {d["nome"] for d in dropped})

    def test_moving_face_is_reported(self):
        shots, _ = framings((2160, 3840), (1080, 1920), FACE, path=[(.5, .36), (.9, .36)])
        self.assertEqual(next(s for s in shots if s["nome"] == "close")["rosto_fora"], .5)

    def test_hands_enter_only_by_mark(self):
        shots, _ = framings((2160, 3840), (1080, 1920), FACE, HANDS)
        plan = {"tipo": "angulos", "saida": {"largura": 1080, "altura": 1920}, "enquadramentos": shots, "marcas": [{"ancora": "isto", "plano": "maos", "motivo": "Mostra o objeto"}]}
        cycle, named = check_angles(plan, 1080, 1920)
        self.assertNotIn("maos", {c["nome"] for c in cycle})
        cuts = {"fps": 30, "duration_frames": 60, "words": [{"text": "Veja", "start": .1, "end": .5}, {"text": "isto.", "start": 1.2, "end": 1.6}],
                "segments": [{"start_frame": 0, "end_frame": 30, "framing": cycle[0]}, {"start_frame": 30, "end_frame": 60, "framing": cycle[1]}]}
        self.assertEqual([s["framing"]["nome"] for s in apply_marks(cuts, plan, named)["segments"]], ["aberto", "maos"])
        for wrong in ({"motivo": ""}, {"plano": "drone"}, {"ancora": "ausente"}):
            with self.subTest(wrong), self.assertRaises(ValueError):
                apply_marks(cuts, {"marcas": [{**plan["marcas"][0], **wrong}]}, named)
        with self.assertRaisesRegex(ValueError, "refaça"):
            check_angles(plan, 1920, 1080)


class LookTests(unittest.TestCase):
    def test_perspective_has_no_empty_border_and_turns_to_the_right_side(self):
        white = Image.new("RGB", (180, 320), "#ffffff")
        for yaw in (-15, 0, 15):
            for pitch in (-15, 0, 15):
                self.assertEqual(tilt(white, yaw, pitch).getextrema(), ((255, 255),) * 3)
        bars = Image.new("L", (200, 200))
        for x in (40, 160):
            ImageDraw.Draw(bars).rectangle((x - 5, 60, x + 5, 140), fill=255)
        turned = tilt(bars.convert("RGB"), 12, 0).convert("L").point(lambda v: 255 if v > 127 else 0)
        heights = [turned.crop(box).getbbox() for box in ((0, 0, 100, 200), (100, 0, 200, 200))]
        self.assertGreater(heights[1][3] - heights[1][1], heights[0][3] - heights[0][1])

    def test_light_changes_tone_and_returns_to_the_original(self):
        image = demo_frame(136, 240)[0]
        options = {"estados": ["original", "noite", "lampada", "original"], "tempos": [0, .5, 1, 2], "troca": .2}
        mean = lambda t: ImageStat.Stat(apply("mudanca-de-luz", image, round(t * 10), **options)).mean
        day, night, lamp = mean(0), mean(.9), mean(1.8)
        self.assertLess(sum(night), sum(day) * .8)
        self.assertGreater(night[2] / night[0], day[2] / day[0])
        self.assertGreater(lamp[0] / lamp[2], day[0] / day[2])
        self.assertEqual(mean(2.9), day)
        for wrong in ({"estados": ["sol"], "tempos": [0]}, {"estados": ["noite"], "tempos": [1]}, {"estados": ["noite", "original"], "tempos": [0]}):
            with self.subTest(wrong), self.assertRaises(ValueError):
                apply("mudanca-de-luz", image, **wrong)

    def test_new_place_keeps_the_person(self):
        image, matte, _ = demo_frame(136, 240)
        result = apply("troca-de-cenario", image, 25, matte=matte, ajuste_de_luz=0)
        inside = matte.point(lambda v: 255 if v == 255 else 0)
        for _ in range(3):
            inside = inside.filter(ImageFilter.MinFilter(3))
        delta = ImageChops.difference(result, image).convert("L")
        self.assertLess(ImageStat.Stat(delta, inside).mean[0], 1)
        self.assertGreater(ImageStat.Stat(delta, ImageChops.invert(matte)).mean[0], 20)

    def test_camera_follows_the_point(self):
        image = Image.new("RGB", (200, 200))
        ImageDraw.Draw(image).rectangle((135, 95, 145, 105), fill="#ffffff")
        result = apply("camera-segue", image, 5, pontos=[[.7, .5]], escala=2)
        left, _, right, _ = result.convert("L").point(lambda v: 255 if v > 127 else 0).getbbox()
        self.assertAlmostEqual((left + right) / 2, 100, delta=3)


class RefilmTests(unittest.TestCase):
    def test_take_is_split_in_pauses_without_gaps(self):
        parts = split_take(82, [(14, 14.4), (17, 18), (33, 33.5), (50, 50.2), (66, 67)])
        self.assertEqual((parts[0]["start"], parts[-1]["end"]), (0, 82))
        self.assertTrue(all(a["end"] == b["start"] for a, b in zip(parts, parts[1:])))
        self.assertTrue(all(10 <= p["end"] - p["start"] <= 20 for p in parts))
        self.assertEqual(parts[0]["end"], 17.5)
        self.assertFalse(split_take(40, [])[0]["em_pausa"])

    def test_prompt_locks_time_and_lists_cameras(self):
        text = prompt(9, [(0, 3, "plongee"), (3, 9, "close")], changes="night light", actions=[(2, "stands up")])
        for part in ("second N", "0-3s", "3-9s", "night light", "stands up"):
            self.assertIn(part, text)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg necessário")
class FlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def take(self, seconds, spoken):
        audio = array("h", (round(9000 * math.sin(2 * math.pi * 220 * n / 16000)) if any(a <= n / 16000 < b for a, b in spoken) else 0 for n in range(round(seconds * 16000))))
        with wave.open(str(self.dir / "a.wav"), "wb") as out:
            out.setparams((1, 2, 16000, 0, "NONE", ""))
            out.writeframes(audio.tobytes())
        # Quadro aberto: a pessoa ocupa o centro de uma tela bem maior.
        with writer(self.dir / "v.mp4", 540, 960, 10) as write:
            for n in range(round(seconds * 10)):
                page = Image.new("RGB", (540, 960), "#56708a")
                page.paste(demo_frame(270, 480, n / 10)[0], (135, 240))
                write(page)
        subprocess.run(["ffmpeg", "-v", "error", "-i", self.dir / "v.mp4", "-i", self.dir / "a.wav", "-c:v", "copy", "-c:a", "aac", self.dir / "take.mp4"], check=True)
        return self.dir / "take.mp4"

    def test_angles_become_scenes_and_render(self):
        take = self.take(7, [(.5, 2.5), (3.5, 5.5)])
        plan = angle_plan(take, [.42, .41, .58, .53], width=270, height=480, sheet=self.dir / "c.jpg")
        self.assertTrue((self.dir / "c.jpg").is_file())
        # Um plano com giro logo depois do aberto, para exercitar o evento de câmera.
        plan["enquadramentos"].sort(key=lambda s: (s["nome"] != "aberto", not s["giro"]))
        plan["enquadramentos"][0]["escala"] = 1.4437  # Recorte de 374×664, que não é 9:16 exato.
        words = [{"text": f"palavra{n}", "start": a, "end": a + .4} for n, a in enumerate((.5, 1, 1.5, 2, 3.5, 4, 4.5, 5))]
        result = init_edit(self.dir, "angulos", "Ângulos", take, {"words": words}, "Sintética", "Própria", "talking-head",
                           changes=["formato.largura=270", "formato.altura=480", "corte.plano_minimo_s=1"], angles=plan)
        timeline = read_json(Path(result["project"]) / "timeline.json")
        self.assertEqual(read_json(Path(result["project"]) / "edit-plan.json")["cuts"]["cover"], [])  # Plano aberto não é imagem congelada.
        self.assertGreater(len({s["framing"]["scale"] for s in timeline["scenes"]}), 1)
        cameras = [e for e in timeline["events"] if e["kind"] == "camera"]
        self.assertTrue(cameras)
        self.assertLessEqual({(e["start_frame"], e["end_frame"]) for e in cameras}, {(s["start_frame"], s["end_frame"]) for s in timeline["scenes"]})
        output = Path(render_project(result["project"])["output"])
        self.assertTrue(read_json(output.with_suffix(".qc.json"))["passed"])
        for frame in read_frames(output, 270, 480, 2):  # Sem fio preto na borda do recorte.
            for box in ((0, 0, 270, 1), (0, 479, 270, 480), (0, 0, 1, 480), (269, 0, 270, 480)):
                self.assertGreater(ImageStat.Stat(frame.crop(box).convert("L")).mean[0], 30)

    def test_refilm_only_prepares_files(self):
        take = self.take(24, [(.5, 11), (12, 23)])
        result = refilm_plan(take, self.dir / "r", price=.5, actions=[[13, "stands up"]])
        self.assertFalse(result["enviado"])
        self.assertEqual(len(result["trechos"]), 2)
        self.assertAlmostEqual(result["trechos"][0]["end"], 11.5, delta=.1)
        self.assertAlmostEqual(result["custo_estimado"]["entrada_e_saida"], 24, delta=.2)
        self.assertIn("At 1.5s", (self.dir / "r/trecho-02.txt").read_text())
        self.assertTrue((self.dir / "r/trecho-02.mp4").is_file())
        with self.assertRaises(FileExistsError):
            refilm_plan(take, self.dir / "r")

    def test_local_engine_prepares_and_runs_with_a_simulated_generator(self):
        take = self.take(9, [(.3, 4), (4.6, 8.5)])
        plan = crossview_plan(take, self.dir / "local")
        self.assertAlmostEqual(plan["trechos"][0]["end"], 4.3, delta=.1)
        captions = {f"crossview. new camera angle: {a}, {e}, {d}." for a in ("same angle", *(f"{k}to the {side}" for k in ("slightly ", "", "far ") for side in ("left", "right")))
                    for e in ("lower", "same height", "higher") for d in ("closer", "same distance", "further")}
        self.assertEqual(len(captions), 63)
        self.assertLessEqual({crossview_settings("t", c, 17, 64, 64)["prompt"] for c in CROSSVIEW}, captions)
        for part in plan["trechos"]:
            settings = read_json(self.dir / "local" / part["ajustes"])
            self.assertEqual(settings["video_length"] % 8, 1)
            stream = next(s for s in probe(self.dir / "local" / part["video"])["streams"] if s["codec_type"] == "video")
            self.assertEqual((int(stream["nb_frames"]), f"{stream['width']}x{stream['height']}"), (settings["video_length"], settings["resolution"]))
            self.assertEqual((stream["width"] % 32, stream["height"] % 32), (0, 0))
        with self.assertRaisesRegex(ValueError, "Câmeras"):
            crossview_plan(take, self.dir / "x", cameras=("maos",))
        # Gerador simulado: confere os argumentos e devolve o vídeo espelhado, sem som.
        wangp = self.dir / "wangp"
        (wangp / "loras/ltx2").mkdir(parents=True)
        (wangp / "wgp.py").write_text("import json, subprocess, sys\na = sys.argv\ns = json.load(open(a[a.index('--process') + 1]))\n"
            "if '--dry-run' not in a:\n    subprocess.run(['ffmpeg', '-v', 'error', '-i', s['video_guide'], '-vf', 'hflip', '-an', a[a.index('--output-dir') + 1] + '/o.mp4'], check=True)\n")
        command = [sys.executable, ROOT / "scripts/refilm_local.py", self.dir / "local", wangp, "--only", "trecho-01"]
        refused = subprocess.run(command, capture_output=True, text=True)
        self.assertIn("huggingface.co/Cseti", refused.stderr)
        (wangp / "loras/ltx2" / CROSSVIEW_LORA).touch()
        subprocess.run([*command, "--dry-run"], check=True, capture_output=True)
        self.assertFalse((self.dir / "local/trecho-01-refilmado.mp4").exists())
        subprocess.run(command, check=True, capture_output=True)
        made = probe(self.dir / "local/trecho-01-refilmado.mp4")
        self.assertEqual({s["codec_type"] for s in made["streams"]}, {"video", "audio"})
        self.assertAlmostEqual(float(made["format"]["duration"]), plan["trechos"][0]["duracao_util_s"], delta=.06)


if __name__ == "__main__":
    unittest.main()
