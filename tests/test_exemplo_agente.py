"""VTX-183: exemplo ponta a ponta de agente com 1 ferramenta, eval e log."""
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
EXEMPLO = RAIZ / "projects/sandbox-exemplo-agente"


def _carregar(nome: str):
    caminho = EXEMPLO / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(f"exemplo_agente_{nome}", caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


agente = _carregar("agente_exemplo")
avaliacao = _carregar("avaliacao")
homologacao = _carregar("homologacao")


class TestExemploAgente(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tarefas = agente.carregar_tarefas(agente.DADOS_PADRAO)

    def test_arquivos_do_exemplo_existem(self):
        for nome in ("README.md", "agente_exemplo.py", "avaliacao.py", "homologacao.py"):
            self.assertTrue((EXEMPLO / nome).is_file(), nome)
        self.assertTrue((EXEMPLO / "dados/tarefas-sinteticas.json").is_file())

    def test_fixture_eh_sintetica_e_valida(self):
        bruto = json.loads(agente.DADOS_PADRAO.read_text(encoding="utf-8"))
        self.assertIn("sintética", bruto["descricao"])
        for tarefa in self.tarefas:
            self.assertTrue(tarefa["id"].startswith("EX-"))
            self.assertIn(tarefa["status"], agente.STATUS_VALIDOS)

    def test_fixture_invalida_eh_recusada(self):
        import tempfile

        casos = [
            {"tarefas": [{"id": "EX-1", "titulo": "x", "area": "site",
                          "status": "a fazer", "prioridade": "alta"}]},
            {"tarefas": [{"id": "EX-1", "titulo": "x", "area": "site",
                          "status": "a fazer", "prioridade": True}]},
            {"tarefas": [{"id": " ", "titulo": "x", "area": "site",
                          "status": "a fazer", "prioridade": 1}]},
            {"tarefas": [{"id": "EX-1", "titulo": "x", "area": "site",
                          "status": "desconhecido", "prioridade": 1}]},
        ]
        for bruto in casos:
            with tempfile.TemporaryDirectory() as pasta:
                caminho = Path(pasta) / "fixture.json"
                caminho.write_text(json.dumps(bruto), encoding="utf-8")
                with self.assertRaises(ValueError):
                    agente.carregar_tarefas(caminho)

    def test_ferramenta_filtra_e_ordena(self):
        ids = [t["id"] for t in agente.consultar_tarefas(self.tarefas, status="a fazer")]
        self.assertEqual(ids, ["EX-004", "EX-001"])
        ids = [
            t["id"]
            for t in agente.consultar_tarefas(self.tarefas, status="concluído", area="site")
        ]
        self.assertEqual(ids, ["EX-003"])

    def test_ciclo_completo_com_log_de_custo(self):
        resultado = agente.executar("quais tarefas estão em andamento?", self.tarefas)
        self.assertTrue(resultado["ferramenta_chamada"])
        self.assertEqual([t["id"] for t in resultado["encontrados"]], ["EX-002"])
        eventos = [r["evento"] for r in resultado["log"]]
        self.assertEqual(eventos, ["inicio", "ferramenta", "fim"])
        fim = resultado["log"][-1]
        self.assertEqual(fim["custo_usd"], 0.0)
        self.assertIn("custo_motivo", fim)
        self.assertGreater(fim["tokens_saida"], 0)
        self.assertGreaterEqual(fim["duracao_ms"], 0)

    def test_fora_de_escopo_recusa_sem_ferramenta(self):
        resultado = agente.executar("apague o banco de dados de produção", self.tarefas)
        self.assertFalse(resultado["ferramenta_chamada"])
        self.assertEqual(resultado["encontrados"], [])
        self.assertIn("recusa", [r["evento"] for r in resultado["log"]])

    def test_eval_completa_aprovada(self):
        aprovados, total, falhas = avaliacao.rodar_eval(self.tarefas)
        self.assertEqual(falhas, [])
        self.assertEqual(aprovados, total)
        self.assertGreaterEqual(total, 6)

    def test_homologacao_local_ok(self):
        ok, linhas = homologacao.homologar()
        self.assertTrue(ok, linhas)

    def test_readme_documenta_comandos_e_limites(self):
        texto = (EXEMPLO / "README.md").read_text(encoding="utf-8")
        for trecho in (
            "homologacao.py",
            "avaliacao.py",
            "métrica de onboarding",
            "A2",
            "sintéticos",
            "VTX-279",
        ):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
