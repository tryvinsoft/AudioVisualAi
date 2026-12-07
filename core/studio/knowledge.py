"""Busca lexical e verificação de um vault Markdown. Sem rede, embeddings ou DB."""
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import unquote, urlsplit
import yaml

STATUSES={"planejado","experimental","testado","validado","desatualizado"}
TEXT_FIELDS=("id","titulo","tipo","categoria","descricao","versao","status","agente_responsavel")
LIST_FIELDS=("tags","ferramentas","fontes","dependencias","projetos","testes","limitacoes")
DATE_FIELDS=("criado_em","ultima_revisao")
EXCLUDED={"templates",".obsidian",".knowledge",".git",".trash"}
STOPWORDS={"a","as","o","os","um","uma","de","do","da","dos","das","e","em","no","na","nos","nas","para","por","com","como","que","se","the","of","and","to","in","for"}


def _normal(value):
    return "".join(c for c in unicodedata.normalize("NFD",str(value).lower()) if unicodedata.category(c)!="Mn")


def _tokens(value):
    return [v for v in re.findall(r"[a-z0-9]+",_normal(value)) if v not in STOPWORDS and len(v)>1]


def _category(value):
    return " ".join(_tokens(value))


def _inside(path,root):
    return path.resolve().is_relative_to(root)


def _metadata_errors(meta):
    errors=[]
    if not isinstance(meta,dict):
        return ["Frontmatter YAML deve ser um objeto"]
    for name in TEXT_FIELDS:
        if not isinstance(meta.get(name),str) or not meta[name].strip():
            errors.append(f"{name}: string não vazia obrigatória")
    for name in LIST_FIELDS:
        if not isinstance(meta.get(name),list) or any(not isinstance(v,str) or not v.strip() for v in meta[name]):
            errors.append(f"{name}: lista de strings obrigatória")
    for name in DATE_FIELDS:
        value=meta.get(name)
        try:
            if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",value):
                raise ValueError()
            date.fromisoformat(value)
        except ValueError:
            errors.append(f"{name}: data ISO YYYY-MM-DD entre aspas obrigatória")
    if isinstance(meta.get("id"),str) and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",meta["id"]):
        errors.append("id: use kebab-case estável")
    if not isinstance(meta.get("status"),str) or meta["status"] not in STATUSES:
        errors.append("status desconhecido")
    if meta.get("status")=="validado" and not meta.get("testes"):
        errors.append("status validado exige evidência registrada em testes")
    if isinstance(meta.get("versao"),str) and not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?",meta["versao"]):
        errors.append("versao: use semver, por exemplo 1.0.0")
    return errors


def _scan(vault):
    root=Path(vault).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Vault deve ser um diretório")
    notes,canvases,errors=[],[],[]
    for folder,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if d not in EXCLUDED and not d.startswith(".") and not (Path(folder)/d).is_symlink())
        for filename in sorted(files):
            path=Path(folder)/filename
            if path.suffix.lower() not in {".md",".canvas"}:
                continue
            relative=path.relative_to(root).as_posix()
            if path.is_symlink() or not _inside(path,root):
                errors.append({"path":relative,"message":"Link simbólico de nota/Canvas não é seguido"})
                continue
            if path.suffix.lower()==".canvas":
                canvases.append(path)
                continue
            try:
                if path.stat().st_size>1_000_000:
                    raise ValueError("Nota excede limite de 1 MB; divida o conteúdo")
                content=path.read_text(encoding="utf-8")
                lines=content.splitlines()
                if not lines or lines[0].strip()!="---":
                    raise ValueError("Frontmatter YAML obrigatório")
                end=next((i for i in range(1,len(lines)) if lines[i].strip()=="---"),None)
                if end is None:
                    raise ValueError("Frontmatter YAML sem fechamento")
                meta=yaml.safe_load("\n".join(lines[1:end]))
                problems=_metadata_errors(meta)
                if problems:
                    errors.extend({"path":relative,"message":v} for v in problems)
                    continue
                notes.append({"path":path,"relative":relative,"metadata":meta,"content":content,
                    "lines":lines,"body_lines":list(enumerate(lines[end+1:],start=end+2)),
                    "body":"\n".join(lines[end+1:]),"bytes":len(content.encode("utf-8"))})
            except (OSError,UnicodeError,ValueError,yaml.YAMLError) as exc:
                errors.append({"path":relative,"message":f"Não foi possível ler nota: {type(exc).__name__}: {str(exc)[:200]}"})
    return root,notes,canvases,errors


