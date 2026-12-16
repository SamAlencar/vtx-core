import importlib.util
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "validar_auditoria_periodica", RAIZ / "scripts/validar_auditoria_periodica.py"
)
modulo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(modulo)

IDS = {"VTX-250", "VTX-260"}
VALIDO = """# Auditoria

- Data: 2026-12-15
- Commit-base: abc123
- Relatório anterior: docs/auditorias/anterior.md

## Achados

| ID | Severidade | Estado | Evidência | Responsável | Critério de aceite | Disposição |
|---|---|---|---|---|---|---|
| A-013 | Médio (P2) | confirmado | backlog/projeto.yaml | orquestrador | aceite restaurado | VTX-260 |
| A-014 | Baixo (P3) | validar | árvore do repositório | orquestrador | reavaliar no próximo ciclo | descarte: entregável ausente é esperado em tarefa a fazer |
"""


class TestValidarAuditoriaPeriodica(unittest.TestCase):
    def test_relatorio_valido_passa(self):
        self.assertEqual(modulo.validar(VALIDO, IDS), [])

    def test_sem_disposicao_falha_fechado(self):
        relatorio = VALIDO.replace("VTX-260 |", "pendente |")
        self.assertTrue(any("disposição" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_tarefa_inexistente_falha(self):
        relatorio = VALIDO.replace("VTX-260 |", "VTX-999 |")
        self.assertTrue(any("inexistente" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_descarte_sem_justificativa_falha(self):
        relatorio = VALIDO.replace("descarte: entregável ausente é esperado em tarefa a fazer", "descarte: não")
        self.assertTrue(any("descarte" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_id_duplicado_e_severidade_invalida_falham(self):
        relatorio = VALIDO.replace("A-014", "A-013").replace("Baixo (P3)", "Urgente")
        erros = modulo.validar(relatorio, IDS)
        self.assertTrue(any("duplicado" in erro for erro in erros))
        self.assertTrue(any("severidade" in erro for erro in erros))

    def test_sem_cabecalho_ou_secao_falha(self):
        self.assertTrue(modulo.validar("# Auditoria\n", IDS))

    def test_cabecalho_vazio_falha_fechado(self):
        relatorio = VALIDO.replace("- Data: 2026-12-15", "- Data:")
        self.assertTrue(any("cabeçalho" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_disposicao_que_so_menciona_tarefa_falha(self):
        relatorio = VALIDO.replace("VTX-260 |", "não encaminhar à VTX-260 |")
        self.assertTrue(any("disposição" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_separador_invalido_falha(self):
        relatorio = VALIDO.replace("|---|---|---|---|---|---|---|", "| x |")
        self.assertTrue(any("separadora" in erro for erro in modulo.validar(relatorio, IDS)))

    def test_ciclo_2026_12_15_valido_contra_backlog_real(self):
        import re

        relatorio = (RAIZ / "docs/auditorias/auditoria-vtx-core-2026-12-15.md").read_text(encoding="utf-8")
        backlog = (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        ids = set(re.findall(r"^- id: (VTX-\d+)", backlog, re.MULTILINE))
        self.assertEqual(modulo.validar(relatorio, ids), [])


if __name__ == "__main__":
    unittest.main()
