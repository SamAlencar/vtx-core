"""Quantitativos e memorial a partir de um IFC (VTX-159).

Somente leitura e só biblioteca padrão: lê o texto STEP (ISO 10303-21),
extrai os conjuntos ``IfcElementQuantity`` ligados aos elementos por
``IfcRelDefinesByProperties`` (ou herdados do tipo via
``IfcRelDefinesByType``), totaliza por nome de quantidade e unidade,
gera a planilha XLSX e o rascunho de memorial descritivo.

Regras fail-closed: referência quebrada, id duplicado, valor não
numérico, negativo ou não finito e quantidade duplicada no mesmo
elemento são erro nomeado, nunca descarte silencioso. Conjunto de
quantidades sem elemento e elemento sem quantidades viram aviso
explícito. Quantidade ausente nunca é inventada nem estimada a partir
da geometria: o que o modelo não declara, o relatório diz que falta.

O memorial sai como rascunho para revisão do projetista; não contém
texto de norma e não substitui a responsabilidade técnica.
"""

from __future__ import annotations

import argparse
import math
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape as _xml_escape

_TIPOS_QUANTIDADE = {
    "IFCQUANTITYLENGTH": "comprimento",
    "IFCQUANTITYAREA": "área",
    "IFCQUANTITYVOLUME": "volume",
    "IFCQUANTITYCOUNT": "contagem",
    "IFCQUANTITYWEIGHT": "massa",
    "IFCQUANTITYTIME": "tempo",
}

_PREFIXOS_SI = {
    "EXA": "E", "PETA": "P", "TERA": "T", "GIGA": "G", "MEGA": "M",
    "KILO": "k", "HECTO": "h", "DECA": "da", "DECI": "d", "CENTI": "c",
    "MILLI": "m", "MICRO": "µ", "NANO": "n", "PICO": "p",
}

_UNIDADES_SI = {
    "METRE": "m", "SQUARE_METRE": "m²", "CUBIC_METRE": "m³",
    "GRAM": "g", "SECOND": "s", "RADIAN": "rad", "STERADIAN": "sr",
    "HERTZ": "Hz", "NEWTON": "N", "PASCAL": "Pa", "JOULE": "J",
    "WATT": "W", "AMPERE": "A", "VOLT": "V", "OHM": "Ω",
    "DEGREE_CELSIUS": "°C", "LUMEN": "lm", "LUX": "lx",
}

_ENTIDADE = re.compile(r"#(\d+)\s*=\s*([A-Z0-9_]+)\s*\(")


class ErroQuantitativos(ValueError):
    """Modelo ilegível ou quantidade inválida; nada é descartado em silêncio."""


@dataclass(frozen=True)
class LinhaQuantidade:
    globalid: str
    classe: str
    elemento: str
    conjunto: str
    quantidade: str
    tipo: str
    valor: float
    unidade: str
    origem: str  # "elemento" ou "tipo"


@dataclass
class Resultado:
    linhas: list[LinhaQuantidade] = field(default_factory=list)
    sem_quantidades: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)

    @property
    def totais(self) -> list[tuple[str, str, str, float, int]]:
        """(quantidade, tipo, unidade, soma, nº de elementos), ordenado."""
        somas: dict[tuple[str, str, str], list] = {}
        for linha in self.linhas:
            chave = (linha.quantidade, linha.tipo, linha.unidade)
            atual = somas.setdefault(chave, [0.0, set()])
            atual[0] += linha.valor
            atual[1].add(linha.globalid)
        return sorted(
            (nome, tipo, unidade, soma, len(elementos))
            for (nome, tipo, unidade), (soma, elementos) in somas.items()
        )


