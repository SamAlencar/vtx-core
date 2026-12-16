"""Comentários ancorados no modelo 3D (BCF) e notificações (VTX-157).

Política pura e fail-closed, sem rede, banco ou envio real: valida o
tópico/comentário ancorado em elemento (GlobalId) e vista, controla as
transições de estado, decide as entregas de notificação respeitando a
opção de sair (opt-out) e serializa o subconjunto BCF ``markup.bcf``
para intercâmbio. O padrão completo está em
``knowledge/engenharia/bim/comentarios-notificacoes.md``.

Identificadores de usuário/projeto são opacos (sem dado pessoal); o
chamador fornece os GUIDs e os instantes, o que mantém a política
determinística e idempotente por ``evento_id``.
"""

from __future__ import annotations

import math
import re
import uuid
from xml.sax.saxutils import escape

ESTADOS = ("aberto", "em_andamento", "resolvido", "fechado")
TRANSICOES = {
    "aberto": {"em_andamento", "resolvido", "fechado"},
    "em_andamento": {"aberto", "resolvido", "fechado"},
    "resolvido": {"aberto", "fechado"},
    "fechado": {"aberto"},
}
PRIORIDADES = ("baixa", "normal", "alta", "critica")
EVENTOS = ("topico_criado", "comentario", "estado_alterado", "mencao", "atribuicao")
CANAIS = ("plataforma", "email")

_GLOBAL_ID = re.compile(r"^[0-9A-Za-z_$]{22}$")
_GUID = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)


def _texto(valor: object, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo} é obrigatório e não pode ser vazio")
    return valor.strip()


def _vetor(valor: object, campo: str) -> list[float]:
    if (
        not isinstance(valor, (list, tuple))
        or len(valor) != 3
        or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in valor)
        or any(not math.isfinite(float(v)) for v in valor)
    ):
        raise ValueError(f"{campo} deve ser um vetor de 3 números finitos")
    return [float(v) for v in valor]


def validar_vista(vista: object) -> dict:
    """Vista BCF mínima: câmera em perspectiva com seleção opcional."""
    if not isinstance(vista, dict):
        raise ValueError("vista é obrigatória (comentário ancorado em vista)")
    posicao = _vetor(vista.get("posicao_camera"), "posicao_camera")
    direcao = _vetor(vista.get("direcao_camera"), "direcao_camera")
    cima = _vetor(vista.get("vetor_cima"), "vetor_cima")
    if math.dist(direcao, [0.0, 0.0, 0.0]) == 0:
        raise ValueError("direcao_camera não pode ser o vetor nulo")
    if math.dist(cima, [0.0, 0.0, 0.0]) == 0:
        raise ValueError("vetor_cima não pode ser o vetor nulo")
    # Direção paralela ao vetor "cima" não define uma vista válida.
    cruz = [
        direcao[1] * cima[2] - direcao[2] * cima[1],
        direcao[2] * cima[0] - direcao[0] * cima[2],
        direcao[0] * cima[1] - direcao[1] * cima[0],
    ]
    if math.dist(cruz, [0.0, 0.0, 0.0]) == 0:
        raise ValueError("direcao_camera não pode ser paralela ao vetor_cima")
    fov = vista.get("campo_de_visao")
    if isinstance(fov, bool) or not isinstance(fov, (int, float)) or not 0 < float(fov) < 180:
        raise ValueError("campo_de_visao deve estar entre 0 e 180 graus (exclusivo)")
    return {
        "posicao_camera": posicao,
        "direcao_camera": direcao,
        "vetor_cima": cima,
        "campo_de_visao": float(fov),
    }


def validar_global_ids(valores: object) -> list[str]:
    """Âncora em elemento: ao menos um GlobalId IFC válido, sem repetir."""
    if not isinstance(valores, (list, tuple)) or not valores:
        raise ValueError("ancora_global_ids exige ao menos um GlobalId")
    ids = []
    for valor in valores:
        if not isinstance(valor, str) or not _GLOBAL_ID.match(valor):
            raise ValueError(f"GlobalId inválido: {valor!r} (esperados 22 caracteres IFC)")
        if valor not in ids:
            ids.append(valor)
    return ids