def _links(note):
    """Ignora exemplos em blocos/trechos de código e extrai destinos sem rede."""
    in_code=False
    for line_number,line in note["body_lines"]:
        if re.match(r"^\s*(```|~~~)",line):
            in_code=not in_code
            continue
        if in_code:
            continue
        line=re.sub(r"`[^`]*`","",line)
        for match in re.finditer(r"\[\[([^\]]+)\]\]",line):
            yield line_number,match.group(1).split("|",1)[0],"wiki"
        line=re.sub(r"\[\[[^\]]+\]\]","",line)
        for match in re.finditer(r"!?\[[^\]]*\]\((<[^>]+>|[^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)",line):
            yield line_number,match.group(1).strip("<>"),"markdown"


def _resolve_link(root,note,target,kind,notes):
    target=unquote(target.strip())
    parsed=urlsplit(target)
    if parsed.scheme or target.startswith("//"):
        return None,None  # Links externos nunca são seguidos.
    target,_,anchor=target.partition("#")
    if not target:
        return note["path"],anchor
    if kind=="markdown":
        candidate=Path(os.path.normpath(note["path"].parent/target))
        result=candidate.resolve()
        if not result.is_relative_to(root):
            if candidate.is_relative_to(root):
                raise ValueError("Destino de link simbólico escapa do vault")
            return None,None  # Referência explícita fora do vault, não indexada.
        return result,anchor
    candidates=[]
    for base in (root,note["path"].parent):
        result=(base/target).resolve()
        if result.suffix=="":
            result=result.with_suffix(".md")
        if result.is_relative_to(root) and result.exists():
            candidates.append(result)
    if not candidates and "/" not in target:
        candidates=[n["path"] for n in notes if n["path"].stem==Path(target).stem]
    unique=list(dict.fromkeys(candidates))
    if len(unique)>1:
        raise ValueError("Wikilink ambíguo; use caminho relativo ao vault")
    if unique:
        return unique[0],anchor
    return (root/(target if Path(target).suffix else target+".md")).resolve(),anchor


def _graph(root,notes):
    by_path={n["path"].resolve():n for n in notes}
    graph={n["relative"]:set() for n in notes}
    errors=[]
    for note in notes:
        for line,target,kind in _links(note):
            try:
                result,anchor=_resolve_link(root,note,target,kind,notes)
                if result is None:
                    continue
                if not result.is_relative_to(root):
                    raise ValueError("Wikilink escapa do vault")
                if not result.is_file():
                    raise ValueError("Destino de link inexistente")
                # Não ler destino symlink externo mesmo quando o link é relativo.
                if not _inside(result,root):
                    raise ValueError("Destino de link simbólico escapa do vault")
                destination=by_path.get(result.resolve())
                if destination:
                    graph[note["relative"]].add(destination["relative"])
                    if anchor:
                        body=destination["body"]
                        if anchor.startswith("^"):
                            found=re.search(r"\^"+re.escape(anchor[1:])+r"\s*$",body,re.M)
                        else:
                            headings=[_category(v.strip().rstrip("#")) for v in re.findall(r"^\s*#{1,6}\s+(.+)$",body,re.M)]
                            found=_category(anchor.replace("-"," ")) in headings
                        if not found:
                            raise ValueError("Cabeçalho/bloco referenciado inexistente")
            except (ValueError,OSError) as exc:
                errors.append({"path":note["relative"],"line":line,"target":target,"message":str(exc)})
    return graph,errors


