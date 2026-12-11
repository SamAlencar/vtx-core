"""VTX-061: ressincronização dos arquivos geridos em repositórios de cliente já criados."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "sincronizar_regras.py"
BOOTSTRAP = RAIZ / "scripts" / "bootstrap_projeto.sh"
sys.path.insert(0, str(RAIZ / "scripts"))
from sincronizar_regras import GERIDOS


def _rodar(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


class TestSincronizarRegras(unittest.TestCase):
    def test_aplica_verifica_e_nao_toca_o_resto(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest / "README.md").write_text("cliente\n", encoding="utf-8")
            self.assertEqual(_rodar("--verificar", tmp).returncode, 1)
            r = _rodar(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            for rel in GERIDOS:
                self.assertEqual(
                    (dest / rel).read_bytes(), (RAIZ / rel).read_bytes(), rel
                )
                self.assertIn(f"atualizado: {rel}", r.stdout)
            self.assertEqual(_rodar("--verificar", tmp).returncode, 0)
            self.assertEqual(_rodar(tmp).stdout, "")
            alvo = dest / GERIDOS[0]
            alvo.write_text("editado no cliente\n", encoding="utf-8")
            r = _rodar("--verificar", tmp)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(r.stdout.strip(), f"desatualizado: {GERIDOS[0]}")
            self.assertEqual(alvo.read_text(encoding="utf-8"), "editado no cliente\n")
            self.assertEqual(_rodar(tmp).stdout.strip(), f"atualizado: {GERIDOS[0]}")
            self.assertEqual(
                (dest / "README.md").read_text(encoding="utf-8"), "cliente\n"
            )

    def test_entradas_invalidas(self):
        self.assertEqual(_rodar().returncode, 2)
        self.assertEqual(_rodar("/caminho/que/nao/existe").returncode, 2)
        self.assertEqual(_rodar(str(RAIZ)).returncode, 2)

    def test_recusa_link_para_fora_e_subpasta_do_vtx_core(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            tempfile.TemporaryDirectory() as fora,
        ):
            dest = Path(tmp)
            (dest / ".cursor").mkdir()
            (dest / ".cursor" / "rules").symlink_to(fora, target_is_directory=True)
            r = _rodar(tmp)
            self.assertEqual(r.returncode, 2)
            self.assertIn("link simbólico", r.stderr)
            self.assertEqual(list(Path(fora).iterdir()), [])
            self.assertFalse((dest / ".pre-commit-config.yaml").exists())
        self.assertEqual(_rodar(str(RAIZ / "templates" / "projeto")).returncode, 2)

    def test_bootstrap_usa_a_mesma_lista(self):
        texto = BOOTSTRAP.read_text(encoding="utf-8")
        self.assertIn("scripts/sincronizar_regras.py", texto)
        for rel in GERIDOS:
            self.assertNotIn(f'cp "$ROOT/{rel}"', texto, rel)


if __name__ == "__main__":
    unittest.main()
