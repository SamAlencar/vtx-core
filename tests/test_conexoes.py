import json
import unittest

import yaml

from scripts.validar_conexoes import (
    SCHEMA_PATH,
    carregar_ferramentas,
    validar_manifesto,
)


class TestManifestosConexoes(unittest.TestCase):
    def setUp(self):
        self.ferramentas = carregar_ferramentas()

    def test_manifestos_do_repositorio_validos(self):
        for projeto in ("vtx-core", "plataforma-projetos"):
            with self.subTest(projeto=projeto):
                caminho = SCHEMA_PATH.parent / projeto / "conexoes.yaml"
                manifesto = yaml.safe_load(caminho.read_text(encoding="utf-8"))
                self.assertEqual(
                    validar_manifesto(manifesto, self.ferramentas, projeto), []
                )

    def test_referencia_de_segredo_nao_aceita_valor(self):
        manifesto = {
            "schema_version": 1,
            "projeto_id": "vtx-core",
            "conexoes": [{
                "id": "api-exemplo",
                "ferramenta_id": "github-mcp-server",
                "tipo": "api",
                "ambiente": "dev",
                "status": "planejada",
                "segredo_ref": "ghp_isto-nao-e-uma-referencia",
            }],
        }
        erros = validar_manifesto(manifesto, self.ferramentas, "vtx-core")
        self.assertTrue(any("segredo_ref" in erro for erro in erros))

    def test_propriedade_de_credencial_e_rejeitada(self):
        manifesto = {
            "schema_version": 1,
            "projeto_id": "vtx-core",
            "conexoes": [{
                "id": "api-exemplo",
                "ferramenta_id": "github-mcp-server",
                "tipo": "api",
                "ambiente": "dev",
                "status": "planejada",
                "token": "valor-ficticio",
            }],
        }
        erros = validar_manifesto(manifesto, self.ferramentas, "vtx-core")
        self.assertTrue(any("Additional properties" in erro for erro in erros))

    def test_ferramenta_precisa_existir_no_catalogo(self):
        manifesto = {
            "schema_version": 1,
            "projeto_id": "vtx-core",
            "conexoes": [{
                "id": "api-exemplo",
                "ferramenta_id": "ferramenta-inexistente",
                "tipo": "api",
                "ambiente": "dev",
                "status": "planejada",
            }],
        }
        erros = validar_manifesto(manifesto, self.ferramentas, "vtx-core")
        self.assertTrue(any("fora do catálogo" in erro for erro in erros))

    def test_ids_de_conexao_sao_unicos(self):
        item = {
            "id": "api-exemplo",
            "ferramenta_id": "github-mcp-server",
            "tipo": "api",
            "ambiente": "dev",
            "status": "planejada",
        }
        manifesto = {
            "schema_version": 1,
            "projeto_id": "vtx-core",
            "conexoes": [item, dict(item)],
        }
        erros = validar_manifesto(manifesto, self.ferramentas, "vtx-core")
        self.assertTrue(any("duplicado" in erro for erro in erros))

    def test_schema_version_e_projeto_sao_obrigatorios(self):
        erros = validar_manifesto({"conexoes": []}, self.ferramentas, "vtx-core")
        self.assertTrue(erros)


if __name__ == "__main__":
    unittest.main()
