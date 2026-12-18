"""Camada de objetos IFC <-> JSON (VTX-152, partes 1 e 2).

O IFC aprovado de cada versão é a fonte da verdade (versionamento-ifc.md §7.1).
`extrair` gera um objeto JSON por elemento (vai para Postgres jsonb e para a IA);
`aplicar` devolve ao IFC base só o que mudou, preservando GlobalId e o resto do
arquivo (geometria, relações não tocadas). Editáveis: nome, psets (da instância),
andar, grupos e tipo. Somente leitura: classe, materiais, qtos.
`aplicar_diferenca` (parte 2) recebe dois snapshots e manda para `aplicar`
só os objetos alterados do diff (diff_objetos.py), sem reler a versão
inteira; criação/exclusão de elemento fica fora desta camada.

Remoção é explícita e tem ida e volta (endurecimento de 2026-12-17): campo
ausente num lote parcial de `aplicar` significa "não mexer", mas
`andar: null`, `tipo: null`, `grupos: []` e Pset ausente do objeto completo
removem a relação/conjunto no IFC. Antes, `andar`/`tipo` null e Pset
inteiro removido eram ignorados em silêncio — o diff apontava a edição, a
volta reportava sucesso e o IFC seguia como estava.

Pós-condição completa (2026-12-17): depois de aplicar o lote, cada objeto
é reextraído do IFC resultante e conferido campo a campo contra o que foi
pedido; qualquer divergência (coerção de tipo da API IFC, propriedade
`null` que o `edit_pset` interpreta como remoção, relação que não pegou)
reverte a transação inteira em vez de reportar sucesso. Antes só
`materiais` tinha essa conferência, então os outros campos podiam
divergir do snapshot aprovado em silêncio. Texto com NUL ou surrogate
isolado é recusado na validação: não é armazenável no `jsonb` da camada.

Pset compartilhado (2026-12-18): um `IfcPropertySet` pode definir vários
elementos ao mesmo tempo (`IfcRelDefinesByProperties` com vários
`RelatedObjects`, comum em exportação de ferramenta BIM). Editar ou
remover esse Pset pela ocorrência de um elemento mutaria os outros em
silêncio — fora do lote e fora da pós-condição. Antes de editar, o
elemento é descompartilhado (sai da relação compartilhada e ganha Pset
próprio com os valores pedidos); antes de remover, só ele sai da relação.
Erro também não ecoa entrada inválida não armazenável nem controle.
Dois Psets de mesmo nome no elemento são tratados todos, não só o id
que o `get_psets` devolve. Pset dentro de conjunto de definições
(`IfcPropertySetDefinitionSet`) também: sair da relação preserva as
demais definições do elemento e dos outros definidos.
"""
from __future__ import annotations

import ifcopenshell
import ifcopenshell.api.group
import ifcopenshell.api.pset
import ifcopenshell.api.spatial
import ifcopenshell.api.type
import ifcopenshell.util.element as ue

from .diff_objetos import (
    _erro,
    diferenca,
    igual_valor,
    texto_json_valido,
    valor_json_valido,
)

EDITAVEIS = ("nome", "psets", "andar", "grupos", "tipo")
SOMENTE_LEITURA = ("classe", "materiais", "qtos")


def _json(v):
    if isinstance(v, (tuple, list)):
        return [_json(x) for x in v]
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    return str(v)


def _ref(e):
    return {"globalid": e.GlobalId, "nome": e.Name} if e is not None else None


def _materiais(e) -> list[str | None]:
    m = ue.get_material(e, should_inherit=True)
    if m is None:
        return []
    if m.is_a("IfcMaterialLayerSetUsage"):
        m = m.ForLayerSet
    for attr, filho in (("MaterialLayers", "Material"), ("MaterialConstituents", "Material"),
                        ("MaterialProfiles", "Material")):
        if hasattr(m, attr):
            # None mantém a posição da camada sem material, alinhada ao IFC.
            return [mat.Name if (mat := getattr(x, filho)) else None for x in getattr(m, attr)]
    if m.is_a("IfcMaterialList"):
        return [x.Name for x in m.Materials]
    return [m.Name] if m.is_a("IfcMaterial") else []


