"""Diff semântico entre versões da camada de objetos IFC (VTX-152, parte 2).

Contrato puro, sem IfcOpenShell: recebe dois snapshots completos no formato de
`objetos.extrair` (um objeto JSON por elemento, identidade por GlobalId) e
devolve adicionados, removidos e alterados com os campos que mudaram. É a
lista que a volta ao IFC consome (só os alterados, ver
`objetos.aplicar_diferenca`) e que o visualizador usa para destacar o diff
entre duas versões por GlobalId.

Fail-closed: snapshot malformado (não-lista, item não-objeto, GlobalId
inválido ou duplicado, campo desconhecido ou ausente) devolve `erros` e
nenhum diff parcial, para ninguém aplicar ou destacar metade de uma versão.
Criação e exclusão de elemento aparecem como adicionados/removidos, mas não
são aplicadas por esta camada: criar continua pelas funções de domínio.
"""
from __future__ import annotations

CAMPOS = ("globalid", "classe", "nome", "tipo", "psets", "qtos", "materiais", "andar", "grupos")


def _erro(gid, codigo, msg):
    return {"globalid": gid, "codigo": codigo, "mensagem": msg}


def _indexar(objetos, rotulo):
    """Valida um snapshot completo e indexa por GlobalId; devolve (índice, erros)."""
    if not isinstance(objetos, list):
        return {}, [_erro(None, "snapshot_invalido", f"snapshot {rotulo} deve ser uma lista")]
    indice, erros = {}, []
    for posicao, obj in enumerate(objetos):
        if not isinstance(obj, dict):
            erros.append(_erro(None, "objeto_invalido", f"snapshot {rotulo}, item {posicao} deve ser um objeto"))
            continue
        gid = obj.get("globalid")
        if not isinstance(gid, str) or not gid:
            erros.append(_erro(gid, "globalid_invalido", f"snapshot {rotulo}, item {posicao}: GlobalId deve ser texto não vazio"))
            continue
        if gid in indice:
            erros.append(_erro(gid, "globalid_duplicado", f"GlobalId repetido no snapshot {rotulo}"))
            continue
        desconhecidos = set(obj) - set(CAMPOS)
        if desconhecidos:
            erros.append(_erro(gid, "campo_desconhecido", f"campos não reconhecidos: {', '.join(sorted(map(str, desconhecidos)))}"))
        ausentes = [c for c in CAMPOS if c not in obj]
        if ausentes:
            erros.append(_erro(gid, "campo_ausente", f"snapshot incompleto, faltam: {', '.join(ausentes)}"))
        indice[gid] = obj
    return indice, erros


def diferenca(antes: list[dict], depois: list[dict]) -> dict:
    """Diff entre dois snapshots completos, ordenado por GlobalId.

    Devolve `adicionados` e `removidos` (GlobalIds), `alterados` com
    `campos` mudados (na ordem de CAMPOS) e o objeto novo, `inalterados`
    (contagem), `destaque` (GlobalIds por categoria, para o visualizador)
    e `erros`. Com qualquer erro, as listas vêm vazias: diff parcial não
    pode ser aplicado nem destacado.
    """
    idx_antes, erros_antes = _indexar(antes, "antes")
    idx_depois, erros_depois = _indexar(depois, "depois")
    erros = erros_antes + erros_depois
    vazio = {"adicionados": [], "removidos": [], "alterados": [], "inalterados": 0,
             "destaque": {"adicionados": [], "removidos": [], "alterados": []}, "erros": erros}
    if erros:
        return vazio

    adicionados = sorted(set(idx_depois) - set(idx_antes))
    removidos = sorted(set(idx_antes) - set(idx_depois))
    alterados, inalterados = [], 0
    for gid in sorted(set(idx_antes) & set(idx_depois)):
        velho, novo = idx_antes[gid], idx_depois[gid]
        campos = [c for c in CAMPOS[1:] if velho[c] != novo[c]]
        if campos:
            alterados.append({"globalid": gid, "campos": campos, "objeto": novo})
        else:
            inalterados += 1
    return {
        "adicionados": adicionados,
        "removidos": removidos,
        "alterados": alterados,
        "inalterados": inalterados,
        "destaque": {
            "adicionados": adicionados,
            "removidos": removidos,
            "alterados": [a["globalid"] for a in alterados],
        },
        "erros": [],
    }
