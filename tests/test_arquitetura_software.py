"""Contrato documental e exercício sintético da VTX-015 (somente biblioteca padrão)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIA = ROOT / "knowledge/engenharia/arquitetura-de-software.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-015-exercicio-arquitetura-2026-12-16.md"


class TestArquiteturaSoftware(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guia = GUIA.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_guia_cobre_estilos_c4_adr_e_governanca(self):
        for termo in (
            "Monólito modular",
            "Hexagonal / portas e adaptadores",
            "Microsserviços",
            "Modelo C4",
            "níveis 1 e 2 obrigatórios",
            "Status: proposto | aceito | substituído",
            "Alternativas:",
            "Consequências:",
            "A2",
            "Checklist",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.guia)

    def test_exercicio_define_tres_metas_e_compara_estilos(self):
        for termo in (
            "Desempenho",
            "Confiabilidade",
            "Recuperabilidade",
            "monólito modular",
            "Microsserviços",
            "hexagonal",
            "p95",
            "RPO",
            "RTO",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.evidencia)

    def test_exercicio_contem_c4_niveis_1_e_2_e_adr_completo(self):
        for termo in (
            "C4 — nível 1",
            "C4 — nível 2",
            "flowchart LR",
            "ADR-0001",
            "Status: proposto",
            "Contexto:",
            "Decisão:",
            "Alternativas:",
            "Consequências:",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.evidencia)

    def test_limites_e_rastreabilidade_estao_explicitos(self):
        for termo in (
            "inteiramente fictício",
            "Não representa arquitetura implantada",
            "Riscos e rastreabilidade",
            "não solicita nem registra aprovação A2",
            "Nenhuma decisão de produção",
            "CI na HEAD final exata",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.evidencia)


if __name__ == "__main__":
    unittest.main()