def _dividir_args(texto: str) -> list:
    """Divide os argumentos STEP respeitando strings e parênteses."""
    args: list = []
    atual: list[str] = []
    profundidade = 0
    em_string = False
    i = 0
    while i < len(texto):
        char = texto[i]
        if em_string:
            atual.append(char)
            if char == "'":
                if i + 1 < len(texto) and texto[i + 1] == "'":
                    atual.append("'")
                    i += 1
                else:
                    em_string = False
        elif char == "'":
            em_string = True
            atual.append(char)
        elif char == "(":
            profundidade += 1
            atual.append(char)
        elif char == ")":
            profundidade -= 1
            atual.append(char)
        elif char == "," and profundidade == 0:
            args.append(_valor("".join(atual).strip()))
            atual = []
        else:
            atual.append(char)
        i += 1
    resto = "".join(atual).strip()
    if resto or args:
        args.append(_valor(resto))
    return args


def _valor(token: str):
    if token in ("$", "*"):
        return None
    if token.startswith("#"):
        return ("ref", int(token[1:]))
    if token.startswith("'") and token.endswith("'") and len(token) >= 2:
        return token[1:-1].replace("''", "'")
    if token.startswith(".") and token.endswith("."):
        return token[1:-1]
    if token.startswith("(") and token.endswith(")"):
        interno = token[1:-1].strip()
        return _dividir_args(interno) if interno else []
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        return token


def _ler_entidades(texto: str) -> dict[int, tuple[str, list]]:
    if "ISO-10303-21" not in texto:
        raise ErroQuantitativos("arquivo sem cabeçalho ISO-10303-21 (STEP/IFC)")
    entidades: dict[int, tuple[str, list]] = {}
    for id_texto, tipo, inicio in (
        (m.group(1), m.group(2), m.end()) for m in _ENTIDADE.finditer(texto)
    ):
        profundidade = 1
        em_string = False
        i = inicio
        while i < len(texto) and profundidade:
            char = texto[i]
            if em_string:
                if char == "'":
                    if i + 1 < len(texto) and texto[i + 1] == "'":
                        i += 1
                    else:
                        em_string = False
            elif char == "'":
                em_string = True
            elif char == "(":
                profundidade += 1
            elif char == ")":
                profundidade -= 1
            i += 1
        if profundidade:
            raise ErroQuantitativos(f"parênteses não fechados na entidade #{id_texto}")
        id_entidade = int(id_texto)
        if id_entidade in entidades:
            raise ErroQuantitativos(f"id de entidade duplicado: #{id_entidade}")
        entidades[id_entidade] = (tipo, _dividir_args(texto[inicio : i - 1]))
    if not entidades:
        raise ErroQuantitativos("nenhuma entidade STEP encontrada")
    return entidades


def _resolver(entidades: dict, valor, contexto: str) -> tuple[str, list]:
    if not (isinstance(valor, tuple) and valor and valor[0] == "ref"):
        raise ErroQuantitativos(f"{contexto}: esperava referência, veio {valor!r}")
    if valor[1] not in entidades:
        raise ErroQuantitativos(f"{contexto}: referência quebrada #{valor[1]}")
    return entidades[valor[1]]


def _refs(valor) -> list:
    if isinstance(valor, list):
        return [item for item in valor if isinstance(item, tuple)]
    if isinstance(valor, tuple):
        return [valor]
    return []


def _unidade(entidades: dict, valor, tipo_quantidade: str) -> str:
    if valor is None:
        return f"({tipo_quantidade}, unidade do projeto)"
    tipo, args = _resolver(entidades, valor, "unidade da quantidade")
    if tipo == "IFCSIUNIT":
        prefixo = _PREFIXOS_SI.get(args[2] or "", "") if len(args) > 2 else ""
        nome = args[3] if len(args) > 3 else None
        simbolo = _UNIDADES_SI.get(nome or "", (nome or "").lower())
        if nome == "GRAM" and prefixo == "k":
            return "kg"
        return f"{prefixo}{simbolo}" if simbolo else f"({tipo_quantidade})"
    if tipo == "IFCCONVERSIONBASEDUNIT":
        nome = args[2] if len(args) > 2 else None
        return str(nome) if nome else f"({tipo_quantidade})"
    if tipo == "IFCDERIVEDUNIT":
        nome = args[2] if len(args) > 2 else None
        return str(nome) if nome else f"({tipo_quantidade})"
    raise ErroQuantitativos(f"unidade não suportada: {tipo}")