def _grupos(e) -> list[dict]:
    rels = [r for r in getattr(e, "HasAssignments", []) or [] if r.is_a("IfcRelAssignsToGroup")]
    return sorted((_ref(r.RelatingGroup) for r in rels), key=lambda g: g["globalid"])


def _psets_proprios(e, **k) -> dict:
    """`get_psets` sem herdar, abrindo conjunto de definições.

    Com o invólucro válido (`IFCPROPERTYSETDEFINITIONSET`) o
    `get_psets` desempacota sozinho; sem ele o atributo relê como
    tupla crua e o `get_psets` quebra em `definition.is_a(...)`.
    Nesse caso as definições são abertas aqui e lidas uma a uma,
    com a mesma semântica (nome -> {id, propriedades}).
    """
    try:
        return ue.get_psets(e, should_inherit=False, **k)
    except AttributeError:
        if e.is_a("IfcTypeObject"):
            definicoes = list(getattr(e, "HasPropertySets", []) or [])
        else:
            definicoes = [d for rel in getattr(e, "IsDefinedBy", []) or []
                          if rel.is_a("IfcRelDefinesByProperties")
                          for d in _definicoes(rel)]
        psets: dict = {}
        for definicao in definicoes:
            if k.get("psets_only") and not definicao.is_a(
                    "IfcPropertySet") and not definicao.is_a(
                    "IfcPreDefinedPropertySet"):
                continue
            if k.get("qtos_only") and not definicao.is_a(
                    "IfcElementQuantity"):
                continue
            psets.setdefault(definicao.Name, {}).update(
                ue.get_property_definition(definicao))
        return psets


def _objeto(e) -> dict:
    def proprios(**k):
        return {n: {p: _json(v) for p, v in d.items() if p != "id"}
                for n, d in _psets_proprios(e, **k).items()}
    return {
        "globalid": e.GlobalId, "classe": e.is_a(), "nome": e.Name,
        "tipo": _ref(ue.get_type(e)) if not e.is_a("IfcTypeObject") else None,
        "psets": proprios(psets_only=True), "qtos": proprios(qtos_only=True),
        "materiais": _materiais(e),
        "andar": _ref(ue.get_container(e)) if not e.is_a("IfcTypeObject") else None,
        "grupos": _grupos(e),
    }


def extrair(f, classe: str = "IfcElement") -> list[dict]:
    """Um objeto JSON-serializável por entidade da classe, ordenado por GlobalId."""
    return sorted((_objeto(e) for e in f.by_type(classe)), key=lambda o: o["globalid"])


def _por_gid(f, ref, classe):
    try:
        e = f.by_guid(ref["globalid"])
    except (RuntimeError, KeyError, TypeError, ValueError):
        return None
    return e if e is not None and e.is_a(classe) else None



def _validar_referencia(f, ref, classe):
    # Referência é {globalid, nome} como `_ref` produz: chave extra, nome
    # fora de texto/null ou nome divergente do IFC base (snapshot velho
    # tentando renomear andar/tipo/grupo pela camada) recusa o lote, em
    # vez de aplicar só o GlobalId e ignorar o resto em silêncio.
    if not isinstance(ref, dict) or not set(ref) <= {"globalid", "nome"}:
        return None
    if not isinstance(ref.get("globalid"), str) or not ref["globalid"]:
        return None
    if "nome" in ref and ref["nome"] is not None and not texto_json_valido(ref["nome"]):
        return None
    entidade = _por_gid(f, ref, classe)
    if entidade is None or ("nome" in ref and ref["nome"] != entidade.Name):
        return None
    return entidade


def _gid_ref(ref):
    return ref.get("globalid") if isinstance(ref, dict) else None


