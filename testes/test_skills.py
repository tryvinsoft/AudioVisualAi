"""Observable installation guarantees; no client session or API call required."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("sync_skills", REPO / "scripts/sync_skills.py")
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)


class SkillInstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        source = self.root / "shared-skills"
        folder = source / "example"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(
            "---\nname: example\ndescription: Example instruction for a concrete task.\n---\nRead STUDIO.md.\n",
            encoding="utf-8",
        )
        (source / "manifest.json").write_text(
            json.dumps({"skills": [{"name": "example", "compatible_agents": ["codex", "claude"]}]}),
            encoding="utf-8",
        )

    def test_relative_links_resolve_to_same_source_and_update_immediately(self):
        report = sync.sync_skills(self.root)
        self.assertEqual(report["status"], "complete")
        original = self.root / "shared-skills/example/SKILL.md"
        original.write_text(original.read_text() + "New shared instruction.\n")
        for relative in sync.AGENT_PATHS.values():
            installed = self.root / relative / "example"
            self.assertTrue(installed.is_symlink())
            self.assertFalse(os.path.isabs(os.readlink(installed)))
            self.assertEqual((installed / "SKILL.md").read_bytes(), original.read_bytes())

    def test_second_install_is_idempotent(self):
        sync.sync_skills(self.root)
        links = [self.root / relative / "example" for relative in sync.AGENT_PATHS.values()]
        before = [link.lstat().st_mtime_ns for link in links]
        report = sync.sync_skills(self.root)
        self.assertEqual([row["status"] for row in report["results"]], ["ready", "ready"])
        self.assertEqual([link.lstat().st_mtime_ns for link in links], before)

    def test_check_does_not_create_directories(self):
        report = sync.sync_skills(self.root, check=True)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual([row["status"] for row in report["results"]], ["missing", "missing"])
        self.assertFalse((self.root / ".agents").exists())
        self.assertFalse((self.root / ".claude").exists())

    def test_existing_file_is_preserved_and_other_agent_installs(self):
        folder = self.root / ".agents/skills"
        folder.mkdir(parents=True)
        existing = folder / "example"
        existing.write_text("Keep my work", encoding="utf-8")
        report = sync.sync_skills(self.root)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(existing.read_text(), "Keep my work")
        self.assertEqual(report["results"][0]["status"], "conflict")
        self.assertTrue((self.root / ".claude/skills/example").is_symlink())

    def test_broken_unknown_symlink_is_preserved(self):
        folder = self.root / ".agents/skills"
        folder.mkdir(parents=True)
        existing = folder / "example"
        existing.symlink_to("missing-third-party")
        report = sync.sync_skills(self.root)
        self.assertEqual(report["results"][0]["status"], "conflict")
        self.assertEqual(os.readlink(existing), "missing-third-party")

    def test_looping_unknown_symlink_is_preserved(self):
        folder = self.root / ".agents/skills"
        folder.mkdir(parents=True)
        existing = folder / "example"
        existing.symlink_to("example")
        report = sync.sync_skills(self.root)
        self.assertEqual(report["results"][0]["status"], "conflict")
        self.assertEqual(os.readlink(existing), "example")

    def test_read_only_agent_does_not_prevent_other_agent(self):
        original_mkdir = Path.mkdir
        denied = self.root / ".agents/skills"

        def mkdir(path, *args, **kwargs):
            if path == denied:
                raise PermissionError("read-only mount")
            return original_mkdir(path, *args, **kwargs)

        with patch.object(Path, "mkdir", mkdir):
            report = sync.sync_skills(self.root)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(report["results"][0]["status"], "unavailable")
        self.assertTrue((self.root / ".claude/skills/example").is_symlink())

    def test_explicit_destination_is_supported_without_default_writes(self):
        destination = self.root / "chosen/codex/skills"
        report = sync.sync_skills(self.root, {"codex": destination})
        self.assertEqual(report["status"], "complete")
        self.assertTrue((destination / "example").is_symlink())
        self.assertFalse((self.root / ".agents").exists())
        self.assertFalse((self.root / ".claude").exists())

    def test_symlink_destination_is_not_followed(self):
        outside = self.root / "other-work"
        outside.mkdir()
        (self.root / ".agents").symlink_to(outside, target_is_directory=True)
        report = sync.sync_skills(self.root)
        self.assertEqual(report["results"][0]["status"], "unavailable")
        self.assertEqual(list(outside.iterdir()), [])

    def test_invalid_frontmatter_prevents_all_mutation(self):
        (self.root / "shared-skills/example/SKILL.md").write_text("No frontmatter")
        with self.assertRaises(ValueError):
            sync.sync_skills(self.root)
        self.assertFalse((self.root / ".agents").exists())
        self.assertFalse((self.root / ".claude").exists())

    def test_untrusted_name_cannot_escape_skill_source(self):
        manifest = self.root / "shared-skills/manifest.json"
        manifest.write_text(json.dumps({"skills": [{"name": "../elsewhere", "compatible_agents": ["codex"]}]}))
        with self.assertRaises(ValueError):
            sync.sync_skills(self.root)
        self.assertFalse((self.root / ".agents").exists())

    def _bundle_manifest(self, source):
        (self.root / "shared-skills/manifest.json").write_text(json.dumps({"skills": [
            {"name": "bundled", "source": source, "compatible_agents": ["codex", "claude"]}]}))

    def test_bundled_skill_keeps_relative_references(self):
        bundle = self.root / "shared-skills/vendor/pack"
        (bundle / "skills/bundled").mkdir(parents=True)
        (bundle / "references").mkdir()
        (bundle / "references/rules.md").write_text("rules")
        (bundle / "skills/bundled/SKILL.md").write_text("---\nname: bundled\ndescription: Bundle.\n---\nBody.\n")
        self._bundle_manifest("vendor/pack/skills/bundled")
        self.assertEqual(sync.sync_skills(self.root)["status"], "complete")
        self.assertEqual(sync.sync_skills(self.root, check=True)["status"], "complete")
        for relative in sync.AGENT_PATHS.values():
            installed = self.root / relative / "bundled"
            self.assertEqual((installed / "../../references/rules.md").read_text(), "rules")

    def test_bundled_source_cannot_escape_or_follow_symlink(self):
        outside = self.root / "outside/bundled"
        outside.mkdir(parents=True)
        (outside / "SKILL.md").write_text("---\nname: bundled\ndescription: X.\n---\nBody.\n")
        (self.root / "shared-skills/linked").symlink_to(self.root / "outside", target_is_directory=True)
        for source in ("../outside/bundled", str(outside), "linked/bundled", "example"):
            with self.subTest(source=source):
                self._bundle_manifest(source)
                with self.assertRaises(ValueError):
                    sync.sync_skills(self.root)
        self.assertFalse((self.root / ".agents").exists())


class InstagramBundleTests(unittest.TestCase):
    def test_vendored_files_match_lock(self):
        bundle = REPO / "shared-skills/vendor/instagram-skills"
        lock = json.loads((bundle.parent / "instagram-skills.lock.json").read_text())
        actual = {str(p.relative_to(bundle)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in bundle.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(actual, lock["sha256"])


if __name__ == "__main__":
    unittest.main()
