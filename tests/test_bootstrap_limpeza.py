"""VTX: o bootstrap remove recursivamente apenas caches/artefatos reproduzíveis."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TIPOS = {
    "python": "projeto",
    "web": "web-next",
    "site": "site",
    "api": "api",
}
DIRETORIOS_DESCARTAVEIS = {
    "node_modules", ".next", "out", "dist", "build", "coverage",
    ".lighthouseci", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".cache", "__pycache__", ".turbo", ".parcel-cache", ".svelte-kit",
    ".astro", ".nyc_output", "playwright-report", "test-results",
}


def _ignorar(_diretorio: str, nomes: list[str]) -> set[str]:
    return {nome for nome in nomes if nome in {".git", ".venv", "node_modules", "__pycache__"}}


class TestLimpezaBootstrap(unittest.TestCase):
    def test_remove_caches_recursivos_dos_quatro_tipos_sem_alterar_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            copia = Path(tmp) / "vtx-core"
            shutil.copytree(RAIZ, copia, ignore=_ignorar)

            casos = {
                "projeto": ("src/__pycache__", "tests/.pytest_cache", "dist"),
                "web-next": ("app/.next", "packages/demo/node_modules", "src/.turbo"),
                "site": ("app/.cache", "coverage", ".lighthouseci"),
                "api": ("src/__pycache__", "packages/api/dist", "tests/test-results"),
            }
            for template, diretorios in casos.items():
                raiz_template = copia / "templates" / template
                for relativo in diretorios:
                    (raiz_template / relativo).mkdir(parents=True, exist_ok=True)
                    (raiz_template / relativo / "artefato.tmp").write_text("descartável", encoding="utf-8")
                (raiz_template / "src").mkdir(parents=True, exist_ok=True)
                (raiz_template / "src" / "modulo.pyc").write_bytes(b"bytecode")
                (raiz_template / "src" / "tsconfig.tsbuildinfo").write_text("cache", encoding="utf-8")
                (raiz_template / "MANTER.txt").write_text("conteúdo do template", encoding="utf-8")

            for tipo, template in TIPOS.items():
                with self.subTest(tipo=tipo):
                    destino = Path(tmp) / f"gerado-{tipo}"
                    resultado = subprocess.run(
                        ["bash", str(copia / "scripts/bootstrap_projeto.sh"),
                         "--tipo", tipo, f"demo-{tipo}", str(destino)],
                        cwd=copia, capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
                    encontrados = [
                        path.relative_to(destino).as_posix()
                        for path in destino.rglob("*")
                        if path.is_dir() and path.name in DIRETORIOS_DESCARTAVEIS
                    ]
                    arquivos = [
                        path.relative_to(destino).as_posix()
                        for path in destino.rglob("*")
                        if path.is_file() and (
                            path.suffix in {".pyc", ".pyo", ".tsbuildinfo"}
                            or path.name == ".DS_Store"
                        )
                    ]
                    self.assertEqual(encontrados, [], f"diretórios residuais: {encontrados}")
                    self.assertEqual(arquivos, [], f"arquivos residuais: {arquivos}")
                    self.assertTrue((destino / "MANTER.txt").is_file())
                    self.assertTrue((destino / "package-lock.json").is_file() if tipo in {"web", "site", "api"} else True)

            # A limpeza atua apenas no destino: os artefatos de origem continuam intactos.
            for template, diretorios in casos.items():
                for relativo in diretorios:
                    self.assertTrue((copia / "templates" / template / relativo).is_dir())

    def test_nao_vaza_artefato_local_e_recusa_destino_interno(self):
        # VTX-061 (2026-12-17), só sintético: a cópia é da árvore de
        # trabalho do template, então .env local, .git aninhado, .venv,
        # FIFO e link para fora vazavam para o cliente; destino dentro do
        # vtx-core só era recusado depois da cópia, já poluindo a subpasta.
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            copia = raiz / "vtx-core"
            shutil.copytree(RAIZ, copia, ignore=_ignorar)
            template = copia / "templates" / "projeto"
            fora = raiz / "fora.txt"
            fora.write_text("não vazar\n", encoding="utf-8")

            (template / ".env").write_text("SEGREDO_SINTETICO=1\n", encoding="utf-8")
            (template / ".env.local").write_text("SEGREDO_SINTETICO=2\n", encoding="utf-8")
            (template / ".envrc").write_text("SEGREDO_SINTETICO=4\n", encoding="utf-8")
            (template / ".ENV").write_text("SEGREDO_SINTETICO=5\n", encoding="utf-8")
            (template / "local.env").write_text("SEGREDO_SINTETICO=6\n", encoding="utf-8")
            (template / ".ENVRC").write_text("SEGREDO_SINTETICO=7\n", encoding="utf-8")
            (template / ".envrc.local").write_text(
                "SEGREDO_SINTETICO=8\n", encoding="utf-8"
            )
            (template / "foo.ENV").write_text("SEGREDO_SINTETICO=9\n", encoding="utf-8")
            # Backup de editor/variante com sufixo também é valor local.
            for nome in (".env~", ".envrc~", "prod.env.bak", "prod.env.local"):
                (template / nome).write_text("SEGREDO_SINTETICO=10\n", encoding="utf-8")
            (template / "local.env.example").write_text(
                "EXEMPLO=\n", encoding="utf-8"
            )
            (template / ".npmrc").write_text(
                "registry=https://exemplo.invalid/\n", encoding="utf-8"
            )
            (template / "sub").mkdir(exist_ok=True)
            (template / "sub" / ".env.production").write_text(
                "SEGREDO_SINTETICO=3\n", encoding="utf-8"
            )
            (template / "sub" / ".env.example").write_text(
                "EXEMPLO=\n", encoding="utf-8"
            )
            (template / ".git").mkdir()
            (template / ".git" / "config").write_text(
                "remoto-do-template\n", encoding="utf-8"
            )
            (template / "sub" / ".git").write_text(
                "gitdir: /fora/do/cliente\n", encoding="utf-8"
            )
            (template / ".venv" / "bin").mkdir(parents=True)
            (template / ".venv" / "bin" / "python").write_text(
                "local\n", encoding="utf-8"
            )
            (template / "atalho-fora.txt").symlink_to(fora)
            (template / "atalho-quebrado.txt").symlink_to(raiz / "nao-existe.txt")
            (template / "atalho-readme.md").symlink_to("README.md")
            if hasattr(os, "mkfifo"):
                os.mkfifo(template / "fila")

            destino = raiz / "gerado"
            resultado = subprocess.run(
                ["bash", str(copia / "scripts/bootstrap_projeto.sh"),
                 "demo-limpo", str(destino)],
                cwd=copia, capture_output=True, text=True, check=False,
            )
            self.assertEqual(
                resultado.returncode, 0, resultado.stdout + resultado.stderr
            )
            for relativo in (
                ".env", ".env.local", ".envrc", ".ENV", "local.env",
                ".ENVRC", ".envrc.local", "foo.ENV",
                ".env~", ".envrc~", "prod.env.bak", "prod.env.local",
                "sub/.env.production", "sub/.git",
                ".venv", "atalho-fora.txt", "atalho-quebrado.txt", "fila",
            ):
                self.assertFalse((destino / relativo).exists(), relativo)
                self.assertFalse((destino / relativo).is_symlink(), relativo)
            self.assertTrue((destino / ".env.example").is_file())
            self.assertTrue((destino / "local.env.example").is_file())
            # .npmrc fica de propósito: pode ser configuração legítima de
            # registro, sem valor local por definição do template.
            self.assertTrue((destino / ".npmrc").is_file())
            self.assertTrue((destino / "sub" / ".env.example").is_file())
            self.assertTrue((destino / "atalho-readme.md").is_symlink())
            self.assertEqual(fora.read_text(encoding="utf-8"), "não vazar\n")
            # O .git do cliente é o git init novo, sem o remoto do template.
            config = destino / ".git" / "config"
            self.assertTrue(config.is_file())
            self.assertNotIn("remoto-do-template", config.read_text(encoding="utf-8"))

            # Destino dentro do vtx-core: recusa antes de criar/copiar.
            interno = copia / "gerado-interno"
            resultado = subprocess.run(
                ["bash", str(copia / "scripts/bootstrap_projeto.sh"),
                 "demo-interno", str(interno)],
                cwd=copia, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(resultado.returncode, 0)
            self.assertIn("dentro do vtx-core", resultado.stderr)
            self.assertFalse(interno.exists())

            vazia = copia / "pasta-vazia"
            vazia.mkdir()
            atalho = raiz / "atalho-interno"
            atalho.symlink_to(vazia, target_is_directory=True)
            resultado = subprocess.run(
                ["bash", str(copia / "scripts/bootstrap_projeto.sh"),
                 "demo-interno", str(atalho)],
                cwd=copia, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(resultado.returncode, 0)
            self.assertEqual(list(vazia.iterdir()), [])

            # Nome que é só ponto/traço não vira projeto.
            destino = raiz / "gerado-nome"
            resultado = subprocess.run(
                ["bash", str(copia / "scripts/bootstrap_projeto.sh"),
                 "..", str(destino)],
                cwd=copia, capture_output=True, text=True, check=False,
            )
            self.assertEqual(resultado.returncode, 2)
            self.assertFalse(destino.exists())


if __name__ == "__main__":
    unittest.main()