def _validar_lote(f, objetos):
    """Valida estrutura, alvos e referências sem alterar o IFC."""
    erros, preparados, vistos = [], [], set()
    if not isinstance(objetos, list):
        return [], [_erro(None, "lote_invalido", "lote deve ser uma lista")]

    campos = {"globalid", *EDITAVEIS, *SOMENTE_LEITURA}
    for indice, obj in enumerate(objetos):
        if not isinstance(obj, dict):
            erros.append(_erro(None, "objeto_invalido", f"item {indice} deve ser um objeto"))
            continue
        gid = obj.get("globalid")
        if not isinstance(gid, str) or not gid:
            erros.append(_erro(gid, "globalid_invalido", "GlobalId deve ser texto não vazio"))
            continue
        if gid in vistos:
            erros.append(_erro(gid, "globalid_duplicado", "GlobalId repetido no lote"))
            continue
        vistos.add(gid)
        desconhecidos = set(obj) - campos
        if desconhecidos:
            erros.append(_erro(gid, "campo_desconhecido",
                               f"{len(desconhecidos)} campo(s) não reconhecido(s) no lote"))
        try:
            elemento = f.by_guid(gid)
        except (RuntimeError, KeyError, TypeError, ValueError):
            elemento = None
        if elemento is None:
            erros.append(_erro(gid, "globalid_inexistente", "GlobalId não existe no IFC base"))
            continue

        # Snapshots completos de extrair incluem campos somente leitura.
        # Aceita-os quando inalterados; rejeita apenas tentativa de modificá-los.
        atual = _objeto(elemento)
        # `materiais` pode ser herdado do tipo: quando o lote troca/remove
        # o tipo, o material do snapshot novo é consequência derivada, não
        # edição — recusá-lo impediria a troca legítima e aceitá-lo como
        # edição seria mentira, porque quem manda é a herança do IFC.
        tipo_muda = "tipo" in obj and _gid_ref(obj["tipo"]) != _gid_ref(atual["tipo"])
        for campo in sorted(set(obj) & set(SOMENTE_LEITURA)):
            if campo == "materiais" and tipo_muda:
                continue
            if not igual_valor(obj[campo], atual[campo]):
                erros.append(_erro(gid, "campo_somente_leitura", f"'{campo}' não é editável nesta camada"))

        if "nome" in obj and obj["nome"] is not None and not texto_json_valido(obj["nome"]):
            erros.append(_erro(gid, "valor_invalido", "'nome' deve ser texto armazenável em jsonb ou null"))
        if "psets" in obj:
            psets = obj["psets"]
            if not isinstance(psets, dict) or any(
                not texto_json_valido(nome) or not nome or not isinstance(props, dict)
                or any(not texto_json_valido(prop) or not prop or prop == "id"
                       or not valor_json_valido(valor)
                       for prop, valor in props.items())
                for nome, props in psets.items()
            ):
                erros.append(_erro(gid, "valor_invalido", "'psets' deve mapear nomes para objetos de propriedades com valores JSON finitos"))

        if obj.get("andar") is not None and _validar_referencia(f, obj["andar"], "IfcSpatialElement") is None:
            erros.append(_erro(gid, "referencia_invalida", "andar não encontrado ou não é IfcSpatialElement"))
        if "grupos" in obj:
            grupos = obj["grupos"]
            if not isinstance(grupos, list):
                erros.append(_erro(gid, "valor_invalido", "'grupos' deve ser uma lista de referências"))
            else:
                ids_grupos = []
                for ref in grupos:
                    grupo = _validar_referencia(f, ref, "IfcGroup")
                    if grupo is None:
                        erros.append(_erro(gid, "referencia_invalida", "grupo não encontrado ou não é IfcGroup"))
                    else:
                        ids_grupos.append(grupo.GlobalId)
                if len(ids_grupos) != len(set(ids_grupos)):
                    erros.append(_erro(gid, "referencia_duplicada", "grupo repetido na lista"))
        if obj.get("tipo") is not None and _validar_referencia(f, obj["tipo"], "IfcTypeObject") is None:
            erros.append(_erro(gid, "referencia_invalida", "tipo não encontrado ou não é IfcTypeObject"))
        preparados.append((gid, elemento, obj))

    return preparados, erros


