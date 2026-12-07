"""Prova opcional real de mixagem upstream, sem modelos ou Foley de terceiros."""
from pathlib import Path
import tempfile
import unittest
from scripts.validate_real_sfx import validate,ROOT,UPSTREAM


@unittest.skipUnless((UPSTREAM/"scripts/mix.py").is_file() and (ROOT/"ferramentas/vendor/ffmpeg-imageio-0.6.0/bin/ffmpeg").is_file(),"Subset Real SFX e FFmpeg7 privado não instalados")
class RealSfxLiveTests(unittest.TestCase):
    def test_two_cues_are_present_in_real_mixed_mp4_at_expected_times(self):
        with tempfile.TemporaryDirectory() as temp:
            report=validate(Path(temp))
            self.assertTrue(report["passed"])
            self.assertEqual([r["t"] for r in report["verification"]["rows"]],[.5,1.5])
            self.assertEqual(report["verification"]["bad"],0)
            self.assertTrue(all(r["present"] and r["judged"] for r in report["verification"]["rows"]))
            self.assertTrue(all(abs(r["off_ms"])<=40 for r in report["verification"]["rows"]))
            self.assertGreater(report["sfx_track_bytes"],10000)


if __name__=="__main__":
    unittest.main()
