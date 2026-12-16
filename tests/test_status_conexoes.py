import unittest

from scripts.verificar_status_conexoes import resumir_manifesto


class TestVerificadorStatusConexoes(unittest.TestCase):
    def test_manifesto_vazio_nao_inventa_conexoes(self):
        linhas = resumir_manifesto(
            {"schema_version": 1, "projeto_id": "vtx-core", "conexoes": []}
        )
        self.assertEqual(linhas, ["vtx-core: nenhuma conexão declarada."])

    def test_resume_status_declarado_sem_resolver_segredo(self):
        manifesto = {
            "schema_version": 1,
            "projeto_id": "vtx-core",
            "conexoes": [
                {
                    "id": "z-api",
                    "ferramenta_id": "github-mcp-server",
                    "tipo": "api",
                    "ambiente": "dev",
                    "status": "planejada",
                    "segredo_ref": "env:EXEMPLO_TOKEN",
                },
                {
                    "id": "a-storage",
                    "ferramenta_id": "github-mcp-server",
                    "tipo": "storage",
                    "ambiente": "staging",
                    "status": "desativada",
                },
            ],
        }
        linhas = resumir_manifesto(manifesto)
        self.assertIn(
            "vtx-core: a-storage | storage | staging | status declarado: desativada",
            linhas,
        )
        self.assertIn(
            "vtx-core: z-api | api | dev | status declarado: planejada",
            linhas,
        )
        self.assertTrue(linhas[-1].startswith("vtx-core: total=2;"))
        self.assertFalse(any("EXEMPLO_TOKEN" in linha for linha in linhas))

    def test_nao_classifica_status_declarado_como_saude(self):
        linhas = resumir_manifesto(
            {
                "schema_version": 1,
                "projeto_id": "vtx-core",
                "conexoes": [
                    {
                        "id": "api",
                        "ferramenta_id": "github-mcp-server",
                        "tipo": "api",
                        "ambiente": "dev",
                        "status": "ativa",
                    }
                ],
            }
        )
        self.assertIn("status declarado: ativa", linhas[0])
        self.assertNotIn("saudável", " ".join(linhas))
        self.assertNotIn("conectada", " ".join(linhas))


if __name__ == "__main__":
    unittest.main()
