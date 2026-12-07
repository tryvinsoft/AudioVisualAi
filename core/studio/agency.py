"""Contratos, permissões e regras de revisão da agência; sem fila, rede ou modelo."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from .storage import ROOT, read_json

NAMES = ("agency-show", "agency-check")
CONFIG = ROOT / "workflows/agencia/agency.json"
SCHEMA = ROOT / "schemas/agency.schema.json"
RECORDS = ("task", "event", "brand")
# Efeitos que saem do computador ou gastam: exigem aprovação humana vinculada ao conteúdo.
GUARDED = {"external-write", "spend"}
# `uncertain`: a chamada externa pode ter ocorrido. Só uma conferência humana tira a tarefa desse estado.
TRANSITIONS = {
    "queued": {"running", "waiting-approval", "blocked", "cancelled"},
    "running": {"queued", "waiting-approval", "blocked", "uncertain", "succeeded", "failed", "cancelled"},
    "waiting-approval": {"queued", "cancelled"},
    "blocked": {"queued", "cancelled"},
    "uncertain": {"succeeded", "failed"},
    "failed": {"queued", "cancelled"},
    "succeeded": set(),
    "cancelled": set(),
}


def load_config():
    return read_json(CONFIG)


def artifact_kinds():
    return tuple(read_json(SCHEMA)["$defs"]["artifact_kind"]["enum"])


def content_sha256(document):
    """Hash estável do documento, usado em referências e aprovações."""
    text = json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(text.encode()).hexdigest()


def agent(config, agent_id):
    for item in config["agents"]:
        if item["id"] == agent_id:
            return item
    raise ValueError(f"Agente desconhecido: {agent_id}")


def authorize(config, agent_id, capability, *, approval=None, subject_sha256=None, at=None):
    """Recusa capacidade alheia, desativada ou, quando publica ou gasta, sem aprovação do mesmo conteúdo."""
    if capability not in agent(config, agent_id)["capabilities"]:
        raise ValueError(f"{agent_id} não tem permissão para {capability}")
    info = config["capabilities"][capability]
    if info["status"] == "disabled":
        raise ValueError(f"{capability} está desativada: {info['blocker']}")
    if info["effect"] in GUARDED:
        if not approval:
            raise ValueError(f"{capability} exige aprovação humana")
        _schema(approval, "approval")
        if not subject_sha256 or approval["subject_sha256"] != subject_sha256:
            raise ValueError("A aprovação se refere a outro conteúdo")
        if info["effect"] == "spend" and "spend_limit" not in approval:
            raise ValueError(f"{capability} exige aprovação com teto de gasto")
        if "expires_at" in approval and _time(approval["expires_at"]) <= (at or datetime.now(timezone.utc)):
            raise ValueError("A aprovação expirou")
    return info


def check_transition(old, new):
    if new not in TRANSITIONS.get(old, ()):
        raise ValueError(f"Mudança de estado inválida: {old} para {new}")


def review_result(policy, criteria, issues):
    """Nota e veredito. Critério sem avaliação impede aprovar; falha crítica reprova com qualquer nota."""
    weights = policy["weights"]
    ids = [c["id"] for c in criteria]
    if len(ids) != len(set(ids)) or set(ids) != set(weights):
        raise ValueError("A revisão deve cobrir cada critério da política uma única vez")
    for item in criteria:
        if (item["score"] is None) != (item["method"] == "pending"):
            raise ValueError(f"{item['id']}: use method pending somente quando não houver nota")
    pending = any(c["score"] is None for c in criteria)
    score = None if pending else round(sum(c["score"] * weights[c["id"]] for c in criteria) / sum(weights.values()), 2)
    if any(i["severity"] == "critical" for i in issues):
        return score, "rejected"
    if pending:
        return None, "pending-human"
    if score >= policy["approve_at"]:
        return score, "approved"
    return score, "changes-requested" if score >= policy["adjust_at"] else "rejected"


def _time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _schema(document, kind):
    schema = {**read_json(SCHEMA), "$ref": f"#/$defs/{kind}"}
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(document),
                    key=lambda e: [str(p) for p in e.path])
    if errors:
        raise ValueError("; ".join(f"{kind}/{'.'.join(map(str, e.path))}: {e.message}" for e in errors[:8]))


def validate(document, kind=None, config=None):
    """Valida um contrato: estrutura pelo schema e regras que o schema não expressa."""
    config = config or load_config()
    if not isinstance(document, dict):
        raise ValueError("O contrato deve ser um objeto JSON")
    kind = kind or document.get("kind")
    if kind not in RECORDS + artifact_kinds():
        raise ValueError(f"Tipo de contrato desconhecido: {kind}")
    _schema(document, kind)
    if kind == "task":
        _task(document, config)
    elif kind not in RECORDS:
        if kind not in agent(config, document["produced_by"])["produces"]:
            raise ValueError(f"{document['produced_by']} não produz {kind}")
        _artifact(kind, document["content"], config)
    return kind


def _task(task, config):
    owner = agent(config, task["assignee"])
    foreign = set(task["capabilities"]) - set(owner["capabilities"])
    if foreign:
        raise ValueError(f"{owner['id']} não tem permissão para {', '.join(sorted(foreign))}")
    unexpected = set(task["expected_outputs"]) - set(owner["produces"])
    if unexpected:
        raise ValueError(f"{owner['id']} não produz {', '.join(sorted(unexpected))}")
    if task["id"] in task["depends_on"]:
        raise ValueError("Tarefa depende dela mesma")
    if task["attempt"] > task["max_attempts"]:
        raise ValueError("Tentativas acima do limite")
    guarded = [c for c in task["capabilities"] if config["capabilities"][c]["effect"] in GUARDED]
    if guarded and not task["approval"]["required"]:
        raise ValueError(f"{', '.join(guarded)} exige aprovação humana")
    if task["approval"]["required"] and not task["approval"]["granted"] and task["status"] in ("running", "uncertain", "succeeded"):
        raise ValueError("Tarefa avançou sem a aprovação exigida")
    previous = None
    for item in task["history"]:
        if item["from"] != previous:
            raise ValueError("Histórico de estados descontínuo")
        if previous is None:
            if item["to"] != "queued":
                raise ValueError("Toda tarefa começa em queued")
        else:
            check_transition(previous, item["to"])
        previous = item["to"]
    if previous != task["status"]:
        raise ValueError("Estado diverge do histórico")


def _artifact(kind, content, config):
    if kind == "dossier":
        if content["period"]["from"] > content["period"]["to"]:
            raise ValueError("Período do dossiê invertido")
        ids = [r["id"] for r in content["references"]]
        if len(ids) != len(set(ids)):
            raise ValueError("Referências repetidas no dossiê")
        if not ids and not content["gaps"]:
            raise ValueError("Dossiê sem referências deve declarar as lacunas")
    elif kind == "review-report":
        expected = review_result(config["review_policy"], content["criteria"], content["issues"])
        if (content["score"], content["verdict"]) != expected:
            raise ValueError(f"Nota ou veredito diverge da política: esperado {expected[0]}, {expected[1]}")
        if content["verdict"] in ("changes-requested", "rejected") and not content["issues"]:
            raise ValueError("Reprovação ou ajuste exige ao menos um problema descrito")
        for issue in content["issues"]:
            if issue["criterion"] not in config["review_policy"]["weights"]:
                raise ValueError(f"Critério desconhecido: {issue['criterion']}")
            if "start_frame" in issue and issue["start_frame"] >= issue["end_frame"]:
                raise ValueError("Intervalo do problema invertido")
    elif kind == "campaign-plan":
        daily, total = content["daily_budget"], content["total_budget"]
        if daily["currency"] != total["currency"] or not 0 < daily["micros"] <= total["micros"]:
            raise ValueError("Orçamento diário deve ser positivo, na mesma moeda e até o total")
    elif kind == "publication":
        if content["state"] == "published" and not content.get("external_id"):
            raise ValueError("Publicação concluída exige o identificador devolvido pela plataforma")
    elif kind == "metrics-report":
        if _time(content["from"]) >= _time(content["to"]):
            raise ValueError("Período das métricas invertido")
        if not content["metrics"] and not content["missing"]:
            raise ValueError("Relatório sem métricas deve declarar o que falta")


def register(sub):
    sub.add_parser("agency-show", help="Mostrar agentes, permissões, bloqueios e política de revisão")
    cmd = sub.add_parser("agency-check", help="Validar um contrato JSON entre agentes, sem executar nada")
    cmd.add_argument("file", type=Path)
    cmd.add_argument("--kind", choices=RECORDS + artifact_kinds(), help="Obrigatório para task, event e brand")


def execute(args):
    if args.command == "agency-show":
        return load_config()
    document = read_json(args.file)
    return {"valid": True, "kind": validate(document, args.kind), "sha256": content_sha256(document)}
