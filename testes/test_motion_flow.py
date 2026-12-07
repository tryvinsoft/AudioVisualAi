from pathlib import Path
import shutil
import tempfile
import unittest

from core.studio.motion_projects import select_motion, init_motion
from core.studio.render import render_project
from core.studio.reference import analyze_reference
from core.studio.storage import ROOT, read_json, json_text
from core.studio.validation import validate_project, schema_validate


class MotionWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_select_workflow_and_explain_unknown_input(self):
        examples = [("Documentário editorial sobre mapas", "editorial-documentary"),
                    ("Comercial de loja e-commerce e carrinho de compra", "ecommerce-commercial"),
                    ("Software SaaS com interface animada", "software-advertisement"),
                    ("Apresentação premium de produto físico em 3D", "product-3d")]
        for idea, expected in examples:
            result = select_motion(idea)
            self.assertEqual(result["template"], expected)
            self.assertEqual(result["confidence"], "rule-match")
        self.assertEqual(select_motion("Uma ideia abstrata")["confidence"], "low")
        self.assertEqual(select_motion("Uma pesquisa de requisitos")["candidates"][0]["score"], 0)

    def test_init_invalid_values_dont_create_project(self):
        for kwargs in [{"fps":0},{"duration":0},{"duration":float("nan")},{"width":33}]:
            with self.assertRaises(ValueError):
                init_motion(self.tmp.name,"invalid","Teste","Software",**kwargs)
            self.assertFalse((Path(self.tmp.name)/"invalid").exists())

    def test_override_and_alias_preserve_editable_source(self):
        result = init_motion(self.tmp.name,"project","Produto","Uma interface",template="premium-product-3d",duration=2,fps=24,width=320,height=180)
        data = validate_project(result["project"])
        self.assertEqual(result["template"],"product-3d")
        self.assertEqual(data["timeline"]["scenes"][0]["motion"]["template"],"product-3d")
        self.assertEqual(data["approvals"]["approvals"],[])
        self.assertIn("48 frames",(Path(result["project"])/"storyboard/STORYBOARD.md").read_text())

    def test_preserved_specification_and_reference_credits(self):
        import hashlib
        provenance = read_json(ROOT/"documentacao/master-prompt-provenance.json")
        body = (ROOT/"MASTER_PROMPT.md").read_bytes()
        self.assertEqual(hashlib.sha256(body[:provenance["original_bytes"]]).hexdigest(),provenance["original_sha256"])
        self.assertEqual(hashlib.sha256((ROOT/"MOTION_GRAPHICS_PROMPTS.md").read_bytes()).hexdigest(),provenance["motion_graphics_prompts_sha256"])
        for name in ("01-editorial-documentary.md","02-ecommerce-commercial.md","03-software-advertisement.md","04-product-3d.md"):
            self.assertIn("@o.bonatti",(ROOT/"referencias/prompts/motion-graphics"/name).read_text())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"Requer mídia local")
    def test_motion_to_universal_timeline_audio_captions_and_reference_analysis(self):
        result = init_motion(self.tmp.name,"project","Estudo de UI","Comercial de software",duration=2,fps=24,width=320,height=180)
        project = Path(result["project"])
        timeline = read_json(project/"timeline.json")
        timeline["events"].append({"id":"caption","kind":"subtitle","start_frame":0,"end_frame":48,"params":{"text":"ESTUDO"}})
        (project/"timeline.json").write_text(json_text(timeline))
        rendered = render_project(project)
        qc = read_json(Path(rendered["output"]).with_suffix(".qc.json"))
        self.assertTrue(qc["passed"])
        self.assertIn("ESTUDO",Path(rendered["output"]).with_suffix(".vtt").read_text())
        analyzed = analyze_reference(rendered["output"],Path(self.tmp.name)/"analysis",max_seconds=2,interval=.5)
        self.assertEqual(analyzed["sample_frames"],4)
        schema_validate(read_json(Path(analyzed["output_dir"])/"timeline.json"),"timeline")
        self.assertTrue((Path(analyzed["output_dir"])/"contact-sheet.jpg").is_file())
        with self.assertRaises(FileExistsError):
            analyze_reference(rendered["output"],Path(analyzed["output_dir"]),max_seconds=2)