def criar_topico(
    *,
    guid: str,
    projeto_id: str,
    modelo_versao: str,
    titulo: str,
    autor_id: str,
    ancora_global_ids: object,
    vista: object,
    descricao: str = "",
    prioridade: str = "normal",
    atribuido_id: str | None = None,
    rotulos: object = (),
) -> dict:
    """Cria um tópico BCF válido ou levanta ``ValueError`` (fail-closed)."""
    if not isinstance(guid, str) or not _GUID.match(guid):
        raise ValueError("guid do tópico deve ser um UUID")
    if prioridade not in PRIORIDADES:
        raise ValueError(f"prioridade inválida: {prioridade!r} (use {', '.join(PRIORIDADES)})")
    if not isinstance(descricao, str):
        raise ValueError("descricao deve ser texto")
    if not isinstance(rotulos, (list, tuple)) or any(
        not isinstance(r, str) or not r.strip() for r in rotulos
    ):
        raise ValueError("rotulos deve ser uma lista de textos não vazios")
    return {
        "guid": guid.lower(),
        "projeto_id": _texto(projeto_id, "projeto_id"),
        "modelo_versao": _texto(modelo_versao, "modelo_versao"),
        "titulo": _texto(titulo, "titulo"),
        "descricao": descricao.strip(),
        "autor_id": _texto(autor_id, "autor_id"),
        "atribuido_id": _texto(atribuido_id, "atribuido_id") if atribuido_id else None,
        "prioridade": prioridade,
        "estado": "aberto",
        "ancora_global_ids": validar_global_ids(ancora_global_ids),
        "vista": validar_vista(vista),
        "rotulos": [r.strip() for r in rotulos],
        "comentarios": [],
    }


def transicionar(topico: dict, novo_estado: str) -> dict:
    """Aplica a máquina de estados do tópico; transição inválida é erro."""
    atual = topico.get("estado")
    if atual not in TRANSICOES:
        raise ValueError(f"estado atual inválido: {atual!r}")
    if novo_estado not in TRANSICOES[atual]:
        permitidos = ", ".join(sorted(TRANSICOES[atual]))
        raise ValueError(
            f"transição {atual} → {novo_estado} não permitida (permitidas: {permitidos})"
        )
    topico["estado"] = novo_estado
    return topico


def comentar(topico: dict, *, guid: str, autor_id: str, texto: str, criado_em: str) -> dict:
    """Acrescenta comentário; tópico fechado exige reabertura antes."""
    if topico.get("estado") not in ESTADOS:
        raise ValueError(f"estado atual inválido: {topico.get('estado')!r}")
    if topico.get("estado") == "fechado":
        raise ValueError(
            "tópico fechado não aceita comentário; reabra antes (fechado → aberto)"
        )
    if not isinstance(guid, str) or not _GUID.match(guid):
        raise ValueError("guid do comentário deve ser um UUID")
    comentario = {
        "guid": guid.lower(),
        "autor_id": _texto(autor_id, "autor_id"),
        "texto": _texto(texto, "texto"),
        "criado_em": _texto(criado_em, "criado_em"),
    }
    if any(c["guid"] == comentario["guid"] for c in topico["comentarios"]):
        raise ValueError("guid de comentário repetido no tópico (idempotência)")
    topico["comentarios"].append(comentario)
    return comentario


def decidir_notificacoes(
    *,
    evento_id: str,
    evento: str,
    autor_id: str,
    destinatarios: object,
    entregas_existentes: object = (),
) -> list[dict]:
    """Decide entregas por canal respeitando opt-out, sem duplicar.

    Cada destinatário declara ``usuario_id``, ``canais`` e as saídas
    ``opt_out_total`` / ``opt_out_email`` / ``opt_out_topico``. O autor
    do evento nunca é notificado do próprio ato. A chave de
    idempotência é ``(evento_id, usuario_id, canal)``: entregas já
    existentes não são geradas de novo (repetição segura).
    """
    _texto(evento_id, "evento_id")
    autor_id = _texto(autor_id, "autor_id")
    if not isinstance(entregas_existentes, (list, tuple)):
        raise ValueError("entregas_existentes deve ser uma lista")
    if evento not in EVENTOS:
        raise ValueError(f"evento inválido: {evento!r} (use {', '.join(EVENTOS)})")
    if not isinstance(destinatarios, (list, tuple)):
        raise ValueError("destinatarios deve ser uma lista")
    ja_entregues = {
        (e.get("evento_id"), e.get("usuario_id"), e.get("canal"))
        for e in entregas_existentes
        if isinstance(e, dict)
    }
    entregas: list[dict] = []
    vistos: set[tuple[str, str, str]] = set()
    for destinatario in destinatarios:
        if not isinstance(destinatario, dict):
            raise ValueError("cada destinatário deve ser um objeto")
        usuario_id = _texto(destinatario.get("usuario_id"), "usuario_id")
        if usuario_id == autor_id:
            continue
        if destinatario.get("opt_out_total") or destinatario.get("opt_out_topico"):
            continue
        canais = destinatario.get("canais", list(CANAIS))
        if not isinstance(canais, (list, tuple)) or any(c not in CANAIS for c in canais):
            raise ValueError(f"canais inválidos para {usuario_id}: {canais!r}")
        for canal in canais:
            if canal == "email" and destinatario.get("opt_out_email"):
                continue
            chave = (evento_id, usuario_id, canal)
            if chave in ja_entregues or chave in vistos:
                continue
            vistos.add(chave)
            entregas.append(
                {
                    "evento_id": evento_id,
                    "evento": evento,
                    "usuario_id": usuario_id,
                    "canal": canal,
                }
            )
    return entregas


