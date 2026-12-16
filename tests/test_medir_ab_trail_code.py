"""VTX-186: protocolo A/B do Trail-code conta chamadas/tokens sem inventar."""

from __future__ import annotations

import importlib.util
import stat
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = (
    RAIZ / "projects/sandbox-trail-code/scripts/medir_ab.py"
)
ESPEC = importlib.util.spec_from_file_location("medir_ab", SCRIPT)
medir_ab = importlib.util.module_from_spec(ESPEC)
ESPEC.loader.exec_module(medir_ab)


def _graft_falso(pasta: Path, cita_esperado: bool) -> Path:
    """Graft de mentira: ask cita (ou não) o esperado; skeleton é curto."""
    alvo = "scripts/alvo.py" if cita_esperado else "scripts/outro.py"
    falso = pasta / "graft-falso"
    falso.write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        "comando = sys.argv[1]\n"
        "if comando == 'build':\n"
        "    print('wiring: 3 nodes, 2 edges, 2 cards [python]')\n"
        "    print('parsed: 2 of 2 files (0 replayed from cache)')\n"
        "elif comando == 'ask':\n"
        f"    print('1. alvo · function  [symbol]\\n   {alvo}:L1-L2')\n"
        "elif comando == 'skeleton':\n"
        "    print('skeleton curto')\n",
        encoding="utf-8",
    )
    falso.chmod(falso.stat().st_mode | stat.S_IEXEC)
    return falso


def _corpus(pasta: Path) -> Path:
    corpus = pasta / "corpus"
    (corpus / "scripts").mkdir(parents=True)
    (corpus / "scripts/alvo.py").write_text(
        "def alvo():\n    return 1\n\n" + "# enchimento\n" * 50,
        encoding="utf-8",
    )
    (corpus / "scripts/outro.py").write_text(
        "def outro():\n    return alvo()\n", encoding="utf-8"
    )
    return corpus


class TestMedirAbTrailCode(unittest.TestCase):
    def test_sem_mapa_busca_e_leitura_integral(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = _corpus(Path(tmp))
            resultado = medir_ab.sem_mapa(
                corpus, "alvo", "scripts/alvo.py"
            )
            self.assertTrue(resultado["sucesso"])
            self.assertEqual(resultado["chamadas"], 2)
            completo = (corpus / "scripts/alvo.py").read_text(
                encoding="utf-8"
            )
            self.assertGreater(
                resultado["tokens"], medir_ab.tokens(completo)
            )

    def test_com_mapa_ask_e_skeleton_sem_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            corpus = _corpus(pasta)
            graft = _graft_falso(pasta, cita_esperado=True)
            resultado = medir_ab.com_mapa(
                str(graft),
                corpus,
                "onde fica o alvo",
                "alvo",
                "scripts/alvo.py",
            )
            self.assertTrue(resultado["sucesso"])
            self.assertFalse(resultado["fallback"])
            self.assertEqual(resultado["chamadas"], 2)
            sem = medir_ab.sem_mapa(corpus, "alvo", "scripts/alvo.py")
            self.assertLess(resultado["tokens"], sem["tokens"])

    def test_com_mapa_sem_citar_paga_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            corpus = _corpus(pasta)
            graft = _graft_falso(pasta, cita_esperado=False)
            resultado = medir_ab.com_mapa(
                str(graft),
                corpus,
                "onde fica o alvo",
                "alvo",
                "scripts/alvo.py",
            )
            self.assertTrue(resultado["fallback"])
            self.assertTrue(resultado["sucesso"])
            # 1 ask + busca e leitura do protocolo sem mapa.
            self.assertEqual(resultado["chamadas"], 3)

    def test_medir_totais_e_agregado(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            corpus = _corpus(pasta)
            graft = _graft_falso(pasta, cita_esperado=True)
            resultado = medir_ab.medir(
                str(graft),
                corpus,
                perguntas=[
                    ("onde fica o alvo", "alvo", "scripts/alvo.py")
                ],
            )
            self.assertEqual(resultado["totais"]["perguntas"], 1)
            self.assertEqual(
                resultado["totais"]["com_mapa"]["fallbacks"], 0
            )
            agregado = resultado["skeleton_agregado"]
            self.assertEqual(agregado["arquivos"], 2)
            self.assertLess(
                agregado["tokens_skeleton"],
                agregado["tokens_completo"],
            )

    def test_script_nao_usa_init_nem_deep(self):
        texto = SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn('"init"', texto)
        self.assertNotIn('"--deep"', texto)
        self.assertIn("DO_NOT_TRACK", texto)


if __name__ == "__main__":
    unittest.main()
