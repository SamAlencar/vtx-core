"""Diff semântico entre versões da camada de objetos IFC (VTX-152, parte 2).

Contrato puro, sem IfcOpenShell: recebe dois snapshots completos no formato de
`objetos.extrair` (um objeto JSON por elemento, identidade por GlobalId) e
devolve adicionados, removidos e alterados com os campos que mudaram. É a
lista que a volta ao IFC consome (só os alterados, ver
`objetos.aplicar_diferenca`) e que o visualizador usa para destacar o diff
entre duas versões por GlobalId.

Fail-closed: snapshot malformado (não-lista, item não-objeto, GlobalId
inválido ou duplicado, campo desconhecido ou ausente, ou valor fora do tipo
que `objetos.extrair` produz) devolve `erros` e nenhum diff parcial, para
ninguém aplicar ou destacar metade de uma versão. Sem a checagem de tipos,
um snapshot editado pela IA com `psets` em texto, `andar` sem referência ou
valor de propriedade aninhado/NaN passava como "alterado" e só quebrava —
ou era ignorado em silêncio — na volta ao IFC. Criação e exclusão de
elemento aparecem como adicionados/removidos, mas não são aplicadas por
esta camada: criar continua pelas funções de domínio.
"""
from __future__ import annotations

import math
import re

CAMPOS = ("globalid", "classe", "nome", "tipo", "psets", "qtos", "materiais", "andar", "grupos")

# GlobalId IFC usa só este alfabeto; o comprimento (22) é conferido contra o
# IFC base em `objetos.aplicar`, porque snapshots sintéticos de teste usam
# ids curtos nomeados como tal.
_GLOBALID = re.compile(r"^[0-9A-Za-z_$]+$")
_CLASSE = re.compile(r"^Ifc[A-Za-z0-9]+$")


def _erro(gid, codigo, msg):
    return {"globalid": gid, "codigo": codigo, "mensagem": msg}


def valor_json_valido(valor) -> bool:
    """Valor de propriedade que a camada transporta: escalar JSON finito ou
    lista de escalares (o que `objetos._json` produz a partir do IFC).

    Objeto aninhado, NaN/Infinity (JSON inválido no Postgres `jsonb`) e
    tipos Python fora do JSON não têm ida e volta: recusar é fail-closed.
    """
    if valor is None or isinstance(valor, (bool, str)):
        return True
    if isinstance(valor, int):
        return True
    if isinstance(valor, float):
        return math.isfinite(valor)
    if isinstance(valor, list):
        return all(valor_json_valido(item) and not isinstance(item, list) for item in valor)
    return False


def igual_valor(a, b) -> bool:
    """Igualdade sensível ao tipo JSON: `1`, `1.0` e `true` são valores
    distintos na camada (inteiro, real e booleano IFC), embora o `==` do
    Python os confunda e escondesse a edição do diff."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(igual_valor(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(igual_valor(x, y) for x, y in zip(a, b))
    return a == b


def _referencia_valida(ref) -> bool:
    """Referência como `objetos._ref` produz: `globalid` e `nome` (este
    pode faltar num lote parcial de `aplicar`, mas chave extra não)."""
    if not isinstance(ref, dict) or not set(ref) <= {"globalid", "nome"}:
        return False
    gid = ref.get("globalid")
    if not isinstance(gid, str) or not _GLOBALID.match(gid):
        return False
    return "nome" not in ref or ref["nome"] is None or isinstance(ref["nome"], str)


def _conjuntos_validos(conjuntos) -> bool:
    """`psets`/`qtos`: nome -> {propriedade: valor JSON válido}.

    A propriedade `id` é recusada porque `extrair` a remove (é o id interno
    do IfcOpenShell): aceitá-la criaria uma propriedade que a próxima
    extração esconderia, quebrando a ida e volta em silêncio.
    """
    if not isinstance(conjuntos, dict):
        return False
    for nome, props in conjuntos.items():
        if not isinstance(nome, str) or not nome or not isinstance(props, dict):
            return False
        for prop, valor in props.items():
            if not isinstance(prop, str) or not prop or prop == "id":
                return False
            if not valor_json_valido(valor):
                return False
    return True


def _validar_valores(obj, gid, rotulo, erros):
    """Tipos de cada campo presente, como `objetos.extrair` os produz."""
    def invalido(campo, esperado):
        erros.append(_erro(gid, "valor_invalido",
                           f"snapshot {rotulo}: '{campo}' deve ser {esperado}"))

    if "classe" in obj and not (isinstance(obj["classe"], str) and _CLASSE.match(obj["classe"])):
        invalido("classe", "classe IFC em texto (ex.: IfcWall)")
    if "nome" in obj and obj["nome"] is not None and not isinstance(obj["nome"], str):
        invalido("nome", "texto ou null")
    for campo in ("tipo", "andar"):
        if campo in obj and obj[campo] is not None and not _referencia_valida(obj[campo]):
            invalido(campo, "null ou referência {globalid, nome}")
    for campo in ("psets", "qtos"):
        if campo in obj and not _conjuntos_validos(obj[campo]):
            invalido(campo, "objeto de conjuntos de propriedades com valores JSON finitos")
    if "materiais" in obj and not (
        isinstance(obj["materiais"], list)
        and all(m is None or isinstance(m, str) for m in obj["materiais"])
    ):
        invalido("materiais", "lista de nomes de material ou null")
    if "grupos" in obj:
        grupos = obj["grupos"]
        if not isinstance(grupos, list) or not all(_referencia_valida(g) for g in grupos):
            invalido("grupos", "lista de referências {globalid, nome}")
        elif len({g["globalid"] for g in grupos}) != len(grupos):
            erros.append(_erro(gid, "referencia_duplicada",
                               f"snapshot {rotulo}: grupo repetido na lista"))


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
        if not isinstance(gid, str) or not _GLOBALID.match(gid):
            erros.append(_erro(gid, "globalid_invalido", f"snapshot {rotulo}, item {posicao}: GlobalId deve ser texto do alfabeto IFC"))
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
        _validar_valores(obj, gid, rotulo, erros)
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
        campos = [c for c in CAMPOS[1:] if not igual_valor(velho[c], novo[c])]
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
