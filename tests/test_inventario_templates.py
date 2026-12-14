"""Contrato do inventário dos quatro esqueletos e versionamento individual."""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from validar_inventario_templates import carregar_inventario, comparar_arquivos, validar


class TestInventarioTemplates(unittest.TestCase):
    def test_inventario_atual_confere_com_quatro_esqueletos_e_geridos(self):
        erros = validar(carregar_inventario())
        self.assertEqual(erros, [])

    def test_detecta_arquivo_novo_e_arquivo_removido(self):
        esperados = {"VERSION", "README.md", "src/app.py"}
        reais = {"VERSION", "README.md", "src/main.py", "novo.txt"}
        novos, removidos = comparar_arquivos(esperados, reais)
        self.assertEqual(novos, {"src/main.py", "novo.txt"})
        self.assertEqual(removidos, {"src/app.py"})

    def test_versoes_individuais_sao_semver_e_coerentes_com_manifesto(self):
        dados = carregar_inventario()
        for tipo, item in dados["templates"].items():
            versao = (RAIZ / "templates" / item["diretorio"] / "VERSION").read_text(encoding="utf-8").strip()
            self.assertRegex(versao, r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
            self.assertEqual(versao, item["versao"], tipo)


if __name__ == "__main__":
    unittest.main()
