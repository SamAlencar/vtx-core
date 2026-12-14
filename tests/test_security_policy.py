"""Contrato mínimo da política pública de reporte de vulnerabilidades."""
import unittest


class TestPoliticaSeguranca(unittest.TestCase):
    def test_politica_existe_e_define_fluxo_privado_sem_contato_inventado(self):
        caminho = __file__.rsplit("/", 1)[0] + "/../SECURITY.md"
        with open(caminho, encoding="utf-8") as arquivo:
            texto = arquivo.read()
        normalizado = texto.casefold()

        for secao in (
            "# política de segurança",
            "## escopo",
            "## como reportar",
            "## tratamento e divulgação",
            "## boa-fé e limites",
        ):
            self.assertIn(secao, normalizado)

        self.assertIn(
            "https://github.com/samalencar/vtx-core/security/advisories/new",
            normalizado,
        )
        self.assertIn("reporte privado de vulnerabilidade do github", normalizado)
        self.assertIn("não publique detalhes técnicos", normalizado)
        self.assertIn("não declara um endereço de e-mail", normalizado)
        self.assertIn("canal privado alternativo verificado", normalizado)
        self.assertIn("não há prazo de resposta", normalizado)

        # O documento não deve publicar e-mail, endereço fictício ou placeholder.
        self.assertNotIn("@", texto)
        self.assertNotIn("mailto:", normalizado)
        self.assertNotIn("security@example", normalizado)
        self.assertNotIn("contato@example", normalizado)
        self.assertNotIn("publicar detalhes", normalizado)


if __name__ == "__main__":
    unittest.main()
