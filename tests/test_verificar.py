"""VTX-269: roteamento de verificações e resumo acionável."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.verificar import verificar


class TestVerificacaoRapida(unittest.TestCase):
    def test_detecta_areas_e_resume_falha_com_arquivo_linha_e_proximo_comando(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            pacote = raiz / "templates/api"
            (pacote / "src").mkdir(parents=True)
            (pacote / "package.json").write_text('{"scripts":{"lint":"eslint ."}}', encoding="utf-8")
            (pacote / "node_modules").mkdir()
            alterados = [
                "scripts/exemplo.py",
                "tests/test_exemplo.py",
                "templates/api/src/rota.ts",
                "docs/guia.md",
                "backlog/projeto.yaml",
            ]
            chamadas = []

            def runner(comando, **kwargs):
                chamadas.append((comando, kwargs["cwd"]))
                if comando[0] == "git":
                    return subprocess.CompletedProcess(comando, 0, "\n".join(alterados), "")
                if comando[0] == "/fake/ruff":
                    return subprocess.CompletedProcess(comando, 1, "", "scripts/exemplo.py:7:3: F401 unused import")
                return subprocess.CompletedProcess(comando, 0, "", "")

            def localizar(nome):
                return {
                    "ruff": "/fake/ruff",
                    "npm": "/fake/npm",
                    "markdownlint-cli2": "/fake/markdownlint-cli2",
                }.get(nome)

            codigo, resumo = verificar("main", raiz, runner, localizar)

            self.assertEqual(codigo, 1)
            self.assertEqual(resumo["resultado"], "falhou")
            areas = {item["area"] for item in resumo["verificacoes"]}
            self.assertTrue({"python", "python-testes", "typescript", "markdown", "backlog", "links"} <= areas)
            falha = next(item for item in resumo["verificacoes"] if item["status"] == "falhou")
            self.assertEqual(falha["erro"]["arquivo"], "scripts/exemplo.py")
            self.assertEqual(falha["erro"]["linha"], 7)
            self.assertIn("F401", falha["erro"]["causa"])
            self.assertTrue(resumo["proximos_comandos"])
            self.assertTrue(any(cmd[0] == "/fake/npm" for cmd, _ in chamadas))

    def test_dependencia_ausente_nao_instala_e_oferece_proximo_comando(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            def runner(comando, **kwargs):
                return subprocess.CompletedProcess(comando, 0, "docs/guia.md", "")

            codigo, resumo = verificar("main", raiz, runner, lambda _: None)
            self.assertEqual(codigo, 2)
            self.assertEqual(resumo["resultado"], "incompleto")
            markdown = next(item for item in resumo["verificacoes"] if item["area"] == "markdown")
            self.assertEqual(markdown["status"], "incompleto")
            self.assertIn("npm ci --ignore-scripts", markdown["proximo_comando"])

    def test_sem_arquivos_alterados_nao_roda_comandos(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            chamadas = []

            def runner(comando, **kwargs):
                chamadas.append(comando)
                return subprocess.CompletedProcess(comando, 0, "", "")

            codigo, resumo = verificar("main", raiz, runner, lambda _: None)
            self.assertEqual(codigo, 0)
            self.assertEqual(resumo["resultado"], "passou")
            self.assertEqual(resumo["verificacoes"], [])
            self.assertIn("Nenhum arquivo alterado", resumo["mensagem"])


if __name__ == "__main__":
    unittest.main()
