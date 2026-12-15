import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from partida import diagnosticar, instalar_hook


class TestPlugPlay(unittest.TestCase):
    def test_partida_no_repositorio(self):
        self.assertEqual(diagnosticar(RAIZ), [])

    def test_partida_pasta_vazia(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertGreaterEqual(len(diagnosticar(Path(tmp))), 5)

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

    def test_roteador_e_mapa(self):
        self.assertIn("qa", (RAIZ / "knowledge/processos/roteador-de-papel.md").read_text())
        self.assertIn("Bitwarden", (RAIZ / "knowledge/operacao/contas-e-acessos.md").read_text())


if __name__ == "__main__":
    unittest.main()
