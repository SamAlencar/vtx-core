"""Receitas IfcOpenShell 0.9 para agentes VTX (skill ifc-python, VTX-145).

Funções pequenas e determinísticas: criar modelo e parede, listar elementos,
ler/gravar Psets, validar contra IDS (ifctester) e diff por GlobalId.
IfcOpenShell e ifctester (LGPL-3.0) são usados como biblioteca, sem modificar.
"""
from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Literal, cast

import ifcopenshell
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.geometry
import ifcopenshell.api.project
import ifcopenshell.api.pset
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.unit
import ifcopenshell.util.element

ESQUEMAS_SUPORTADOS = ("IFC2X3", "IFC4", "IFC4X3", "IFC4X3_ADD2")


def _validar_nome(nome: str) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError(f"nome deve ser texto não vazio (recebido {nome!r})")
    return nome.strip()


def criar_modelo(
    schema: Literal["IFC2X3", "IFC4", "IFC4X3", "IFC4X3_ADD2"] = "IFC4",
    nome: str = "Projeto",
) -> ifcopenshell.file:
    """IFC novo com projeto, unidades padrão do IfcOpenShell (mm, m², m³), contexto Body e Site/Edifício/Pavimento.

    A API (`ifcopenshell.api.*`) recebe medidas em metro e converte para mm no arquivo.
    Esquema fora de ESQUEMAS_SUPORTADOS e nome vazio são recusados antes de criar o arquivo.
    """
    if schema not in ESQUEMAS_SUPORTADOS:
        raise ValueError(
            f"esquema IFC não suportado: {schema!r} "
            f"(válidos: {', '.join(ESQUEMAS_SUPORTADOS)})"
        )
    nome = _validar_nome(nome)
    # O stub do IfcOpenShell 0.9 ainda não declara IFC4X3_ADD2 no Literal de
    # create_file, embora o runtime aceite (coberto por teste); cast só de tipo.
    f = ifcopenshell.api.project.create_file(
        version=cast(Literal["IFC2X3", "IFC4", "IFC4X3"], schema)
    )
    projeto = ifcopenshell.api.root.create_entity(f, ifc_class="IfcProject", name=nome)
    ifcopenshell.api.unit.assign_unit(f)  # padrão: milímetro, m², m³
    modelo = ifcopenshell.api.context.add_context(f, context_type="Model")
    ifcopenshell.api.context.add_context(
        f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=modelo
    )
    pai = projeto
    for classe, n in (("IfcSite", "Terreno"), ("IfcBuilding", "Edificio"), ("IfcBuildingStorey", "Terreo")):
        filho = ifcopenshell.api.root.create_entity(f, ifc_class=classe, name=n)
        ifcopenshell.api.aggregate.assign_object(f, products=[filho], relating_object=pai)
        pai = filho
    return f


def _contexto_body(f):
    for c in f.by_type("IfcGeometricRepresentationSubContext"):
        if c.ContextIdentifier == "Body":
            return c
    raise ValueError("modelo sem contexto Body; use criar_modelo()")


def definir_pset(f, elemento, psets: dict) -> None:
    """Cria ou edita Psets: {"Pset_WallCommon": {"IsExternal": True}}."""
    existentes = ifcopenshell.util.element.get_psets(elemento)
    for nome, props in psets.items():
        if nome in existentes:
            pset = f.by_id(existentes[nome]["id"])
        else:
            pset = ifcopenshell.api.pset.add_pset(f, product=elemento, name=nome)
        ifcopenshell.api.pset.edit_pset(f, pset=pset, properties=props)


def criar_parede(f, nome: str, comprimento: float, espessura: float, altura: float,
                 psets: dict | None = None):
    """IfcWall reta no eixo X do primeiro pavimento, medidas em metro (> 0 e finitas).

    Nome vazio, dimensão não finita (NaN/infinito), modelo sem pavimento ou sem
    contexto Body são recusados antes de criar qualquer entidade.
    """
    nome = _validar_nome(nome)
    for rotulo, v in (("comprimento", comprimento), ("espessura", espessura), ("altura", altura)):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or abs(v) == float("inf") or v <= 0:
            raise ValueError(f"{rotulo} deve ser número finito > 0 (recebido {v!r})")
    pavimentos = f.by_type("IfcBuildingStorey")
    if not pavimentos:
        raise ValueError("modelo sem pavimento (IfcBuildingStorey); use criar_modelo()")
    contexto = _contexto_body(f)
    parede = ifcopenshell.api.root.create_entity(f, ifc_class="IfcWall", name=nome)
    rep = ifcopenshell.api.geometry.add_wall_representation(
        f, context=contexto, length=comprimento, height=altura, thickness=espessura
    )
    ifcopenshell.api.geometry.assign_representation(f, product=parede, representation=rep)
    ifcopenshell.api.geometry.edit_object_placement(f, product=parede)
    pavimento = pavimentos[0]
    ifcopenshell.api.spatial.assign_container(f, products=[parede], relating_structure=pavimento)
    if psets:
        definir_pset(f, parede, psets)
    return parede


