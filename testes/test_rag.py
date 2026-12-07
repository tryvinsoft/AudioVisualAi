"""RAG textual em repositórios temporários; nenhum modelo ou rede externa."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest

from core.studio import rag
from testes.test_knowledge import note


class FakeEmbedder:
    """Duas dimensões: 'sombrio' e 'escuro' são sinônimos; o resto é ortogonal."""
    model = "fake:1"

    def __init__(self, key="fake:1@a"):
        self.key, self.calls = key, []

    def embed(self, texts, query=False):
        self.calls.append((query, list(texts)))
        return [rag._unit([1, .1] if any(w in t.lower() for w in ("sombrio", "escuro")) else [0, 1]) for t in texts]


class Offline:
    model = "ausente:1"

    @property
    def key(self):
        raise rag.EmbeddingError("Ollama indisponível")


class RagTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.vault = self.root / "conhecimento"
        self.light = note(self.vault / "luz.md", "luz", title="Render escuro", body="## Causa\n\nO denoiser falhou. [[som]]",
                          limitacoes=["Só na versão 3.0.1"])
        self.sound = note(self.vault / "som.md", "som", title="Passos", body="## Foley\n\nSons de passos.", categoria="som")

    def paths(self, query, **options):
        options.setdefault("model", None)  # o modelo padrão exigiria o Ollama do host
        return [r["path"] for r in rag.search(query, self.root, **options)["results"]]

    def test_results_carry_provenance_and_links(self):
        result = rag.search("denoiser", self.root, model=None)["results"][0]
        start, end = result["lines"]
        self.assertEqual("\n".join(self.light.read_text().splitlines()[start - 1:end]), result["text"])
        self.assertEqual((result["id"], result["status"], result["heading"]), ("luz", "experimental", "Causa"))
        self.assertEqual(result["limitacoes"], ["Só na versão 3.0.1"])
        self.assertEqual(result["related"], ["conhecimento/som.md"])

    def test_edits_and_removals_reach_the_next_search_without_reindexing(self):
        self.assertEqual(self.paths("denoiser"), ["conhecimento/luz.md"])
        note(self.light, "luz", title="Render escuro", body="## Causa\n\nMemória insuficiente.")
        self.assertEqual(self.paths("denoiser"), [])
        self.assertEqual(self.paths("memoria insuficientes"), ["conhecimento/luz.md"])
        self.light.unlink()
        self.assertEqual(self.paths("memoria"), [])

    def test_only_changed_chunks_are_embedded_and_orphans_are_dropped(self):
        fake = FakeEmbedder()
        first = rag.build_index(self.root, fake)
        self.assertEqual(first["embedded"], first["chunks"])
        self.assertEqual(rag.build_index(self.root, fake)["embedded"], 0)
        note(self.sound, "som", title="Passos", body="## Foley\n\nSons de porta.", categoria="som")
        self.assertEqual(rag.build_index(self.root, fake)["embedded"], 1)
        self.sound.unlink()
        self.light.write_text(self.light.read_text().replace(" [[som]]", ""))
        status = rag.build_index(self.root, fake)
        self.assertEqual(rag.index_status(self.root)["vectors"], {fake.key: status["chunks"]})

    def test_new_weights_do_not_reuse_old_vectors(self):
        rag.build_index(self.root, FakeEmbedder())
        other = FakeEmbedder("fake:1@b")
        self.assertGreater(rag.build_index(self.root, other)["embedded"], 0)

    def test_hybrid_finds_synonym_that_words_miss(self):
        self.assertEqual(self.paths("sombrio", mode="bm25"), [])
        self.assertEqual(self.paths("sombrio", mode="hybrid", model=FakeEmbedder())[0], "conhecimento/luz.md")

    def test_missing_model_falls_back_only_in_auto(self):
        found = rag.search("denoiser", self.root, model=Offline())
        self.assertEqual((found["mode"], found["model"]), ("bm25", None))
        self.assertTrue(found["results"])
        self.assertIn("Busca só por palavras", found["warnings"][-1]["message"])
        with self.assertRaises(rag.EmbeddingError):
            rag.search("denoiser", self.root, mode="hybrid", model=Offline())

    def test_filters_apply_to_both_rankings_and_outdated_is_opt_in(self):
        note(self.vault / "velha.md", "velha", title="Escuro antigo", body="## A\n\nescuro denoiser", status="desatualizado")
        for options in ({"mode": "bm25"}, {"mode": "vector", "model": FakeEmbedder()}):
            self.assertNotIn("conhecimento/velha.md", self.paths("escuro", **options))
            self.assertIn("conhecimento/velha.md", self.paths("escuro", outdated=True, **options))
            self.assertEqual(set(self.paths("escuro", status="desatualizado", **options)), {"conhecimento/velha.md"})
            self.assertNotIn("conhecimento/luz.md", self.paths("escuro", category="Som", **options))

    def test_corpus_is_an_allowlist(self):
        files = {"shared-skills/luz/SKILL.md": True, "shared-skills/vendor/x/skills/y/SKILL.md": False,
                 "biblioteca/estilos/neon.md": True, "biblioteca/vozes/privada.md": False, "documentacao/GUIA.md": True,
                 "projetos/meu/DECISIONS.md": True, "projetos/demo-x/DECISIONS.md": False, "projetos/meu/HANDOFF.md": False}
        for name in files:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text("# Título\n\nzebra\n")
        (self.root / "documentacao/LINK.md").symlink_to(self.root / "biblioteca/vozes/privada.md")
        self.assertEqual(set(self.paths("zebra", limit=20)), {name for name, included in files.items() if included})

    def test_extra_properties_are_searchable(self):
        note(self.vault / "glitch.md", "glitch", title="Glitch", body="## Uso\n\nTexto.", intensidade="frenetica", parametros={"fps": 12})
        self.assertEqual(self.paths("frenética"), ["conhecimento/glitch.md"])

    def test_library_json_records_are_documents(self):
        catalog = self.root / "biblioteca/efeitos/catalogo.json"
        catalog.parent.mkdir(parents=True)
        record = {"id": "iris", "nome": "Íris", "descricao": "Círculo revela o plano.", "status": "testado", "limitacoes": ["Só 1080p"],
                  "parametros": {"fundo": {"descricao": "zebra"}, "raio": {"padrao": 2, "descricao": "Abertura inicial"}}}
        catalog.write_text(json.dumps({"efeitos": [record, {**record, "id": "rasgo", "nome": "Rasgo", "descricao": "Papel."}]}, indent=1))
        (catalog.parent / "fixture.json").write_text('{"colunas": [1, "circulo"]}')
        result = rag.search("circulo", self.root, model=None)["results"]
        self.assertEqual([r["path"] for r in result], ["biblioteca/efeitos/catalogo.json#iris"])
        self.assertEqual((result[0]["status"], result[0]["limitacoes"]), ("testado", ["Só 1080p"]))
        self.assertIn('"iris"', catalog.read_text().splitlines()[result[0]["lines"][0] - 1])
        self.assertEqual(len(self.paths("abertura", status="testado")), 2)
        self.assertEqual(self.paths("zebra"), [])

    def test_long_document_and_context_budget_are_bounded(self):
        body = "\n\n".join(f"## Parte {i}\n\n" + "cavalo " * 60 for i in range(6))
        note(self.vault / "longa.md", "longa", title="Longa", body=body)
        self.assertEqual(len(self.paths("cavalo", limit=20)), 2)
        found = rag.search("cavalo", self.root, model=None, max_chars=200)["results"]
        self.assertEqual(sum(len(r["text"]) for r in found), 200)
        self.assertTrue(found[-1]["truncated"])

    def test_chunks_keep_code_and_tables_whole(self):
        table = "\n".join(f"| linha {i} | valor |" for i in range(30))
        text = f"# T\n\nintro\n\n## A\n\n```bash\n# comentário\n\ncomando\n```\n\n{table}\n\n### B\n\nfim"
        chunks = rag.chunk_markdown(text.splitlines(), limit=100)
        self.assertEqual([c["heading"] for c in chunks], ["T", "T > A", "T > A", "T > A > B"])
        self.assertIn("# comentário\n\ncomando", chunks[1]["text"])
        self.assertEqual(chunks[2]["text"], table)

    def test_query_syntax_is_inert_and_rebuild_recovers_corrupt_index(self):
        self.assertEqual(self.paths('denoiser" OR title:* NEAR('), ["conhecimento/luz.md"])
        self.assertEqual(self.paths("???"), [])
        rag.index_path(self.root).write_bytes(b"corrompido" * 200)
        with self.assertRaisesRegex(ValueError, "rag-index"):
            self.paths("denoiser")
        rag.build_index(self.root, None, rebuild=True)
        self.assertEqual(self.paths("denoiser"), ["conhecimento/luz.md"])

    def test_ollama_contract_on_loopback(self):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def reply(self, value):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(value).encode())

            def do_GET(self):
                self.reply({"models": [{"name": "embeddinggemma:300m", "digest": "abcdef0123456789"}]})

            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append(payload["input"])
                self.reply({"embeddings": [[3, 4]] * len(payload["input"])})

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        client = rag.Ollama("embeddinggemma:300m", url)
        self.assertTrue(client.key.startswith("embeddinggemma:300m@abcdef012345+"))
        self.assertAlmostEqual(client.embed(["{text} luz"], query=True)[0][0], .6, places=6)
        self.assertEqual(seen, [["task: search result | query: {text} luz"]])
        with self.assertRaisesRegex(rag.EmbeddingError, "não está instalado"):
            rag.Ollama("outro", url).key
        for remote in ("http://example.com:11434", "https://127.0.0.1", "http://127.0.0.1.example.com"):
            with self.assertRaises(ValueError):
                rag.Ollama("m", remote)

    def test_evaluation_cases_point_to_existing_documents(self):
        cases = json.loads((rag.ROOT / "testes/rag_eval.json").read_text())["cases"]
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        for case in cases:
            for target in case["relevant"]:
                self.assertTrue((rag.ROOT / target.partition("#")[0]).is_file(), target)


if __name__ == "__main__":
    unittest.main()
