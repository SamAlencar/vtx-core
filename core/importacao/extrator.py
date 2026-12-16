"""Extração somente-leitura de arquivos importados (VTX-153).

Somente biblioteca padrão, sem dependência nova e sem executar conteúdo do
arquivo: DWG entra como anexo (nunca é interpretado nem convertido aqui),
DXF em texto é lido por pares de códigos de grupo, PDF tem o texto dos
fluxos extraído sem OCR, e DOCX/XLSX são lidos como ZIP + XML com limites
fail-closed contra zip-bomb, XXE, macro e caminho fora do pacote.

Arquivo real de cliente, conversão de DWG e OCR ficam fora deste módulo:
conversão só em processo separado e isolado (VTX-147), com ferramenta de
licença registrada na matriz de `knowledge/engenharia/importacao-arquivos.md`.
"""

from __future__ import annotations

import hashlib
import io
import re
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree

MAX_BYTES_ENTRADA = 25 * 1024 * 1024
MAX_ENTRADAS_ZIP = 2000
MAX_BYTES_DESCOMPRIMIDOS = 100 * 1024 * 1024
MAX_BYTES_PARTE_XML = 10 * 1024 * 1024
MAX_RAZAO_COMPRESSAO = 200
MAX_CARACTERES_TEXTO = 1_000_000

_MAGIAS_DWG = {
    b"AC1009": "R11/R12",
    b"AC1012": "R13",
    b"AC1014": "R14",
    b"AC1015": "2000",
    b"AC1018": "2004",
    b"AC1021": "2007",
    b"AC1024": "2010",
    b"AC1027": "2013",
    b"AC1032": "2018",
}


class ErroImportacao(ValueError):
    """Recusa fail-closed de importação, com código estável para o chamador."""

    def __init__(self, codigo: str, mensagem: str) -> None:
        super().__init__(mensagem)
        self.codigo = codigo


@dataclass(frozen=True)
class ResultadoImportacao:
    formato: str
    texto: str
    metadados: dict = field(default_factory=dict)
    avisos: tuple = ()


def _limitar_texto(texto: str, avisos: list) -> str:
    if len(texto) > MAX_CARACTERES_TEXTO:
        avisos.append("texto truncado no limite de caracteres")
        return texto[:MAX_CARACTERES_TEXTO]
    return texto


def _texto_limpo(texto: str) -> str:
    return "".join(c for c in texto if c in "\n\t" or ord(c) >= 0x20)


def extrair_arquivo(caminho: str | Path) -> ResultadoImportacao:
    caminho = Path(caminho)
    with caminho.open("rb") as arquivo:
        dados = arquivo.read(MAX_BYTES_ENTRADA + 1)
    return extrair_bytes(dados, caminho.name)


def extrair_bytes(dados: bytes, nome: str) -> ResultadoImportacao:
    if not dados:
        raise ErroImportacao("arquivo_vazio", "arquivo vazio não é importável")
    if len(dados) > MAX_BYTES_ENTRADA:
        raise ErroImportacao(
            "arquivo_muito_grande",
            f"arquivo acima do limite de {MAX_BYTES_ENTRADA} bytes",
        )
    extensao = Path(nome).suffix.lower().lstrip(".")
    base = {
        "nome": Path(nome).name,
        "tamanho_bytes": len(dados),
        "sha256": hashlib.sha256(dados).hexdigest(),
    }
    if dados[:6] in _MAGIAS_DWG:
        _conferir_extensao(extensao, {"dwg"})
        return _dwg(dados, base)
    if dados.startswith(b"%PDF-"):
        _conferir_extensao(extensao, {"pdf"})
        return _pdf(dados, base)
    if dados.startswith(b"AutoCAD Binary DXF"):
        raise ErroImportacao(
            "dxf_binario",
            "DXF binário não é interpretado; converter em processo separado",
        )
    if zipfile.is_zipfile(io.BytesIO(dados)):
        return _ooxml(dados, base, extensao)
    if extensao == "dxf" or _parece_dxf(dados):
        _conferir_extensao(extensao, {"dxf", ""})
        return _dxf(dados, base)
    raise ErroImportacao(
        "formato_nao_suportado",
        "formato não reconhecido por conteúdo (DWG, DXF, PDF, DOCX ou XLSX)",
    )


