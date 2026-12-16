"""Harness local de evals de modelagem IFC (VTX-163).

Avalia o IFC resultante de um pedido de referência contra a especificação
IDS do caso e compara execuções entre trocas de modelo/prompt (regressão).

Subconjunto IDS declarado (fail-closed): faceta de aplicabilidade
``entity`` e faceta de requisito ``property`` (conjunto + nome, tipo
opcional). Qualquer outra faceta de requisito é recusada com erro
explícito em vez de aprovada silenciosamente; conformidade IDS completa
é papel do motor real (ifctester, VTX-145), não deste harness.

Somente biblioteca padrão, sem rede, sem credencial e sem dado pessoal:
os casos são sintéticos e o relatório guarda apenas ids de caso,
vereditos e os rótulos de modelo/versão de prompt informados por quem roda.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

LIMITE_IFC_BYTES = 20_000_000
LIMITE_IDS_BYTES = 1_000_000
ESQUEMAS_ACEITOS = ("IFC4", "IFC4X3_ADD2")


@dataclass(frozen=True)
class CasoEval:
    """Pedido de referência com o resultado IFC esperado."""

    id: str
    pedido: str
    entidade: str
    quantidade_minima: int
    propriedades: tuple[tuple[str, str, str], ...]  # (pset, nome, tipo IDS)


CASOS: tuple[CasoEval, ...] = (
    CasoEval(
        "parede-externa",
        "Crie uma parede externa de alvenaria com 5 m de comprimento.",
        "IFCWALL",
        1,
        (("Pset_WallCommon", "IsExternal", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "parede-estrutural",
        "Crie uma parede estrutural interna e marque se ela é portante.",
        "IFCWALL",
        1,
        (("Pset_WallCommon", "LoadBearing", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "porta-corta-fogo",
        "Insira uma porta corta-fogo e informe a classificação de fogo.",
        "IFCDOOR",
        1,
        (("Pset_DoorCommon", "FireRating", "IFCLABEL"),),
    ),
    CasoEval(
        "janela-externa",
        "Insira uma janela na fachada e marque que ela é externa.",
        "IFCWINDOW",
        1,
        (("Pset_WindowCommon", "IsExternal", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "laje-portante",
        "Crie a laje do pavimento e marque se ela é portante.",
        "IFCSLAB",
        1,
        (("Pset_SlabCommon", "LoadBearing", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "pilar-portante",
        "Lance um pilar de concreto e marque se ele é portante.",
        "IFCCOLUMN",
        1,
        (("Pset_ColumnCommon", "LoadBearing", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "viga-portante",
        "Lance uma viga de concreto e marque se ela é portante.",
        "IFCBEAM",
        1,
        (("Pset_BeamCommon", "LoadBearing", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "cobertura-externa",
        "Modele a cobertura e marque que ela é externa.",
        "IFCROOF",
        1,
        (("Pset_RoofCommon", "IsExternal", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "escada-interna",
        "Modele a escada interna ligando os dois pavimentos.",
        "IFCSTAIR",
        1,
        (("Pset_StairCommon", "IsExternal", "IFCBOOLEAN"),),
    ),
    CasoEval(
        "ambiente-nomeado",
        "Crie o ambiente da sala e informe se ele é externo.",
        "IFCSPACE",
        1,
        (("Pset_SpaceCommon", "IsExternal", "IFCBOOLEAN"),),
    ),
)


def gerar_ids(caso: CasoEval) -> str:
    """Gera a especificação IDS 1.0 do caso (entidade + propriedades)."""
    requisitos = "\n".join(
        f'        <property dataType="{tipo}">'
        f"<propertySet><simpleValue>{pset}</simpleValue></propertySet>"
        f"<baseName><simpleValue>{nome}</simpleValue></baseName>"
        f"</property>"
        for pset, nome, tipo in caso.propriedades
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<ids xmlns="http://standards.buildingsmart.org/IDS">\n'
        f"  <info><title>VTX-163 eval {caso.id}</title>"
        "<version>1.0</version></info>\n"
        "  <specifications>\n"
        f'    <specification name="{caso.id}" '
        f'ifcVersion="{" ".join(ESQUEMAS_ACEITOS)}">\n'
        '      <applicability minOccurs="1" maxOccurs="unbounded">\n'
        "        <entity><name>"
        f"<simpleValue>{caso.entidade}</simpleValue>"
        "</name></entity>\n"
        "      </applicability>\n"
        "      <requirements>\n"
        f"{requisitos}\n"
        "      </requirements>\n"
        "    </specification>\n"
        "  </specifications>\n"
        "</ids>\n"
    )


# --- Leitura mínima de IFC STEP (somente o que o subconjunto IDS exige) ---

_ENTIDADE_RE = re.compile(r"#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*?)\)\s*;", re.DOTALL)
_ESQUEMA_RE = re.compile(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", re.IGNORECASE)


def _dividir_argumentos(texto: str) -> list[str]:
    """Divide argumentos STEP respeitando aspas simples e parênteses."""
    partes: list[str] = []
    atual: list[str] = []
    profundidade = 0
    em_aspas = False
    i = 0
    while i < len(texto):
        caractere = texto[i]
        if em_aspas:
            atual.append(caractere)
            if caractere == "'":
                if i + 1 < len(texto) and texto[i + 1] == "'":
                    atual.append(texto[i + 1])
                    i += 1
                else:
                    em_aspas = False
        elif caractere == "'":
            em_aspas = True
            atual.append(caractere)
        elif caractere == "(":
            profundidade += 1
            atual.append(caractere)
        elif caractere == ")":
            profundidade -= 1
            atual.append(caractere)
        elif caractere == "," and profundidade == 0:
            partes.append("".join(atual).strip())
            atual = []
        else:
            atual.append(caractere)
        i += 1
    if atual or texto.strip():
        partes.append("".join(atual).strip())
    return partes


def _texto_argumento(argumento: str) -> str | None:
    argumento = argumento.strip()
    if len(argumento) >= 2 and argumento.startswith("'") and argumento.endswith("'"):
        return argumento[1:-1].replace("''", "'")
    return None


def _refs(argumentos: list[str], indice: int) -> list[int]:
    if indice >= len(argumentos):
        return []
    return [int(ref) for ref in re.findall(r"#(\d+)", argumentos[indice])]


class ModeloIFC:
    """Índice somente-leitura das entidades de um IFC STEP sintético."""

    def __init__(self, texto: str) -> None:
        if len(texto.encode("utf-8")) > LIMITE_IFC_BYTES:
            raise ValueError("IFC acima do limite de tamanho do harness")
        esquema = _ESQUEMA_RE.search(texto)
        self.esquema = esquema.group(1).upper() if esquema else None
        self.tipos: dict[int, str] = {}
        self.argumentos: dict[int, list[str]] = {}
        for ref, tipo, argumentos in _ENTIDADE_RE.findall(texto):
            numero = int(ref)
            self.tipos[numero] = tipo.upper()
            self.argumentos[numero] = _dividir_argumentos(argumentos)
        if not self.tipos:
            raise ValueError("nenhuma entidade STEP encontrada no IFC")

    def refs_do_tipo(self, tipo: str) -> list[int]:
        return sorted(ref for ref, t in self.tipos.items() if t == tipo.upper())

    def propriedades_da_entidade(self, ref: int) -> dict[tuple[str, str], str | None]:
        """Mapa (pset, nome) -> tipo do valor, via IfcRelDefinesByProperties."""
        resultado: dict[tuple[str, str], str | None] = {}
        for rel_ref in self.refs_do_tipo("IFCRELDEFINESBYPROPERTIES"):
            args = self.argumentos[rel_ref]
            objetos = _refs(args, 4)
            definicoes = _refs(args, 5)
            if ref not in objetos:
                continue
            for pset_ref in definicoes:
                if self.tipos.get(pset_ref) != "IFCPROPERTYSET":
                    continue
                pset_args = self.argumentos[pset_ref]
                nome_pset = _texto_argumento(pset_args[2]) if len(pset_args) > 2 else None
                if not nome_pset:
                    continue
                for prop_ref in _refs(pset_args, 4):
                    if self.tipos.get(prop_ref) != "IFCPROPERTYSINGLEVALUE":
                        continue
                    prop_args = self.argumentos[prop_ref]
                    nome = _texto_argumento(prop_args[0]) if prop_args else None
                    if not nome:
                        continue
                    valor = prop_args[2].strip() if len(prop_args) > 2 else ""
                    tipo_valor = None
                    casamento = re.match(r"([A-Z0-9_]+)\s*\(", valor.upper())
                    if casamento:
                        tipo_valor = casamento.group(1)
                    resultado[(nome_pset, nome)] = tipo_valor
        return resultado


def _nome_local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _filho(elemento: ET.Element, nome: str) -> ET.Element | None:
    for filho in elemento:
        if _nome_local(filho.tag) == nome:
            return filho
    return None


def _valor_simples(elemento: ET.Element | None) -> str | None:
    if elemento is None:
        return None
    for filho in elemento:
        if _nome_local(filho.tag) == "simpleValue" and filho.text:
            return filho.text.strip()
    return None


def validar_ids(modelo: ModeloIFC, ids_xml: str) -> list[str]:
    """Valida o subconjunto IDS declarado; lista vazia = aprovado.

    Fail-closed: XML malformado, DOCTYPE/ENTITY (XXE), faceta de
    requisito fora do subconjunto ou especificação sem aplicabilidade
    geram erro nomeado, nunca aprovação silenciosa.
    """
    if len(ids_xml.encode("utf-8")) > LIMITE_IDS_BYTES:
        return ["IDS acima do limite de tamanho do harness"]
    if "<!DOCTYPE" in ids_xml or "<!ENTITY" in ids_xml:
        return ["IDS com DOCTYPE/ENTITY recusado (proteção contra XXE)"]
    try:
        raiz = ET.fromstring(ids_xml)
    except ET.ParseError as erro:
        return [f"IDS malformado: {erro}"]

    erros: list[str] = []
    especificacoes = [
        elemento
        for elemento in raiz.iter()
        if _nome_local(elemento.tag) == "specification"
    ]
    if not especificacoes:
        return ["IDS sem nenhuma especificação"]

    for especificacao in especificacoes:
        nome_spec = especificacao.get("name", "(sem nome)")
        aplicabilidade = _filho(especificacao, "applicability")
        entidade_el = (
            _filho(aplicabilidade, "entity") if aplicabilidade is not None else None
        )
        entidade = _valor_simples(
            _filho(entidade_el, "name") if entidade_el is not None else None
        )
        if aplicabilidade is not None:
            for faceta in aplicabilidade:
                if _nome_local(faceta.tag) != "entity":
                    erros.append(
                        f"{nome_spec}: faceta de aplicabilidade "
                        f"'{_nome_local(faceta.tag)}' fora do subconjunto IDS "
                        "do harness (usar motor IDS completo)"
                    )
        if not entidade:
            erros.append(f"{nome_spec}: aplicabilidade sem entidade (fora do subconjunto)")
            continue
        refs = modelo.refs_do_tipo(entidade)
        min_ocorre = (aplicabilidade.get("minOccurs") or "0") if aplicabilidade is not None else "0"
        if not refs and min_ocorre != "0":
            erros.append(f"{nome_spec}: nenhuma entidade {entidade} no IFC")
            continue
        requisitos = _filho(especificacao, "requirements")
        if requisitos is None:
            continue
        for faceta in requisitos:
            nome_faceta = _nome_local(faceta.tag)
            if nome_faceta != "property":
                erros.append(
                    f"{nome_spec}: faceta de requisito '{nome_faceta}' fora do "
                    "subconjunto IDS do harness (usar motor IDS completo)"
                )
                continue
            pset = _valor_simples(_filho(faceta, "propertySet"))
            base = _valor_simples(_filho(faceta, "baseName"))
            tipo_esperado = faceta.get("dataType")
            if not pset or not base:
                erros.append(f"{nome_spec}: propriedade sem conjunto ou nome no IDS")
                continue
            for ref in refs:
                propriedades = modelo.propriedades_da_entidade(ref)
                if (pset, base) not in propriedades:
                    erros.append(
                        f"{nome_spec}: {entidade} #{ref} sem {pset}.{base}"
                    )
                elif tipo_esperado and propriedades[(pset, base)] != tipo_esperado.upper():
                    erros.append(
                        f"{nome_spec}: {pset}.{base} com tipo "
                        f"{propriedades[(pset, base)] or '(ausente/sem tipo)'}, "
                        f"esperado {tipo_esperado}"
                    )
    return erros


def avaliar_caso(caso: CasoEval, ifc_texto: str) -> dict:
    """Avalia um caso: esquema aceito, quantidade mínima e IDS do caso."""
    erros: list[str] = []
    try:
        modelo = ModeloIFC(ifc_texto)
    except ValueError as erro:
        return {"id": caso.id, "aprovado": False, "erros": [str(erro)]}
    if modelo.esquema not in ESQUEMAS_ACEITOS:
        erros.append(
            f"esquema {modelo.esquema or '(ausente)'} fora dos aceitos "
            f"{', '.join(ESQUEMAS_ACEITOS)}"
        )
    quantidade = len(modelo.refs_do_tipo(caso.entidade))
    if quantidade < caso.quantidade_minima:
        erros.append(
            f"{caso.entidade}: {quantidade} entidade(s), "
            f"mínimo {caso.quantidade_minima}"
        )
    erros.extend(validar_ids(modelo, gerar_ids(caso)))
    return {"id": caso.id, "aprovado": not erros, "erros": erros}


def executar_suite(
    resultados: dict[str, str], *, modelo: str, prompt_versao: str
) -> dict:
    """Roda os 10 casos; caso ausente reprova e caso desconhecido é erro."""
    conhecidos = {caso.id for caso in CASOS}
    desconhecidos = sorted(set(resultados) - conhecidos)
    avaliacoes = []
    for caso in CASOS:
        if caso.id not in resultados:
            avaliacoes.append(
                {"id": caso.id, "aprovado": False, "erros": ["resultado ausente"]}
            )
        else:
            avaliacoes.append(avaliar_caso(caso, resultados[caso.id]))
    aprovados = sum(1 for item in avaliacoes if item["aprovado"])
    return {
        "modelo": modelo,
        "prompt_versao": prompt_versao,
        "total": len(CASOS),
        "aprovados": aprovados,
        "desconhecidos": desconhecidos,
        "casos": avaliacoes,
    }


def comparar_regressao(anterior: dict, atual: dict) -> dict:
    """Compara duas execuções; regressão = caso aprovado que passou a falhar."""
    antes = {item["id"]: item["aprovado"] for item in anterior.get("casos", [])}
    depois = {item["id"]: item["aprovado"] for item in atual.get("casos", [])}
    if set(antes) != set(depois) or not antes:
        return {
            "comparavel": False,
            "motivo": "conjuntos de casos diferentes ou vazios",
            "regressoes": [],
            "melhorias": [],
        }
    return {
        "comparavel": True,
        "motivo": None,
        "regressoes": sorted(
            caso for caso in antes if antes[caso] and not depois[caso]
        ),
        "melhorias": sorted(
            caso for caso in antes if not antes[caso] and depois[caso]
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evals de modelagem IFC (VTX-163)")
    parser.add_argument(
        "--resultados",
        required=True,
        help="JSON {caso_id: caminho_do_ifc} com os IFCs resultantes",
    )
    parser.add_argument("--modelo", required=True, help="rótulo do modelo avaliado")
    parser.add_argument(
        "--prompt-versao", required=True, help="versão do prompt avaliado"
    )
    parser.add_argument(
        "--baseline", help="relatório JSON anterior para comparar regressão"
    )
    args = parser.parse_args(argv)

    try:
        manifesto = json.loads(Path(args.resultados).read_text(encoding="utf-8"))
        if not isinstance(manifesto, dict) or not all(
            isinstance(caso, str) and isinstance(caminho, str)
            for caso, caminho in manifesto.items()
        ):
            print(
                "manifesto de resultados deve ser um objeto JSON "
                "{caso_id: caminho_do_ifc}",
                file=sys.stderr,
            )
            return 2
        resultados = {
            caso: Path(caminho).read_text(encoding="utf-8")
            for caso, caminho in manifesto.items()
        }
        anterior = None
        if args.baseline:
            anterior = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
            if not isinstance(anterior, dict):
                print("baseline deve ser um objeto JSON de relatório", file=sys.stderr)
                return 2
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as erro:
        print(f"entrada inválida: {erro}", file=sys.stderr)
        return 2
    relatorio = executar_suite(
        resultados, modelo=args.modelo, prompt_versao=args.prompt_versao
    )
    if anterior is not None:
        relatorio["regressao"] = comparar_regressao(anterior, relatorio)
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    regressao = relatorio.get("regressao", {})
    if (
        relatorio["aprovados"] != relatorio["total"]
        or relatorio["desconhecidos"]
        or regressao.get("regressoes")
        or (anterior is not None and not regressao.get("comparavel"))
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
