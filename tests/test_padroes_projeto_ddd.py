"""VTX-016: consistência do guia DDD e de seu exercício sintético."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/engenharia/padroes-de-projeto-ddd.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-016-exercicio-ddd-2026-12-16.md"
INDEX = ROOT / "knowledge/INDEX.md"
MESTRE = ROOT / "backlog/projeto.yaml"


class TestGuiaPadroesDDD(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = DOC.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_documento_indexado_e_com_escopo_completo(self):
        self.assertIn("engenharia/padroes-de-projeto-ddd.md", INDEX.read_text(encoding="utf-8"))
        for secao in (
            "## 2. DDD estratégico: dividir o problema",
            "## 3. DDD tático: modelar dentro do contexto",
            "## 4. Padrões de projeto: catálogo orientado ao problema",
            "## 6. Exemplo sintético aplicado à VTX",
            "## 7. Quando não usar DDD tático",
            "## 8. Checklist de aplicação",
            "## Fontes",
        ):
            self.assertIn(secao, self.doc)

    def test_exemplo_respeita_invariantes_descritos(self):
        exemplo = self.doc.split("## 6. Exemplo sintético aplicado à VTX", 1)[1].split("## 7.", 1)[0]
        for termo in (
            "class PrazoResposta", "if self.minutos <= 0",
            "class Solicitacao", "if self.estado is not Estado.ABERTA",
            "SolicitacaoAtribuida", "equipe_id: UUID",
            "SolicitaçãoRepository", "Outbox", "Adapter", "Strategy",
        ):
            self.assertIn(termo, exemplo)

    def test_fronteiras_e_padroes_tem_criterio_de_uso_e_nao_uso(self):
        for termo in (
            "núcleo", "suporte", "genérico", "bounded contexts",
            "camada anticorrupção", "idempotentes", "Use quando",
            "Evite quando", "força observada",
        ):
            self.assertIn(termo, self.doc)

    def test_exercicio_sintetico_nao_afirma_operacao_real(self):
        self.assertIn("caso fictício", self.evidencia)
        self.assertIn("representa cliente", self.evidencia.lower())
        self.assertIn("revisão independente", self.evidencia)
        self.assertIn("CI verde na HEAD final exata", self.evidencia)

    def test_exercicio_cobre_agregado_valor_evento_e_adaptador(self):
        for termo in (
            "PrazoResposta", "Solicitação", "SolicitaçãoAtribuida",
            "referenciada por ID", "transições inválidas", "Outbox", "Adapter", "Strategy",
        ):
            self.assertIn(termo, self.evidencia)

    def test_status_mestre_e_entregavel_unicos(self):
        mestre = MESTRE.read_text(encoding="utf-8")
        bloco = re.search(r"(?ms)^- id: VTX-016\n(.*?)(?=^- id: VTX-|\Z)", mestre)
        self.assertIsNotNone(bloco)
        self.assertIn("entregavel: knowledge/engenharia/padroes-de-projeto-ddd.md", bloco.group(1))
        self.assertIn("status: concluído", bloco.group(1))
        self.assertEqual(mestre.count("id: VTX-016"), 1)


if __name__ == "__main__":
    unittest.main()
