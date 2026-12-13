"""VTX-269: roteamento de verificações e resumo acionável."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.verificar import _raizes_node, verificar


class TestVerificacaoRapida(unittest.TestCase):
    def test_detecta_commit_staged_unstaged_untracked_e_resume_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            for relativo in ("scripts/exemplo.py", "templates/api/src/rota.ts", "docs/guia.md", "docs/novo.md"):
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text("# fixture\n", encoding="utf-8")
            pacote = raiz / "templates/api"
            (pacote / "src").mkdir(parents=True, exist_ok=True)
            (pacote / "package.json").write_text(
                json.dumps({"scripts": {"lint": "eslint .", "typecheck": "tsc --noEmit", "test": "vitest run"}}),
                encoding="utf-8",
            )
            (pacote / "node_modules").mkdir()
            (raiz / "tests").mkdir()
            (raiz / "tests/test_exemplo.py").write_text("import unittest\n", encoding="utf-8")
            comandos_git = {
                "commits": ["scripts/exemplo.py", "tests/test_exemplo.py", "templates/api/src/rota.ts", "backlog/projeto.yaml"],
                "unstaged": ["docs/guia.md"],
                "staged": ["templates/api/package.json"],
                "untracked": ["docs/novo.md"],
            }
            chamadas = []

            def runner(comando, **kwargs):
                chamadas.append((comando, kwargs["cwd"]))
                if comando[0] == "git":
                    if comando[1] == "ls-files":
                        chave = "untracked"
                    elif "--cached" in comando:
                        chave = "staged"
                    elif comando[-1] == "main...HEAD":
                        chave = "commits"
                    else:
                        chave = "unstaged"
                    return subprocess.CompletedProcess(comando, 0, "\n".join(comandos_git[chave]), "")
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
            self.assertEqual(
                set(resumo["arquivos_alterados"]),
                {arquivo for grupo in comandos_git.values() for arquivo in grupo},
            )
            areas = {item["area"] for item in resumo["verificacoes"]}
            self.assertTrue({"python", "python-testes", "typescript", "markdown", "backlog", "links"} <= areas)
            falha = next(item for item in resumo["verificacoes"] if item["status"] == "falhou")
            self.assertEqual(falha["erro"]["arquivo"], "scripts/exemplo.py")
            self.assertEqual(falha["erro"]["linha"], 7)
            self.assertIn("F401", falha["erro"]["causa"])
            self.assertTrue(resumo["proximos_comandos"])
            self.assertTrue(any(cmd[0] == "/fake/npm" for cmd, _ in chamadas))
            self.assertTrue(any("test_exemplo.py" in cmd for cmd, _ in chamadas if cmd[0] != "git"))

    def test_dependencia_markdown_ausente_nao_instala_e_roda_verificador_de_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "docs").mkdir()
            (raiz / "docs/guia.md").write_text("# Guia\n", encoding="utf-8")
            chamadas = []

            def runner(comando, **kwargs):
                chamadas.append(comando)
                if comando[0] == "git":
                    return subprocess.CompletedProcess(comando, 0, "docs/guia.md", "")
                return subprocess.CompletedProcess(comando, 0, "", "")

            codigo, resumo = verificar("main", raiz, runner, lambda _: None)
            self.assertEqual(codigo, 2)
            self.assertEqual(resumo["resultado"], "incompleto")
            markdown = next(item for item in resumo["verificacoes"] if item["area"] == "markdown")
            self.assertEqual(markdown["status"], "incompleto")
            self.assertIn("npm ci --ignore-scripts", markdown["proximo_comando"])
            self.assertTrue(any("scripts/verificar_links.py" in cmd for cmd in chamadas))

    def test_python_sem_teste_correspondente_fica_incompleto(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "scripts").mkdir()
            (raiz / "scripts/sem_teste.py").write_text("pass\n", encoding="utf-8")

            def runner(comando, **kwargs):
                if comando[0] == "git":
                    saida = "scripts/sem_teste.py" if comando[-1] == "main...HEAD" else ""
                    return subprocess.CompletedProcess(comando, 0, saida, "")
                return subprocess.CompletedProcess(comando, 0, "", "")

            codigo, resumo = verificar("main", raiz, runner, lambda nome: "/fake/ruff" if nome == "ruff" else None)
            self.assertEqual(codigo, 2)
            self.assertEqual(resumo["resultado"], "incompleto")
            teste = next(item for item in resumo["verificacoes"] if item["area"] == "python-testes")
            self.assertIn("nenhum teste correspondente", teste["erro"]["causa"])
            self.assertIn("tests/test_sem_teste.py", teste["proximo_comando"])

    def test_scripts_npm_ausentes_nao_sao_reportados_como_passou(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            pacote = raiz / "web"
            (pacote / "src").mkdir(parents=True)
            (pacote / "src/app.ts").write_text("export {};\n", encoding="utf-8")
            (pacote / "package.json").write_text('{"scripts":{"lint":"eslint ."}}', encoding="utf-8")
            (pacote / "node_modules").mkdir()

            def runner(comando, **kwargs):
                if comando[0] == "git":
                    saida = "web/src/app.ts" if comando[-1] == "main...HEAD" else ""
                    return subprocess.CompletedProcess(comando, 0, saida, "")
                return subprocess.CompletedProcess(comando, 0, "", "")

            codigo, resumo = verificar("main", raiz, runner, lambda nome: "/fake/npm" if nome == "npm" else None)
            self.assertEqual(codigo, 2)
            ausentes = [v for v in resumo["verificacoes"] if v["status"] == "incompleto"]
            self.assertTrue(any("typecheck" in v["erro"]["causa"] for v in ausentes))
            self.assertTrue(any("test" in v["erro"]["causa"] for v in ausentes))

    def test_busca_package_json_nao_sai_da_raiz_do_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "package.json").write_text('{"scripts":{"lint":"eslint ."}}', encoding="utf-8")
            raiz = base / "repo"
            (raiz / "src").mkdir(parents=True)
            self.assertEqual(_raizes_node(["src/app.ts"], raiz), [])

    def test_arquivos_excluidos_nao_entram_em_lint_ou_testes_por_arquivo(self):
        casos = (
            ("scripts/removido.py", "python"),
            ("docs/removido.md", "markdown"),
            ("src/removido.ts", "typescript"),
        )
        for arquivo, area in casos:
            with self.subTest(arquivo=arquivo), tempfile.TemporaryDirectory() as tmp:
                raiz = Path(tmp)
                chamadas = []

                def runner(comando, **kwargs):
                    chamadas.append(comando)
                    if comando[0] == "git":
                        saida = arquivo if comando[-1] == "main...HEAD" else ""
                        return subprocess.CompletedProcess(comando, 0, saida, "")
                    return subprocess.CompletedProcess(comando, 0, "", "")

                ferramentas = {
                    "ruff": "/fake/ruff",
                    "npm": "/fake/npm",
                    "markdownlint-cli2": "/fake/markdownlint-cli2",
                }
                codigo, resumo = verificar("main", raiz, runner, ferramentas.get)
                self.assertEqual(codigo, 0, resumo)
                self.assertEqual(resumo["arquivos_alterados"], [arquivo])
                comandos = [cmd for cmd in chamadas if cmd[0] != "git"]
                if area == "markdown":
                    self.assertTrue(any("scripts/verificar_links.py" in cmd for cmd in comandos))
                    self.assertFalse(any(cmd[0] == "/fake/markdownlint-cli2" for cmd in comandos))
                else:
                    self.assertEqual(comandos, [])

    def test_sem_arquivos_alterados_nao_roda_comandos(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            def runner(comando, **kwargs):
                return subprocess.CompletedProcess(comando, 0, "", "")

            codigo, resumo = verificar("main", raiz, runner, lambda _: None)
            self.assertEqual(codigo, 0)
            self.assertEqual(resumo["resultado"], "passou")
            self.assertEqual(resumo["verificacoes"], [])
            self.assertIn("Nenhum arquivo alterado", resumo["mensagem"])


if __name__ == "__main__":
    unittest.main()