def _canvas_errors(root,path):
    relative=path.relative_to(root).as_posix()
    errors=[]
    try:
        if path.stat().st_size>1_000_000:
            raise ValueError("Canvas excede 1 MB")
        value=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value,dict) or not isinstance(value.get("nodes"),list) or not isinstance(value.get("edges"),list):
            raise ValueError("Canvas requer arrays nodes e edges")
        ids=[]
        for node in value["nodes"]:
            if not isinstance(node,dict) or not isinstance(node.get("id"),str) or not node["id"]:
                raise ValueError("Node sem ID válido")
            ids.append(node["id"])
            if node.get("type") not in {"text","file","group","link"}:
                raise ValueError("Tipo de node desconhecido")
            if node["type"]=="file":
                file=node.get("file")
                if not isinstance(file,str) or not file:
                    raise ValueError("Node file sem caminho")
                target=(root/file).resolve()
                if not target.is_relative_to(root) or not target.is_file():
                    raise ValueError("Node file fora do vault ou inexistente")
        if len(set(ids))!=len(ids):
            raise ValueError("IDs de nodes duplicados")
        edge_ids=[]
        for edge in value["edges"]:
            if not isinstance(edge,dict) or not isinstance(edge.get("id"),str) or not edge["id"] or edge.get("fromNode") not in ids or edge.get("toNode") not in ids:
                raise ValueError("Edge sem ID ou com node inexistente")
            edge_ids.append(edge["id"])
        if len(set(edge_ids))!=len(edge_ids):
            raise ValueError("IDs de edges duplicados")
    except (OSError,UnicodeError,ValueError) as exc:
        errors.append({"path":relative,"message":f"Canvas inválido: {exc}"})
    return errors


def check_knowledge(vault):
    root,notes,canvases,errors=_scan(vault)
    ids=Counter(n["metadata"]["id"] for n in notes)
    for identifier,count in ids.items():
        if count>1:
            errors.append({"path":"","message":f"ID duplicado: {identifier}"})
    for note in notes:
        for dependency in note["metadata"]["dependencias"]:
            if dependency not in ids:
                errors.append({"path":note["relative"],"message":f"Dependência de conhecimento inexistente: {dependency}"})
    graph,link_errors=_graph(root,notes)
    errors.extend(link_errors)
    for path in canvases:
        errors.extend(_canvas_errors(root,path))
    return {"valid":not errors,"vault":str(root),"documents":len(notes),"canvases":len(canvases),
        "links":sum(map(len,graph.values())),"errors":errors,
        "limitations":["Evidência em testes é um registro; este comando não reexecuta testes nem valida afirmações externas."]}


def _record_usage(root,query,total,returned,elapsed):
    directory=root/".knowledge"
    if directory.is_symlink():
        raise ValueError("Pasta de log não pode ser link simbólico")
    directory.mkdir(exist_ok=True)
    path=directory/"usage.jsonl"
    if path.is_symlink():
        raise ValueError("Arquivo de log não pode ser link simbólico")
    entry={"at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "query_sha256":hashlib.sha256(_normal(query).encode()).hexdigest(),
        "query_token_count":len(_tokens(query)),"matched_documents":total,
        "returned_documents":returned,"elapsed_ms":elapsed}
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_APPEND|getattr(os,"O_NOFOLLOW",0),0o600)
    with os.fdopen(fd,"a",encoding="utf-8") as stream:
        stream.write(json.dumps(entry,ensure_ascii=False)+"\n")
    return str(path)


