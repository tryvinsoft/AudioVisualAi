"""RAG textual local: ingestão incremental, BM25, embeddings e fusão de rankings.

O índice SQLite é derivado dos arquivos Markdown e pode ser apagado a qualquer
momento. Embeddings vêm de um Ollama em loopback; sem ele, resta o BM25.
"""
from __future__ import annotations

from array import array
from contextlib import closing
import hashlib
import ipaddress
import json
import math
from operator import mul
import os
from pathlib import Path
import re
import sqlite3
import sys
import time
from urllib import error, request
from urllib.parse import urlsplit

import yaml

from .knowledge import STATUSES, _category, _graph, _scan, _tokens, search_knowledge
from .storage import ROOT

NAMES = ("rag-index", "rag-search", "rag-status", "rag-eval")
SCHEMA_VERSION = "1"
MODES = ("auto", "bm25", "vector", "hybrid")
# Escolhido por comparação em rag-eval; veja documentacao/RAG_STRATEGY.md.
DEFAULT_MODEL = "embeddinggemma:300m"
CHUNK_CHARS = 1400
CANDIDATES = 50
RRF_K = 60
# Peso do ranking vetorial na fusão; o BM25 vale 1 e serve mais a comandos e termos exatos.
# Ajustado no grupo `ajuste` e conferido no `reserva`.
VECTOR_WEIGHT = 10
# Fora do Vault, só entram estes caminhos. Pacotes de terceiros, vozes privadas,
# fixtures demo-* e STATUS/HANDOFF gerados por projeto ficam de fora.
SOURCES = {
    "skill": ("shared-skills/*/SKILL.md",),
    "biblioteca": ("biblioteca/**/*.md", "biblioteca/**/*.json"),
    "documentacao": ("documentacao/*.md",),
    "workflow": ("workflows/**/*.md",),
    "projeto": ("projetos/*/PROJECT.md", "projetos/*/DECISIONS.md", "projetos/*/storyboard/STORYBOARD.md"),
}
EXCLUDED = ("biblioteca/vozes/", "projetos/demo-")
# Formatos de entrada exigidos por família de modelo: (consulta, documento).
PROMPTS = {
    "qwen3-embedding": ("Instruct: Given a search query, retrieve relevant passages that answer the query\nQuery:{text}", "{text}"),
    "embeddinggemma": ("task: search result | query: {text}", "title: none | text: {text}"),
}
TABLES = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS docs(path TEXT PRIMARY KEY, source TEXT, doc_id TEXT, title TEXT, status TEXT,
  category TEXT, sha TEXT, fontes TEXT, limitacoes TEXT);
CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY, path TEXT, heading TEXT, start_line INTEGER,
  end_line INTEGER, text TEXT, sha TEXT);
