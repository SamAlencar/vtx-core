import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from partida import CHECAGENS, diagnosticar, instalar_hook, main


def _estrutura_minima(raiz):
    for caminho in CHECAGENS:
        destino = raiz / caminho
        if caminho in {".cursor/rules", ".github/prompts"}:
            destino.mkdir(parents=True, exist_ok=True)
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text("conteúdo sintético\n", encoding="utf-8")
    (raiz / ".githooks" / "pre-push").write_text(
        "#!/bin/sh\n# vtx-core VTX-225\nexit 0\n", encoding="utf-8"
    )


class TestPlugPlay(unittest.TestCase):
    def test_partida_no_repositorio(self):
        self.assertEqual(diagnosticar(RAIZ), [])

    def test_partida_pasta_vazia(self):
        with tempfile.TemporaryDirectory() as tmp:
            problemas = diagnosticar(Path(tmp))
            self.assertGreaterEqual(len(problemas), len(CHECAGENS))
            self.assertTrue(any("scripts/doctor.py" in p for p in problemas))
            self.assertTrue(any(".vscode/tasks.json" in p for p in problemas))

    def test_diagnostico_sem_git_e_python_antigo(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            _estrutura_minima(raiz)
            problemas = diagnosticar(
                raiz, localizar=lambda _nome: None, versao_python=(3, 11, 0)
            )
            self.assertTrue(any("Git não encontrado" in p for p in problemas))
            self.assertTrue(any("Python 3.12" in p for p in problemas))

    def test_instala_hook_e_preserva_executabilidade(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem = raiz / ".githooks" / "pre-push"
            origem.parent.mkdir()
            origem.write_text("#!/bin/sh\n# vtx-core VTX-225\nexit 0\n")
            hooks = raiz / ".git" / "hooks"
            respostas = [
                SimpleNamespace(returncode=1, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout=str(hooks), stderr=""),
            ]
            with patch("partida.subprocess.run", side_effect=respostas):
                destino = instalar_hook(raiz)
            self.assertEqual(destino.read_text(), origem.read_text())
            self.assertTrue(destino.stat().st_mode & 0o111)

    def test_reinstala_hook_proprio_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem = raiz / ".githooks" / "pre-push"
            origem.parent.mkdir()
            origem.write_text("#!/bin/sh\n# vtx-core VTX-225\nexit 0\n")
            hooks = raiz / ".git" / "hooks"
            hooks.mkdir(parents=True)
            (hooks / "pre-push").write_text("# vtx-core VTX-225\nversão antiga\n")
            respostas = [
                SimpleNamespace(returncode=1, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout=str(hooks), stderr=""),
            ]
            with patch("partida.subprocess.run", side_effect=respostas):
                destino = instalar_hook(raiz)
            self.assertEqual(destino.read_text(), origem.read_text())

    def test_nao_sobrescreve_hook_de_terceiros(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem = raiz / ".githooks" / "pre-push"
            origem.parent.mkdir()
            origem.write_text("# vtx-core VTX-225\n")
            hooks = raiz / ".git" / "hooks"
            hooks.mkdir(parents=True)
            destino = hooks / "pre-push"
            destino.write_text("# hook de terceiro\n")
            respostas = [
                SimpleNamespace(returncode=1, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout=str(hooks), stderr=""),
            ]
            with patch("partida.subprocess.run", side_effect=respostas):
                with self.assertRaisesRegex(RuntimeError, "não sobrescrevi"):
                    instalar_hook(raiz)
            self.assertEqual(destino.read_text(), "# hook de terceiro\n")

    def test_nao_sobrescreve_hook_binario_de_terceiros(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem = raiz / ".githooks" / "pre-push"
            origem.parent.mkdir()
            origem.write_text("# vtx-core VTX-225\n")
            hooks = raiz / ".git" / "hooks"
            hooks.mkdir(parents=True)
            destino = hooks / "pre-push"
            destino.write_bytes(b"\xff\xfe hook binario")
            respostas = [
                SimpleNamespace(returncode=1, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout=str(hooks), stderr=""),
            ]
            with patch("partida.subprocess.run", side_effect=respostas):
                with self.assertRaisesRegex(RuntimeError, "não sobrescrevi"):
                    instalar_hook(raiz)
            self.assertEqual(destino.read_bytes(), b"\xff\xfe hook binario")

    def test_respeita_core_hooks_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem = raiz / ".githooks" / "pre-push"
            origem.parent.mkdir()
            origem.write_text("# vtx-core VTX-225\n")
            resposta = SimpleNamespace(returncode=0, stdout=".hooks-custom\n", stderr="")
            with patch("partida.subprocess.run", return_value=resposta):
                with self.assertRaisesRegex(RuntimeError, "core.hooksPath"):
                    instalar_hook(raiz)

    def test_main_check_only_nao_instala_e_diz_proximo_passo(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            _estrutura_minima(raiz)
            chamadas = []

            def executar(comando, cwd, check):
                chamadas.append(comando)
                return SimpleNamespace(returncode=0)

            def instalar(_raiz):
                raise AssertionError("check-only não deve instalar hook")

            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main(
                    ["--check-only"], raiz=raiz, executar=executar, instalar=instalar
                )
            self.assertEqual(codigo, 0)
            self.assertEqual(len(chamadas), 1)
            self.assertTrue(chamadas[0][1].endswith("scripts/doctor.py"))
            self.assertIn("próximo passo", saida.getvalue())

    def test_main_instala_hook_apos_doctor_verde(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            _estrutura_minima(raiz)
            instalados = []

            def executar(_comando, cwd, check):
                return SimpleNamespace(returncode=0)

            def instalar(raiz_instalar):
                instalados.append(raiz_instalar)
                return raiz_instalar / ".git" / "hooks" / "pre-push"

            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main([], raiz=raiz, executar=executar, instalar=instalar)
            self.assertEqual(codigo, 0)
            self.assertEqual(instalados, [raiz])
            self.assertIn("hook pre-push instalado", saida.getvalue())
            self.assertIn("ambiente pronto", saida.getvalue())

    def test_main_doctor_vermelho_nao_instala_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            _estrutura_minima(raiz)

            def executar(_comando, cwd, check):
                return SimpleNamespace(returncode=2)

            def instalar(_raiz):
                raise AssertionError("doctor vermelho não deve instalar hook")

            with self.assertRaisesRegex(SystemExit, "Doctor encontrou problemas"):
                main([], raiz=raiz, executar=executar, instalar=instalar)

    def test_main_estrutura_incompleta_falha_antes_do_doctor(self):
        with tempfile.TemporaryDirectory() as tmp:
            def executar(_comando, cwd, check):
                raise AssertionError("estrutura incompleta não deve chamar o doctor")

            with self.assertRaisesRegex(SystemExit, "falta AGENTS.md"):
                main([], raiz=Path(tmp), executar=executar)

    def test_tarefa_de_abertura_do_editor(self):
        dados = json.loads((RAIZ / ".vscode" / "tasks.json").read_text(encoding="utf-8"))
        tarefa = dados["tasks"][0]
        self.assertEqual(tarefa["runOptions"]["runOn"], "folderOpen")
        self.assertEqual(tarefa["command"], "python3")
        self.assertEqual(tarefa["args"], ["scripts/partida.py"])
        self.assertEqual(tarefa["windows"]["command"], "py")
        self.assertEqual(tarefa["windows"]["args"], ["-3", "scripts/partida.py"])

    def test_roteador_e_mapa(self):
        self.assertIn("qa", (RAIZ / "knowledge/processos/roteador-de-papel.md").read_text())
        self.assertIn("Bitwarden", (RAIZ / "knowledge/operacao/contas-e-acessos.md").read_text())


if __name__ == "__main__":
    unittest.main()