def _definicoes(rel) -> list:
    """Definições de uma relação: entidade única ou conjunto.

    `IfcPropertySetDefinitionSet` é tipo definido que envolve um
    conjunto de definições: no STEP chega como
    `IFCPROPERTYSETDEFINITIONSET((#a,#b))` e o IfcOpenShell o expõe
    com `wrappedValue` (é assim que o `get_psets` o desempacota).
    Tupla/lista crua também é aberta, por defesa.
    """
    definicao = rel.RelatingPropertyDefinition
    if definicao is None:
        return []
    if isinstance(definicao, (list, tuple)):
        return [d for d in definicao if d is not None]
    is_a = getattr(definicao, "is_a", None)
    if is_a is not None and is_a("IfcPropertySetDefinitionSet"):
        return [d for d in definicao.wrappedValue or [] if d is not None]
    return [definicao]


def _descompartilhar_pset(f, e, pset) -> bool:
    """Tira `e` das relações que definem `pset` também para outros.

    Devolve True se o Pset era compartilhado ou estava num conjunto de
    definições (e `e` saiu dele, sem tocar nos demais definidos nem no
    Pset deles, preservando as outras definições do conjunto para `e`).
    Sem isto, `edit_pset`/`remove_pset` na ocorrência de um elemento
    mutaria todos os elementos que compartilham o mesmo
    `IfcPropertySet` — efeito fora do lote que a pós-condição, que só
    confere os objetos pedidos, não enxerga.
    """
    rels = [rel for rel in list(getattr(e, "IsDefinedBy", []) or [])
            if rel.is_a("IfcRelDefinesByProperties")
            and pset in _definicoes(rel)]
    # Compartilhado é definir OUTRO elemento: RelatedObjects só com o
    # próprio elemento duplicado não compartilha com ninguém — tratar
    # como compartilhado deixaria relação vazia órfã ao sair dela. Já
    # conjunto de definições exige sair mesmo solo: `remove_pset` na
    # entidade levaria junto as demais definições do conjunto.
    def unicos(entidades):
        vistos, saida = set(), []
        for entidade in entidades:
            if entidade.id() not in vistos:
                vistos.add(entidade.id())
                saida.append(entidade)
        return saida

    todos_outros = unicos(x for rel in rels
                          for x in list(rel.RelatedObjects or [])
                          if x != e)
    compartilhado = bool(todos_outros)
    # Conjunto é ter definição DISTINTA além do Pset: o mesmo Pset
    # repetido no conjunto (exportação duplicada) não é conjunto —
    # tratar como conjunto solo devolveria True sem tirar o Pset de
    # `e`, e ele seguiria definindo ao lado do novo/após a remoção.
    conjunto = any(len({d.id() for d in _definicoes(rel)}) > 1
                   for rel in rels)
    if not compartilhado and not conjunto:
        # Elemento duplicado em RelatedObjects (mesma ocorrência
        # repetida, sem outro elemento e sem conjunto) não é
        # compartilhamento: normaliza a duplicidade e o caminho
        # normal (edit_pset/remove_pset) segue — sem normalizar, o
        # remove_pset tira uma ocorrência só, o Pset segue definindo
        # `e` e o lote revertia na pós-condição.
        for rel in rels:
            deduplicados = unicos(rel.RelatedObjects or [])
            if len(deduplicados) != len(list(rel.RelatedObjects or [])):
                rel.RelatedObjects = deduplicados
            if len(_definicoes(rel)) > 1:
                # Só o mesmo Pset repetido no conjunto: normaliza
                # para definição única, senão edit/remove_pset
                # tropeça no conjunto/tupla crua.
                rel.RelatingPropertyDefinition = pset
        return False
    # Compartilhado em alguma relação: `e` sai de todas as que definem
    # este Pset, inclusive uma solo — senão a solo manteria o Pset velho
    # definindo `e` ao lado do novo (editar) ou após a remoção. As
    # demais definições de um conjunto seguem definindo `e` e os outros,
    # cada uma na sua relação: o setter do IfcOpenShell não aceita
    # atribuir o conjunto de definições de volta (Attribute not set com
    # lista ou tupla), então o conjunto é desfeito em relações de
    # definição única, válidas em qualquer esquema.
    def nova_relacao(objetos, definicao):
        nova = ifcopenshell.api.root.create_entity(
            f, ifc_class="IfcRelDefinesByProperties")
        nova.RelatedObjects = objetos
        nova.RelatingPropertyDefinition = definicao
        return nova

    for rel in rels:
        restantes = unicos(d for d in _definicoes(rel) if d != pset)
        outros = unicos(x for x in list(rel.RelatedObjects or [])
                        if x != e)
        if outros and not restantes:
            # Definição única compartilhada: só `e` sai da relação.
            rel.RelatedObjects = outros
        elif outros:
            # Conjunto compartilhado: a relação original fica com os
            # outros e o próprio Pset (que segue valendo para eles);
            # as demais definições ganham relação própria para os
            # outros e também definem `e` em relações próprias. Sem
            # isto, sair do conjunto tiraria o Pset dos outros.
            rel.RelatedObjects = outros
            rel.RelatingPropertyDefinition = pset
            for definicao in restantes:
                nova_relacao(outros, definicao)
                nova_relacao([e], definicao)
        elif restantes:
            # Conjunto solo: a relação original fica com `e` (sem
            # duplicidade) e a primeira restante; as demais ganham
            # relação própria para `e`.
            rel.RelatedObjects = [e]
            rel.RelatingPropertyDefinition = restantes[0]
            for definicao in restantes[1:]:
                nova_relacao([e], definicao)
        else:
            # Relação solo do mesmo Pset quando outra relação é
            # compartilhada: `e` sai dela também (senão o Pset velho
            # seguiria definindo `e`), sem deixar RelatedObjects
            # vazio — a relação passa a definir os outros, como a
            # compartilhada já define.
            rel.RelatedObjects = todos_outros or [e]
    return True


