import argparse
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from core.studio import agency, cli
from core.studio.storage import ROOT, read_json

HASH = "a" * 64


class AgencyTests(unittest.TestCase):
    def setUp(self):
        self.config = agency.load_config()
        self.example = read_json(ROOT / "workflows/agencia/exemplo-ficticio.json")
        self.docs = {d["kind"]: d for d in self.example["artifacts"]}

    def rejects(self, kind, change, message):
        doc = deepcopy(self.example.get(kind) or self.docs[kind])
        change(doc if kind in agency.RECORDS else doc["content"])
        with self.assertRaisesRegex(ValueError, message):
            agency.validate(doc, kind, self.config)

    def approval(self, **extra):
        return {"by": "human", "reference": "FIXTURE: autorização sintética do teste",
                "at": "2026-01-05T12:00:00+00:00", "subject_sha256": HASH, **extra}

    # Configuração

    def test_registry_points_only_to_real_commands_and_skills(self):
        action = next(a for a in cli.parser()._actions if isinstance(a, argparse._SubParsersAction))
        skills = {s["name"] for s in read_json(ROOT / "shared-skills/manifest.json")["skills"]}
        for name, cap in self.config["capabilities"].items():
            with self.subTest(name):
                self.assertIn(cap["effect"], {"read", "write-local", "external-read", "external-write", "spend"})
                self.assertIn(cap["status"], {"available", "manual", "disabled"})
                self.assertLessEqual(set(cap.get("commands", [])), set(action.choices))
                self.assertLessEqual(set(cap.get("skills", [])), skills)
                if cap["status"] == "available":
                    self.assertTrue(cap.get("commands") or cap.get("skills"))
                else:
                    self.assertTrue(cap["blocker"].strip())

    def test_every_agent_has_limited_permissions_and_a_verifiable_output(self):
        schema = read_json(agency.SCHEMA)["$defs"]
        agents = self.config["agents"]
        self.assertEqual([a["id"] for a in agents], schema["agent_id"]["enum"])
        produced = {k for a in agents for k in a["produces"]}
        self.assertEqual(produced, set(agency.artifact_kinds()))
        used = set()
        for item in agents:
            caps = set(item["capabilities"])
            self.assertTrue(item["produces"], item["id"])
            self.assertLess(caps, set(self.config["capabilities"]))
            self.assertLessEqual(set(item["consumes"]), produced)
            used |= caps
        self.assertEqual(used, set(self.config["capabilities"]))

    def test_risky_duties_stay_separated(self):
        effects = {a["id"]: {self.config["capabilities"][c]["effect"] for c in a["capabilities"]} for a in self.config["agents"]}
        self.assertFalse(effects["market-intelligence"] & agency.GUARDED)
        self.assertEqual(effects["reviewer"], {"read"})
        self.assertFalse(effects["director"] & agency.GUARDED)
        self.assertEqual(self.config["default_autonomy"], "assisted")

    # Contratos

    def test_fictional_example_covers_and_links_every_contract(self):
        for kind in agency.RECORDS:
            agency.validate(self.example[kind], kind, self.config)
        self.assertEqual(set(self.docs), set(agency.artifact_kinds()))
        hashes = {}

        def refs(value):
            if isinstance(value, dict):
                if set(value) == {"kind", "id", "version", "sha256"}:
                    yield value
                for item in value.values():
                    yield from refs(item)
            elif isinstance(value, list):
                for item in value:
                    yield from refs(item)
        for doc in self.example["artifacts"]:
            agency.validate(doc, config=self.config)
            for ref in refs(doc["content"]):
                self.assertEqual(hashes[ref["kind"], ref["id"], ref["version"]], ref["sha256"])
            hashes[doc["kind"], doc["id"], doc["version"]] = agency.content_sha256(doc)

    def test_dossier_separates_fact_from_hypothesis_and_has_no_private_metrics(self):
        def unsupported(c): c["references"][0]["findings"][0]["evidence"] = []
        self.rejects("dossier", unsupported, "dossier/content.references.0.findings.0.evidence")
        for name in ("spend", "revenue", "roas", "conversions"):
            self.rejects("dossier", lambda c: c["references"][0]["metrics"].update({name: 10}), name)
        self.rejects("dossier", lambda c: c.update(references=[], gaps=[]), "lacunas")

    def test_only_the_responsible_agent_produces_each_artifact(self):
        review = deepcopy(self.docs["review-report"])
        review["produced_by"] = "video-editor"
        with self.assertRaisesRegex(ValueError, "não produz"):
            agency.validate(review, config=self.config)

    def test_brand_accepts_variable_names_never_secrets(self):
        self.rejects("brand", lambda b: b["credential_refs"].update(meta="EAAB-segredo-123"), "credential_refs")

    def test_campaign_starts_paused_with_consistent_budget(self):
        self.rejects("campaign-plan", lambda c: c.update(initial_status="ACTIVE"), "PAUSED")
        self.rejects("campaign-plan", lambda c: c["daily_budget"].update(micros=200_000_000), "Orçamento")
        self.rejects("campaign-plan", lambda c: c["daily_budget"].update(currency="USD"), "Orçamento")

    def test_publication_needs_platform_receipt(self):
        self.rejects("publication", lambda c: c.update(state="published"), "identificador")

    # Tarefas e permissões

    def test_task_rules(self):
        self.rejects("task", lambda t: t.update(capabilities=["publish-buffer"]), "permissão")
        self.rejects("task", lambda t: t.update(expected_outputs=["production"]), "não produz")
        self.rejects("task", lambda t: t.update(depends_on=[t["id"]]), "dela mesma")
        self.rejects("task", lambda t: t.update(status="succeeded"), "diverge do histórico")
        self.rejects("task", lambda t: t.update(attempt=4), "limite")

        def paid(task):
            task.update(assignee="video-editor", expected_outputs=["production"], capabilities=["voice-paid"])
        self.rejects("task", paid, "exige aprovação")

        def started(task):
            paid(task)
            task["approval"]["required"] = True
            task["status"] = "running"
            task["history"].append({"at": "2026-01-05T12:01:00Z", "actor": "director", "from": "queued", "to": "running", "note": "x"})
        self.rejects("task", started, "sem a aprovação")

    def test_uncertain_external_call_is_never_retried_automatically(self):
        for new in ("succeeded", "failed"):
            agency.check_transition("uncertain", new)
        for old, new in (("uncertain", "queued"), ("uncertain", "running"), ("succeeded", "queued"), ("cancelled", "running")):
            with self.assertRaises(ValueError):
                agency.check_transition(old, new)

    def test_authorize_blocks_foreign_disabled_and_unapproved_use(self):
        allow = lambda *a, **k: agency.authorize(self.config, *a, **k)
        allow("market-intelligence", "reference-metadata")
        for args, message in ((("reviewer", "production-render"), "permissão"),
                              (("traffic-manager", "ads-activate"), "desativada"),
                              (("video-editor", "voice-paid"), "aprovação humana")):
            with self.assertRaisesRegex(ValueError, message):
                allow(*args)
        limit = {"spend_limit": {"currency": "USD", "micros": 50_000}}
        allow("video-editor", "voice-paid", approval=self.approval(**limit), subject_sha256=HASH)
        cases = ((self.approval(**limit), "b" * 64, "outro conteúdo"), (self.approval(), HASH, "teto"),
                 (self.approval(**limit, expires_at="2026-01-06T00:00:00Z"), HASH, "expirou"),
                 ({**self.approval(**limit), "by": "director"}, HASH, "human"))
        for approval, sha, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                allow("video-editor", "voice-paid", approval=approval, subject_sha256=sha, at=datetime(2026, 1, 7, tzinfo=timezone.utc))

    # Revisão

    def review(self, score, issues=(), pending=()):
        criteria = [{"id": c, "score": None if c in pending else score, "method": "pending" if c in pending else "human", "note": "x"}
                    for c in self.config["review_policy"]["weights"]]
        return agency.review_result(self.config["review_policy"], criteria, list(issues))

    def test_review_bands(self):
        for score, verdict in ((100, "approved"), (90, "approved"), (89.99, "changes-requested"), (75, "changes-requested"), (74.99, "rejected")):
            self.assertEqual(self.review(score), (score, verdict))

    def test_critical_issue_rejects_and_unheard_audio_waits_for_human(self):
        self.assertEqual(self.review(100, [{"severity": "critical"}]), (100, "rejected"))
        self.assertEqual(self.review(100, pending=("audio-quality",)), (None, "pending-human"))
        self.assertEqual(self.review(100, [{"severity": "critical"}], ("audio-quality",)), (None, "rejected"))

    def test_report_cannot_claim_another_verdict_or_skip_criteria(self):
        self.rejects("review-report", lambda c: c["criteria"][0].update(score=0), "diverge")
        self.rejects("review-report", lambda c: c["criteria"].pop(), "cada critério")

        def low(content):
            for item in content["criteria"]:
                item["score"] = 60
            content.update(score=60, verdict="rejected")
        self.rejects("review-report", low, "ao menos um problema")

    # CLI

    def test_cli_checks_without_side_effects(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dossie.json"
            path.write_text(json.dumps(self.docs["dossier"]), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(cli.main(["agency-check", str(path)]), 0)
            self.assertEqual(json.loads(out.getvalue())["sha256"], agency.content_sha256(self.docs["dossier"]))
            for text in ("[]", '{"kind": "inventado"}'):
                path.write_text(text)
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(cli.main(["agency-check", str(path)]), 1)
            self.assertEqual(len(list(Path(tmp).iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
