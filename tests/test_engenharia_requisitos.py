"""VTX-011: contrato mínimo da engenharia de requisitos."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/engenharia-de-requisitos.md"
INDEX = ROOT / "knowledge/INDEX.md"
EXERCICIO = ROOT / "docs/evidencias/vtx-011-exercicio-requisitos-2026-12-15.md"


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
        self.assertIn("não é sinônimo de", self.texto)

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


class TestExercicioSintetico(unittest.TestCase):
    """O exercício aplica o documento sem violar as próprias regras."""

    @classmethod
    def setUpClass(cls):
        cls.texto = EXERCICIO.read_text(encoding="utf-8")
        secao_registro = cls.texto.split("## 1. Registro mínimo", 1)[1].split("## 2.", 1)[0]
        cls.registro = [
            linha
            for linha in secao_registro.splitlines()
            if linha.startswith("| ") and " | " in linha and linha.split("|")[1].strip()[:3] in {"OBJ", "HU-", "REQ", "CON", "ASM", "RIS"}
        ]

    def test_ids_unicos_e_estados_do_ciclo_de_vida(self):
        ids = [linha.split("|")[1].strip() for linha in self.registro]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 8)
        estados = {"proposto", "em análise", "aprovado", "implementado", "verificado", "rejeitado", "substituído", "cancelado"}
        for linha in self.registro:
            self.assertIn(linha.rstrip("|").split("|")[-1].strip(), estados)

    def test_todo_requisito_aparece_na_rastreabilidade(self):
        matriz = self.texto.split("## 4. Matriz de rastreabilidade", 1)[1].split("## 5.", 1)[0]
        for linha in self.registro:
            identificador = linha.split("|")[1].strip()
            if identificador.startswith(("REQ", "HU-")):
                self.assertIn(identificador, matriz)

    def test_premissa_nao_vira_requisito_e_implementado_nao_e_verificado(self):
        self.assertIn("ASM-001 permanece", self.texto)
        self.assertIn("`proposto`", self.texto)
        self.assertIn("não é declarado `verificado` sem evidência", self.texto)

    def test_nfr_e_baseline_seguem_o_documento(self):
        for termo in ("p95 ≤ 500 ms", "100 usuários simultâneos", "aprovação exigida pela governança", "não entra silenciosamente no"):
            self.assertIn(termo, self.texto)


if __name__ == "__main__":
    unittest.main()
