"""Leitura e consolidação do backlog (mestre + diários)."""
import glob
import os

import yaml


class UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader que recusa chaves duplicadas em qualquer mapa YAML."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in mapping:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"chave duplicada {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def ler_yaml(arquivo):
    """Carrega YAML com validação estrita de chaves duplicadas."""
    return yaml.load(arquivo, Loader=UniqueKeyLoader)

STATUS_VALIDOS = {"a fazer", "em andamento", "concluído", "aguardando", "cancelado"}
# aguardando: bloqueada por aprovação/dependência externa; cancelado: fora da fila e do progresso.
PADRAO_DIA = "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].yaml"
# VTX-174: bloco PRIVADO de tarefa A2 (mestre ou diário); a presença dele marca a tarefa como A2.
CHAVES_APROVACAO = ("pedido_em", "respondido_em", "evidencia")


def _mesclar_aprovacao(tarefa, bloco):
    """Mescla campo a campo; bloco que não é mapa substitui (o validador acusa)."""
    atual = tarefa.get("aprovacao")
    if isinstance(bloco, dict) and isinstance(atual, dict):
        tarefa["aprovacao"] = {**atual, **bloco}
    else:
        tarefa["aprovacao"] = dict(bloco) if isinstance(bloco, dict) else bloco


def _status(v):
    s = str(v or "").strip().lower()
    return s if s in STATUS_VALIDOS else "a fazer"


def carregar(dir_backlog):
    """Retorna (projeto, dias). O status de cada tarefa do projeto é o do diário mais recente que a cita.

    O bloco `aprovacao` (VTX-174) é mesclado campo a campo na mesma ordem (o mais recente prevalece).
    """
    dias = []
    for caminho in sorted(glob.glob(os.path.join(dir_backlog, PADRAO_DIA))):
        with open(caminho, encoding="utf-8") as f:
            doc = ler_yaml(f) or {}
        data = str(doc.get("data") or os.path.basename(caminho)[:10])
        dias.append({"data": data, "tarefas": doc.get("tarefas") or []})
    dias.sort(key=lambda d: d["data"])

    projeto = {"projeto": "", "fases": [], "tarefas": []}
    mestre = os.path.join(dir_backlog, "projeto.yaml")
    if os.path.exists(mestre):
        with open(mestre, encoding="utf-8") as f:
            projeto = ler_yaml(f) or projeto
    idx = {t["id"]: t for t in projeto.get("tarefas", [])}
    for dia in dias:  # ordem cronológica: o mais recente prevalece
        for t in dia["tarefas"]:
            if t.get("id") in idx:
                idx[t["id"]]["status"] = t.get("status")
                if "aprovacao" in t:
                    _mesclar_aprovacao(idx[t["id"]], t["aprovacao"])
    for t in projeto.get("tarefas", []):
        t["status"] = _status(t.get("status"))
    return projeto, dias
