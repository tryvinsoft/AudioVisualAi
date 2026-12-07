import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from core.studio import storage
from core.studio.project import init_project, checkpoint, approve, require_approval, plan
from core.studio.storage import ROOT, read_json, json_text, local_path, transaction, project_lock, recover
from core.studio.validation import validate_project, schema_validate


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = init_project(self.tmp.name, "projeto", "Título", "Ideia")

    def edit(self, name, fn):
        path = self.project / (name + ".json")
        value = read_json(path)
        fn(value)
        path.write_text(json_text(value))

    def test_init_is_complete_and_never_replaces_existing_project(self):
        self.assertEqual(validate_project(self.project)["manifest"]["id"], "projeto")
        before = (self.project / "PROJECT.md").read_bytes()
        with self.assertRaises(FileExistsError):
            init_project(self.tmp.name, "projeto", "Outro", "Outra")
        self.assertEqual((self.project / "PROJECT.md").read_bytes(), before)
        self.assertEqual(ROOT, Path(__file__).resolve().parents[1])

    def test_handoff_between_three_agents_preserves_creative_documents(self):
        protected = ["PROJECT.md", "TASKS.md", "DECISIONS.md", "storyboard/STORYBOARD.md"]
        before = {name: (self.project / name).read_bytes() for name in protected}
        for n, agent in enumerate(["codex", "claude", "codex"], 1):
            manifest = checkpoint(self.project, agent, "storyboard", f"Etapa {n}", "Pedir aprovação")
            self.assertEqual(manifest["revision"], n)
            self.assertEqual(validate_project(self.project)["manifest"]["history"][-1]["agent"], agent)
            self.assertIn(f"Etapa {n}", (self.project / "HANDOFF.md").read_text())
        self.assertEqual(before, {name: (self.project / name).read_bytes() for name in protected})
        self.assertEqual(read_json(self.project / "approvals.json")["approvals"], [])
        self.assertEqual(len(plan(self.project)["stages"]), 21)

    def test_empty_checkpoint_does_not_corrupt_state(self):
        original = (self.project / "manifest.json").read_bytes()
        for summary, next_action in [("", "Next"), ("Resumo", " ")]:
            with self.assertRaises(ValueError):
                checkpoint(self.project, "codex", "preview", summary, next_action)
        self.assertEqual((self.project / "manifest.json").read_bytes(), original)
        validate_project(self.project)

    def test_approval_digest_and_revocation(self):
        with self.assertRaises(ValueError): require_approval(self.project)
        approve(self.project, "human", "FIXTURE: autorização sintética exclusiva do teste")
        require_approval(self.project)
        self.edit("timeline", lambda value: value["scenes"][0].update(title="Mudou"))
        with self.assertRaises(ValueError): require_approval(self.project)
        approve(self.project, "human", "FIXTURE: nova autorização sintética")
        require_approval(self.project)
        approve(self.project, "human", "FIXTURE: revogação", "revoked")
        with self.assertRaises(ValueError): require_approval(self.project)

    def test_approval_needs_human_and_evidence(self):
        for by, ref in [("codex", "Teste"), ("human", " ")]:
            with self.assertRaises(ValueError): approve(self.project, by, ref)

    def test_invalid_temporal_and_reference_data_are_rejected(self):
        original = (self.project / "timeline.json").read_bytes()
        mutations = [lambda t: t["scenes"][0].update(end_frame=49),
            lambda t: t["scenes"][0].update(start_frame=1),
            lambda t: t["events"].append({"id": "bad", "kind": "sfx", "start_frame": 0,
                "end_frame": 50, "params": {}}),
            lambda t: t["scenes"][0].update(asset_id="absent")]
        for mutation in mutations:
            (self.project / "timeline.json").write_bytes(original)
            self.edit("timeline", mutation)
            with self.assertRaises(ValueError): validate_project(self.project)

    def test_duplicate_ids_and_unknown_fields_rejected(self):
        self.edit("timeline", lambda t: t["scenes"].append(t["scenes"][0].copy()))
        with self.assertRaisesRegex(ValueError, "duplicados"): validate_project(self.project)
        with self.assertRaises(ValueError): schema_validate({"schema_version": "1.0", "approvals": [], "unknown": 1}, "approvals")

    def test_asset_paths_cannot_escape_through_symlink(self):
        (self.project / "media/outside").symlink_to(Path(self.tmp.name))
        for name in ["../outside", "/etc/passwd", "media/outside/file"]:
            with self.assertRaises(ValueError): local_path(self.project, name)

    def test_lock_prevents_concurrent_writers(self):
        with project_lock(self.project):
            with self.assertRaises(ValueError): checkpoint(self.project, "claude", "briefing", "Teste", "Next")
        self.assertFalse((self.project / ".studio.lock").exists())

    def test_interrupted_multifile_checkpoint_can_be_recovered(self):
        real_write = storage.atomic_write
        count = 0
        def fail_third(*args, **kwargs):
            nonlocal count
            count += 1
            if count == 3: raise OSError("Falha simulada")
            return real_write(*args, **kwargs)
        with patch.object(storage, "atomic_write", side_effect=fail_third):
            with self.assertRaises(OSError): checkpoint(self.project, "codex", "preview", "Persistido", "Revisar")
        with self.assertRaisesRegex(ValueError, "Transação incompleta"): validate_project(self.project)
        recover(self.project)
        self.assertEqual(validate_project(self.project)["manifest"]["revision"], 1)
        self.assertIn("Persistido", (self.project / "HANDOFF.md").read_text())

    def test_schema_invalid_transaction_is_not_started(self):
        with project_lock(self.project):
            with self.assertRaises(ValueError): transaction(self.project, {"manifest.json": "{}"})
        self.assertFalse((self.project / ".studio-pending.json").exists())
        validate_project(self.project)
