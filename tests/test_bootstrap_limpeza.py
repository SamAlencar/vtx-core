"""VTX: o bootstrap remove recursivamente apenas caches/artefatos reproduzíveis."""

from __future__ import annotations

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


if __name__ == "__main__":
    unittest.main()