def _conferir_extensao(extensao: str, esperadas: set) -> None:
    if extensao and extensao not in esperadas:
        raise ErroImportacao(
            "extensao_divergente",
            f"extensão .{extensao} diverge do conteúdo detectado",
        )


def _dwg(dados: bytes, base: dict) -> ResultadoImportacao:
    magia = dados[:6]
    return ResultadoImportacao(
        formato="dwg",
        texto="",
        metadados={
            **base,
            "versao_dwg": _MAGIAS_DWG[magia],
            "acao": "anexo_somente_leitura",
        },
        avisos=(
            "DWG não é interpretado nem convertido neste caminho; "
            "prévia 2D só com ferramenta aberta em processo separado",
        ),
    )


def _parece_dxf(dados: bytes) -> bool:
    amostra = dados[:4096]
    return b"SECTION" in amostra and b"ENTITIES" in dados[:65536]


def _dxf(dados: bytes, base: dict) -> ResultadoImportacao:
    try:
        linhas = dados.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        linhas = dados.decode("latin-1").splitlines()
    pares = []
    for i in range(0, len(linhas) - 1, 2):
        codigo = linhas[i].strip()
        if not codigo.lstrip("-").isdigit():
            raise ErroImportacao(
                "dxf_invalido", "DXF sem pares de códigos de grupo válidos"
            )
        pares.append((int(codigo), linhas[i + 1].strip()))
    entidades: dict = {}
    camadas: set = set()
    textos: list = []
    versao = None
    entidade_atual = None
    for indice, (codigo, valor) in enumerate(pares):
        if codigo == 0:
            entidade_atual = valor
            if valor not in {"SECTION", "ENDSEC", "EOF", "TABLE", "ENDTAB"}:
                entidades[valor] = entidades.get(valor, 0) + 1
        elif codigo == 1 and indice and pares[indice - 1] == (9, "$ACADVER"):
            versao = valor
        elif codigo == 8:
            camadas.add(valor)
        elif entidade_atual in {"TEXT", "MTEXT"} and codigo in {1, 3}:
            textos.append(re.sub(r"\\[A-Za-z][^;]*;", "", valor))
    avisos: list = []
    texto = _limitar_texto(_texto_limpo("\n".join(textos)), avisos)
    return ResultadoImportacao(
        formato="dxf",
        texto=texto,
        metadados={
            **base,
            "versao_dxf": versao,
            "entidades": dict(sorted(entidades.items())),
            "camadas": sorted(camadas),
            "acao": "somente_leitura",
        },
        avisos=tuple(avisos),
    )


def _pdf(dados: bytes, base: dict) -> ResultadoImportacao:
    if b"/Encrypt" in dados:
        raise ErroImportacao(
            "pdf_protegido", "PDF protegido por senha não é importado"
        )
    textos: list = []
    total_descomprimido = 0
    for bruto in re.findall(rb"stream\r?\n(.*?)endstream", dados, re.DOTALL):
        conteudo = bruto.rstrip(b"\r\n")
        try:
            # Teto fail-closed: fluxo comprimido não pode virar bomba de
            # memória; descomprime no máximo o limite total + 1 byte.
            restante = MAX_BYTES_DESCOMPRIMIDOS - total_descomprimido
            conteudo = zlib.decompressobj().decompress(conteudo, restante + 1)
        except zlib.error:
            pass  # fluxo sem compressão: segue como está
        total_descomprimido += len(conteudo)
        if total_descomprimido > MAX_BYTES_DESCOMPRIMIDOS:
            raise ErroImportacao(
                "pdf_fluxo_muito_grande",
                "fluxos do PDF descomprimidos acima do limite",
            )
        if b"Tj" not in conteudo and b"TJ" not in conteudo:
            continue
        for literal in re.findall(rb"\((?:\\.|[^\\()])*\)\s*Tj", conteudo):
            textos.append(_pdf_literal(literal))
        for arranjo in re.findall(rb"\[(.*?)\]\s*TJ", conteudo, re.DOTALL):
            partes = [
                _pdf_literal(p)
                for p in re.findall(rb"\((?:\\.|[^\\()])*\)", arranjo)
            ]
            textos.append("".join(partes))
    avisos: list = []
    if not textos:
        avisos.append("nenhum texto extraível; OCR fica fora deste caminho")
    texto = _limitar_texto(_texto_limpo("\n".join(textos)), avisos)
    versao = dados[5:8].decode("ascii", "replace")
    return ResultadoImportacao(
        formato="pdf",
        texto=texto,
        metadados={**base, "versao_pdf": versao, "acao": "somente_leitura"},
        avisos=tuple(avisos),
    )