def search_knowledge(vault,query,status=None,category=None,limit=5,record=False):
    started=time.perf_counter()
    if not isinstance(record,bool):
        raise ValueError("record deve ser booleano explícito")
    if not isinstance(query,str) or not query.strip() or len(query)>2000:
        raise ValueError("Consulta deve conter 1–2000 caracteres")
    if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=20:
        raise ValueError("limit deve estar entre 1 e 20")
    if status is not None and (not isinstance(status,str) or status not in STATUSES):
        raise ValueError("Filtro de status desconhecido")
    terms=set(_tokens(query))
    if not terms:
        raise ValueError("Consulta não contém termos pesquisáveis")
    root,notes,_,warnings=_scan(vault)
    graph,link_errors=_graph(root,notes)
    warnings.extend(link_errors)
    counts={n["relative"]:Counter(_tokens(n["body"]+" "+n["metadata"]["descricao"])) for n in notes}
    frequencies=Counter(term for term in terms for note in notes if counts[note["relative"]][term] or term in _tokens(note["metadata"]["titulo"]+" "+" ".join(note["metadata"]["tags"])))
    ranked=[]
    for note in notes:
        meta=note["metadata"]
        if status is not None and meta["status"]!=status:
            continue
        if category is not None and _category(meta["categoria"])!=_category(category):
            continue
        title=set(_tokens(meta["titulo"]))
        tags=set(_tokens(" ".join(meta["tags"]+meta["ferramentas"])))
        category_terms=set(_tokens(meta["categoria"]))
        score=0
        for term in terms:
            frequency=counts[note["relative"]][term]
            weight=4*(term in title)+3*(term in tags)+2*(term in category_terms)+math.log1p(frequency)
            score+=weight*math.log(1+(len(notes)+1)/(frequencies[term]+1))
        if not score:
            continue
        excerpts=[]
        for number,line in note["body_lines"]:
            if terms & set(_tokens(line)):
                excerpt=line.strip()
                if len(excerpt)>240:
                    normal=_normal(excerpt)
                    positions=[normal.find(t) for t in terms if normal.find(t)>=0]
                    start=max(0,min(positions,default=0)-60)
                    excerpt=excerpt[start:start+240]
                excerpts.append({"line":number,"text":excerpt})
                if len(excerpts)==4:
                    break
        if not excerpts:
            number=next((i for i,line in enumerate(note["lines"],1) if terms & set(_tokens(line))),1)
            excerpts=[{"line":number,"text":note["lines"][number-1][:240]}]
        relative=note["relative"]
        related=sorted(graph[relative])
        backlinks=sorted(k for k,links in graph.items() if relative in links)
        ranked.append({"id":meta["id"],"title":meta["titulo"][:160],"path":str(note["path"]),
            "relative_path":relative,"status":meta["status"],"category":meta["categoria"],
            "score":round(score,4),"excerpts":excerpts,"related":related[:12],"related_count":len(related),
            "backlinks":backlinks[:12],"backlinks_count":len(backlinks)})
    ranked.sort(key=lambda item:(-item["score"],item["relative_path"]))
    elapsed=round((time.perf_counter()-started)*1000,3)
    result={"query":query,"results":ranked[:limit],"total_matches":len(ranked),
        "scanned_documents":len(notes),"warnings":warnings[:20],"warning_count":len(warnings),
        "elapsed_ms":elapsed,"recorded":bool(record)}
    if record:
        result["log_path"]=_record_usage(root,query,len(ranked),len(result["results"]),elapsed)
    return result


def _usage_metrics(root):
    path=root/".knowledge/usage.jsonl"
    result={"recorded_queries":0,"zero_hit_queries":0,"repeated_query_events":0,"mean_latency_ms":None,"logging":"opt_in"}
    if path.is_symlink() or not _inside(path,root) or not path.is_file():
        return result
    if path.stat().st_size>10_000_000:
        result["limitation"]="Log excede 10 MB; análise de uso omitida"
        return result
    entries=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            entry=json.loads(line)
            if not isinstance(entry,dict) or not re.fullmatch(r"[a-f0-9]{64}",entry.get("query_sha256","")):
                continue
            if not isinstance(entry.get("matched_documents"),int) or not isinstance(entry.get("elapsed_ms"),(int,float)) or not math.isfinite(entry["elapsed_ms"]):
                continue
            entries.append(entry)
        except (ValueError,TypeError):
            continue
    count=len(entries)
    result.update(recorded_queries=count,zero_hit_queries=sum(e["matched_documents"]==0 for e in entries),
        repeated_query_events=count-len({e["query_sha256"] for e in entries}),
        mean_latency_ms=round(sum(e["elapsed_ms"] for e in entries)/count,3) if count else None)
    return result


