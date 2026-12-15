import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/seguranca/lgpd-por-projeto.md"


class TestLgpdPorProjeto(unittest.TestCase):
    def test_documento_cobre_aceite_da_vtx_291(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        for termo in (
            "finalidade",
            "base legal",
            "retenção",
            "acesso",
            "checklist de execução e entrega",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, texto)

    def test_registro_por_projeto_e_modelo_preenchivel(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        for termo in (
            "3. Registro obrigatório por projeto",
            "3.1 Modelo preenchível",
            "Sistemas / país",
            "Aprovação / evidência",
            "Uma linha por categoria de dado e finalidade",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, texto)

    def test_portao_de_dados_pessoais_nao_e_contornado_por_ci_ou_silencio(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        self.assertIn("não iniciar o tratamento", texto)
        self.assertIn("a2 de samuel", texto)
        self.assertIn("silêncio", texto)
        self.assertIn("não substituem a2", texto)

    def test_retencao_nao_define_prazo_universal(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        self.assertIn("não inventa prazo padrão", texto)
        self.assertIn("por categoria e finalidade", texto)
        self.assertIn("ciclo máximo", texto)

    def test_acesso_e_ambiente_separados_por_menor_privilegio(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        for termo in (
            "menor privilégio",
            "dados sintéticos",
            "isolar dados entre clientes",
            "acesso excepcional",
            "revogar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, texto)

    def test_entrega_inclui_evidencia_e_pendencias(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        for termo in (
            "pacote de entrega ao cliente",
            "evidência técnica",
            "decisões a2",
            "pendências",
            "aceite/validação do controlador",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, texto)

    def test_incidentes_cobrem_comunicacao_e_retencao_regulatoria(self):
        texto = DOCUMENTO.read_text(encoding="utf-8").casefold()
        self.assertIn("três dias úteis", texto)
        self.assertIn("cinco anos", texto)
        self.assertIn("resolução cd/anpd nº 15/2024", texto)

    def test_referencia_ao_guia_geral_e_fontes_primarias(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        self.assertIn("[LGPD e compliance técnico](lgpd-compliance.md)", texto)
        self.assertIn("https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm", texto)
        self.assertIn("https://www.gov.br/anpd/", texto)


if __name__ == "__main__":
    unittest.main()