def extrair(texto_ifc: str) -> Resultado:
    """Extrai as quantidades declaradas no modelo; nunca estima as ausentes."""
    entidades = _ler_entidades(texto_ifc)
    resultado = Resultado()

    conjuntos: dict[int, tuple[str, list]] = {}
    for id_entidade, (tipo, args) in entidades.items():
        if tipo == "IFCELEMENTQUANTITY":
            nome = args[2] if len(args) > 2 and args[2] else f"conjunto #{id_entidade}"
            quantidades = _refs(args[5]) if len(args) > 5 else []
            conjuntos[id_entidade] = (str(nome), quantidades)

    # elemento (id) -> [(conjunto_id, origem)]
    ligacoes: dict[int, list[tuple[int, str]]] = {}
    elementos_com_relacao: set[int] = set()
    for tipo, args in entidades.values():
        if tipo == "IFCRELCONTAINEDINSPATIALSTRUCTURE" and len(args) > 4:
            for ref in _refs(args[4]):
                elementos_com_relacao.add(ref[1])
        elif tipo == "IFCRELDEFINESBYPROPERTIES" and len(args) > 5:
            destino = args[5]
            _resolver(entidades, destino, "definição de propriedades/quantidades")
            for ref in _refs(args[4]):
                elementos_com_relacao.add(ref[1])
                if isinstance(destino, tuple) and destino[1] in conjuntos:
                    ligacoes.setdefault(ref[1], []).append((destino[1], "elemento"))
        elif tipo == "IFCRELDEFINESBYTYPE" and len(args) > 5:
            _tipo_obj, args_tipo = _resolver(entidades, args[5], "tipo do elemento")
            conjuntos_do_tipo = []
            for ref in _refs(args_tipo[5] if len(args_tipo) > 5 else None):
                _resolver(entidades, ref, "conjuntos do tipo do elemento")
                if ref[1] in conjuntos:
                    conjuntos_do_tipo.append(ref[1])
            for ref in _refs(args[4]):
                elementos_com_relacao.add(ref[1])
                for conjunto_id in conjuntos_do_tipo:
                    ligacoes.setdefault(ref[1], []).append((conjunto_id, "tipo"))

    conjuntos_ligados = {cid for lista in ligacoes.values() for cid, _ in lista}
    for conjunto_id, (nome, _quantidades) in sorted(conjuntos.items()):
        if conjunto_id not in conjuntos_ligados:
            resultado.avisos.append(
                f"conjunto de quantidades sem elemento ligado: {nome} (#{conjunto_id})"
            )

    vistos: set[tuple[str, str, str]] = set()
    nomes_do_elemento: set[tuple[str, str]] = set()
    for elemento_id in sorted(ligacoes):
        tipo_elemento, args_elemento = _resolver(
            entidades, ("ref", elemento_id), "elemento"
        )
        globalid = str(args_elemento[0]) if args_elemento else f"#{elemento_id}"
        nome_elemento = (
            str(args_elemento[2])
            if len(args_elemento) > 2 and args_elemento[2]
            else "(sem nome)"
        )
        for conjunto_id, origem in sorted(
            ligacoes[elemento_id], key=lambda item: item[1] != "elemento"
        ):
            nome_conjunto, quantidades = conjuntos[conjunto_id]
            if not quantidades:
                resultado.avisos.append(
                    f"conjunto vazio em {nome_elemento} ({globalid}): {nome_conjunto}"
                )
            for ref in quantidades:
                tipo_q, args_q = _resolver(entidades, ref, "quantidade")
                if tipo_q not in _TIPOS_QUANTIDADE:
                    raise ErroQuantitativos(
                        f"entidade não é quantidade física: {tipo_q} em {nome_conjunto}"
                    )
                tipo = _TIPOS_QUANTIDADE[tipo_q]
                nome_q = str(args_q[0]) if args_q and args_q[0] else "(sem nome)"
                valor = args_q[3] if len(args_q) > 3 else None
                if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                    raise ErroQuantitativos(
                        f"quantidade sem valor numérico: {nome_conjunto}.{nome_q}"
                        f" em {nome_elemento} ({globalid})"
                    )
                if not math.isfinite(valor) or valor < 0:
                    raise ErroQuantitativos(
                        f"quantidade inválida ({valor}): {nome_conjunto}.{nome_q}"
                        f" em {nome_elemento} ({globalid})"
                    )
                if origem == "tipo" and (globalid, nome_q) in nomes_do_elemento:
                    resultado.avisos.append(
                        f"quantidade do tipo ignorada por prevalecer a do "
                        f"elemento: {nome_conjunto}.{nome_q} em "
                        f"{nome_elemento} ({globalid})"
                    )
                    continue
                chave = (globalid, nome_conjunto, nome_q)
                if chave in vistos:
                    raise ErroQuantitativos(
                        f"quantidade duplicada: {nome_conjunto}.{nome_q}"
                        f" em {nome_elemento} ({globalid})"
                    )
                vistos.add(chave)
                if origem == "elemento":
                    nomes_do_elemento.add((globalid, nome_q))
                resultado.linhas.append(
                    LinhaQuantidade(
                        globalid=globalid,
                        classe=tipo_elemento,
                        elemento=nome_elemento,
                        conjunto=nome_conjunto,
                        quantidade=nome_q,
                        tipo=tipo,
                        valor=float(valor),
                        unidade=_unidade(
                            entidades, args_q[2] if len(args_q) > 2 else None, tipo
                        ),
                        origem=origem,
                    )
                )

    com_quantidades = {linha.globalid for linha in resultado.linhas}
    for elemento_id in sorted(elementos_com_relacao):
        tipo_elemento, args_elemento = _resolver(
            entidades, ("ref", elemento_id), "elemento relacionado"
        )
        globalid = str(args_elemento[0]) if args_elemento else f"#{elemento_id}"
        if globalid not in com_quantidades:
            nome = (
                str(args_elemento[2])
                if len(args_elemento) > 2 and args_elemento[2]
                else "(sem nome)"
            )
            resultado.sem_quantidades.append(f"{tipo_elemento} {nome} ({globalid})")

    resultado.linhas.sort(
        key=lambda linha: (linha.classe, linha.elemento, linha.conjunto, linha.quantidade)
    )
    return resultado