def _pdf_literal(bruto: bytes) -> str:
    interno = bruto[1:-1] if bruto.startswith(b"(") else bruto
    interno = re.sub(rb"\\([0-7]{1,3})", lambda m: bytes([int(m.group(1), 8)]), interno)
    interno = (
        interno.replace(b"\\n", b"\n")
        .replace(b"\\r", b"")
        .replace(b"\\(", b"(")
        .replace(b"\\)", b")")
        .replace(b"\\\\", b"\\")
    )
    return interno.decode("latin-1")


def _abrir_zip_seguro(dados: bytes) -> zipfile.ZipFile:
    pacote = zipfile.ZipFile(io.BytesIO(dados))
    infos = pacote.infolist()
    if len(infos) > MAX_ENTRADAS_ZIP:
        raise ErroImportacao("zip_muitas_entradas", "pacote com entradas demais")
    total = 0
    nomes = set()
    for info in infos:
        nome = info.filename
        if nome.startswith(("/", "\\")) or ".." in Path(nome).parts:
            raise ErroImportacao(
                "zip_caminho_fora_do_pacote", f"entrada fora do pacote: {nome}"
            )
        if nome in nomes:
            raise ErroImportacao("zip_entrada_duplicada", f"entrada duplicada: {nome}")
        nomes.add(nome)
        if info.flag_bits & 0x1:
            raise ErroImportacao("zip_protegido", "pacote protegido por senha")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ErroImportacao("zip_link_simbolico", f"link simbólico: {nome}")
        total += info.file_size
        if total > MAX_BYTES_DESCOMPRIMIDOS:
            raise ErroImportacao(
                "zip_muito_grande", "conteúdo descomprimido acima do limite"
            )
        if info.compress_size and info.file_size / info.compress_size > (
            MAX_RAZAO_COMPRESSAO
        ):
            raise ErroImportacao(
                "zip_razao_de_compressao", f"razão de compressão suspeita: {nome}"
            )
    if any("vbaProject" in n or (n.endswith(".bin") and "macros" in n) for n in nomes):
        raise ErroImportacao(
            "macro_nao_aceita", "macro não é executada nem aceita neste caminho"
        )
    return pacote


def _xml_seguro(pacote: zipfile.ZipFile, nome: str) -> ElementTree.Element:
    info = pacote.getinfo(nome)
    if info.file_size > MAX_BYTES_PARTE_XML:
        raise ErroImportacao("xml_muito_grande", f"parte XML acima do limite: {nome}")
    bruto = pacote.read(nome)
    # DTD/entidade em qualquer codificação comum (UTF-8/16/32): a checagem
    # só em ASCII deixaria XML UTF-16 passar com entidade interna (XXE).
    marcadores = [
        marcador.encode(codificacao)
        for marcador in ("<!DOCTYPE", "<!ENTITY")
        for codificacao in ("utf-8", "utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")
    ]
    if any(marcador in bruto for marcador in marcadores):
        raise ErroImportacao("xml_com_dtd", "XML com DTD/entidade é recusado (XXE)")
    try:
        return ElementTree.fromstring(bruto)
    except ElementTree.ParseError as erro:
        raise ErroImportacao("xml_invalido", f"XML inválido em {nome}") from erro