def _project_metrics(projects_dir):
    root=Path(projects_dir).resolve()
    result={"scanned":0,"declared_export_stage":0,"completed_with_current_technical_evidence":0,"unknown":0}
    if not root.is_dir():
        return result
    from .storage import artifact_digest,digest
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.is_symlink():
            continue
        manifest_path=folder/"manifest.json"
        if not manifest_path.is_file() or manifest_path.is_symlink():
            continue
        result["scanned"]+=1
        try:
            for relative in ("manifest.json","approvals.json","timeline.json","assets.json","storyboard/STORYBOARD.md"):
                candidate=folder/relative
                if candidate.is_symlink() or not _inside(candidate,folder):
                    raise ValueError("Arquivo do projeto escapa da pasta")
            manifest=json.loads(manifest_path.read_text())
            if not isinstance(manifest,dict):
                raise ValueError("Manifest do projeto inválido")
            if manifest.get("stage")!="export":
                continue
            result["declared_export_stage"]+=1
            timeline=json.loads((folder/"timeline.json").read_text())
            if not isinstance(manifest.get("id"),str) or not manifest["id"] or not isinstance(timeline,dict) or timeline.get("project_id")!=manifest["id"] or not isinstance(timeline.get("duration_frames"),int) or timeline["duration_frames"]<1:
                raise ValueError("Identidade/duração do projeto não verificável")
            approved=json.loads((folder/"approvals.json").read_text())["approvals"][-1]
            if not isinstance(approved,dict):
                raise ValueError("Registro de aprovação inválido")
            approval_ok=approved.get("decision")=="approved" and approved.get("by")=="human" and approved.get("artifact_sha256")==artifact_digest(folder)
            final_ok=False
            for report_path in (folder/"exportacoes").glob("*.qc.json"):
                if report_path.is_symlink() or not _inside(report_path,folder):
                    continue
                report=json.loads(report_path.read_text())
                if not isinstance(report,dict):
                    continue
                media=report_path.with_suffix("").with_suffix(".mp4")
                if report.get("passed") is True and report.get("mode")=="final" and report.get("scene_id") is None and report.get("rendered_frames")==timeline["duration_frames"] and report.get("project_id")==manifest["id"] and report.get("timeline_sha256")==digest(folder/"timeline.json") and media.is_file() and not media.is_symlink() and _inside(media,folder):
                    final_ok=True
                    break
            if approval_ok and final_ok:
                result["completed_with_current_technical_evidence"]+=1
            else:
                result["unknown"]+=1
        except (OSError,ValueError,KeyError,IndexError,TypeError):
            result["unknown"]+=1
    return result


def assess_maturity(vault,projects_dir):
    root,notes,canvases,errors=_scan(vault)
    usage=_usage_metrics(root)
    count=len(notes)
    relevant=[n for n in notes if n["metadata"]["tipo"] not in {"indice","index","metadados"} and n["metadata"]["status"]!="desatualizado"]
    queries=usage["recorded_queries"]
    signals=[]
    if len(relevant)>100:
        signals.append("more_than_100_relevant_documents")
    if queries>=5 and usage["zero_hit_queries"]/queries>=.3:
        signals.append("recorded_zero_hit_rate_at_least_30_percent")
    if queries>=5 and usage["repeated_query_events"]/queries>=.3:
        signals.append("recorded_repeated_queries_at_least_30_percent")
    # Quantidade isolada jamais habilita RAG. Os limiares são gatilhos de estudo,
    # não uma avaliação semântica nem uma implementação automática.
    qualitative=[signal for signal in signals if signal!="more_than_100_relevant_documents"]
    compare=len(qualitative)>=2 or ("more_than_100_relevant_documents" in signals and bool(qualitative))
    return {"captured_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"vault":str(root),"documents":count,"relevant_documents":len(relevant),
        "bytes":sum(n["bytes"] for n in notes),"words":sum(len(n["body"].split()) for n in notes),
        "statuses":dict(sorted(Counter(n["metadata"]["status"] for n in notes).items())),
        "categories":dict(sorted(Counter(n["metadata"]["categoria"] for n in notes).items())),
        "validated_experiments":sum(n["metadata"]["status"]=="validado" and n["metadata"]["tipo"] in {"experimento","experiment"} for n in notes),
        "projects":_project_metrics(projects_dir),"usage":usage,"canvases":len(canvases),
        "unmeasured":{"retrieval_difficulty":None,"context_tokens":None,"repeated_research":None,
            "duplicate_solutions":None,"semantic_recall":None,"artistic_project_completion":None},
        "signals":signals,"recommendation":"compare_retrieval_experiment" if compare else "continue_textual",
        "rag_implemented":False,"scan_errors":errors,
        "limitations":["Uso reflete somente consultas com --record; ausência de log não significa ausência de consultas.",
            "Repetição e zero resultados são sinais exploratórios, não prova de necessidade de RAG.",
            "Projetos concluídos exigem etapa export, aprovação atual, QC final da timeline completa, identidade/duração conferidas e MP4; isso não comprova revisão artística.",
            "Evidências YAML são registros; seus testes não são reexecutados nesta avaliação."]}