def _psets_mesmo_nome(e, nome) -> list:
    """Todos os IfcPropertySet distintos com `nome` definindo `e`.

    `get_psets` colapsa por nome e devolve um id só: com dois Psets de
    mesmo nome no elemento (exportação duplicada), editar/remover só o
    devolvido manteria o outro definindo `e` com os valores velhos —
    ao lado do novo, ou após a remoção — fora do lote/pós-condição.
    Conjunto de definições é aberto: o Pset pode estar dentro dele.
    """
    vistos, psets = set(), []
    for rel in list(getattr(e, "IsDefinedBy", []) or []):
        if not rel.is_a("IfcRelDefinesByProperties"):
            continue
        for definicao in _definicoes(rel):
            if not definicao.is_a("IfcPropertySet"):
                continue
            if definicao.Name != nome or definicao.id() in vistos:
                continue
            vistos.add(definicao.id())
            psets.append(definicao)
    return psets


def _aplicar_objeto(f, e, obj):
    atual, mudou = _objeto(e), False
    if "nome" in obj and obj["nome"] != atual["nome"]:
        e.Name, mudou = obj["nome"], True
    if "psets" in obj and not igual_valor(obj["psets"], atual["psets"]):
        existentes = _psets_proprios(e, psets_only=True)
        # Pset inteiro ausente do objeto novo é remoção, não "não mexer":
        # sem isto ele sobrevivia à volta e a próxima extração divergia do
        # snapshot aplicado, com sucesso reportado.
        for nome in atual["psets"]:
            if nome not in obj["psets"] and nome in existentes:
                # Todos os Psets desse nome, não só o id que o
                # `get_psets` devolve. Compartilhado: remover é só sair
                # da relação; os outros mantêm o Pset intacto.
                for pset in _psets_mesmo_nome(e, nome) or [
                        f.by_id(existentes[nome]["id"])]:
                    if not _descompartilhar_pset(f, e, pset):
                        ifcopenshell.api.pset.remove_pset(
                            f, product=e, pset=pset)
        for nome, props in obj["psets"].items():
            velho = atual["psets"].get(nome, {})
            novo = {**{p: None for p in velho if p not in props}, **props}
            if igual_valor(novo, velho):
                continue
            velhos = _psets_mesmo_nome(e, nome) if nome in existentes else []
            if len(velhos) == 1 and not _descompartilhar_pset(f, e, velhos[0]):
                # Único e não compartilhado: edita no lugar, como antes.
                pset = velhos[0]
            else:
                # Novo, compartilhado ou duplicado de mesmo nome: sai de
                # todos os velhos (compartilhado segue valendo para os
                # outros; solo duplicado é removido) e ganha Pset
                # próprio. Cada velho é avaliado uma vez só: depois de
                # sair da relação compartilhada, reavaliar diria "solo"
                # e o remove_pset mutaria o Pset dos outros.
                restantes = velhos[1:] if len(velhos) == 1 else velhos
                for velho_pset in restantes:
                    if not _descompartilhar_pset(f, e, velho_pset):
                        ifcopenshell.api.pset.remove_pset(
                            f, product=e, pset=velho_pset)
                pset = ifcopenshell.api.pset.add_pset(f, product=e, name=nome)
            ifcopenshell.api.pset.edit_pset(f, pset=pset, properties=novo)
        mudou = True
    if "andar" in obj and _gid_ref(obj["andar"]) != _gid_ref(atual["andar"]):
        if obj["andar"] is None:
            ifcopenshell.api.spatial.unassign_container(f, products=[e])
        else:
            s = _por_gid(f, obj["andar"], "IfcSpatialElement")
            ifcopenshell.api.spatial.assign_container(f, products=[e], relating_structure=s)
        mudou = True
    if "grupos" in obj:
        novos = {g["globalid"] for g in obj["grupos"]}
        velhos = {g["globalid"] for g in atual["grupos"]}
        for g in velhos - novos:
            ifcopenshell.api.group.unassign_group(f, products=[e], group=f.by_guid(g))
        for g in novos - velhos:
            grp = _por_gid(f, {"globalid": g}, "IfcGroup")
            ifcopenshell.api.group.assign_group(f, products=[e], group=grp)
        mudou |= novos != velhos
    if "tipo" in obj and _gid_ref(obj["tipo"]) != _gid_ref(atual["tipo"]):
        if obj["tipo"] is None:
            ifcopenshell.api.type.unassign_type(f, related_objects=[e])
        else:
            t = _por_gid(f, obj["tipo"], "IfcTypeObject")
            ifcopenshell.api.type.assign_type(f, related_objects=[e], relating_type=t)
        mudou = True
    return mudou


