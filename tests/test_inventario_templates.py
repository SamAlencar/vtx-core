"""Contrato do inventário dos quatro esqueletos e versionamento individual."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from validar_inventario_templates import carregar_inventario, validar


class TestInventarioTemplates(unittest.TestCase):
    def test_inventario_atual_confere_com_quatro_esqueletos_e_geridos(self):
        erros = validar(carregar_inventario())
        self.assertEqual(erros, [])

    def test_detecta_arquivo_novo_e_arquivo_removido(self):
        dados = carregar_inventario()
        item = dados["templates"]["api"]
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            pasta = raiz / "templates" / item["diretorio"]
            pasta.mkdir(parents=True)
            for caminho in item["arquivos_geridos"] + item["arquivos_versionados_individualmente"]:
                destino = pasta / caminho
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text("fixture\\n", encoding="utf-8")
            (pasta / "novo-arquivo.txt").write_text("novo\\n", encoding="utf-8")
            removido = item["arquivos_versionados_individualmente"][0]
            (pasta / removido).unlink()
            # A validação completa também consulta GERIDOS; a fixture reproduz
            # apenas a verificação de inventário sem depender do restante do repo.
            esperados = set(item["arquivos_geridos"] + item["arquivos_versionados_individualmente"])
            from validar_inventario_templates import arquivos_reais
            reais = arquivos_reais(pasta)
            self.assertEqual(reais - esperados, {"novo-arquivo.txt"})
            self.assertEqual(esperados - reais, {removido})

    def test_versoes_individuais_sao_semver_e_coerentes_com_manifesto(self):
        dados = carregar_inventario()
        for tipo, item in dados["templates"].items():
            versao = (RAIZ / "templates" / item["diretorio"] / "VERSION").read_text(encoding="utf-8").strip()
            self.assertRegex(versao, r"^(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)$")
            self.assertEqual(versao, item["versao"], tipo)


if __name__ == "__main__":
    unittest.main()
