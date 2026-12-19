"""Fluxo planejado/etapa: kanban e gráfico sem inventar dado (2026-12-19)."""
import importlib.util
import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
def carregar(nome, rel):
    spec = importlib.util.spec_from_file_location(nome, RAIZ / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


val = carregar("validar_backlog", "scripts/validar_backlog.py")
MESTRE = {"fluxo": {"etapas": [
    {"id": "concepcao", "nome": "Concepção", "ordem": 1},
    {"id": "revisao", "nome": "Revisão", "ordem": 2, "depende_de": ["concepcao"]}]}}
class FluxoTest(unittest.TestCase):
    def test_fluxo_valido_e_legado_sem_fluxo(self):
        self.assertEqual(val._erros_fluxo(MESTRE, [{"id": "VTX-001", "etapa": "revisao"}]), [])
        self.assertEqual(val._erros_fluxo({}, [{"id": "VTX-001"}]), [])
    def test_etapa_inexistente_ciclo_e_ordem_repetida(self):
        self.assertTrue(val._erros_fluxo(MESTRE, [{"id": "VTX-001", "etapa": "x"}]))
        ciclo = {"fluxo": {"etapas": [
            {"id": "a", "nome": "A", "ordem": 1, "depende_de": ["b"]},
            {"id": "b", "nome": "B", "ordem": 1, "depende_de": ["a"]}]}}
        erros = val._erros_fluxo(ciclo, [])
        self.assertTrue(any("ciclo" in e for e in erros))
        self.assertTrue(any("ordem repetida" in e for e in erros))
    def test_schema_evento_tem_etapa_core_e_template(self):
        for rel in ("registro/eventos/esquema.json",
                    "templates/projeto/registro/eventos/esquema.json"):
            d = json.loads((RAIZ / rel).read_text(encoding="utf-8"))
            self.assertIn("etapa", d["properties"], rel)
            self.assertIn({"required": ["etapa"]}, d["anyOf"], rel)
    def test_template_nasce_com_fluxo_e_perfil_aponta(self):
        backlog = (RAIZ / "templates/projeto/backlog/projeto.yaml").read_text(encoding="utf-8")
        perfil = (RAIZ / "templates/projeto/docs/perfil-projeto.yaml").read_text(encoding="utf-8")
        self.assertIn("fluxo:", backlog)
        self.assertIn("depende_de: [concepcao]", backlog)
        self.assertIn("backlog/projeto.yaml#fluxo", perfil)
    def test_evento_move_etapa_e_recusa_inexistente(self):
        import tempfile
        ev = carregar("aplicar_evento_registro", "scripts/aplicar_evento_registro.py")
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "backlog").mkdir()
            (raiz / "backlog/projeto.yaml").write_text(
                'projeto: "T"\nfases: [{id: F1, nome: "F"}]\n'
                'fluxo: {etapas: [{id: concepcao, nome: "C", ordem: 1},'
                ' {id: revisao, nome: "R", ordem: 2, depende_de: [concepcao]}]}\n'
                'tarefas: [{id: VTX-001, titulo: "T", fase: F1, area: "A",'
                ' prioridade: 1, status: "a fazer", etapa: concepcao}]\n', encoding="utf-8")
            base = {"versao": 1, "idempotencia": "move-1", "data": "2026-12-19",
                    "tarefa": "VTX-001", "autor": {"papel": "produtor", "nome": "a"},
                    "etapa": "revisao"}
            ev.validar(base, raiz)
            plano = ev.planejar(base, raiz)
            ev.aplicar(plano, raiz)
            diario = (raiz / "backlog/2026-12-19.yaml").read_text(encoding="utf-8")
            self.assertIn("etapa: revisao", diario)
            self.assertIn("a fazer", diario)
            ruim = {**base, "idempotencia": "move-2", "etapa": "nada"}
            with self.assertRaises(ev.EventoInvalido):
                ev.planejar(ruim, raiz)
if __name__ == "__main__":
    unittest.main()