def listar(f, classe: str = "IfcElement") -> list[dict]:
    """Elementos da classe (com subclasses), em qualquer esquema (IFC2X3/IFC4/IFC4X3)."""
    return [{"GlobalId": e.GlobalId, "classe": e.is_a(), "nome": e.Name} for e in f.by_type(classe)]


def ler_psets(elemento) -> dict:
    """Psets e Qtos do elemento (herdados do tipo incluídos), sem a chave interna 'id'."""
    return {n: {k: v for k, v in p.items() if k != "id"}
            for n, p in ifcopenshell.util.element.get_psets(elemento).items()}


_XSD_IDS = Path(__file__).with_name("schemas") / "ids-1.0.xsd"


@cache
def esquema_ids():
    """XMLSchema do IDS 1.0 montado só com arquivos locais (VTX-192).

    O ids.xsd importa xml.xsd e afins por URL do W3C; sem isto o xmlschema os baixa
    da rede. O XSD versionado é a cópia oficial sem alteração (ver schemas/NOTICE.md);
    as URLs são desviadas para as cópias que o próprio xmlschema instala.
    """
    import xmlschema

    locais = Path(xmlschema.__file__).with_name("schemas")
    mapa = {
        "http://www.w3.org/2001/xml.xsd": locais / "XML" / "xml.xsd",
        "http://www.w3.org/2001/XMLSchema.xsd": locais / "XSD_1.0" / "XMLSchema.xsd",
        "http://www.w3.org/2001/XMLSchema-instance": locais / "XSI" / "XMLSchema-instance.xsd",
    }
    return xmlschema.XMLSchema(str(_XSD_IDS), uri_mapper={u: c.as_uri() for u, c in mapa.items()})


def validar_ids(caminho_ifc, caminho_ids, validar_xsd: bool = False) -> dict:
    """Valida o IFC contra um arquivo IDS 1.0; devolve resumo JSON-serializável.

    Roda offline: o ifctester usa o schema local de `esquema_ids()`. Com
    `validar_xsd=True` (IDS de terceiros) o XML é conferido contra o XSD antes.
    """
    from ifctester import ids, reporter  # type: ignore[import-untyped]

    ids.schema = esquema_ids()  # ifctester lê este global em open()/from_string()
    regras = ids.open(str(caminho_ids), validate=validar_xsd)
    modelo = ifcopenshell.open(str(caminho_ifc))  # manter vivo até o report (senão "Instance #n not found")
    regras.validate(modelo)
    rel = reporter.Json(regras).report()
    especs = [{"nome": s["name"], "aprovado": s["status"],
               "falhas": [fl.get("reason") for r in s.get("requirements", []) for fl in r.get("failed_entities", [])]}
              for s in rel["specifications"]]
    return {"aprovado": bool(rel["status"]), "especificacoes": especs}


def _assinatura(e) -> tuple:
    return (e.is_a(), e.Name, repr(sorted(ler_psets(e).items())))


def diff_por_globalid(a, b, classe: str = "IfcElement") -> dict:
    """Diff semântico simples entre duas versões: identidade = GlobalId.

    'alterados' compara classe, nome e Psets (não geometria). Se o exportador
    regerar GlobalId, tudo aparece como removido + adicionado (ver VTX-151).
    """
    ea = {e.GlobalId: e for e in a.by_type(classe)}
    eb = {e.GlobalId: e for e in b.by_type(classe)}
    return {
        "adicionados": [{"GlobalId": g, "classe": eb[g].is_a(), "nome": eb[g].Name}
                        for g in sorted(eb.keys() - ea.keys())],
        "removidos": [{"GlobalId": g, "classe": ea[g].is_a(), "nome": ea[g].Name}
                      for g in sorted(ea.keys() - eb.keys())],
        "alterados": [{"GlobalId": g, "classe": eb[g].is_a(), "nome": eb[g].Name}
                      for g in sorted(ea.keys() & eb.keys())
                      if _assinatura(ea[g]) != _assinatura(eb[g])],
    }
