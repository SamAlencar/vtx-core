"""Contrato documental da proposta restante da VTX-302."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROPOSTA = RAIZ / "docs/evidencias/vtx-302-proposta-intencao-repositorios-2026-12-17.md"


class TestVTX302IntencaoRepositorios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = PROPOSTA.read_text(encoding="utf-8")

    def test_quatro_repositorios_sao_propostas_sem_inferencia(self):
        for nome in ("acestep-runpod", "percept-drive", "pub-policy", "tek-token"):
            with self.subTest(repositorio=nome):
                self.assertIn(f"SamAlencar/{nome}", self.texto)
        self.assertIn("não permite inferir", self.texto)
        self.assertIn("proposta para decisão de Samuel", self.texto)
        self.assertIn("A2 individual", self.texto)

    def test_oito_branches_b09_estao_nomeadas(self):
        for nome in ("painel-central", "vtx-acompanhamento", "plataforma-projetos",
                     "4medco-med-hub", "acestep-runpod", "percept-drive",
                     "pub-policy", "tek-token"):
            with self.subTest(repositorio=nome):
                self.assertIn(f"SamAlencar/{nome}", self.texto)
        self.assertIn("Sem proteção", self.texto)

    def test_403_nao_e_interpretado_como_zero_alertas(self):
        self.assertIn("HTTP 403", self.texto)
        self.assertIn("não consultável", self.texto)
        self.assertIn("não zero alertas", self.texto)
        self.assertIn("Nenhum token foi criado", self.texto)

    def test_nao_autoriza_mutacoes_ou_merge_pelo_produtor(self):
        self.assertIn("configuração administrativa e permanecem inalterados", self.texto)
        self.assertIn("Produtor não mescla nem revisa o próprio PR", self.texto)


if __name__ == "__main__":
    unittest.main()