def _ooxml(dados: bytes, base: dict, extensao: str) -> ResultadoImportacao:
    pacote = _abrir_zip_seguro(dados)
    nomes = set(pacote.namelist())
    if "word/document.xml" in nomes:
        _conferir_extensao(extensao, {"docx"})
        return _docx(pacote, base)
    if "xl/workbook.xml" in nomes:
        _conferir_extensao(extensao, {"xlsx"})
        return _xlsx(pacote, base, nomes)
    raise ErroImportacao(
        "zip_sem_documento", "ZIP sem documento DOCX ou planilha XLSX reconhecível"
    )


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _docx(pacote: zipfile.ZipFile, base: dict) -> ResultadoImportacao:
    raiz = _xml_seguro(pacote, "word/document.xml")
    paragrafos = []
    for paragrafo in raiz.iter():
        if _local(paragrafo.tag) != "p":
            continue
        partes = []
        for no in paragrafo.iter():
            nome = _local(no.tag)
            if nome == "t" and no.text:
                partes.append(no.text)
            elif nome == "tab":
                partes.append("\t")
            elif nome in {"br", "cr"}:
                partes.append("\n")
        paragrafos.append("".join(partes))
    avisos: list = []
    texto = _limitar_texto(_texto_limpo("\n".join(paragrafos)), avisos)
    return ResultadoImportacao(
        formato="docx",
        texto=texto,
        metadados={
            **base,
            "paragrafos": len(paragrafos),
            "acao": "somente_leitura",
        },
        avisos=tuple(avisos),
    )


def _xlsx(
    pacote: zipfile.ZipFile, base: dict, nomes: set
) -> ResultadoImportacao:
    compartilhadas: list = []
    if "xl/sharedStrings.xml" in nomes:
        raiz = _xml_seguro(pacote, "xl/sharedStrings.xml")
        for item in raiz:
            compartilhadas.append(
                "".join(no.text or "" for no in item.iter() if _local(no.tag) == "t")
            )
    livro = _xml_seguro(pacote, "xl/workbook.xml")
    titulos = [
        no.get("name", "") for no in livro.iter() if _local(no.tag) == "sheet"
    ]
    folhas = sorted(
        (n for n in nomes if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
        key=lambda n: int(re.search(r"sheet(\d+)\.xml", n).group(1)),
    )
    avisos: list = []
    if any(n.startswith("xl/externalLinks/") for n in nomes):
        avisos.append("links externos ignorados, nunca seguidos")
    linhas: list = []
    for indice, folha in enumerate(folhas):
        titulo = titulos[indice] if indice < len(titulos) else folha
        linhas.append(f"## {titulo}")
        raiz = _xml_seguro(pacote, folha)
        for linha in raiz.iter():
            if _local(linha.tag) != "row":
                continue
            celulas = []
            for celula in linha:
                if _local(celula.tag) != "c":
                    continue
                celulas.append(_valor_celula(celula, compartilhadas))
            if any(celulas):
                linhas.append("\t".join(celulas))
    texto = _limitar_texto(_texto_limpo("\n".join(linhas)), avisos)
    return ResultadoImportacao(
        formato="xlsx",
        texto=texto,
        metadados={
            **base,
            "folhas": titulos,
            "acao": "somente_leitura",
        },
        avisos=tuple(avisos),
    )


def _valor_celula(celula: ElementTree.Element, compartilhadas: list) -> str:
    tipo = celula.get("t", "")
    valor = ""
    for no in celula.iter():
        nome = _local(no.tag)
        if nome == "v" and no.text is not None:
            valor = no.text
        elif nome == "t" and no.text:
            valor += no.text
    if tipo == "s" and valor.isdigit():
        posicao = int(valor)
        return compartilhadas[posicao] if posicao < len(compartilhadas) else ""
    if tipo == "b":
        return "VERDADEIRO" if valor == "1" else "FALSO"
    return valor
