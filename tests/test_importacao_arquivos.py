"""Testes da importação somente-leitura de arquivos (VTX-153).

Todos os arquivos são sintéticos e gerados em tempo de execução; nenhum
arquivo real de cliente, macro ou valor de credencial entra no repositório.
"""

import io
import unittest
import zipfile
import zlib
from pathlib import Path

from importacao import ErroImportacao, extrair_bytes
from importacao import extrator as modulo_extrator

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/engenharia/importacao-arquivos.md"


def zip_bytes(partes: dict) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, conteudo in partes.items():
            pacote.writestr(nome, conteudo)
    return buffer.getvalue()


def docx_sintetico() -> bytes:
    documento = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main"><w:body>'
        "<w:p><w:r><w:t>Memorial sintético</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Parede</w:t></w:r><w:r><w:tab/></w:r>"
        "<w:r><w:t>15 cm</w:t></w:r></w:p>"
        "</w:body></w:document>"
    )
    return zip_bytes({"word/document.xml": documento})


def xlsx_sintetico() -> bytes:
    compartilhadas = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/'
        'spreadsheetml/2006/main">'
        "<si><t>Item</t></si><si><t>Quantidade</t></si><si><t>Parede</t></si>"
        "</sst>"
    )
    livro = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/'
        'spreadsheetml/2006/main"><sheets>'
        '<sheet name="Quantitativos" sheetId="1"/></sheets></workbook>'
    )
    folha = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/'
        'spreadsheetml/2006/main"><sheetData>'
        '<row><c t="s"><v>0</v></c><c t="s"><v>1</v></c></row>'
        '<row><c t="s"><v>2</v></c><c><f>2*3</f><v>6</v></c>'
        '<c t="b"><v>1</v></c></row>'
        "</sheetData></worksheet>"
    )
    return zip_bytes(
        {
            "xl/workbook.xml": livro,
            "xl/sharedStrings.xml": compartilhadas,
            "xl/worksheets/sheet1.xml": folha,
        }
    )


def pdf_sintetico() -> bytes:
    fluxo = zlib.compress(b"BT (Planta sintetica) Tj [(Pare) 20 (de)] TJ ET")
    return (
        b"%PDF-1.7\n1 0 obj<</Length "
        + str(len(fluxo)).encode()
        + b"/Filter/FlateDecode>>stream\n"
        + fluxo
        + b"\nendstream endobj\n%%EOF"
    )


def dxf_sintetico() -> bytes:
    pares = [
        (0, "SECTION"), (2, "HEADER"), (9, "$ACADVER"), (1, "AC1032"),
        (0, "ENDSEC"), (0, "SECTION"), (2, "ENTITIES"),
        (0, "LINE"), (8, "PAREDE"),
        (0, "TEXT"), (8, "TEXTO"), (1, "Sala sintetica"),
        (0, "MTEXT"), (8, "TEXTO"), (1, "Area 12 m2"),
        (0, "ENDSEC"), (0, "EOF"),
    ]
    return "\n".join(f"{c}\n{v}" for c, v in pares).encode()


class TestExtracao(unittest.TestCase):
    def test_dwg_e_anexo_somente_leitura(self):
        resultado = extrair_bytes(b"AC1032" + b"\x00" * 64, "planta.dwg")
        self.assertEqual(resultado.formato, "dwg")
        self.assertEqual(resultado.texto, "")
        self.assertEqual(resultado.metadados["versao_dwg"], "2018")
        self.assertEqual(
            resultado.metadados["acao"], "anexo_somente_leitura"
        )
        self.assertTrue(resultado.avisos)

    def test_dxf_texto_entidades_e_camadas(self):
        resultado = extrair_bytes(dxf_sintetico(), "planta.dxf")
        self.assertEqual(resultado.formato, "dxf")
        self.assertIn("Sala sintetica", resultado.texto)
        self.assertIn("Area 12 m2", resultado.texto)
        self.assertEqual(resultado.metadados["versao_dxf"], "AC1032")
        self.assertEqual(resultado.metadados["entidades"]["LINE"], 1)
        self.assertEqual(resultado.metadados["camadas"], ["PAREDE", "TEXTO"])

    def test_pdf_texto_sem_ocr(self):
        resultado = extrair_bytes(pdf_sintetico(), "memorial.pdf")
        self.assertEqual(resultado.formato, "pdf")
        self.assertIn("Planta sintetica", resultado.texto)
        self.assertIn("Parede", resultado.texto)

    def test_docx_paragrafos(self):
        resultado = extrair_bytes(docx_sintetico(), "memorial.docx")
        self.assertEqual(resultado.formato, "docx")
        self.assertIn("Memorial sintético", resultado.texto)
        self.assertIn("Parede\t15 cm", resultado.texto)
        self.assertEqual(resultado.metadados["paragrafos"], 2)

    def test_xlsx_valores_em_cache_sem_recalcular_formula(self):
        resultado = extrair_bytes(xlsx_sintetico(), "quantitativos.xlsx")
        self.assertEqual(resultado.formato, "xlsx")
        self.assertIn("## Quantitativos", resultado.texto)
        self.assertIn("Item\tQuantidade", resultado.texto)
        self.assertIn("Parede\t6\tVERDADEIRO", resultado.texto)
        self.assertNotIn("2*3", resultado.texto)


