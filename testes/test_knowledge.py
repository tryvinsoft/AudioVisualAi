"""Busca e maturidade com vaults isolados; nenhuma rede ou RAG."""
import json
from pathlib import Path
import tempfile
import unittest
import yaml
from core.studio.knowledge import search_knowledge,check_knowledge,assess_maturity


def note(path,identifier,title="Iluminação cinematográfica",body="## Técnica\n\nIluminação de produto com luz suave.",**updates):
    meta={"id":identifier,"titulo":title,"tipo":"tecnica","categoria":"iluminacao",
        "descricao":"Técnica testável para o estúdio.","tags":["luz"],"ferramentas":["Blender"],
        "fontes":[],"criado_em":"2026-12-07","ultima_revisao":"2026-12-07","versao":"1.0.0",
        "status":"experimental","dependencias":[],"projetos":[],"testes":[],"limitacoes":["Fixture"],"agente_responsavel":"codex"}
    meta.update(updates)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("---\n"+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False)+"---\n\n"+body+"\n",encoding="utf-8")
    return path


class KnowledgeTests(unittest.TestCase):
    def test_accent_normalization_filters_ranking_and_bounded_excerpts(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            target=note(root/"lighting.md","lighting",body="## Técnica\n\n"+"Iluminação de produto. "*80,status="validado",testes=["python3 -m unittest testes.test_motion"])
            note(root/"edit.md","editing",title="Edição",body="## Montagem\n\nLuz e som na edição.",categoria="edicao")
            result=search_knowledge(root,"iluminacao cinematografica",status="validado",category="Iluminação",limit=1)
            self.assertEqual(result["results"][0]["path"],str(target))
            excerpt=result["results"][0]["excerpts"][0]
            self.assertLessEqual(len(excerpt["text"]),240)
            self.assertIn(excerpt["text"],target.read_text().splitlines()[excerpt["line"]-1])
            self.assertFalse((root/".knowledge").exists())
            title_only=search_knowledge(root,"cinematografica")["results"][0]["excerpts"][0]
            self.assertIn(title_only["text"],target.read_text().splitlines()[title_only["line"]-1])

    def test_wikilinks_headers_aliases_backlinks_and_outside_markdown(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/"vault"
            a=note(root/"a.md","note-a",body="## Começo\n\nVeja [[sub/b#Técnica|luz]] e [arquivo externo](../../other.md).\n```\n[[inexistente]]\n```\n`[[outro-inexistente]]`")
            note(root/"sub/b.md","note-b",title="Técnica B")
            self.assertTrue(check_knowledge(root)["valid"])
            result=search_knowledge(root,"iluminacao")
            first=next(v for v in result["results"] if v["id"]=="note-a")
            second=next(v for v in result["results"] if v["id"]=="note-b")
            self.assertEqual(first["related"],["sub/b.md"])
            self.assertEqual(second["backlinks"],["a.md"])

    def test_duplicate_id_missing_dependency_and_bad_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            note(root/"a.md","same",body="## A\n\n[[missing]] [[b#unknown]]",dependencias=["missing-id"])
            note(root/"b.md","same")
            check=check_knowledge(root)
            self.assertFalse(check["valid"])
            messages=" ".join(e["message"] for e in check["errors"])
            self.assertIn("ID duplicado",messages)
            self.assertIn("Dependência",messages)
            self.assertIn("Destino de link inexistente",messages)
            self.assertIn("Cabeçalho",messages)

    def test_validation_requires_evidence_and_complete_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            note(root/"invalid.md","invalid",status="validado")
            result=check_knowledge(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("evidência" in e["message"] for e in result["errors"]))
            (root/"unsafe.md").write_text("---\nvalue: !!python/object/apply:os.system ['touch /tmp/never-run']\n---\n")
            result=check_knowledge(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("ConstructorError" in e["message"] for e in result["errors"]))

    def test_templates_and_symlinks_are_not_indexed(self):
        with tempfile.TemporaryDirectory() as temp:
            parent=Path(temp)
            root=parent/"vault"
            note(root/"real.md","real")
            (root/"templates").mkdir()
            (root/"templates/placeholder.md").write_text("unfilled template")
            outside=note(parent/"private.md","private",body="Secret words")
            (root/"linked.md").symlink_to(outside)
            result=search_knowledge(root,"Secret")
            self.assertEqual(result["results"],[])
            self.assertEqual(result["scanned_documents"],1)
            self.assertTrue(any("simbólico" in e["message"] for e in result["warnings"]))

    def test_logging_opt_in_omits_raw_query_and_counts_usage(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            note(root/"a.md","note-a")
            query="minha consulta privada sobre iluminacao"
            search_knowledge(root,query)
            self.assertFalse((root/".knowledge").exists())
            search_knowledge(root,query,record=True)
            search_knowledge(root,query,record=True)
            content=(root/".knowledge/usage.jsonl").read_text()
            self.assertNotIn(query,content)
            self.assertNotIn("privada",content)
            result=assess_maturity(root,root/"projects")
            self.assertEqual(result["usage"]["recorded_queries"],2)
            self.assertEqual(result["usage"]["repeated_query_events"],1)
            self.assertIsNone(result["unmeasured"]["context_tokens"])
            self.assertFalse(result["rag_implemented"])

    def test_document_count_alone_never_recommends_rag(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for i in range(101):
                note(root/f"note-{i}.md",f"note-{i}")
            result=assess_maturity(root,root/"projects")
            self.assertEqual(result["relevant_documents"],101)
            self.assertEqual(result["recommendation"],"continue_textual")
            for _ in range(5):
                search_knowledge(root,"zzzzzz missing query",record=True)
            result=assess_maturity(root,root/"projects")
            self.assertEqual(result["recommendation"],"compare_retrieval_experiment")
            self.assertFalse(result["rag_implemented"])

    def test_qualitative_signals_can_trigger_review_below_100_documents(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            note(root/"a.md","note-a")
            for _ in range(5):
                search_knowledge(root,"zzzzzz missing query",record=True)
            result=assess_maturity(root,root/"projects")
            self.assertEqual(result["relevant_documents"],1)
            self.assertEqual(result["recommendation"],"compare_retrieval_experiment")
            self.assertFalse(result["rag_implemented"])

    def test_canvas_nodes_edges_and_file_references(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            note(root/"a.md","note-a")
            canvas=root/"board.canvas"
            canvas.write_text(json.dumps({"nodes":[{"id":"a","type":"file","file":"a.md"},{"id":"b","type":"text","text":"Study"}],"edges":[{"id":"edge","fromNode":"a","toNode":"b"}]}))
            self.assertTrue(check_knowledge(root)["valid"])
            canvas.write_text(json.dumps({"nodes":[{"id":"a","type":"file","file":"../outside.md"}],"edges":[]}))
            self.assertFalse(check_knowledge(root)["valid"])
            canvas.write_text(json.dumps({"nodes":[{"id":"a","type":"text"}],"edges":[{"id":"edge","fromNode":"a","toNode":"missing"}]}))
            self.assertFalse(check_knowledge(root)["valid"])

    def test_export_stage_alone_does_not_count_completed_projects(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/"vault"
            note(root/"a.md","note-a",tipo="experimento",status="validado",testes=["executed fixture"])
            projects=Path(temp)/"projects"
            folder=projects/"sample"
            folder.mkdir(parents=True)
            (folder/"manifest.json").write_text(json.dumps({"stage":"export"}))
            result=assess_maturity(root,projects)
            self.assertEqual(result["validated_experiments"],1)
            self.assertEqual(result["projects"]["declared_export_stage"],1)
            self.assertEqual(result["projects"]["completed_with_current_technical_evidence"],0)
            self.assertEqual(result["projects"]["unknown"],1)

    def test_invalid_queries_rejected_before_logging(self):
        with tempfile.TemporaryDirectory() as temp:
            for query,kwargs in (("",{}),("de para",{}),("motion",{"limit":0}),("motion",{"status":"inventado"})):
                with self.assertRaises(ValueError):
                    search_knowledge(Path(temp),query,**kwargs)

    def test_partial_final_and_wrong_project_report_never_count_complete(self):
        from core.studio.project import init_project
        from core.studio.storage import artifact_digest,digest
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)
            vault=base/"vault"
            note(vault/"a.md","note-a")
            projects=base/"projects"
            folder=init_project(projects,"fixture","Fixture","Technical evidence test")
            manifest=json.loads((folder/"manifest.json").read_text())
            manifest["stage"]="export"
            (folder/"manifest.json").write_text(json.dumps(manifest))
            timeline=json.loads((folder/"timeline.json").read_text())
            timeline["duration_frames"]=96
            timeline["scenes"].append({"id":"s02","start_frame":48,"end_frame":96,"source":"color"})
            (folder/"timeline.json").write_text(json.dumps(timeline))
            (folder/"approvals.json").write_text(json.dumps({"approvals":[{"decision":"approved","by":"human","artifact_sha256":artifact_digest(folder)}]}))
            report_path=folder/"exportacoes/final.qc.json"
            (folder/"exportacoes/final.mp4").write_bytes(b"isolated report fixture; not a real render")
            report={"passed":True,"mode":"final","scene_id":"s01","rendered_frames":48,"project_id":"fixture","timeline_sha256":digest(folder/"timeline.json")}
            report_path.write_text(json.dumps(report))
            self.assertEqual(assess_maturity(vault,projects)["projects"]["completed_with_current_technical_evidence"],0)
            report.update(scene_id=None,rendered_frames=96)
            report_path.write_text(json.dumps(report))
            self.assertEqual(assess_maturity(vault,projects)["projects"]["completed_with_current_technical_evidence"],1)
            report["project_id"]="other-project"
            report_path.write_text(json.dumps(report))
            self.assertEqual(assess_maturity(vault,projects)["projects"]["completed_with_current_technical_evidence"],0)


if __name__=="__main__":
    unittest.main()
