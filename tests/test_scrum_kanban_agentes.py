"""VTX-012: verifica regras de fluxo, métricas e a evidência de uso real."""

import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/scrum-kanban-agentes.md"
INDEX = ROOT / "knowledge/INDEX.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-012-uso-real-2026-12-15.md"
DIARIO = ROOT / "backlog/2026-12-15.yaml"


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


class TestEvidenciaUsoReal(unittest.TestCase):
    """A evidência de fechamento reproduz números dos artefatos do repositório."""

    @classmethod
    def setUpClass(cls):
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.diario = DIARIO.read_text(encoding="utf-8")

    def _ids_listados(self, rotulo):
        linha = next(
            linha for linha in self.evidencia.splitlines() if rotulo in linha
        )
        return re.findall(r"VTX-\d+", linha)

    def _status_no_diario(self, tarefa):
        padrao = rf"- id: {tarefa}\n(?:.*\n)*?\s+status: \"([^\"]+)\""
        encontrado = re.search(padrao, self.diario)
        return encontrado.group(1) if encontrado else None

    def test_serie_de_throughput_reproduz_p50_e_p15(self):
        linhas = re.findall(
            r"^\| (2026-\d{2}-\d{2}) \| (\d+) \|$",
            self.evidencia,
            flags=re.MULTILINE,
        )
        self.assertEqual(len(linhas), 12)
        serie = sorted(int(valor) for _, valor in linhas)
        self.assertEqual(serie, [2, 4, 7, 7, 8, 8, 9, 11, 12, 12, 29, 34])
        self.assertEqual(statistics.median(serie), 8.5)
        posicao = (len(serie) - 1) * 0.15
        base = int(posicao)
        p15 = serie[base] + (serie[base + 1] - serie[base]) * (posicao - base)
        self.assertAlmostEqual(p15, 5.95)
        self.assertIn("throughput P50 de 8,5", self.evidencia)
        self.assertIn("P15 de 5,9", self.evidencia)
        self.assertIn("12 dias ativos em 28 dias corridos (43%)", self.evidencia)

    def test_quadro_do_dia_confere_com_o_diario(self):
        concluidas = self._ids_listados("Concluídas no dia (30)")
        em_andamento = self._ids_listados("Em andamento no dia (9)")
        self.assertEqual(len(concluidas), 30)
        self.assertEqual(len(em_andamento), 9)
        for tarefa in concluidas:
            self.assertEqual(self._status_no_diario(tarefa), "concluído", tarefa)
        for tarefa in em_andamento:
            self.assertEqual(self._status_no_diario(tarefa), "em andamento", tarefa)
        self.assertEqual(self._status_no_diario("VTX-030"), "aguardando")

    def test_checklist_e_limites_declarados(self):
        self.assertEqual(self.evidencia.count("- [x]"), 8)
        self.assertIn("WIP = 1 tarefa ativa por agente", self.evidencia)
        self.assertIn("Capacidade/cota: não medido", self.evidencia)
        self.assertIn("não medidos nesta evidência", self.evidencia)
        self.assertIn("parcial continua parcial com pendência nomeada", self.evidencia)


if __name__ == "__main__":
    unittest.main()
