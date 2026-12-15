"""VTX-300 — Parte 1: contrato integrado de descoberta e integridade."""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validar_catalogo import validar_documentos

class TestVtx300Parte1Integridade(unittest.TestCase):
    def test_raiz_e_colecao_invalidas_sao_diagnosticadas(self):
        self.assertEqual(validar_documentos(None), ["catálogo: raiz deve ser um objeto"])
        self.assertEqual(validar_documentos({}), ["documentos: coleção ausente"])
        self.assertEqual(validar_documentos({"documentos": {}}), ["documentos: coleção deve ser uma lista"])

    def test_registros_e_metadados_malformados_nao_interrompem_a_varredura(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario)
            (root / "knowledge").mkdir()
            (root / "knowledge/guia.md").write_text("# Guia", encoding="utf-8")
            catalogo = {"documentos": [None, {"caminho": 42}, {
                "caminho": "knowledge/guia.md", "tipo": [], "maturidade": [],
                "proprietario": 7, "revisado_em": "data-invalida",
                "revisar_em_dias": True, "evidencia": [],
                "uso": {"classe": [], "carga": "sob_demanda",
                       "criterio": "critério", "quando": "gatilho",
                       "nao_carregar_por_padrao": "exclusão"},
                "referencias": "docs/ref.md"}]}
            erros = validar_documentos(catalogo, root=root, hoje=date(2026, 12, 15))

        texto = "\n".join(erros)
        for esperado in ("documentos[0]: registro deve ser objeto",
                         "documentos[1]: caminho inválido",
                         "metadado ausente ou inválido: tipo",
                         "metadado ausente ou inválido: maturidade",
                         "metadado ausente ou inválido: proprietario",
                         "revisado_em inválido", "revisar_em_dias inválido",
                         "uso.classe inválida", "referências devem ser uma lista"):
            with self.subTest(esperado=esperado):
                self.assertIn(esperado, texto)

    def test_descoberta_referencia_quebrada_e_revisao_vencida_sao_independentes(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario)
            (root / "knowledge").mkdir()
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text("# Guia", encoding="utf-8")
            (root / "knowledge/outro.md").write_text("# Outro", encoding="utf-8")
            (root / "docs/valida.md").write_text("# Referência", encoding="utf-8")
            catalogo = {"documentos": [{
                "caminho": "knowledge/guia.md", "tipo": "guia",
                "maturidade": "experimental", "proprietario": "equipe",
                "revisado_em": "2026-01-01", "revisar_em_dias": 30,
                "evidencia": "Registro sintético verificável.",
                "referencias": ["docs/inexistente.md", "docs/valida.md"]
            }]}
            erros = validar_documentos(catalogo, root=root, hoje=date(2026, 12, 15))

        texto = "\n".join(erros)
        self.assertIn("knowledge/outro.md: sem registro de metadados", texto)
        self.assertIn("referência quebrada: docs/inexistente.md", texto)
        self.assertIn("revisão vencida desde 2026-01-31", texto)
        self.assertNotIn("referência quebrada: docs/valida.md", texto)

if __name__ == "__main__":
    unittest.main()
