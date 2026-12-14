"""VTX-011: contrato mínimo da engenharia de requisitos."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/engenharia-de-requisitos.md"
INDEX = ROOT / "knowledge/INDEX.md"


class TestEngenhariaDeRequisitos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")

    def test_documento_indexado_e_com_ciclo_operacional(self):
        self.assertIn("processos/engenharia-de-requisitos.md", self.indice)
        for secao in (
            "## 9. Identificação, estado e registro de requisitos",
            "## 10. Verificação, validação e rastreabilidade",
            "## 11. Checklist de qualidade e atributos não funcionais",
            "## 12. Controle de mudanças e baseline",
        ):
            self.assertIn(secao, self.texto)

    def test_ids_estaveis_e_estados_distinguem_implementado_de_verificado(self):
        for identificador in ("OBJ-001", "REQ-F-001", "REQ-NF-001", "CON-001", "ASM-001", "RISK-001", "HU-001"):
            self.assertIn(identificador, self.texto)
        self.assertIn("proposto → em análise → aprovado → implementado → verificado", self.texto)
        self.assertIn("Implementado não é sinônimo de verificado", self.texto)

    def test_rastreabilidade_e_metodos_de_verificacao(self):
        for termo in ("Origem/objetivo", "Requisito/HU", "Issue", "PR/entrega", "Teste/evidência"):
            self.assertIn(termo, self.texto)
        for metodo in ("teste (executa comportamento)", "inspeção (examina artefato)", "análise (compara", "demonstração (observa operação)"):
            self.assertIn(metodo, self.texto)

    def test_nfr_exige_contexto_metrica_condicao_e_verificacao(self):
        for termo in ("contexto, métrica, limiar, carga/condição e método de medição", "p95 ≤ 500 ms", "100 usuários simultâneos"):
            self.assertIn(termo, self.texto)

    def test_mudanca_de_baseline_exige_impacto_e_aprovacao(self):
        for termo in ("impacto em escopo, prazo, custo, arquitetura, dados, segurança, testes e dependências", "aprovação exigida pela governança", "não entra silenciosamente no desenvolvimento"):
            self.assertIn(termo, self.texto)


if __name__ == "__main__":
    unittest.main()
