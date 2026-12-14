"""VTX-012: verifica regras de fluxo e métricas operacionais."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/scrum-kanban-agentes.md"
INDEX = ROOT / "knowledge/INDEX.md"


class TestScrumKanbanAgentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")

    def test_documento_indexado_e_estados_alinhados_ao_backlog(self):
        self.assertIn("processos/scrum-kanban-agentes.md", self.indice)
        for estado in ("a fazer", "em andamento", "aguardando", "concluído", "cancelado"):
            self.assertIn(estado, self.texto)

    def test_metrica_e_previsao_nao_usam_meta_fixa(self):
        self.assertIn("histórico recente de throughput e dias ativos", self.texto)
        self.assertIn("não extrapolar uma meta fixa por semana", self.texto)
        self.assertIn("Capacidade/cota", self.texto)
        self.assertIn("não medido", self.texto)
        self.assertNotIn("meta atual: 14", self.texto)
        self.assertNotIn("2/dia", self.texto)

    def test_wip_e_bloqueios_tem_tratamento_explicito(self):
        self.assertIn("WIP = 1 tarefa ativa por agente", self.texto)
        self.assertIn("marcados como", self.texto)
        self.assertIn("Bloqueado por mais de 1 dia ativo", self.texto)

    def test_integracao_realizada_pelo_verificador_apos_os_portoes(self):
        self.assertIn("o autor não integra o próprio trabalho", self.texto)
        self.assertIn("verificador responsável pelo ciclo do PR", self.texto)
        self.assertIn("revisão independente aprovada na HEAD exata", self.texto)
        self.assertIn("Somente então", self.texto)
        self.assertIn("realiza o merge", self.texto)
        self.assertIn("mantém o PR aberto", self.texto)
        self.assertIn("nunca contorna regras de proteção", self.texto)

    def test_eventos_sao_assincronos_e_por_artefato(self):
        self.assertIn("não pressupõe reunião diária", self.texto)
        self.assertIn("backlog/AAAA-MM-DD.yaml", self.texto)
        self.assertIn("Definition of Ready", self.texto)
        self.assertIn("Definition of Done", self.texto)


if __name__ == "__main__":
    unittest.main()