def serializar_markup_bcf(topico: dict) -> str:
    """Serializa o subconjunto intercambiável ``markup.bcf`` (BCF-XML).

    Só campos do padrão: Topic (Guid, TopicType, TopicStatus, Title,
    Priority, Labels, CreationAuthor, AssignedTo, Description),
    Comments e a referência de Viewpoint com a seleção por GlobalId.
    Texto do usuário é escapado; nenhum dado pessoal é incluído além
    dos identificadores opacos já presentes no tópico.
    """
    aspas = {chr(34): "&quot;"}
    estados_bcf = {
        "aberto": "Open",
        "em_andamento": "In Progress",
        "resolvido": "Resolved",
        "fechado": "Closed",
    }
    if topico.get("estado") not in estados_bcf:
        raise ValueError(f"estado atual inválido: {topico.get('estado')!r}")
    estado_bcf = estados_bcf[topico["estado"]]
    # O ViewPoint tem GUID próprio (distinto do tópico), derivado de
    # forma determinística para a serialização ser reproduzível.
    viewpoint_guid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"vtx-bcf-viewpoint:{topico['guid']}"))
    linhas = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<Markup>",
        f'  <Topic Guid="{escape(topico["guid"], aspas)}" TopicType="Issue" '
        f'TopicStatus="{estado_bcf}">',
        f"    <Title>{escape(topico['titulo'])}</Title>",
        f"    <Priority>{escape(topico['prioridade'])}</Priority>",
    ]
    if topico.get("rotulos"):
        rotulos = "".join(f"<Label>{escape(r)}</Label>" for r in topico["rotulos"])
        linhas.append(f"    <Labels>{rotulos}</Labels>")
    linhas.append(f"    <CreationAuthor>{escape(topico['autor_id'])}</CreationAuthor>")
    if topico.get("atribuido_id"):
        linhas.append(f"    <AssignedTo>{escape(topico['atribuido_id'])}</AssignedTo>")
    if topico.get("descricao"):
        linhas.append(f"    <Description>{escape(topico['descricao'])}</Description>")
    linhas.append("  </Topic>")
    for comentario in topico.get("comentarios", []):
        linhas += [
            f'  <Comment Guid="{escape(comentario["guid"], aspas)}">',
            f"    <Date>{escape(comentario['criado_em'])}</Date>",
            f"    <Author>{escape(comentario['autor_id'])}</Author>",
            f"    <Comment>{escape(comentario['texto'])}</Comment>",
            "  </Comment>",
        ]
    selecao = "".join(
        f'<Component IfcGuid="{escape(g, aspas)}"/>' for g in topico["ancora_global_ids"]
    )
    vista = topico["vista"]
    pos = vista["posicao_camera"]
    direcao = vista["direcao_camera"]
    cima = vista["vetor_cima"]
    linhas += [
        "  <Viewpoints>",
        f'    <ViewPoint Guid="{viewpoint_guid}">',
        "      <VisualizationInfo>",
        f"        <Components><Selection>{selecao}</Selection></Components>",
        "        <PerspectiveCamera>",
        f'          <CameraViewPoint X="{pos[0]}" Y="{pos[1]}" Z="{pos[2]}"/>',
        f'          <CameraDirection X="{direcao[0]}" Y="{direcao[1]}" Z="{direcao[2]}"/>',
        f'          <CameraUpVector X="{cima[0]}" Y="{cima[1]}" Z="{cima[2]}"/>',
        f"          <FieldOfView>{vista['campo_de_visao']}</FieldOfView>",
        "        </PerspectiveCamera>",
        "      </VisualizationInfo>",
        "    </ViewPoint>",
        "  </Viewpoints>",
        "</Markup>",
    ]
    return "\n".join(linhas) + "\n"
