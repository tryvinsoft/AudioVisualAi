from argparse import Namespace
import array
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave

from core.studio.cli import demo, add_asset
from core.studio.project import init_project, approve
from core.studio.render import render_project, subtitle_text
from core.studio.media import probe
from core.studio.storage import read_json, json_text, digest


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe necessários")
class RenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(demo(Namespace(base=Path(self.tmp.name), slug="demo", title="Teste", idea="Fixture"))["project"])

    def edit(self, fn):
        path = self.project / "timeline.json"
        value = read_json(path)
        fn(value)
        path.write_text(json_text(value))

    def test_render_decode_frames_subtitles_and_audio_event_sync(self):
        result = render_project(self.project)
        path = Path(result["output"])
        qc = read_json(path.with_suffix(".qc.json"))
        self.assertTrue(qc["passed"])
        video = next(s for s in qc["probe"]["streams"] if s["codec_type"] == "video")
        self.assertEqual(int(video["nb_frames"]), 96)
        self.assertEqual(video["avg_frame_rate"], "24/1")
        self.assertIn("00:00:02,000", path.with_suffix(".srt").read_text())
        self.assertTrue(path.with_suffix(".vtt").read_text().startswith("WEBVTT"))
        audio = Path(self.tmp.name) / "mix.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(audio)], check=True, capture_output=True)
        with wave.open(str(audio)) as wav:
            samples = array.array("h", wav.readframes(wav.getnframes()))
        self.assertLess(max(map(abs, samples[:int(1.9*48000)])), 20)
        self.assertGreater(max(map(abs, samples[int(2.05*48000):int(2.2*48000)])), 100)
        # Movimento real entre frames, além da mudança de cenas.
        frames = []
        for second in [0.2, 1.0]:
            frames.append(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(second), "-i", str(path), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout)
        self.assertNotEqual(frames[0], frames[1])

    def test_uneven_cuts_remain_on_frame_boundaries(self):
        def mutate(t):
            boundaries = [0, 23, 46, 69, 96]
            t["scenes"] = [{"id": f"s{n}", "source": "color", "start_frame": a, "end_frame": b}
                           for n, (a, b) in enumerate(zip(boundaries, boundaries[1:]))]
            t["events"] = []
        self.edit(mutate)
        rendered = render_project(self.project)
        self.assertEqual(probe(rendered["output"])["streams"][0]["avg_frame_rate"], "24/1")

    def test_subtitle_without_burn_in_stays_only_in_sidecar(self):
        def mutate(t):
            t["scenes"] = [{"id": "s01", "source": "color", "color": "#000000", "start_frame": 0, "end_frame": 96}]
            t["events"] = [{"id": "legenda", "kind": "subtitle", "start_frame": 0, "end_frame": 96,
                            "params": {"text": "Texto da cena", "burn_in": False}}]
        self.edit(mutate)
        output = Path(render_project(self.project)["output"])
        self.assertIn("Texto da cena", output.with_suffix(".srt").read_text())
        pixels = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(output), "-frames:v", "1", "-f", "rawvideo",
                                 "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
        self.assertLess(max(pixels) - min(pixels), 8)

    def test_storyboard_image_change_invalidates_approval(self):
        from core.studio.project import require_approval
        keyframe = self.project / "storyboard/keyframe.png"
        keyframe.write_bytes(b"first fixture")
        approve(self.project, "human", "Autorização simulada em teste temporário")
        require_approval(self.project)
        keyframe.write_bytes(b"revised fixture")
        with self.assertRaisesRegex(ValueError, "aprovação atual"):
            require_approval(self.project)

    def test_music_ducking_and_scene_grading(self):
        music = Path(self.tmp.name) / "music.wav"
        silent = Path(self.tmp.name) / "speech.wav"
        for dest, source in ((music, "sine=frequency=330:duration=4"), (silent, "anullsrc=r=48000:cl=mono")):
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",source,"-t","4",str(dest)],check=True)
            add_asset(Namespace(project=self.project,file=dest,id=dest.stem,kind="audio",source="fixture",license="original"))
        def mutate(t):
            t["scenes"][0].update(color="#c03035",color_grade={"saturation":0})
            t["scenes"][0].pop("title",None)
            t["events"] = [
                {"id":"music","kind":"music","start_frame":0,"end_frame":96,"asset_id":"music","params":{"gain_db":0,"duck_db":-18}},
                {"id":"speech","kind":"dialogue","start_frame":24,"end_frame":48,"asset_id":"speech","params":{}}
            ]
        self.edit(mutate)
        output = render_project(self.project)["output"]
        def decoded(time, args):
            return subprocess.check_output(["ffmpeg","-v","error","-ss",time,"-i",output,*args,"-"])
        peaks = [max(map(abs,array.array("h",decoded(t,["-vn","-ac","1","-t","0.2","-f","s16le"]))))
                 for t in ("0.4","1.4","2.4")]
        self.assertLess(peaks[1], min(peaks[0],peaks[2])*0.19)
        pixel = decoded("0.2", ["-an","-frames:v","1","-vf","scale=1:1","-f","rawvideo","-pix_fmt","rgb24"])
        self.assertLess(max(pixel)-min(pixel),5)

    def test_partial_render_ignores_other_backend_events_and_rebases_subtitles(self):
        def mutate(t):
            t["scenes"][1]["source"] = "external"
            t["events"].append({"id":"cam02", "kind":"camera", "start_frame":48,"end_frame":96,"scene_id":"s02","params":{"movement":"orbit"}})
        self.edit(mutate)
        result = render_project(self.project, "s01")
        self.assertEqual(result["frames"], 48)
        with self.assertRaises(ValueError): render_project(self.project)

    def test_final_requires_current_human_approval_in_fixture_only(self):
        with self.assertRaisesRegex(ValueError, "aprovação"): render_project(self.project, final=True)
        approve(self.project, "human", "FIXTURE DE TESTE: autorização simulada, sem efeito em projetos reais")
        result = render_project(self.project, "s02", final=True)
        self.assertEqual(result["frames"], 48)
        self.assertIn("00:00:00,000", Path(result["output"]).with_suffix(".srt").read_text())
        self.edit(lambda t: t["scenes"][0].update(title="Revisão"))
        with self.assertRaisesRegex(ValueError, "aprovação"): render_project(self.project, final=True)

    def test_unknown_cut_params_fail_instead_of_being_ignored(self):
        self.edit(lambda t: t["events"].append({"id":"cut", "kind":"cut", "start_frame":48,"end_frame":49,"params":{"unknown":True}}))
        with self.assertRaisesRegex(ValueError, "cut aceita"): render_project(self.project)

    def test_raw_video_cut_and_audio_asset_preserve_sources(self):
        video = Path(self.tmp.name) / "original.mp4"
        audio = Path(self.tmp.name) / "voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24", "-t", "3", "-c:v", "libx264", "-threads", "2", str(video)], check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", "sine=frequency=330:duration=3", str(audio)], check=True, capture_output=True)
        hashes = (digest(video), digest(audio))
        for file, kind, ident in [(video,"video","raw"), (audio,"audio","voice")]:
            add_asset(Namespace(project=self.project,file=file,id=ident,kind=kind,source="Fixture sintética",license="original"))
        def mutate(t):
            t["scenes"][0].update(source="video",asset_id="raw",source_in_frame=24)
            t["events"].append({"id":"voice","kind":"narration","start_frame":0,"end_frame":48,"params":{"gain_db":-10},"asset_id":"voice"})
        self.edit(mutate)
        result = render_project(self.project, "s01")
        self.assertEqual(result["frames"], 48)
        self.assertEqual((digest(video),digest(audio)), hashes)
        self.assertEqual(probe(result["output"])["streams"][0]["width"], 640)


class SubtitleTests(unittest.TestCase):
    def test_sidecars_sort_cues_and_use_exclusive_frame_end(self):
        events = [{"id":"b","start_frame":48,"end_frame":72,"params":{"text":"Depois"}},
                  {"id":"a","start_frame":0,"end_frame":24,"params":{"text":"Antes"}}]
        text = subtitle_text(events, 24, 0, 96, "srt")
        self.assertLess(text.index("Antes"), text.index("Depois"))
        self.assertIn("00:00:00,000 --> 00:00:01,000", text)
