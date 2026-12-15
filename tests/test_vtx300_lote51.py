"""VTX-300 lote 51: falhas de resolução não interrompem a validação."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote51(unittest.TestCase):
    def test_ciclo_simbolico_e_reportado_e_referencia_posterior_e_processada(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario) / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )
            (root / "docs/arquivo-valido.md").write_text(
                "Referência sintética.\n", encoding="utf-8"
            )
            primeiro = root / "docs/ciclo-a"
            segundo = root / "docs/ciclo-b"
            try:
                primeiro.symlink_to(segundo)
                segundo.symlink_to(primeiro)
            except (NotImplementedError, OSError) as erro:
                self.skipTest(f"links simbólicos indisponíveis: {erro}")

            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 51",
                        "referencias": [
                            "docs/ciclo-a",
                            "docs/arquivo-valido.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        nao_resoluveis = [
            erro for erro in erros if "referência inválida ou não resolvível" in erro
        ]
        self.assertEqual(len(nao_resoluveis), 1, erros)
        self.assertTrue(
            any(
                "referência inválida ou não resolvível: docs/ciclo-a" in erro
                for erro in nao_resoluveis
            ),
            erros,
        )
        self.assertFalse(
            any("referência quebrada: docs/arquivo-valido.md" in erro for erro in erros),
            erros,
        )

    def test_caminho_com_nul_e_reportado_e_referencia_posterior_e_processada(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario) / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )
            (root / "docs/arquivo-valido.md").write_text(
                "Referência sintética.\n", encoding="utf-8"
            )
            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 51",
                        "referencias": [
                            "docs/invalida\x00path",
                            "docs/arquivo-valido.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        nao_resoluveis = [
            erro for erro in erros if "referência inválida ou não resolvível" in erro
        ]
        self.assertEqual(len(nao_resoluveis), 1, erros)
        self.assertTrue(
            any(
                "referência inválida ou não resolvível: docs/invalida" in erro
                for erro in nao_resoluveis
            ),
            erros,
        )
        self.assertFalse(
            any("referência quebrada: docs/arquivo-valido.md" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
