import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_catalogo import validar


class TestCatalogoCoringa(unittest.TestCase):
    def test_catalogo_real_valido(self):
        import yaml
        dados = yaml.safe_load((RAIZ / "knowledge/ferramentas/recursos.yaml").read_text())
        self.assertEqual(validar(dados["recursos"]), [])

    def test_adotado_sem_licenca_recusa(self):
        recurso = {"id": "x", "nome": "X", "link": "https://example.com",
                   "licenca": "não declarada", "status": "adotado",
                   "uso_agentes": "uso", "riscos": "risco",
                   "responsavel": "orquestrador", "revisado_em": "2026-12-12"}
        for licenca in ["não declarada", "sem licença declarada",
                        "desconhecida", "source-available"]:
            with self.subTest(licenca=licenca):
                recurso["licenca"] = licenca
                self.assertTrue(validar([recurso]))

    def test_protocolo_e_prompt_existem(self):
        protocolo = (RAIZ / "knowledge/processos/busca-de-repositorios.md").read_text()
        for termo in ["search-first", "A2", "licença", "pin"]:
            self.assertIn(termo, protocolo)
        self.assertTrue((RAIZ / ".github/prompts/buscar-repositorio.prompt.md").exists())
        self.assertTrue((RAIZ / "knowledge/ferramentas/versoes-pinadas.md").exists())


if __name__ == "__main__":
    unittest.main()