class TestRecusasFailClosed(unittest.TestCase):
    def codigo(self, dados: bytes, nome: str) -> str:
        with self.assertRaises(ErroImportacao) as contexto:
            extrair_bytes(dados, nome)
        return contexto.exception.codigo

    def test_vazio_e_formato_desconhecido(self):
        self.assertEqual(self.codigo(b"", "x.pdf"), "arquivo_vazio")
        self.assertEqual(
            self.codigo(b"conteudo qualquer", "x.txt"),
            "formato_nao_suportado",
        )

    def test_extensao_divergente_do_conteudo(self):
        self.assertEqual(
            self.codigo(pdf_sintetico(), "memorial.docx"),
            "extensao_divergente",
        )
        self.assertEqual(
            self.codigo(docx_sintetico(), "memorial.xlsx"),
            "extensao_divergente",
        )

    def test_pdf_protegido_e_dxf_binario(self):
        self.assertEqual(
            self.codigo(b"%PDF-1.7 /Encrypt 5 0 R", "x.pdf"), "pdf_protegido"
        )
        self.assertEqual(
            self.codigo(b"AutoCAD Binary DXF\x00", "x.dxf"), "dxf_binario"
        )

    def test_xxe_e_macro_recusados(self):
        xxe = zip_bytes(
            {
                "word/document.xml": (
                    '<?xml version="1.0"?><!DOCTYPE w [<!ENTITY x "y">]>'
                    "<w:document/>"
                )
            }
        )
        self.assertEqual(self.codigo(xxe, "x.docx"), "xml_com_dtd")
        macro = zip_bytes(
            {
                "word/document.xml": "<w:document/>",
                "word/vbaProject.bin": b"macro sintetica",
            }
        )
        self.assertEqual(self.codigo(macro, "x.docx"), "macro_nao_aceita")

    def test_zip_bomb_e_caminho_fora_do_pacote(self):
        bomba = zip_bytes({"word/document.xml": "A" * 300000})
        self.assertEqual(
            self.codigo(bomba, "x.docx"), "zip_razao_de_compressao"
        )
        fora = zip_bytes(
            {"../fora.xml": "x", "word/document.xml": "<w:document/>"}
        )
        self.assertEqual(
            self.codigo(fora, "x.docx"), "zip_caminho_fora_do_pacote"
        )


    def test_pdf_fluxo_descomprimido_acima_do_limite(self):
        # Bomba de descompressão: fluxo pequeno que expande além do teto
        # é recusado sem materializar o conteúdo inteiro.
        fluxo = zlib.compress(b"(A) Tj " * 10000)
        pdf = (
            b"%PDF-1.7\n1 0 obj<</Filter/FlateDecode>>stream\n"
            + fluxo
            + b"\nendstream endobj\n%%EOF"
        )
        limite = modulo_extrator.MAX_BYTES_DESCOMPRIMIDOS
        modulo_extrator.MAX_BYTES_DESCOMPRIMIDOS = 1024
        try:
            self.assertEqual(
                self.codigo(pdf, "x.pdf"), "pdf_fluxo_muito_grande"
            )
        finally:
            modulo_extrator.MAX_BYTES_DESCOMPRIMIDOS = limite

    def test_xxe_em_xml_utf16_recusado(self):
        documento = (
            '<?xml version="1.0" encoding="UTF-16"?>'
            '<!DOCTYPE w [<!ENTITY x "y">]><w:document/>'
        ).encode("utf-16")
        xxe = zip_bytes({"word/document.xml": documento})
        self.assertEqual(self.codigo(xxe, "x.docx"), "xml_com_dtd")

    def test_xlsx_folhas_em_ordem_numerica(self):
        livro = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/'
            'spreadsheetml/2006/main"><sheets>'
            '<sheet name="Segunda" sheetId="2"/>'
            '<sheet name="Decima" sheetId="10"/></sheets></workbook>'
        )

        def folha(texto):
            return (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/'
                'spreadsheetml/2006/main"><sheetData>'
                f'<row><c t="inlineStr"><is><t>{texto}</t></is></c></row>'
                "</sheetData></worksheet>"
            )

        pacote = zip_bytes(
            {
                "xl/workbook.xml": livro,
                "xl/worksheets/sheet2.xml": folha("conteudo da segunda"),
                "xl/worksheets/sheet10.xml": folha("conteudo da decima"),
            }
        )
        resultado = extrair_bytes(pacote, "x.xlsx")
        self.assertLess(
            resultado.texto.index("conteudo da segunda"),
            resultado.texto.index("conteudo da decima"),
        )


class TestDocumentoMatriz(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_matriz_formato_ferramenta_licenca(self):
        for formato in ("DWG", "DXF", "PDF", "DOCX", "XLSX"):
            self.assertIn(f"| {formato} |", self.texto)
        for trecho in (
            "LibreCAD",
            "GPL-2.0",
            "ezdxf",
            "MIT",
            "pypdf",
            "BSD-3-Clause",
            "PyMuPDF",
            "AGPL-3.0",
            "python-docx",
            "openpyxl",
            "biblioteca padrão",
            "PSF",
        ):
            self.assertIn(trecho, self.texto)

    def test_regras_e_limites_nomeados(self):
        for trecho in (
            "anexo somente-leitura",
            "processo separado",
            "fail-closed",
            "OCR",
            "Arquivo real de cliente",
            "VTX-147",
            "core/importacao/",
            "tests/test_importacao_arquivos.py",
        ):
            self.assertIn(trecho, self.texto)

    def test_index_e_roteamento(self):
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("engenharia/importacao-arquivos.md", index)
        roteamento = (ROOT / "knowledge/roteamento.json").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "knowledge/engenharia/importacao-arquivos.md", roteamento
        )


if __name__ == "__main__":
    unittest.main()
