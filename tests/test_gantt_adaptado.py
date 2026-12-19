import importlib.util
import json
import pathlib
import tempfile
import unittest

RAIZ = pathlib.Path(__file__).resolve().parents[1]
_spec_vb = importlib.util.spec_from_file_location(
    "validar_backlog", RAIZ / "scripts/validar_backlog.py")
vb = importlib.util.module_from_spec(_spec_vb)
_spec_vb.loader.exec_module(vb)
spec = importlib.util.spec_from_file_location("aplicar", RAIZ / "scripts/aplicar_evento_registro.py")
aplicar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aplicar)

FAIXA = {"inicio_min": "2026-01-05", "inicio_max": "2026-01-07",
         "fim_min": "2026-01-09", "fim_max": "2026-01-12"}

class TestPlano(unittest.TestCase):
    def test_faixa_valida_e_gatilho_sem_barra(self):
        self.assertEqual(vb._erros_plano("T", {"previsto": FAIXA, "recurso": "frente-a"}), [])
        self.assertEqual(vb._erros_plano("T", {"gatilho": "cliente"}, "aguardando"), [])
    def test_recusa(self):
        self.assertTrue(vb._erros_plano("T", {"previsto": FAIXA}, "aguardando"))
        self.assertTrue(vb._erros_plano("T", {"previsto": {**FAIXA, "fim_max": "2026-01-01"}}))
        self.assertTrue(vb._erros_plano("T", {"recurso": "Frente A!"}))
        self.assertTrue(vb._erros_plano("T", {"previsto": {"inicio": "2026-01-05"}}))
    def test_planejado_passado_opcional(self):
        for p in ["backlog/SCHEMA.md", "templates/projeto/backlog/SCHEMA.md"]:
            t = (RAIZ/p).read_text()
            self.assertIn("Planejado passado opcional", t)
            self.assertIn("executado permanece", t)
            self.assertIn("atrás do login", t)
    def test_schema_core_template_iguais(self):
        a = json.loads((RAIZ/"registro/eventos/esquema.json").read_text())
        b = json.loads((RAIZ/"templates/projeto/registro/eventos/esquema.json").read_text())
        self.assertEqual(a["properties"]["plano"], b["properties"]["plano"])

def evento(papel="orquestrador", **kw):
    e = {"versao":1,"idempotencia":"gantt-1","data":"2026-12-19","tarefa":"PRJ-001",
         "autor":{"papel":papel,"nome":"orq"},
         "plano":{"previsto":FAIXA,"recurso":"frente-a"}}
    e.update(kw)
    return e

class TestEventoPlano(unittest.TestCase):
    def test_so_orquestrador_e_janela(self):
        with tempfile.TemporaryDirectory() as d:
            aplicar.validar(evento(), pathlib.Path(d))
            with self.assertRaises(aplicar.EventoInvalido):
                aplicar.validar(evento(papel="produtor"), pathlib.Path(d))
            with self.assertRaises(aplicar.EventoInvalido):
                aplicar.validar(evento(plano={"previsto":{**FAIXA,"fim_min":"2026-01-01"}}), pathlib.Path(d))
    def test_aplica_no_mestre_e_recusa_aguardando(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = pathlib.Path(d)
            (raiz/"backlog").mkdir()
            (raiz/"backlog/projeto.yaml").write_text(
                'projeto: X\nfases: [{id: F1, nome: F}]\ntarefas:\n'
                '  - {id: PRJ-001, titulo: T, fase: F1, area: A, prioridade: 1, status: "a fazer"}\n')
            plano = aplicar.planejar(evento(), raiz)
            self.assertIn("frente-a", plano[raiz/"backlog/projeto.yaml"])
            (raiz/"backlog/projeto.yaml").write_text(
                'projeto: X\nfases: [{id: F1, nome: F}]\ntarefas:\n'
                '  - {id: PRJ-001, titulo: T, fase: F1, area: A, prioridade: 1, status: aguardando}\n')
            with self.assertRaises(aplicar.EventoInvalido):
                aplicar.planejar(evento(idempotencia="gantt-2"), raiz)

if __name__ == "__main__":
    unittest.main()
