"""Explicit graph reachability, isolation, export and CLI contracts."""
import argparse
import json
from pathlib import Path
import tempfile
import unittest

import yaml

from core.studio.graphs import build_graph, execute, local_graph, register, write_graph


def note(root, filename, identifier, body="", **updates):
    metadata = {"id": identifier, "titulo": identifier, "tipo": "tecnica", "categoria": "motion-graphics",
                "descricao": "Fixture de ligações explícitas", "tags": ["motion"], "ferramentas": [], "fontes": [],
                "criado_em": "2026-12-07", "ultima_revisao": "2026-12-07", "versao": "1.0.0",
                "status": "experimental", "dependencias": [], "projetos": [], "testes": [],
                "limitacoes": ["Fixture"], "agente_responsavel": "codex"}
    metadata.update(updates)
    path = root / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + yaml.safe_dump(metadata, allow_unicode=True) + "---\n\n" + body, encoding="utf-8")
    return path


class GraphTests(unittest.TestCase):
    def fixture(self, root):
        note(root, "a.md", "note-a", "[[sub/b|B]] [[sub/b]] [externo](../../outside.md)\n```\n[[missing]]\n```\n")
        note(root, "sub/b.md", "note-b", "[[c]]")
        note(root, "c.md", "note-c")
        note(root, "incoming.md", "note-incoming", "[[a]]")
        note(root, "isolated.md", "note-isolated")
        (root / "templates").mkdir()
        (root / "templates/empty.md").write_text("No metadata: must not become a node")

    def test_directed_edges_backlinks_duplicates_and_exclusion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            self.fixture(root)
            graph = build_graph(root)
            self.assertEqual(len(graph["nodes"]), 5)
            self.assertEqual({(e["source"], e["target"]) for e in graph["edges"]},
                             {("note-a", "note-b"), ("note-b", "note-c"), ("note-incoming", "note-a")})
            a = next(n for n in graph["nodes"] if n["id"] == "note-a")
            self.assertEqual([n["id"] for n in a["backlinks"]], ["note-incoming"])
            self.assertEqual([n["id"] for n in a["outgoing"]], ["note-b"])
            self.assertFalse(graph["rag_implemented"])

    def test_local_bfs_follows_both_directions_and_depth(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            self.fixture(root)
            graph = build_graph(root)
            self.assertEqual([n["id"] for n in local_graph(graph, "note-a", 0)["nodes"]], ["note-a"])
            one = local_graph(graph, "a.md", 1)
            self.assertEqual({n["id"] for n in one["nodes"]}, {"note-a", "note-b", "note-incoming"})
            two = local_graph(graph, str(root / "a.md"), 2)
            self.assertEqual({n["id"] for n in two["nodes"]}, {"note-a", "note-b", "note-c", "note-incoming"})
            self.assertNotIn("note-isolated", {n["id"] for n in two["nodes"]})
            self.assertEqual(len(graph["nodes"]), 5)  # Local views never mutate the source graph.

    def test_invalid_focus_depth_and_vault_fail_clearly(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            self.fixture(root)
            graph = build_graph(root)
            for focus, depth in (("../outside.md", 1), ("absent", 1), ("note-a", -1), ("note-a", 9), ("note-a", True)):
                with self.subTest(focus=focus, depth=depth), self.assertRaises(ValueError):
                    local_graph(graph, focus, depth)
            note(root, "broken.md", "broken", "[[nonexistent]]")
            with self.assertRaisesRegex(ValueError, "knowledge-check"):
                build_graph(root)

    def test_export_is_offline_escapes_markup_and_preserves_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            source = note(root, "safe name.md", "safe-name", titulo="</script><script>alert(1)</script>")
            original = source.read_bytes()
            output = Path(temp) / "artifacts"
            result = write_graph(build_graph(root), output)
            html = Path(result["html"]).read_text()
            self.assertIn("\\u003c/script>", html)
            self.assertNotIn("</script><script>alert(1)</script>", html)
            self.assertIn("safe%20name.md", html)
            self.assertIn("obsidian://open?path=", html)
            self.assertNotIn('<script src=', html)
            self.assertNotIn("https://cdn", html)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(json.loads(Path(result["json"]).read_text())["nodes"][0]["id"], "safe-name")
            with self.assertRaisesRegex(ValueError, "Artefato já existe"):
                write_graph(build_graph(root), output)
            write_graph(build_graph(root), output, overwrite=True)

    def test_no_external_symlink_is_read_or_followed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            source = note(root, "a.md", "note-a")
            outside = Path(temp) / "private.md"
            outside.write_text("PRIVATE_SENTINEL")
            (root / "outside.md").symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "simbólico"):
                build_graph(root)
            (root / "outside.md").unlink()
            graph = build_graph(root)
            (Path(temp) / "exports").symlink_to(root, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "simbólico"):
                write_graph(graph, Path(temp) / "exports")
            self.assertNotIn("PRIVATE_SENTINEL", json.dumps(graph))
            self.assertTrue(source.is_file())

    def test_register_execute_and_local_json_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vault"
            self.fixture(root)
            parser = argparse.ArgumentParser()
            register(parser.add_subparsers(dest="command", required=True))
            args = parser.parse_args(["graph-local", "note-a", "--depth", "1", "--vault", str(root), "--output-dir", str(Path(temp) / "artifacts")])
            result = execute(args)
            snapshot = json.loads(Path(result["json"]).read_text())
            self.assertEqual(snapshot["mode"], "local")
            self.assertEqual(snapshot["focus_id"], "note-a")
            self.assertEqual(len(snapshot["nodes"]), 3)
            html = Path(result["html"]).read_text()
            self.assertIn('"id": "note-isolated"', html)  # Full source snapshot makes refocusing possible offline.
            self.assertIn('"initial_view": {"mode": "local", "focus_id": "note-a", "depth": 1}', html)


if __name__ == "__main__":
    unittest.main()
