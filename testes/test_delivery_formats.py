"""Os cinco formatos do prompt mestre atravessam o mesmo render e QC de entrega."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from core.studio.project import OUTPUT_FORMATS, approve, init_project
from core.studio.render import render_project


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requer FFmpeg")
class FormatosDeEntrega(unittest.TestCase):
    def test_frame_por_formato(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, size in OUTPUT_FORMATS.items():
                with self.subTest(name=name):
                    p = init_project(tmp, "teste-"+name, "Teste", "Fixture temporária", name)
                    path = p/"timeline.json"
                    t = json.loads(path.read_text())
                    t["duration_frames"] = t["scenes"][0]["end_frame"] = 3
                    path.write_text(json.dumps(t))
                    approve(p, "human", "FIXTURE AUTOMATIZADA EM DIRETÓRIO TEMPORÁRIO")
                    result = render_project(p, final=True)
                    qc = json.loads(Path(result["qc"]).read_text())
                    video = qc["probe"]["streams"][0]
                    self.assertEqual((video["width"],video["height"]), size)
                    self.assertEqual(int(video["nb_frames"]), 3)
