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
ou era ignorado em silêncio — na volta ao IFC. Inteiro fora da faixa
segura do JSON (além de ±(2**53-1)) também é recusado: o visualizador
lê o snapshot com `JSON.parse`, onde esse inteiro perde precisão em
silêncio e o diff destacaria/aplicaria um valor diferente do aprovado. Texto com NUL ou surrogate
isolado também é recusado: não é armazenável no Postgres `jsonb` da camada
nem codificável em UTF-8, então aceitá-lo só adiaria a falha para depois do
diff. Referência de snapshot completo exige `nome` (como `extrair` produz;
omitir o nome não é edição) e `grupos` compara como conjunto, porque a
relação de grupo não tem ordem — reordenar a lista não é mudança nem deve
destacar o elemento no diff visual. Erro não ecoa entrada inválida
(GlobalId ou nome de campo não armazenável vira ausência/contagem e
controle/ANSI/quebra de linha/invisível ecoado é neutralizado), porque
o erro também é gravado na camada. Criação e exclusão de
elemento aparecem como adicionados/removidos, mas não são aplicadas por
esta camada: criar continua pelas funções de domínio.
"""
from __future__ import annotations

import math
import re
import unicodedata

CAMPOS = ("globalid", "classe", "nome", "tipo", "psets", "qtos", "materiais", "andar", "grupos")

# GlobalId IFC usa só este alfabeto; o comprimento (22) é conferido contra o
# IFC base em `objetos.aplicar`, porque snapshots sintéticos de teste usam
# ids curtos nomeados como tal.
_GLOBALID = re.compile(r"^[0-9A-Za-z_$]+$")
_CLASSE = re.compile(r"^Ifc[A-Za-z0-9]+$")


def _sanitizar_erro(texto) -> str:
    # Controle C0/C1/DEL, surrogate, separador de linha/parágrafo, bidi,
    # marca invisível (zero-width, word joiner, BOM, soft hyphen, filler
    # hangul/braille), seletor de variação e tag não vão para a
    # camada/log: além de não armazenável (NUL/surrogate), não
    # atribuído (Cn) e uso privado (Co) ecoados são glifo sem
    # significado compartilhado — escondem o que entrou no erro do
    # mesmo jeito que invisível; quebra de
    # linha (inclusive NEL)/ANSI ecoado forja linha de log, bidi inverte
    # a leitura da mensagem e invisível esconde o que foi ecoado. Texto
    # comum (acento, pontuação) passa intacto. Formato (categoria
    # Cf inteira: árabe/siríaco/egípcio/shorthand/musical além dos
    # já listados) e especiais/não-caracteres também não passam.
    return "".join(
        "?" if (unicodedata.category(c) in ("Cf", "Cn", "Co")
                or ord(c) < 0x20 or 0x7F <= ord(c) <= 0x9F
                or 0xFFF0 <= ord(c) <= 0xFFF8
                or ord(c) in (0xFFFE, 0xFFFF)
                or 0xD800 <= ord(c) <= 0xDFFF
                or ord(c) in (0x00AD, 0x034F, 0x061C, 0x115F, 0x1160,
                              0x17B4, 0x17B5, 0x180E, 0x2028, 0x2029,
                              0x2065, 0x2800, 0x3164, 0xFEFF, 0xFFA0,
                              0xFFFC)
                or 0x180B <= ord(c) <= 0x180D
                or 0x206A <= ord(c) <= 0x206F
                or 0xFFF9 <= ord(c) <= 0xFFFB
                or 0x200B <= ord(c) <= 0x200F
                or 0x202A <= ord(c) <= 0x202E
                or 0x2060 <= ord(c) <= 0x2064
                or 0x2066 <= ord(c) <= 0x2069
                or 0xFE00 <= ord(c) <= 0xFE0F
                or 0xE0000 <= ord(c) <= 0xE007F
                or 0xE0100 <= ord(c) <= 0xE01EF)
        else c
        for c in str(texto))


def _erro(gid, codigo, msg):
    # O erro também vai para a camada (jsonb/log): GlobalId inválido não é
    # ecoado se não for texto armazenável, curto e sem controle — um
    # surrogate isolado ou um valor gigante no snapshot não pode quebrar
    # o próprio erro. A mensagem passa pelo mesmo crivo: exceção da API
    # IFC ecoada pode trazer nome/valor não armazenável ou gigante.
    if not (isinstance(gid, str) and len(gid) <= 64 and texto_json_valido(gid)
            and _sanitizar_erro(gid) == gid):
        gid = None
    return {"globalid": gid, "codigo": codigo,
            "mensagem": _sanitizar_erro(msg)[:500]}


def texto_json_valido(valor) -> bool:
    """Texto que a camada transporta e armazena: sem NUL (recusado pelo
    Postgres `jsonb`/`text`) e sem surrogate isolado (não codificável em
    UTF-8). `objetos.extrair` nunca produz nenhum dos dois a partir de um
    IFC STEP; um snapshot editado com eles não tem ida e volta."""
    return (
        isinstance(valor, str)
        and "\x00" not in valor
        and not any(0xD800 <= ord(c) <= 0xDFFF for c in valor)
    )


def valor_json_valido(valor) -> bool:
    """Valor de propriedade que a camada transporta: escalar JSON finito ou
    lista de escalares (o que `objetos._json` produz a partir do IFC).

    Objeto aninhado, NaN/Infinity (JSON inválido no Postgres `jsonb`) e
    tipos Python fora do JSON não têm ida e volta: recusar é fail-closed.
    Inteiro além de ±(2**53-1) também não: é a faixa segura do JSON
    consumido pelo visualizador (`JSON.parse` arredondaria em silêncio,
    e dois inteiros distintos virariam o mesmo número no diff visual).
    """
    if valor is None or isinstance(valor, bool):
        return True
    if isinstance(valor, str):
        return texto_json_valido(valor)
    if isinstance(valor, int):
        return -(2**53 - 1) <= valor <= 2**53 - 1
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
    """Referência como `objetos._ref` produz num snapshot completo:
    exatamente `globalid` e `nome` (este pode ser null, mas não faltar —
    omitir o nome passava como "alterado" e a volta, que só usa o
    GlobalId, reportava sucesso sem o snapshot bater com a extração)."""
    if not isinstance(ref, dict) or set(ref) != {"globalid", "nome"}:
        return False
    gid = ref.get("globalid")
    if not isinstance(gid, str) or not _GLOBALID.match(gid):
        return False
    return ref["nome"] is None or texto_json_valido(ref["nome"])


def _conjuntos_validos(conjuntos) -> bool:
    """`psets`/`qtos`: nome -> {propriedade: valor JSON válido}.

    A propriedade `id` é recusada porque `extrair` a remove (é o id interno
    do IfcOpenShell): aceitá-la criaria uma propriedade que a próxima
    extração esconderia, quebrando a ida e volta em silêncio.
    """
    if not isinstance(conjuntos, dict):
        return False
    for nome, props in conjuntos.items():
        if not texto_json_valido(nome) or not nome or not isinstance(props, dict):
            return False
        for prop, valor in props.items():
            if not texto_json_valido(prop) or not prop or prop == "id":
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
    if "nome" in obj and obj["nome"] is not None and not texto_json_valido(obj["nome"]):
        invalido("nome", "texto armazenável em jsonb ou null")
    for campo in ("tipo", "andar"):
        if campo in obj and obj[campo] is not None and not _referencia_valida(obj[campo]):
            invalido(campo, "null ou referência {globalid, nome}")
    for campo in ("psets", "qtos"):
        if campo in obj and not _conjuntos_validos(obj[campo]):
            invalido(campo, "objeto de conjuntos de propriedades com valores JSON finitos")
    if "materiais" in obj and not (
        isinstance(obj["materiais"], list)
        and all(m is None or texto_json_valido(m) for m in obj["materiais"])
    ):
        invalido("materiais", "lista de nomes de material ou null")
    if "grupos" in obj:
        grupos = obj["grupos"]
        if not isinstance(grupos, list) or not all(_referencia_valida(g) for g in grupos):
            invalido("grupos", "lista de referências {globalid, nome}")
        elif len({g["globalid"] for g in grupos}) != len(grupos):
            erros.append(_erro(gid, "referencia_duplicada",
                               f"snapshot {rotulo}: grupo repetido na lista"))


def _campo_igual(campo, a, b) -> bool:
    """Igualdade de um campo do snapshot. `grupos` é relação de conjunto
    (`extrair` ordena por GlobalId, mas a ordem não é dado do modelo):
    reordenar a lista não é edição e não pode destacar o elemento."""
    if campo == "grupos":
        return igual_valor(
            sorted(a, key=lambda g: g["globalid"]),
            sorted(b, key=lambda g: g["globalid"]),
        )
    return igual_valor(a, b)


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
            # Sem ecoar os nomes: chave com NUL/surrogate não é armazenável
            # e quebraria o erro que deveria só recusar o snapshot.
            erros.append(_erro(gid, "campo_desconhecido",
                               f"{len(desconhecidos)} campo(s) não reconhecido(s) no snapshot {rotulo}"))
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
        campos = [c for c in CAMPOS[1:] if not _campo_igual(c, velho[c], novo[c])]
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
