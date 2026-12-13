import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from backup import Repositorio, espelhar, ler_manifesto  # noqa: E402


def git(comando: list[str], cwd: Path | None = None) -> str:
    return subprocess.run(
        ["git", *comando], cwd=cwd, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.strip()


class TestBackup(unittest.TestCase):
    def test_espelha_e_valida_restauracao(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto = raiz / "origem.git"
            trabalho = raiz / "trabalho"
            destino = raiz / "backups"
            git(["init", "--bare", str(remoto)])
            git(["init", str(trabalho)])
            git(["config", "user.name", "Teste"], cwd=trabalho)
            git(["config", "user.email", "teste@example.invalid"], cwd=trabalho)
            (trabalho / "arquivo.txt").write_text("conteudo\n", encoding="utf-8")
            git(["add", "arquivo.txt"], cwd=trabalho)
            git(["commit", "-m", "inicial"], cwd=trabalho)
            git(["branch", "-M", "main"], cwd=trabalho)
            git(["tag", "v1.0"], cwd=trabalho)
            git(["remote", "add", "origin", str(remoto)], cwd=trabalho)
            git(["push", "-u", "origin", "main", "--tags"], cwd=trabalho)

            resultado = espelhar(Repositorio("teste", str(remoto)), destino)

            self.assertEqual(resultado["restauracao"], "validada")
            self.assertEqual(resultado["refs"], 2)
            self.assertTrue((destino / "teste.git" / "HEAD").exists())

    def test_manifesto_rejeita_nome_duplicado(self):
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            manifesto.write_text(
                "repo https://github.com/org/repo.git\n"
                "repo https://github.com/org/outro.git\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicado"):
                ler_manifesto(manifesto)


if __name__ == "__main__":
    unittest.main()