CREATE INDEX IF NOT EXISTS chunks_path ON chunks(path);
CREATE INDEX IF NOT EXISTS chunks_sha ON chunks(sha);
CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(title, heading, body);
CREATE TABLE IF NOT EXISTS vectors(sha TEXT, model TEXT, vector BLOB, PRIMARY KEY(sha, model));
CREATE TABLE IF NOT EXISTS links(source TEXT, target TEXT, PRIMARY KEY(source, target));
"""


class EmbeddingError(ValueError):
    """Ollama ou modelo indisponível."""


# --- Ingestão -------------------------------------------------------------

def _stem(token):
    """Reduz plural e gênero do português; termos curtos e com dígitos ficam exatos."""
    if len(token) < 4 or any(c.isdigit() for c in token):
        return token
    for ending, replacement in (("coes", "cao"), ("oes", "ao"), ("ais", "al"), ("eis", "el"), ("ns", "m")):
        if token.endswith(ending):
            return token[:-len(ending)] + replacement
    token = token[:-1] if token.endswith("s") else token
    return token[:-1] if len(token) > 4 and token[-1] in "aeo" else token


def _lexical(text):
    return " ".join(_stem(t) for t in _tokens(text))


def _split_frontmatter(content):
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            meta = yaml.safe_load("\n".join(lines[1:end]))
            if isinstance(meta, dict):
                return meta, lines, end + 1
    return {}, lines, 0


def chunk_markdown(lines, first=0, limit=CHUNK_CHARS):
    """Divide por título; seções longas quebram só entre blocos (parágrafo, tabela, código)."""
    chunks, trail, blocks, block = [], [], [], []
    fence = None

    def close_block():
        if block:
            blocks.append((block[0][0], block[-1][0], "\n".join(v for _, v in block)))
            block.clear()

    def close_section():
        close_block()
        heading = " > ".join(title for _, title in trail)
        group = []
        for item in blocks + [None]:
            size = sum(len(v[2]) for v in group)
            if group and (item is None or size + len(item[2]) > limit):
                chunks.append({"heading": heading, "start": group[0][0], "end": group[-1][1],
                               "text": "\n\n".join(v[2] for v in group)})
                group = []
            if item:
                group.append(item)
        blocks.clear()

    for number, line in enumerate(lines[first:], start=first + 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if fence is None:
                fence = marker.group(1)
            elif marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = None
            block.append((number, line))
            continue
        if fence:
            block.append((number, line))
            continue
        title = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if title:
            close_section()
            level = len(title.group(1))
            trail[:] = [t for t in trail if t[0] < level] + [(level, title.group(2))]
        elif not line.strip():
            close_block()
        else:
            block.append((number, line))
    close_section()
    return chunks


def _document(path, source, content, meta, lines, first):
    """Documento pronto para o índice, com a ficha YAML como primeiro trecho."""
    heading = next((l[2:].strip() for l in lines[first:] if l.startswith("# ")), None)
    title = str(meta.get("titulo") or meta.get("name") or heading or path)
    if source == "projeto":
        title = f"{title} ({path.split('/')[1]})"
    chunks = chunk_markdown(lines, first)
    if meta:
        # Propriedades extras entram sem mudança de código; as administrativas não ajudam a busca.
        skip = {"id", "titulo", "name", "criado_em", "ultima_revisao", "versao", "agente_responsavel", "fontes"}
        rows = []
        for key, value in meta.items():
            if key in skip or value in (None, "", [], {}):
                continue
            if isinstance(value, list):
                value = "; ".join(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str) for v in value)
            elif isinstance(value, dict):
                value = json.dumps(value, ensure_ascii=False, default=str)
            rows.append(f"{key}: {value}")
        chunks.insert(0, {"heading": "Ficha", "start": 1, "end": first, "text": "\n".join(rows)})

    def strings(key):
        value = meta.get(key)
        return json.dumps([str(v) for v in value] if isinstance(value, list) else [], ensure_ascii=False)

    return {"path": path, "source": source, "doc_id": str(meta.get("id") or path), "title": title,
            "status": meta.get("status") if meta.get("status") in STATUSES else None,
            "category": str(meta["categoria"]) if meta.get("categoria") else None,
            "sha": hashlib.sha256(content.encode()).hexdigest(),
            "fontes": strings("fontes"), "limitacoes": strings("limitacoes"), "chunks": chunks}


def _library_records(path, content):
    """Efeitos, folhas e identidades em JSON: cada registro com id e nome vira um documento."""
    value = json.loads(content)
    records = []
    if isinstance(value, dict):
        records = [value] + [item for group in value.values() if isinstance(group, list) for item in group]
    records = [r for r in records if isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("nome"), str)]
    lines = content.splitlines()

    def words(item):
        # Números e cores não ajudam a achar uma técnica; o agente abre o arquivo para usá-los.
        if isinstance(item, str):
            return [] if not item or item.startswith("#") else [item]
        if isinstance(item, dict):
            return [f"{k}: {', '.join(found)}" for k, v in item.items() if (found := words(v))]
        return [w for v in item for w in words(v)] if isinstance(item, list) else []

    for record in records:
        skip = {"id", "nome", "schema_version", "codigo", "preview", "testes", "evidencias", "fontes", "workflow"}
        body = {k: v for k, v in record.items() if k not in skip}
        if isinstance(body.get("parametros"), dict):
            # Cores e fonte repetem em todos os efeitos e só aproximariam registros diferentes.
            body["parametros"] = {k: v.get("descricao") if isinstance(v, dict) else v for k, v in body["parametros"].items()
                                  if k not in ("fundo", "texto_cor", "destaque", "fonte")}
        marker = json.dumps(record["id"], ensure_ascii=False)
        line = next((i for i, l in enumerate(lines, 1) if re.match(rf'\s*"id":\s*{re.escape(marker)}', l)), 1)
        chunks, group = [], []
        for row in words(body) + [None]:
            if group and (row is None or sum(map(len, group)) + len(row) > CHUNK_CHARS):
                chunks.append({"heading": "Ficha", "start": line, "end": line, "text": "\n".join(group)})
                group = []
            if row:
                group.append(row)
        meta = {"id": record["id"], "titulo": f"{record['nome']} ({path.split('/')[1]})", "status": record.get("status"),
                "categoria": record.get("categoria") or path.split("/")[1],
                "fontes": record.get("fontes"), "limitacoes": record.get("limitacoes")}
        document = _document(f"{path}#{record['id']}", "biblioteca", json.dumps(record, sort_keys=True) + str(line), meta, [], 0)
        yield {**document, "chunks": chunks}


def load_corpus(root=ROOT):
    """Lê Vault e documentos permitidos. Retorna documentos, links do Vault e avisos."""
    root = Path(root).resolve()
    documents, links, warnings = [], [], []
    vault = root / "conhecimento"
    if vault.is_dir():
        base, notes, _, errors = _scan(vault)
        graph, link_errors = _graph(base, notes)
        warnings += errors + link_errors
        for note in notes:
            first = len(note["lines"]) - len(note["body_lines"])
            documents.append(_document("conhecimento/" + note["relative"], "vault", note["content"],
                                       note["metadata"], note["lines"], first))
        links = [("conhecimento/" + a, "conhecimento/" + b) for a, targets in graph.items() for b in targets if a != b]
    for source, patterns in SOURCES.items():
        for path in sorted({p for pattern in patterns for p in root.glob(pattern)}):
            relative = path.relative_to(root).as_posix()
            if relative.startswith(EXCLUDED) or not path.is_file():
                continue
            if path.resolve() != path:
                warnings.append({"path": relative, "message": "Link simbólico não é seguido"})
                continue
            try:
                if path.stat().st_size > 1_000_000:
                    raise ValueError("Documento excede 1 MB")
                content = path.read_text(encoding="utf-8")
                if path.suffix == ".json":
                    documents.extend(_library_records(relative, content))
                else:
                    documents.append(_document(relative, source, content, *_split_frontmatter(content)))
            except (OSError, ValueError, yaml.YAMLError) as exc:
                warnings.append({"path": relative, "message": f"Documento ignorado: {str(exc)[:200]}"})
    return documents, links, warnings


# --- Embeddings -----------------------------------------------------------

class Ollama:
    """Cliente mínimo restrito a loopback: o conteúdo das notas não sai da máquina."""

    def __init__(self, model, url=None):
        self.model = model if ":" in model else model + ":latest"
        url = url or os.environ.get("STUDIO_OLLAMA_URL", "http://127.0.0.1:11434")
        host = urlsplit(url).hostname or ""
        try:
            local = host == "localhost" or ipaddress.ip_address(host).is_loopback
        except ValueError:
            local = False
        if urlsplit(url).scheme != "http" or not local:
            raise ValueError("O endereço do Ollama deve ser http em loopback")
        self.url = url.rstrip("/")
        # Um proxy do ambiente tiraria o texto da máquina.
        self.opener = request.build_opener(request.ProxyHandler({}))
        self._key = None

    def _call(self, path, payload=None, timeout=10):
        data = json.dumps(payload).encode() if payload is not None else None
        try:
            with self.opener.open(request.Request(self.url + path, data, {"Content-Type": "application/json"}), timeout=timeout) as response:
                return json.load(response)
        except error.HTTPError as exc:
            raise EmbeddingError(f"Ollama respondeu {exc.code}: {exc.read(200).decode(errors='replace')}") from exc
        except (OSError, ValueError) as exc:
            raise EmbeddingError(f"Ollama indisponível: {exc}") from exc

    @property
    def key(self):
        """Nome e digest: trocar os pesos ou o formato de entrada invalida os vetores."""
        if self._key is None:
            found = next((m for m in self._call("/api/tags").get("models", []) if m["name"] == self.model), None)
            if not found:
                raise EmbeddingError(f"Modelo {self.model} não está instalado no Ollama")
            prompt = hashlib.sha256("|".join(self._prompts()).encode()).hexdigest()[:6]
            self._key = f"{self.model}@{found['digest'][:12]}+{prompt}"
        return self._key

    def _prompts(self):
        return PROMPTS.get(self.model.split(":")[0], ("{text}", "{text}"))

    def embed(self, texts, query=False):
        prompt = self._prompts()[0 if query else 1]
        result = self._call("/api/embed", {"model": self.model, "input": [prompt.replace("{text}", t) for t in texts],
                                           "truncate": True}, timeout=600)
        vectors = result.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise EmbeddingError("Ollama retornou quantidade inesperada de vetores")
        return [_unit(v) for v in vectors]


def _unit(vector):
    norm = math.sqrt(sum(v * v for v in vector))
    if not norm or not math.isfinite(norm):
        raise EmbeddingError("Vetor de embedding inválido")
    return array("f", (v / norm for v in vector))


def _embedder(model):
    return Ollama(model) if isinstance(model, str) else model


# --- Índice ---------------------------------------------------------------

def index_path(root=ROOT):
    return Path(root) / "conhecimento/.knowledge/rag.sqlite"


def _connect(root):
    path = index_path(root)
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError("O índice não pode ser link simbólico")
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    try:
        version = None
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='meta'").fetchone():
            version = db.execute("SELECT value FROM meta WHERE key='schema'").fetchone()
        if version != (SCHEMA_VERSION,):
            for table in ("meta", "docs", "chunks", "fts", "vectors", "links"):
                db.execute(f"DROP TABLE IF EXISTS {table}")
            db.executescript(TABLES)
            db.execute("INSERT OR REPLACE INTO meta VALUES('schema',?)", (SCHEMA_VERSION,))
            db.commit()
    except sqlite3.DatabaseError as exc:
        db.close()
        raise ValueError(f"Índice ilegível; apague {path} e execute rag-index: {exc}") from exc
    return db


def _fingerprint(root):
    """Caminho, tamanho e data dos arquivos: evita reler tudo quando nada mudou."""
    root = Path(root).resolve()
    patterns = ["conhecimento/**/*.md", *(p for group in SOURCES.values() for p in group)]
    entries = []
    for path in sorted({p for pattern in patterns for p in root.glob(pattern)}):
        info = path.lstat()
        entries.append(f"{path.relative_to(root)}|{info.st_size}|{info.st_mtime_ns}|{info.st_ctime_ns}")
    return hashlib.sha256("\n".join(entries).encode()).hexdigest()


def _sync(db, root):
    fingerprint = _fingerprint(root)
    cached = dict(db.execute("SELECT key, value FROM meta"))
    if cached.get("fingerprint") == fingerprint:
        return {"documents": db.execute("SELECT count(*) FROM docs").fetchone()[0], "updated": 0, "removed": 0,
                "warnings": json.loads(cached["warnings"])}
    documents, links, warnings = load_corpus(root)
    db.execute("BEGIN IMMEDIATE")
    known = dict(db.execute("SELECT path, sha FROM docs"))
    current = {d["path"] for d in documents}
    changed = [d for d in documents if known.get(d["path"]) != d["sha"]]
    removed = [p for p in known if p not in current]
    for path in removed + [d["path"] for d in changed]:
        db.execute("DELETE FROM fts WHERE rowid IN (SELECT id FROM chunks WHERE path=?)", (path,))
        db.execute("DELETE FROM chunks WHERE path=?", (path,))
        db.execute("DELETE FROM docs WHERE path=?", (path,))
    for d in changed:
        db.execute("INSERT INTO docs VALUES(?,?,?,?,?,?,?,?,?)", tuple(d[k] for k in (
            "path", "source", "doc_id", "title", "status", "category", "sha", "fontes", "limitacoes")))
        for c in d["chunks"]:
            sha = hashlib.sha256(_embed_text(d["title"], c["heading"], c["text"]).encode()).hexdigest()
            row = db.execute("INSERT INTO chunks(path,heading,start_line,end_line,text,sha) VALUES(?,?,?,?,?,?)",
                             (d["path"], c["heading"], c["start"], c["end"], c["text"], sha)).lastrowid
            db.execute("INSERT INTO fts(rowid,title,heading,body) VALUES(?,?,?,?)",
                       (row, _lexical(d["title"]), _lexical(c["heading"]), _lexical(c["text"])))
    db.execute("DELETE FROM links")
    db.executemany("INSERT OR IGNORE INTO links VALUES(?,?)", links)
    if changed or removed:
        db.execute("DELETE FROM vectors WHERE sha NOT IN (SELECT sha FROM chunks)")
    db.executemany("INSERT OR REPLACE INTO meta VALUES(?,?)",
                   [("fingerprint", fingerprint), ("warnings", json.dumps(warnings, ensure_ascii=False))])
    db.commit()
    return {"documents": len(documents), "updated": len(changed), "removed": len(removed), "warnings": warnings}


def _embed_text(title, heading, text):
    return f"{title} > {heading}\n{text}" if heading else f"{title}\n{text}"


def _embed_missing(db, embedder):
    rows = db.execute("""SELECT c.sha, d.title, c.heading, c.text FROM chunks c JOIN docs d USING(path)
        WHERE NOT EXISTS (SELECT 1 FROM vectors v WHERE v.sha=c.sha AND v.model=?) GROUP BY c.sha""", (embedder.key,)).fetchall()
    for start in range(0, len(rows), 16):
        batch = rows[start:start + 16]
        vectors = embedder.embed([_embed_text(*row[1:]) for row in batch])
        # Grava por lote: uma interrupção não perde o que já foi calculado.
        with db:
            db.executemany("INSERT OR REPLACE INTO vectors VALUES(?,?,?)",
                           [(row[0], embedder.key, v.tobytes()) for row, v in zip(batch, vectors)])
    return len(rows)


def build_index(root=ROOT, model=DEFAULT_MODEL, rebuild=False):
    started = time.perf_counter()
    if rebuild:
        index_path(root).unlink(missing_ok=True)
    with closing(_connect(root)) as db:
        result = _sync(db, root)
        result["chunks"] = db.execute("SELECT count(*) FROM chunks").fetchone()[0]
        result["embedded"] = _embed_missing(db, _embedder(model)) if model else 0
    result.update(model=getattr(model, "model", model), index=str(index_path(root)),
                  bytes=index_path(root).stat().st_size, elapsed_ms=round((time.perf_counter() - started) * 1000, 1))
    return result


def index_status(root=ROOT):
    if not index_path(root).is_file():
        return {"exists": False, "index": str(index_path(root)), "default_model": DEFAULT_MODEL}
    with closing(_connect(root)) as db:
        return {"exists": True, "index": str(index_path(root)), "bytes": index_path(root).stat().st_size,
                "default_model": DEFAULT_MODEL,
                "documents": dict(db.execute("SELECT source, count(*) FROM docs GROUP BY source")),
                "chunks": db.execute("SELECT count(*) FROM chunks").fetchone()[0],
                "links": db.execute("SELECT count(*) FROM links").fetchone()[0],
                "vectors": dict(db.execute("SELECT model, count(*) FROM vectors GROUP BY model"))}


# --- Busca ----------------------------------------------------------------

def _allowed(db, status, category, source, outdated):
    """Filtros valem antes do ranking; desatualizado só aparece quando pedido."""
    allowed = set()
    for path, doc_source, doc_status, doc_category in db.execute("SELECT path, source, status, category FROM docs"):
        if status and doc_status != status or source and doc_source != source:
            continue
        if category and _category(doc_category or "") != _category(category):
            continue
        if doc_status == "desatualizado" and not outdated and status != "desatualizado":
            continue
        allowed.add(path)
    return {row: path for row, path in db.execute("SELECT id, path FROM chunks") if path in allowed}


def _bm25(db, query, allowed):
    terms = list(dict.fromkeys(_lexical(query).split()))
    if not terms:
        return []
    match = " OR ".join(f'"{t}"' for t in terms)
    rows = db.execute("SELECT rowid FROM fts WHERE fts MATCH ? ORDER BY bm25(fts, 3.0, 2.0, 1.0), rowid", (match,))
    result = []
    for (row,) in rows:
        if row in allowed:
            result.append(row)
            if len(result) == CANDIDATES:
                break
    return result


def _vector(db, vector, key, allowed):
    scored = []
    for row, blob in db.execute("SELECT c.id, v.vector FROM chunks c JOIN vectors v ON v.sha=c.sha AND v.model=?", (key,)):
        if row in allowed:
            other = array("f")
            other.frombytes(blob)
            if len(other) != len(vector):
                raise EmbeddingError("Dimensão do modelo mudou; execute rag-index --rebuild")
            scored.append((sum(map(mul, vector, other)), row))
    scored.sort(key=lambda v: (-v[0], v[1]))
    return [row for _, row in scored[:CANDIDATES]]


def _fuse(lexical, semantic):
    scores = {}
    for ranking, weight in ((lexical, 1), (semantic, VECTOR_WEIGHT)):
        for position, row in enumerate(ranking, 1):
            scores[row] = scores.get(row, 0) + weight / (RRF_K + position)
    return sorted(scores, key=lambda row: (-scores[row], row))


def search(query, root=ROOT, mode="auto", model=DEFAULT_MODEL, status=None, category=None, source=None,
           outdated=False, limit=5, max_chars=6000, refresh=True):
    """Trechos com origem. `auto` usa a busca híbrida e recua para BM25 se faltar o modelo."""
    started = time.perf_counter()
    if not isinstance(query, str) or not query.strip() or len(query) > 2000:
        raise ValueError("Consulta deve conter 1–2000 caracteres")
    if mode not in MODES:
        raise ValueError("Modo de busca desconhecido")
    if status is not None and status not in STATUSES:
        raise ValueError("Filtro de status desconhecido")
    if source is not None and source != "vault" and source not in SOURCES:
        raise ValueError("Fonte desconhecida")
    if not 1 <= limit <= 20 or not 200 <= max_chars <= 50_000:
        raise ValueError("limit deve estar entre 1 e 20; max-chars, entre 200 e 50000")
    if mode in ("vector", "hybrid") and not model:
        raise ValueError("Este modo exige --model")
    with closing(_connect(root)) as db:
        warnings = _sync(db, root)["warnings"] if refresh else []
        allowed = _allowed(db, status, category, source, outdated)
        lexical = _bm25(db, query, allowed) if mode != "vector" else []
        used, ranking = "bm25", lexical
        if mode != "bm25" and model:
            try:
                embedder = _embedder(model)
                if refresh:
                    _embed_missing(db, embedder)
                semantic = _vector(db, embedder.embed([query], query=True)[0], embedder.key, allowed)
                used, ranking = ("vector", semantic) if mode == "vector" else ("hybrid", _fuse(lexical, semantic))
            except EmbeddingError as exc:
                if mode != "auto":
                    raise
                warnings.append({"path": "", "message": f"Busca só por palavras: {exc}"})
        results, per_document, remaining = [], {}, max_chars
        for row in ranking:
            path = allowed[row]
            if len(results) == limit or remaining <= 0:
                break
            # Duas seções por documento evitam que um texto longo ocupe toda a resposta.
            if per_document.get(path, 0) == 2:
                continue
            per_document[path] = per_document.get(path, 0) + 1
            heading, start, end, text, doc_id, title, doc_source, doc_status, doc_category, fontes, limits = db.execute(
                """SELECT heading, start_line, end_line, text, doc_id, title, source, status, category, fontes, limitacoes
                FROM chunks JOIN docs USING(path) WHERE id=?""", (row,)).fetchone()
            excerpt = text[:remaining]
            remaining -= len(excerpt)
            results.append({"id": doc_id, "title": title, "path": path, "heading": heading, "lines": [start, end],
                "source": doc_source, "status": doc_status, "category": doc_category, "text": excerpt,
                "truncated": len(excerpt) < len(text), "fontes": json.loads(fontes), "limitacoes": json.loads(limits),
                "related": [r[0] for r in db.execute("""SELECT target FROM links WHERE source=?1
                    UNION SELECT source FROM links WHERE target=?1 ORDER BY 1 LIMIT 12""", (path,))]})
    return {"query": query, "mode": used, "model": getattr(model, "model", model) if used != "bm25" else None,
            "results": results, "warnings": warnings[:20], "warning_count": len(warnings),
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 1)}


# --- Avaliação ------------------------------------------------------------

def evaluate(cases_path, root=ROOT, models=(), split=None):
    """Compara mecanismos pela posição do primeiro trecho relevante, nas mesmas consultas."""
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))["cases"]
    cases = [c for c in cases if c["relevant"] and (split is None or c["split"] == split)]
    for case in cases:
        for target in case["relevant"]:
            if not (Path(root) / target.partition("#")[0]).is_file():
                raise ValueError(f"Documento esperado não existe: {target}")
    build_index(root, None)
    embedders = [_embedder(m) for m in models]
    indexing = {e.model: build_index(root, e)["elapsed_ms"] for e in embedders}

    def engine(mode, embedder=None, source=None):
        def run(query):
            found = search(query, root, mode=mode, model=embedder, source=source, limit=20, max_chars=50_000, refresh=False)
            return [(r["path"], r["heading"]) for r in found["results"]]
        return run

    def current(query):
        found = search_knowledge(Path(root) / "conhecimento", query, limit=20)
        return [("conhecimento/" + r["relative_path"], "") for r in found["results"]]

    def matches(target, item):
        path, _, heading = target.partition("#")
        return item[0] == target or item[0] == path and heading in item[1]

    scopes = {"vault": {"atual": current, "bm25": engine("bm25", source="vault")}, "tudo": {"bm25": engine("bm25")}}
    for e in embedders:
        for mode in ("vector", "hybrid"):
            scopes["vault"][f"{mode} {e.model}"] = engine(mode, e, "vault")
            scopes["tudo"][f"{mode} {e.model}"] = engine(mode, e)
    report = {"indexing_ms": indexing, "scopes": {}}
    for scope, engines in scopes.items():
        report["scopes"][scope] = {}
        for name, run in engines.items():
            ranks, recalls, times, misses = [], [], [], []
            for case in cases:
                relevant = {p for p in case["relevant"] if scope == "tudo" or p.startswith("conhecimento/")}
                if not relevant:
                    continue
                started = time.perf_counter()
                found = run(case["query"])
                times.append((time.perf_counter() - started) * 1000)
                rank = next((i for i, item in enumerate(found, 1) if any(matches(t, item) for t in relevant)), None)
                ranks.append(rank if rank and rank <= 10 else None)
                recalls.append(sum(any(matches(t, item) for item in found[:5]) for t in relevant) / len(relevant))
                if not rank or rank > 5:
                    misses.append(case["id"])
            times.sort()
            count = len(ranks)
            report["scopes"][scope][name] = {"queries": count,
                "hit@1": round(sum(r == 1 for r in ranks) / count, 3),
                "hit@5": round(sum(bool(r and r <= 5) for r in ranks) / count, 3),
                "recall@5": round(sum(recalls) / count, 3),
                "mrr@10": round(sum(1 / r for r in ranks if r) / count, 3),
                "p50_ms": round(times[count // 2], 1), "p95_ms": round(times[min(count - 1, int(count * .95))], 1),
                "missed": misses} if count else {"queries": 0}
    return report


# --- CLI ------------------------------------------------------------------

def register(sub):
    index = sub.add_parser("rag-index", help="Atualizar o índice local do RAG; só processa o que mudou")
    index.add_argument("--model", default=DEFAULT_MODEL, help="Modelo de embeddings já instalado no Ollama")
    index.add_argument("--rebuild", action="store_true", help="Apagar o índice derivado e reconstruir")
    find = sub.add_parser("rag-search", help="Buscar trechos com fonte em notas, skills, documentos e projetos")
    find.add_argument("query")
    find.add_argument("--mode", choices=MODES, default="auto")
    find.add_argument("--model", default=DEFAULT_MODEL)
    find.add_argument("--status", choices=sorted(STATUSES))
    find.add_argument("--category")
    find.add_argument("--source", choices=("vault", *SOURCES))
    find.add_argument("--outdated", action="store_true", help="Incluir notas desatualizadas")
    find.add_argument("--limit", type=int, default=5)
    find.add_argument("--max-chars", type=int, default=6000, help="Teto de texto devolvido ao agente")
    sub.add_parser("rag-status", help="Mostrar documentos, trechos e vetores do índice")
    test = sub.add_parser("rag-eval", help="Comparar a busca atual, BM25, vetores e híbrida")
    test.add_argument("--cases", type=Path, default=ROOT / "testes/rag_eval.json")
    test.add_argument("--model", action="append", default=[])
    test.add_argument("--split", choices=("ajuste", "reserva"))
    for command in (index, find, sub.choices["rag-status"], test):
        command.add_argument("--root", type=Path, default=ROOT)


def execute(args):
    if args.command == "rag-index":
        return build_index(args.root, args.model, args.rebuild)
    if args.command == "rag-search":
        return search(args.query, args.root, args.mode, args.model, args.status, args.category, args.source,
                      args.outdated, args.limit, args.max_chars)
    if args.command == "rag-status":
        return index_status(args.root)
    return evaluate(args.cases, args.root, args.model, args.split)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="RAG textual do estúdio")
    register(parser.add_subparsers(dest="command", required=True))
    try:
        print(json.dumps(execute(parser.parse_args()), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        sys.exit(f"Erro: {exc}")
