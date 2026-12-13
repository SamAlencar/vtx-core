import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validar_catalogo import validar_documentos


class TestCatalogoDocumental(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge/a.md").write_text("# A", encoding="utf-8")
        (self.root / "knowledge/b.md").write_text("# B", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def registro(self, caminho="knowledge/a.md", **overrides):
        item = {
            "caminho": caminho,
            "tipo": "guia",
            "maturidade": "experimental",
            "proprietario": "qa",
            "revisado_em": "2026-12-01",
            "revisar_em_dias": 30,
            "evidencia": "teste",
            "referencias": [],
        }
        item.update(overrides)
        return item

    def test_documento_sem_registro_e_identificado(self):
        erros = validar_documentos(
            {"documentos": [self.registro()]},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertTrue(any("knowledge/b.md: sem registro" in e for e in erros))

    def test_metadado_ausente_e_identificado(self):
        item = self.registro()
        del item["proprietario"]
        erros = validar_documentos(
            {"documentos": [item]},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertTrue(any("metadado ausente: proprietario" in e for e in erros))

    def test_referencia_quebrada_e_identificada(self):
        item = self.registro(referencias=["knowledge/nao-existe.md"])
        erros = validar_documentos(
            {"documentos": [item]},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertTrue(any("referência quebrada" in e for e in erros))

    def test_revisao_vencida_e_identificada(self):
        item = self.registro(revisado_em="2026-01-01", revisar_em_dias=30)
        erros = validar_documentos(
            {"documentos": [item]},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertTrue(any("revisão vencida" in e for e in erros))

    def test_catalogo_sem_inconsistencias(self):
        registros = [
            self.registro("knowledge/a.md"),
            self.registro("knowledge/b.md"),
        ]
        erros = validar_documentos(
            {"documentos": registros},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertEqual(erros, [])

    def test_maturidade_invalida_e_identificada(self):
        item = self.registro(maturidade="pronto")
        erros = validar_documentos(
            {"documentos": [item]},
            root=self.root,
            hoje=date(2026, 12, 13),
        )
        self.assertTrue(any("maturidade inválida" in e for e in erros))


if __name__ == "__main__":
    unittest.main()
