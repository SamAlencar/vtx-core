"""VTX-205: retrospectiva por entrega com no máximo 3 ajustes, cada um tarefa ou PR."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

from verificar_retrospectiva import ajustes, verificar_texto

SCRIPT = os.path.join(RAIZ, "scripts", "verificar_retrospectiva.py")
TEMPLATE = os.path.join(RAIZ, "knowledge", "templates", "retrospectiva.md")
SOP = os.path.join(RAIZ, "knowledge", "processos", "fluxo-entre-agentes.md")
IDS = {"VTX-205", "VTX-174"}


def _retro(linhas: list[str], extra: str = "") -> str:
    tabela = "\n".join(linhas)
    return (
        "# Retrospectiva\n\n## 1. Dados\n\nPrazo: ok.\n\n"
        "## 4. Ajustes na base (máximo 3)\n\n"
        "| # | Ajuste | Onde na base | Tarefa ou PR | Dono |\n"
        "|---|---|---|---|---|\n"
        f"{tabela}\n{extra}\n## 5. Fontes\n\n- x\n"
    )


class TestVerificador(unittest.TestCase):
    def test_tres_ajustes_validos(self):
        texto = _retro([
            "| 1 | Regra nova | knowledge/x.md | VTX-205 | Orquestrador |",
            "| 2 | Teste | tests/ | #12 | QA |",
            "| 3 | Runbook | docs/runbook.md | https://github.com/SamAlencar/vtx-core/pull/7 | DevOps/SRE |",
        ])
        self.assertEqual(verificar_texto(texto, IDS), [])
        self.assertEqual(len(ajustes(texto)), 3)

    def test_quatro_ajustes_falha(self):
        texto = _retro([f"| {i} | A | knowledge/x.md | VTX-205 | QA |" for i in range(1, 5)])
        self.assertTrue(any("máximo 3" in e for e in verificar_texto(texto, IDS)))

    def test_ajuste_sem_tarefa_nem_pr_falha(self):
        texto = _retro(["| 1 | Melhorar algo | knowledge/x.md | depois | QA |"])
        self.assertTrue(any("tarefa VTX ou PR" in e for e in verificar_texto(texto, IDS)))

    def test_id_inexistente_no_backlog_falha(self):
        texto = _retro(["| 1 | A | knowledge/x.md | VTX-999 | QA |"])
        self.assertTrue(any("VTX-999" in e for e in verificar_texto(texto, IDS)))
        # Sem backlog (repositório de cliente), o formato basta.
        self.assertEqual(verificar_texto(texto, None), [])

    def test_sem_secao_de_ajustes_falha(self):
        texto = "# Retrospectiva\n\n## 1. Dados\n\nok\n"
        self.assertTrue(any("Ajustes na base" in e for e in verificar_texto(texto, IDS)))

    def test_tabela_vazia_exige_nenhum_ajuste_explicito(self):
        self.assertTrue(verificar_texto(_retro([]), IDS))
        texto = _retro([], "\nNenhum ajuste: entrega de manutenção sem lição nova.\n")
        self.assertEqual(verificar_texto(texto, IDS), [])

    def test_cli_no_repositorio_real(self):
        r = subprocess.run([sys.executable, SCRIPT], check=False, cwd=RAIZ, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_cli_falha_com_arquivo_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            arq = Path(tmp) / "2026-12-05-x.md"
            arq.write_text(_retro(["| 1 | A | k | depois | QA |"]), encoding="utf-8")
            r = subprocess.run([sys.executable, SCRIPT, str(arq)], check=False, cwd=RAIZ, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("2026-12-05-x.md", r.stdout)


class TestTemplateESop(unittest.TestCase):
    def test_template_tem_secoes(self):
        texto = Path(TEMPLATE).read_text(encoding="utf-8")
        for secao in ("Dados da entrega", "O que funcionou", "O que travou", "Ajustes na base (máximo 3)", "Fontes"):
            self.assertIn(secao, texto)

    def test_template_preenchido_passa(self):
        texto = Path(TEMPLATE).read_text(encoding="utf-8")
        # O exemplo do modelo usa VTX-000/#000 como placeholder; preenchido, deve passar.
        preenchido = texto.replace("VTX-000", "VTX-205").replace("#000", "#12")
        self.assertEqual(verificar_texto(preenchido, IDS), [])
        # Sem preencher, o placeholder não é tarefa existente.
        self.assertTrue(verificar_texto(texto, IDS))

    def test_sop_exige_retrospectiva_com_link(self):
        texto = Path(SOP).read_text(encoding="utf-8")
        self.assertIn("../templates/retrospectiva.md", texto)
        self.assertRegex(texto, re.compile(r"no máximo 3 ajustes", re.IGNORECASE))
        self.assertIn("verificar_retrospectiva.py", texto)


if __name__ == "__main__":
    unittest.main()
