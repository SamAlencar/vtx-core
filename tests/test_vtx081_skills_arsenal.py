"""VTX-081: receitas curtas em skills/ só chamam scripts existentes.

Parcial nomeada: as receitas de VTX-078/079/080 entram quando os
scripts do arsenal existirem, após a coleta da VTX-076 (até
2027-01-13). VTX-077 foi cancelada e não gera receita de scaffold.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / "skills"
RECEITAS = (
    "partida-e-contexto",
    "verificacao-rapida",
    "validacao-documental",
    "medicao-de-uso",
)
SCRIPTS_FUTUROS = (
    "scripts/arsenal/revisao.py",
    "scripts/arsenal/seguranca.py",
    "scripts/arsenal/prontidao_deploy.py",
    "scripts/arsenal/scaffold.py",
)
PROIBIDOS = (
    "curl ",
    "sudo",
    "rm -rf",
    "--no-verify",
    "push --force",
    "pip install",
    "npm install",
)
_CITACAO_SCRIPT = re.compile(r"scripts/[\w./-]+\.py")


def _frontmatter(texto: str) -> dict[str, str]:
    assert texto.startswith("---\n"), "SKILL.md sem frontmatter"
    bloco = texto.split("---\n", 2)[1]
    campos = {}
    for linha in bloco.splitlines():
        if ": " in linha:
            chave, valor = linha.split(": ", 1)
            campos[chave.strip()] = valor.strip()
    return campos


class TestSkillsArsenalVTX081(unittest.TestCase):
    def test_receitas_existem_curtas_com_frontmatter(self):
        for nome in RECEITAS:
            caminho = SKILLS / nome / "SKILL.md"
            self.assertTrue(caminho.is_file(), caminho)
            texto = caminho.read_text(encoding="utf-8")
            campos = _frontmatter(texto)
            self.assertEqual(campos.get("name"), nome)
            self.assertGreater(len(campos.get("description", "")), 40)
            self.assertLessEqual(len(texto.splitlines()), 80, nome)

    def test_todo_script_citado_existe(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            citados = set(_CITACAO_SCRIPT.findall(texto))
            self.assertTrue(citados, nome)
            for script in citados:
                self.assertTrue((RAIZ / script).is_file(), f"{nome}: {script}")

    def test_sem_comando_de_script_futuro_nem_proibido(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            for futuro in SCRIPTS_FUTUROS:
                self.assertNotIn(futuro, texto, nome)
            for proibido in PROIBIDOS:
                self.assertNotIn(proibido, texto, nome)

    def test_readme_lista_receitas_e_pendencias_nomeadas(self):
        texto = (SKILLS / "README.md").read_text(encoding="utf-8")
        for nome in RECEITAS:
            self.assertIn(f"{nome}/SKILL.md", texto)
        for pendencia in ("VTX-078", "VTX-079", "VTX-080", "2027-01-13"):
            self.assertIn(pendencia, texto)
        self.assertIn("VTX-077 foi cancelada", texto)
        self.assertIn("aguardando", texto)

    def test_backlog_mantem_parcial_aguardando_dependencias(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-081")
        self.assertEqual(tarefa["status"], "aguardando")
        self.assertEqual(tarefa["entregavel"], "skills/")
        self.assertIn("Parcial nomeada", tarefa["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-081"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")


if __name__ == "__main__":
    unittest.main()
