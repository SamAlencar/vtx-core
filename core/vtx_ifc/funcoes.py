"""Funções de domínio para tool-calling da IA (VTX-146).

A IA não escreve script: escolhe uma função do catálogo e manda parâmetros JSON.
`chamar()` valida contra o JSON Schema (jsonschema, MIT), aplica regras de domínio
e devolve sempre {"ok": True, "resultado": ...} ou {"ok": False, "erro": {...}}.
Medidas de entrada em milímetro (como no Revit e nos itens tek TM-262). A API do IfcOpenShell
recebe metro (SI) e converte para a unidade do arquivo; entidade criada crua (perfil) e leitura
de geometria usam a unidade do arquivo, por isso o fator `calculate_unit_scale`.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from copy import deepcopy
from typing import Any, TypedDict

import ifcopenshell.api.feature
import ifcopenshell.api.geometry
import ifcopenshell.api.profile
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.unit
import jsonschema
import numpy as np

from . import receitas


class _Funcao(TypedDict):
    descricao: str
    schema: dict[str, Any]
    executar: Callable[..., Any]


VERSAO_ESQUEMA = "0.2.0"  # 0.2.0: nome não vazio, teto em peitoril/posição, número finito, mensagens pt-BR
MM = 0.001
_pos = {"type": "number", "exclusiveMinimum": 0, "maximum": 100000}
_coord = {"type": "number", "minimum": -1e6, "maximum": 1e6}
_nao_neg = {"type": "number", "minimum": 0, "maximum": 100000}  # mesmo teto de _pos (100 m)
_nome = {"type": "string", "minLength": 1, "maxLength": 80, "pattern": r"\S"}  # \S: não aceita só espaços


class ErroDominio(Exception):
    def __init__(self, codigo: str, mensagem: str, campo: str | None = None):
        super().__init__(mensagem)
        self.codigo, self.mensagem, self.campo = codigo, mensagem, campo


def _parede(f, a):
    psets = {"Pset_WallCommon": {"IsExternal": a["externa"]}} if "externa" in a else None
    w = receitas.criar_parede(f, a["nome"], a["comprimento_mm"] * MM, a["espessura_mm"] * MM,
                              a["altura_mm"] * MM, psets)
    return {"GlobalId": w.GlobalId}


def _dimensoes_parede(f, w) -> tuple[float, float]:
    """Comprimento (X) e altura (Z) em metro, lidos da extrusão do Body."""
    k = ifcopenshell.util.unit.calculate_unit_scale(f)  # unidade do arquivo -> metro
    for rep in w.Representation.Representations:
        for item in rep.Items:
            if item.is_a("IfcExtrudedAreaSolid"):
                area = item.SweptArea
                pts = area.OuterCurve.Points.CoordList if area.is_a("IfcArbitraryClosedProfileDef") else None
                if pts:
                    xs = [p[0] for p in pts]
                    return (max(xs) - min(xs)) * k, item.Depth * k
    raise ErroDominio("REGRA_VIOLADA", "parede sem extrusão simples; abra o vão manualmente", "parede")


def _vao(f, a):
    try:
        w = f.by_guid(a["parede"])
    except RuntimeError:
        w = None
    if w is None or not w.is_a("IfcWall"):
        raise ErroDominio("ELEMENTO_NAO_ENCONTRADO", f"parede {a['parede']} não existe", "parede")
    comp, alt = _dimensoes_parede(f, w)
    x0, x1 = a["posicao_mm"] * MM, (a["posicao_mm"] + a["largura_mm"]) * MM
    z1 = (a["peitoril_mm"] + a["altura_mm"]) * MM
    if x1 > comp + 1e-9:
        raise ErroDominio("REGRA_VIOLADA", f"vão termina em {x1:.3f} m, parede tem {comp:.3f} m", "posicao_mm")
    if z1 > alt + 1e-9:
        raise ErroDominio("REGRA_VIOLADA", f"vão sobe até {z1:.3f} m, parede tem {alt:.3f} m", "altura_mm")
    vao = ifcopenshell.api.root.create_entity(f, ifc_class="IfcOpeningElement", name="Vão")
    r = ifcopenshell.api.geometry.add_wall_representation(
        f, context=receitas._contexto_body(f), length=a["largura_mm"] * MM, height=a["altura_mm"] * MM,
        thickness=1.0, offset=-0.5)  # atravessa a parede com folga
    ifcopenshell.api.geometry.assign_representation(f, product=vao, representation=r)
    m = ifcopenshell.util.placement.get_local_placement(w.ObjectPlacement) @ np.array(
        [[1, 0, 0, x0], [0, 1, 0, 0], [0, 0, 1, a["peitoril_mm"] * MM], [0, 0, 0, 1]], dtype=float)
    ifcopenshell.api.geometry.edit_object_placement(f, product=vao, matrix=m)
    ifcopenshell.api.feature.add_feature(f, feature=vao, element=w)
    return {"GlobalId": vao.GlobalId, "parede": w.GlobalId}


def _pilar(f, a):
    p = ifcopenshell.api.root.create_entity(f, ifc_class="IfcColumn", name=a["nome"])
    k = ifcopenshell.util.unit.calculate_unit_scale(f)  # entidade crua: unidade do arquivo
    perfil = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                             XDim=a["largura_mm"] * MM / k, YDim=a["profundidade_mm"] * MM / k)
    r = ifcopenshell.api.geometry.add_profile_representation(
        f, context=receitas._contexto_body(f), profile=perfil, depth=a["altura_mm"] * MM)
    ifcopenshell.api.geometry.assign_representation(f, product=p, representation=r)
    m = np.eye(4)
    m[0, 3], m[1, 3] = a["x_mm"] * MM, a["y_mm"] * MM
    ifcopenshell.api.geometry.edit_object_placement(f, product=p, matrix=m)
    ifcopenshell.api.spatial.assign_container(f, products=[p], relating_structure=f.by_type("IfcBuildingStorey")[0])
    return {"GlobalId": p.GlobalId}


def _obj(props: dict, obrig: list[str]) -> dict:
    return {"type": "object", "properties": props, "required": obrig, "additionalProperties": False}


FUNCOES: dict[str, _Funcao] = {
    "criar_parede": {
        "descricao": "Cria parede reta no pavimento térreo, origem (0,0), ao longo de X.",
        "schema": _obj({"nome": _nome, "comprimento_mm": _pos,
                        "espessura_mm": _pos, "altura_mm": _pos, "externa": {"type": "boolean"}},
                       ["nome", "comprimento_mm", "espessura_mm", "altura_mm"]),
        "executar": _parede,
    },
    "abrir_vao": {
        "descricao": "Abre vão (porta/janela) numa parede existente, medido do início da parede.",
        "schema": _obj({"parede": {"type": "string", "pattern": "^[0-9A-Za-z_$]{22}$"}, "largura_mm": _pos,
                        "altura_mm": _pos, "peitoril_mm": _nao_neg, "posicao_mm": _nao_neg},
                       ["parede", "largura_mm", "altura_mm", "peitoril_mm", "posicao_mm"]),
        "executar": _vao,
    },
    "lancar_pilar": {
        "descricao": "Lança pilar retangular no pavimento térreo, centrado em (x, y).",
        "schema": _obj({"nome": _nome, "largura_mm": _pos,
                        "profundidade_mm": _pos, "altura_mm": _pos, "x_mm": _coord, "y_mm": _coord},
                       ["nome", "largura_mm", "profundidade_mm", "altura_mm", "x_mm", "y_mm"]),
        "executar": _pilar,
    },
}


def ferramentas() -> list[dict]:
    """Catálogo no formato de tool-calling (name/description/input_schema) para a API da IA."""
    # Consumidores podem adaptar o payload sem alterar o schema validado no servidor.
    return [{"name": n, "description": d["descricao"], "input_schema": deepcopy(d["schema"]),
             "x-versao-esquema": VERSAO_ESQUEMA} for n, d in FUNCOES.items()]


def _erro(codigo, mensagem, campo=None):
    return {"ok": False, "erro": {"codigo": codigo, "campo": campo, "mensagem": mensagem}}


def _resumo(valor: Any) -> str:
    """Valor recebido em texto curto, para a mensagem de erro em pt-BR."""
    texto = repr(valor)
    return texto if len(texto) <= 80 else texto[:77] + "..."


def _campo_nao_finito(args: Any) -> str | None:
    """Primeiro campo com número não finito (NaN/Infinito), ou None.

    O JSON Schema não expressa "finito" e comparações com NaN são sempre
    falsas, então NaN atravessaria minimum/maximum e chegaria à geometria.
    """
    if not isinstance(args, dict):
        return None
    for campo, valor in args.items():
        pilha = [valor]
        while pilha:
            atual = pilha.pop()
            if isinstance(atual, float) and not math.isfinite(atual):
                return campo
            if isinstance(atual, dict):
                pilha.extend(atual.values())
            elif isinstance(atual, (list, tuple)):
                pilha.extend(atual)
    return None


_TIPOS_PT = {"number": "um número", "string": "um texto", "boolean": "um booleano",
             "object": "um objeto JSON", "array": "uma lista", "integer": "um número inteiro"}


def _mensagem_pt(erro: Any) -> tuple[str | None, str]:
    """Traduz o erro do jsonschema para o contrato pt-BR: campo, valor recebido e limite."""
    campo = erro.path[0] if erro.path else None
    limite, recebido = erro.validator_value, _resumo(erro.instance)
    if erro.validator == "required":
        faltantes = [c for c in limite if c not in erro.instance]
        campo = faltantes[0] if faltantes else campo
        return campo, f"campo obrigatório ausente: '{campo}'; informe o campo e repita a chamada"
    if erro.validator == "additionalProperties":
        permitidos = set(erro.schema.get("properties", {}))
        extras = sorted(set(erro.instance) - permitidos)
        campo = extras[0] if extras else campo
        return campo, (f"campo não permitido: '{campo}' (valor recebido: {_resumo(erro.instance.get(campo))}); "
                       "remova o campo e repita a chamada")
    if campo is None:
        return None, f"os argumentos devem ser um objeto JSON; valor recebido: {recebido}"
    if erro.validator == "type":
        esperado = _TIPOS_PT.get(limite, str(limite))
        return campo, f"campo '{campo}' deve ser {esperado}; valor recebido: {recebido}"
    if erro.validator == "minimum":
        return campo, f"campo '{campo}' deve ser maior ou igual a {limite}; valor recebido: {recebido}"
    if erro.validator == "exclusiveMinimum":
        return campo, f"campo '{campo}' deve ser maior que {limite}; valor recebido: {recebido}"
    if erro.validator == "maximum":
        return campo, f"campo '{campo}' deve ser menor ou igual a {limite}; valor recebido: {recebido}"
    if erro.validator == "exclusiveMaximum":
        return campo, f"campo '{campo}' deve ser menor que {limite}; valor recebido: {recebido}"
    if erro.validator == "minLength":
        return campo, f"campo '{campo}' deve ter pelo menos {limite} caractere(s); valor recebido: {recebido}"
    if erro.validator == "maxLength":
        return campo, f"campo '{campo}' deve ter no máximo {limite} caracteres; valor recebido: {recebido}"
    if erro.validator == "pattern" and campo == "nome":
        return campo, f"campo 'nome' não pode ser só espaços; valor recebido: {recebido}"
    if erro.validator == "pattern":
        return campo, f"campo '{campo}' fora do formato esperado; valor recebido: {recebido}"
    return campo, f"campo '{campo}' inválido; valor recebido: {recebido}"


def chamar(f, nome: str, args: dict) -> dict:
    """Único ponto de entrada da IA. Nunca lança exceção para o chamador."""
    if not isinstance(nome, str) or nome not in FUNCOES:
        return _erro("FUNCAO_DESCONHECIDA", "nome de função inválido ou fora do catálogo; use ferramentas()")
    nao_finito = _campo_nao_finito(args)
    if nao_finito is not None:
        return _erro("PARAMETRO_INVALIDO",
                     f"campo '{nao_finito}' deve ser um número finito; "
                     f"valor recebido: {_resumo(args[nao_finito])}", nao_finito)
    v = jsonschema.Draft202012Validator(FUNCOES[nome]["schema"])
    falhas = sorted(v.iter_errors(args), key=lambda e: list(e.path))
    if falhas:
        campo, mensagem = _mensagem_pt(falhas[0])
        return _erro("PARAMETRO_INVALIDO", mensagem, campo)
    try:
        return {"ok": True, "resultado": FUNCOES[nome]["executar"](f, args)}
    except ErroDominio as e:
        return _erro(e.codigo, e.mensagem, e.campo)
    except Exception:  # noqa: BLE001 — não expor detalhes internos ao modelo/chamador
        return _erro("ERRO_INTERNO", "falha interna ao executar a função; interrompa e encaminhe para diagnóstico")
