"""VTX-238: instruções do Copilot espelham as regras do Cursor (applyTo = globs)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
GLOBAL = RAIZ / ".github" / "copilot-instructions.md"

MAPA = {
    ".cursor/rules/assuntos/testes-api.mdc": ".github/instructions/testes-api.instructions.md",
    ".cursor/rules/assuntos/frontend-seguranca.mdc": ".github/instructions/frontend-seguranca.instructions.md",
    ".cursor/rules/stacks/comum.mdc": ".github/instructions/stack-comum.instructions.md",
    ".cursor/rules/stacks/typescript.mdc": ".github/instructions/stack-typescript.instructions.md",
    ".cursor/rules/stacks/react.mdc": ".github/instructions/stack-react.instructions.md",
    ".cursor/rules/stacks/react-native.mdc": ".github/instructions/stack-react-native.instructions.md",
    ".cursor/rules/stacks/python.mdc": ".github/instructions/stack-python.instructions.md",
    ".cursor/rules/papeis/planejamento.mdc": ".github/instructions/papel-planejamento.instructions.md",
    ".cursor/rules/papeis/execucao.mdc": ".github/instructions/papel-execucao.instructions.md",
}
LIMITE_LINHAS = 40


def _campo(texto: str, nome: str) -> str:
    m = re.search(rf'^{nome}:\s*"?([^"\n]+)"?\s*$', texto, re.MULTILINE)
    return m.group(1) if m else ""


class TestVscodeInstrucoes(unittest.TestCase):
    def test_global_curta_e_com_ponteiros(self):
        texto = GLOBAL.read_text(encoding="utf-8")
        self.assertLessEqual(len(texto.splitlines()), LIMITE_LINHAS)
        for trecho in ("AGENTS.md", "A0", "A3", "mesclar_pr.sh", "knowledge/INDEX.md"):
            self.assertIn(trecho, texto, trecho)
        self.assertTrue((RAIZ / "AGENTS.md").is_file())

    def test_nome_bate_com_o_mapa(self):
        mapa = (RAIZ / "knowledge" / "templates" / "vscode" / "README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(".github/copilot-instructions.md", mapa)
        self.assertTrue(GLOBAL.is_file())
        self.assertFalse((RAIZ / ".github" / "muse-instructions.md").exists())

    def test_apply_to_igual_ao_glob(self):
        for origem, destino in MAPA.items():
            with self.subTest(destino=destino):
                regra = (RAIZ / origem).read_text(encoding="utf-8")
                instrucao = (RAIZ / destino).read_text(encoding="utf-8")
                self.assertTrue(instrucao.startswith("---\n"), destino)
                self.assertTrue(_campo(instrucao, "name"), destino)
                self.assertTrue(_campo(instrucao, "description"), destino)
                self.assertEqual(
                    _campo(instrucao, "applyTo"), _campo(regra, "globs"), destino
                )
                self.assertLessEqual(len(instrucao.splitlines()), LIMITE_LINHAS, destino)

    def test_sem_referencia_a_superficie_do_cursor(self):
        for destino in MAPA.values():
            texto = (RAIZ / destino).read_text(encoding="utf-8")
            self.assertNotIn(".cursor/rules/", texto, destino)


if __name__ == "__main__":
    unittest.main()
