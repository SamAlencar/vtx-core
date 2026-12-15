"""VTX-300 lote 43: confina referências locais ao repositório."""

import re
import unittest
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"


def _tem_prefixo_windows(referencia: str) -> bool:
    """Detecta unidade Windows e formas usuais de caminho UNC."""
    if referencia.startswith(("\\\\", "//")):
        return True
    partes = PurePosixPath(referencia).parts
    return bool(partes and re.match(r"^[A-Za-z]:", partes[0]))


class TestVtx300Lote43(unittest.TestCase):
    def test_prefixos_de_unidade_e_unc_sao_rejeitados(self):
        casos_windows = (
            "C:/fora/arquivo.md",
            "z:relativo/arquivo.md",
            r"\\servidor\share\arquivo.md",
            "//servidor/share/arquivo.md",
        )
        for referencia in casos_windows:
            with self.subTest(referencia=referencia):
                self.assertTrue(_tem_prefixo_windows(referencia))

        self.assertFalse(_tem_prefixo_windows("docs/arquivo.md"))

    def test_referencias_dos_pendentes_sao_caminhos_locais_confinados(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        pendentes = [
            item
            for item in catalogo["documentos"]
            if item.get("curadoria") == "pendente"
        ]
        self.assertEqual(len(pendentes), 104)
        raiz = ROOT.resolve()

        for item in pendentes:
            caminho_documento = item["caminho"]
            referencias = item.get("referencias")
            with self.subTest(caminho=caminho_documento):
                self.assertIsInstance(referencias, list)
                self.assertTrue(referencias)
                self.assertEqual(len(referencias), len(set(referencias)))

                for referencia in referencias:
                    with self.subTest(referencia=referencia):
                        self.assertIsInstance(referencia, str)
                        self.assertTrue(referencia)
                        posix = PurePosixPath(referencia)
                        self.assertFalse(_tem_prefixo_windows(referencia))
                        self.assertFalse(posix.is_absolute())
                        self.assertEqual(posix.as_posix(), referencia)
                        self.assertNotIn("..", posix.parts)
                        self.assertNotIn("\\", referencia)
                        destino = (ROOT / Path(*posix.parts)).resolve()
                        self.assertTrue(destino.is_relative_to(raiz))
                        self.assertTrue(destino.is_file())


if __name__ == "__main__":
    unittest.main()
