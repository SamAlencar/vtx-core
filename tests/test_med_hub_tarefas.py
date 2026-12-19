"""VTX-197: uma tarefa por história do incremento 1 do med-hub, com o Gherkin do PRD como aceite."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
PRD = RAIZ / "projects/med-hub/docs/produto/PRD.md"
MESTRE = RAIZ / "backlog/projeto.yaml"
README = RAIZ / "projects/med-hub/README.md"

# história -> (id da tarefa, depende_de esperado)
TAREFAS = {
    "HU-01": ("VTX-245", ["VTX-197"]),
    "HU-04": ("VTX-246", ["VTX-197", "VTX-245"]),
    "HU-02": ("VTX-247", ["VTX-197", "VTX-246"]),
}


def _cenarios(prd: str, hu: str) -> list[str]:
    bloco = re.search(rf"\*\*{hu} .*?```gherkin\n(.*?)```", prd, re.DOTALL)
    assert bloco, f"PRD sem Gherkin para {hu}"
    return [linha.strip() for linha in bloco.group(1).splitlines() if linha.strip()]


@unittest.skipUnless(
    PRD.is_file(),
    "PRD migrado em 2026-12-19 (VTX-187) para o repositório privado "
    "SamAlencar/4medco-med-hub; conteúdo conferido lá e no manifesto",
)
class TestMedHubTarefas(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.prd = PRD.read_text(encoding="utf-8")
        mestre = yaml.safe_load(MESTRE.read_text(encoding="utf-8"))
        cls.tarefas = {t["id"]: t for t in mestre["tarefas"]}

    def test_uma_tarefa_por_historia(self):
        for hu, (tid, deps) in TAREFAS.items():
            with self.subTest(hu=hu):
                t = self.tarefas[tid]
                self.assertEqual(t["area"], "med-hub")
                self.assertEqual(t["fase"], "F14")
                self.assertIn(hu, t["titulo"])
                self.assertEqual(t["depende_de"], deps)

    def test_aceite_usa_gherkin_do_prd(self):
        for hu, (tid, _) in TAREFAS.items():
            notas = " ".join(self.tarefas[tid]["notas"].split())
            for linha in _cenarios(self.prd, hu):
                with self.subTest(hu=hu, linha=linha):
                    self.assertIn(linha, notas)

    def test_nao_passa_a_frente_do_f14_tecnico(self):
        for tid, _ in TAREFAS.values():
            self.assertGreater(int(self.tarefas[tid]["prioridade"]), int(self.tarefas["VTX-203"]["prioridade"]))

    def test_hu22_fora_do_incremento_1_anotado(self):
        self.assertIn("HU-22", self.tarefas["VTX-197"]["notas"])
        for tid, _ in TAREFAS.values():
            self.assertNotIn("HU-22", self.tarefas[tid]["titulo"])

    def test_readme_aponta_repositorio(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn("https://github.com/SamAlencar/4medco-med-hub", readme)
        for tid, _ in TAREFAS.values():
            self.assertIn(tid, readme)


if __name__ == "__main__":
    unittest.main()
