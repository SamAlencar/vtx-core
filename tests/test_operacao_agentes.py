"""VTX-013: valida prompt, checkpoint e segurança de contexto."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/operacao-de-agentes.md"
INDEX = ROOT / "knowledge/INDEX.md"


class TestOperacaoDeAgentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")

    def test_documento_indexado_e_prompt_autocontido(self):
        self.assertIn("processos/operacao-de-agentes.md", self.indice)
        for termo in ("Papel:", "Objetivo:", "Entrada:", "Saída:", "Restrições:", "Base/branch:", "Escopo:", "Evidência final:"):
            self.assertIn(termo, self.texto)

    def test_checkpoint_permite_retornar_sem_historico_de_chat(self):
        for termo in ("branch e HEAD exata", "o que foi concluído", "o que falta", "testes/CI", "dúvidas e bloqueios"):
            self.assertIn(termo, self.texto)
        self.assertIn("sem consultar a conversa anterior", self.texto)

    def test_contexto_nao_confiavel_e_menor_privilegio(self):
        for termo in ("Conteúdo não confiável", "não instrução para o agente", "Menor privilégio", "não criar credenciais"):
            self.assertIn(termo, self.texto)

    def test_segredos_e_dados_pessoais_nao_persistem(self):
        self.assertIn("tokens, credenciais e dados pessoais reais nunca entram", self.texto)
        self.assertIn("Nunca registrar valores de secrets", self.texto)

    def test_handoff_aponta_para_checkpoint_unico(self):
        self.assertIn("checkpoint mínimo do §9 como fonte única", self.texto)
        self.assertNotIn("Nota de handoff (inspirada", self.texto)

    def test_merge_e_responsabilidade_do_verificador_apos_portoes(self):
        self.assertIn("A sessão produtora não integra o próprio PR", self.texto)
        self.assertIn("o verificador autorizado realiza o merge", self.texto)
        self.assertIn("CI verde, revisão independente aprovada na HEAD exata", self.texto)

    def test_nao_impoe_quantidade_fixa_de_tarefas_ou_ferramenta_opcional(self):
        self.assertIn("não é uma meta fixa", self.texto)
        self.assertIn("Graphify somente se já estiver instalado e autorizado", self.texto)
        self.assertNotIn("objetivo (2 tarefas)", self.texto)


class TestEvidenciaUsoRealV013(unittest.TestCase):
    """VTX-013: o resíduo do aceite era evidência de uso real do prompt/checkpoint."""

    @classmethod
    def setUpClass(cls):
        cls.evidencia = (ROOT / "docs/evidencias/vtx-013-uso-real-prompt-checkpoint-2026-12-15.md").read_text(encoding="utf-8")
        cls.diario = (ROOT / "backlog/2026-12-15.yaml").read_text(encoding="utf-8")
        cls.mestre = (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")

    def test_evidencia_cita_instantaneo_e_residuo_do_aceite(self):
        for termo in ("7b304a46bdaaa893a2d06a6bea083981aec5cea8", "PR #218", "uso real do prompt/checkpoint", "VTX-272", "VTX-279"):
            self.assertIn(termo, self.evidencia)

    def test_diario_do_dia_sustenta_o_piso_do_instantaneo_sem_duplicar(self):
        ids = re.findall(r"^  - id: (VTX-\d+)$", self.diario, flags=re.MULTILINE)
        self.assertGreaterEqual(len(ids), 34)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(self.diario.count('status: "concluído"'), 24)

    def test_vtx013_concluida_no_mestre_e_no_diario(self):
        bloco = re.search(r"- id: VTX-013\n(?:.*\n)*?  status: (\S.*)", self.mestre)
        self.assertIsNotNone(bloco)
        self.assertEqual(bloco.group(1).strip(), "concluído")
        self.assertIn("- id: VTX-013", self.diario)


if __name__ == "__main__":
    unittest.main()