def _campo_divergente(extraido: dict, pedido: dict) -> str | None:
    """Primeiro campo pedido que o IFC resultante não reproduz, ou None.

    Só os campos presentes no lote são conferidos (campo ausente em lote
    parcial é "não mexer", e consequência derivada fora do pedido — ex.:
    material herdado ao trocar o tipo sem declarar `materiais` — não é
    divergência). `grupos` compara como conjunto e referência sem `nome`
    (lote parcial, inclusive dentro de `grupos`) confere só o GlobalId.
    """
    for campo, valor in pedido.items():
        if campo == "globalid":
            continue
        efetivo = extraido[campo]
        if campo == "grupos":
            efetivos = sorted(efetivo, key=lambda g: g["globalid"])
            pedidos = sorted(valor, key=lambda g: g["globalid"])
            igual = len(efetivos) == len(pedidos) and all(
                e["globalid"] == q["globalid"]
                and ("nome" not in q or e["nome"] == q["nome"])
                for e, q in zip(efetivos, pedidos)
            )
        elif campo in ("andar", "tipo"):
            igual = (
                efetivo is None and valor is None
            ) or (
                efetivo is not None and valor is not None
                and efetivo["globalid"] == valor["globalid"]
                and ("nome" not in valor or efetivo["nome"] == valor["nome"])
            )
        else:
            igual = igual_valor(efetivo, valor)
        if not igual:
            return campo
    return None