def _celula(valor, coluna: int, linha: int) -> str:
    ref = f"{chr(64 + coluna) if coluna <= 26 else 'A' + chr(64 + coluna - 26)}{linha}"
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return f'<c r="{ref}"><v>{valor!r}</v></c>'
    return f'<c r="{ref}" t="inlineStr"><is><t>{_xml_escape(str(valor))}</t></is></c>'


def _planilha(linhas: list[list]) -> str:
    corpo = "".join(
        f'<row r="{i}">{"".join(_celula(v, j, i) for j, v in enumerate(linha, 1))}</row>'
        for i, linha in enumerate(linhas, 1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"<sheetData>{corpo}</sheetData></worksheet>"
    )


def gerar_xlsx(resultado: Resultado, destino: str | Path) -> Path:
    """Planilha com uma linha por quantidade e aba de totais."""
    detalhe: list[list] = [["GlobalId", "Classe", "Elemento", "Conjunto", "Quantidade",
                "Tipo", "Valor", "Unidade", "Origem"]]
    detalhe += [
        [linha.globalid, linha.classe, linha.elemento, linha.conjunto,
         linha.quantidade, linha.tipo, linha.valor, linha.unidade, linha.origem]
        for linha in resultado.linhas
    ]
    totais: list[list] = [["Quantidade", "Tipo", "Unidade", "Total", "Elementos"]]
    totais += [list(total) for total in resultado.totais]

    arquivos = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-'
            'package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.'
            'openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Id="rId1" Type="http://schemas.'
            'openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>'
        ),
        "xl/workbook.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Quantitativos" sheetId="1" r:id="rId1"/>'
            '<sheet name="Totais" sheetId="2" r:id="rId2"/></sheets></workbook>'
        ),
        "xl/_rels/workbook.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Id="rId1" Type="http://schemas.'
            'openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://'
            'schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet2.xml"/></Relationships>'
        ),
        "xl/worksheets/sheet1.xml": _planilha(detalhe),
        "xl/worksheets/sheet2.xml": _planilha(totais),
    }
    destino = Path(destino)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, conteudo in arquivos.items():
            pacote.writestr(nome, conteudo)
    return destino


