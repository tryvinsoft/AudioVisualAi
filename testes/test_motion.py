"""Execução real dos quatro templates, determinismo e contratos do backend CPU."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from PIL import ImageChops, ImageStat
from core.studio.motion import normalize_spec,render_motion_frame,render_motion_clip
from core.studio.motion.components import cubic_bezier,counter,parallax,typed_text
from core.studio.motion.geometry import cuboid,project,rotate

TEMPLATES=("editorial-documentary","ecommerce-commercial","software-advertisement","product-3d")


class MotionComponentsTests(unittest.TestCase):
    def test_easing_endpoints_monotonicity_and_time_inversion(self):
        samples=[cubic_bezier(i/20) for i in range(21)]
        self.assertEqual(samples[0],0)
        self.assertEqual(samples[-1],1)
        self.assertEqual(samples,sorted(samples))
        self.assertGreater(cubic_bezier(.5),.5)
        self.assertEqual(counter(0,100,1),100)
        self.assertEqual(typed_text("abcdef",.5),"abc")
        self.assertEqual(parallax(10,20,(2,4),.5),(9,18))

    def test_real_mesh_has_depth_and_perspective(self):
        vertices,faces=cuboid(2.5,1.5,.1)
        self.assertEqual(len(vertices),8)
        self.assertEqual(len(faces),6)
        self.assertEqual(len({v[2] for v in vertices}),2)
        near=project((1,0,1),(0,0),1)
        far=project((1,0,-1),(0,0),1)
        self.assertGreater(near[0],far[0])
        self.assertNotEqual(rotate(vertices[0],.4),vertices[0])

    def test_aliases_and_unsupported_fields(self):
        self.assertEqual(normalize_spec({"template":"software-reference-ad"})["template"],"software-advertisement")
        for spec in ({"template":"invented"},{"template":"product-3d","ignored":True},{"template":"product-3d","palette":["red"]},{"template":"product-3d","claims":[{"text":"unverified"}]},{"template":"product-3d","motion_blur":True}):
            with self.assertRaises(ValueError):
                normalize_spec(spec)

    def test_frames_deterministic_dynamic_and_final_hold(self):
        for template in TEMPLATES:
            with self.subTest(template=template):
                spec={"template":template,"title":"Estudo técnico"}
                a=render_motion_frame(spec,320,180,12,72)
                b=render_motion_frame(spec,320,180,12,72)
                c=render_motion_frame(spec,320,180,40,72)
                self.assertEqual(a.tobytes(),b.tobytes())
                rms=sum(ImageStat.Stat(ImageChops.difference(a,c)).rms)/3
                self.assertGreater(rms,3,"Composição deve apresentar movimento observável")
                self.assertEqual(render_motion_frame(spec,320,180,68,72).tobytes(),render_motion_frame(spec,320,180,71,72).tobytes())

    def test_temporal_supersampling_changes_moving_frame(self):
        plain=render_motion_frame({"template":"ecommerce-commercial"},320,180,6,48)
        blur=render_motion_frame({"template":"ecommerce-commercial","motion_blur":3},320,180,6,48)
        self.assertNotEqual(plain.tobytes(),blur.tobytes())


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg/FFprobe ausentes")
class MotionRenderTests(unittest.TestCase):
    def test_four_real_mp4_previews_and_keyframes(self):
        with tempfile.TemporaryDirectory(prefix="motion-tests-") as temp:
            base=Path(temp)
            for template in TEMPLATES:
                with self.subTest(template=template):
                    path=base/f"{template}.mp4"
                    result=render_motion_clip({"template":template,"title":"Preview técnico"},path,320,180,24,48)
                    self.assertTrue(path.stat().st_size>1000)
                    self.assertEqual(result["frames"],48)
                    self.assertEqual(len(set(result["frame_sha256"].values())),3)
                    metadata=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))
                    self.assertEqual(metadata["streams"][0]["nb_frames"],"48")
                    self.assertEqual(metadata["streams"][0]["codec_name"],"h264")
                    decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-vf","select=eq(n\\,24)","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"])
                    self.assertEqual(len(decoded),320*180*3)
                    with self.assertRaises(FileExistsError):
                        render_motion_clip({"template":template},path,320,180,24,48)

    def test_invalid_dimension_and_duration_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as temp:
            output=Path(temp)/"clip.mp4"
            for spec,width in (({"template":"product-3d"},321),({"template":"product-3d","duration":10},320)):
                with self.assertRaises(ValueError):
                    render_motion_clip(spec,output,width,180,24,48)
                self.assertFalse(output.exists())


if __name__=="__main__":
    unittest.main()