def aplicar(f, objetos: list[dict]) -> dict:
    """Valida o lote inteiro e aplica tudo ou restaura o IFC ao estado anterior."""
    preparados, erros = _validar_lote(f, objetos)
    if erros:
        return {"alterados": 0, "erros": erros}
    if not preparados:
        return {"alterados": 0, "erros": []}

    try:
        f.begin_transaction()
        if f.transaction is None:
            return {"alterados": 0, "erros": [_erro(None, "transacao_indisponivel", "IfcOpenShell não iniciou uma transação")]}
        alterados = sum(_aplicar_objeto(f, elemento, obj) for _, elemento, obj in preparados)
        # Pós-condição completa: reextrai cada objeto do IFC resultante e
        # confere todos os campos pedidos. A API IFC pode coagir tipos
        # (inteiro em propriedade real), interpretar valor null como
        # remoção da propriedade ou manter associação material ao
        # desvincular o tipo; nunca confirme sucesso se o snapshot
        # solicitado divergir do IFC efetivamente resultante — a próxima
        # versão nasceria diferente do aprovado sem nenhum erro.
        for gid, elemento, obj in preparados:
            divergente = _campo_divergente(_objeto(elemento), obj)
            if divergente is not None:
                raise ValueError(
                    f"campo '{divergente}' do GlobalId {gid} divergiu do snapshot após aplicar"
                )
        f.end_transaction()
        return {"alterados": alterados, "erros": []}
    except Exception as exc:  # noqa: BLE001 - rollback deve cobrir qualquer falha da API IFC.
        try:
            if f.transaction is not None:
                f.discard_transaction()
        except Exception as rollback_exc:  # noqa: BLE001 - reporta falha mesmo se rollback lançar erro inesperado.
            return {"alterados": 0, "erros": [_erro(None, "falha_rollback", f"falha ao restaurar IFC: {rollback_exc}")]}
        return {"alterados": 0, "erros": [_erro(None, "falha_aplicacao", f"lote revertido: {exc}")]}


def aplicar_diferenca(f, antes: list[dict], depois: list[dict]) -> dict:
    """Volta ao IFC só com os objetos alterados entre dois snapshots.

    Devolve o resultado de `aplicar` acrescido de `enviados` (quantos
    objetos foram mandados), `inalterados` e `destaque` (GlobalIds por
    categoria, para o visualizador). Adicionado/removido recusa o lote
    inteiro sem mutar: criar elemento é das funções de domínio e excluir
    não é operação desta camada.
    """
    diff = diferenca(antes, depois)
    base = {"alterados": 0, "enviados": 0, "inalterados": diff["inalterados"],
            "destaque": diff["destaque"]}
    if diff["erros"]:
        return {**base, "erros": diff["erros"]}
    if diff["adicionados"] or diff["removidos"]:
        return {**base, "erros": [_erro(
            None, "criacao_exclusao_fora_da_camada",
            "adicionados/removidos não são aplicados pela camada de objetos: "
            f"adicionados={len(diff['adicionados'])}, "
            f"removidos={len(diff['removidos'])} (ids no destaque)")]}
    objetos = [a["objeto"] for a in diff["alterados"]]
    if not objetos:
        return {**base, "erros": []}
    resultado = aplicar(f, objetos)
    return {**base, "alterados": resultado["alterados"],
            "enviados": len(objetos), "erros": resultado["erros"]}
