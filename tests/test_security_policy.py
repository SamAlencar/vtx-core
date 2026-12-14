"""Contrato mínimo da política pública de reporte de vulnerabilidades."""
from pathlib import Path
import re
import unittest


RAIZ = Path(__file__).resolve().parents[1]
POLITICA = RAIZ / "SECURITY.md"


class TestPoliticaSeguranca(unittest.TestCase):
    def test_politica_existe_e_define_fluxo_privado_sem_contato_inventado(self):
        self.assertTrue(POLITICA.is_file())
        texto = POLITICA.read_text(encoding="utf-8")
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

        # Não introduzir e-mail, endereço fictício ou placeholder de contato.
        self.assertNotRegex(texto, r"(?i)mailto:")
        self.assertNotRegex(texto, r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}")
        self.assertNotRegex(texto, r"(?i)(seu[-_ ]?email|security@example|contato@example)")
        self.assertNotIn("publicar detalhes", normalizado)


if __name__ == "__main__":
    unittest.main()