def _numero(valor: float) -> str:
    return f"{valor:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_memorial(resultado: Resultado, titulo: str = "Memorial descritivo") -> str:
    """Rascunho de memorial a partir das quantidades declaradas no modelo."""
    linhas = [
        f"# {titulo} (rascunho)",
        "",
        "> Rascunho gerado das quantidades declaradas no modelo IFC"
        " (`IfcElementQuantity`). Exige revisão do projetista antes de"
        " qualquer uso: conferir unidades, conjuntos ausentes e elementos"
        " sem quantidades. Não contém texto de norma nem substitui a"
        " responsabilidade técnica.",
        "",
        "## Totais por quantidade",
        "",
        "| Quantidade | Tipo | Unidade | Total | Elementos |",
        "|---|---|---|---:|---:|",
    ]
    linhas += [
        f"| {nome} | {tipo} | {unidade} | {_numero(soma)} | {elementos} |"
        for nome, tipo, unidade, soma, elementos in resultado.totais
    ] or ["| (nenhuma quantidade declarada) | | | | |"]
    linhas += ["", "## Quantidades por elemento", ""]
    atual = None
    for linha in resultado.linhas:
        chave = (linha.globalid, linha.elemento, linha.classe)
        if chave != atual:
            atual = chave
            linhas += [f"### {linha.elemento} ({linha.classe}, `{linha.globalid}`)", ""]
        linhas.append(
            f"- {linha.conjunto} · {linha.quantidade}:"
            f" {_numero(linha.valor)} {linha.unidade} (origem: {linha.origem})"
        )
    if resultado.sem_quantidades:
        linhas += ["", "## Elementos sem quantidades declaradas", ""]
        linhas += [f"- {item}" for item in resultado.sem_quantidades]
        linhas += [
            "",
            "Quantidade ausente não foi estimada: completar no modelo ou"
            " justificar no memorial revisado.",
        ]
    if resultado.avisos:
        linhas += ["", "## Avisos da extração", ""]
        linhas += [f"- {aviso}" for aviso in resultado.avisos]
    linhas += [
        "",
        "## Revisão do projetista",
        "",
        "- [ ] Unidades conferidas contra o modelo e o projeto.",
        "- [ ] Elementos sem quantidades tratados ou justificados.",
        "- [ ] Totais conferidos por amostragem contra o modelo.",
        "- [ ] Descrições, materiais e acabamentos completados pelo projetista.",
        "",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extrai quantitativos IFC para XLSX e rascunho de memorial."
    )
    parser.add_argument("modelo", help="arquivo .ifc (STEP, somente leitura)")
    parser.add_argument("--xlsx", help="planilha de quantitativos a gerar")
    parser.add_argument("--memorial", help="rascunho de memorial (.md) a gerar")
    args = parser.parse_args(argv)
    resultado = extrair(Path(args.modelo).read_text(encoding="utf-8", errors="strict"))
    if args.xlsx:
        gerar_xlsx(resultado, args.xlsx)
    if args.memorial:
        Path(args.memorial).write_text(gerar_memorial(resultado), encoding="utf-8")
    print(
        f"{len(resultado.linhas)} quantidades, {len(resultado.totais)} totais,"
        f" {len(resultado.sem_quantidades)} elementos sem quantidades,"
        f" {len(resultado.avisos)} avisos"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
