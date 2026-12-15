"""Contratos opcionais de classe de uso e carga do catálogo VTX-300."""
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validar_catalogo import validar_uso

ESPERADOS = {
    "knowledge/operacao/contas-de-servico.md": ("operacional", "prioritaria_enxuta"),
    "knowledge/seguranca/auditoria-de-acessos.md": ("operacional", "prioritaria_enxuta"),
    "knowledge/seguranca/cofre-de-segredos.md": ("operacional", "prioritaria_enxuta"),
    "knowledge/seguranca/rotacao-de-segredos.md": ("operacional", "sob_demanda"),
    "knowledge/templates/projeto.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/engenharia/evals-de-ambiente.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/engenharia/golden-paths.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/engenharia/verificacao-rapida.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/retrospectiva.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/relatorio-gitleaks-vtx-core-2026-12-13.md": ("historico", "sob_demanda"),
}


class TestCatalogoUsoCarga(unittest.TestCase):
    def test_lote_quatorze_classifica_itens_com_gatilhos_e_exclusoes(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in ESPERADOS
        }
        self.assertEqual(set(registros), set(ESPERADOS))
        contagens = {"operacional": 0, "desenvolvimento": 0, "historico": 0}
        cargas = {"prioritaria_enxuta": 0, "sob_demanda": 0}
        for caminho, (classe, carga) in ESPERADOS.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                contagens[classe] += 1
                cargas[carga] += 1
        self.assertEqual(
            contagens, {"operacional": 4, "desenvolvimento": 5, "historico": 1}
        )
        self.assertEqual(cargas, {"prioritaria_enxuta": 3, "sob_demanda": 7})

    def test_classificacao_nao_altera_curadoria(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        for caminho in ESPERADOS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if "relatorio-gitleaks" in caminho:
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                    self.assertNotIn("maturidade", item)

    def test_registros_anteriores_sem_uso_continuam_validos(self):
        self.assertEqual(validar_uso({"caminho": "knowledge/legado.md"}), [])

    def test_rejeita_tipos_invalidos_sem_excecao(self):
        item = {
            "uso": {
                "classe": [],
                "carga": {},
                "criterio": "critério",
                "quando": "gatilho",
                "nao_carregar_por_padrao": "exclusão",
            }
        }
        erros = validar_uso(item)
        self.assertTrue(any("uso.classe inválida" in erro for erro in erros))
        self.assertTrue(any("uso.carga inválida" in erro for erro in erros))

    def test_rejeita_classe_e_carga_incompativeis(self):
        item = {
            "uso": {
                "classe": "historico",
                "carga": "prioritaria_enxuta",
                "criterio": "consulta histórica",
                "quando": "em auditoria",
                "nao_carregar_por_padrao": "fora da auditoria",
            }
        }
        self.assertTrue(
            any("deve ser sob_demanda" in erro for erro in validar_uso(item))
        )


if __name__ == "__main__":
    unittest.main()
