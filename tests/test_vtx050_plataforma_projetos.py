"""Contrato da VTX-050: definição, triagem e PRD do piloto plataforma-projetos.

Verifica que a ficha de triagem segue o modelo do guia VTX-066, que a
classificação é SaaS + módulo de IA, e que o PRD cobre definição, triagem,
escopo do MVP aprovado, histórias, requisitos não funcionais e a decisão
A2-2026-009 do Samuel que concluiu a VTX-050.
"""

import os
import unittest

import yaml

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJETO = os.path.join(RAIZ, "projects", "plataforma-projetos")


def ler(*partes):
    with open(os.path.join(*partes), encoding="utf-8") as f:
        return f.read()


@unittest.skipUnless(
    os.path.exists(os.path.join(PROJETO, "ficha.md")),
    "ficha/PRD migrados em 2026-12-19 (VTX-187) para o repositório "
    "privado SamAlencar/plataforma-projetos; conteúdo conferido lá e "
    "no manifesto",
)
class TestVtx050(unittest.TestCase):
    def test_ficha_segue_modelo_da_triagem(self):
        texto = ler(PROJETO, "ficha.md")
        bloco = texto.split("```yaml", 1)[1].split("```", 1)[0]
        ficha = yaml.safe_load(bloco)
        for campo in (
            "projeto",
            "pedido",
            "objetivo_negocio",
            "usuario_principal",
            "tipo_principal",
            "modulos",
            "incerteza",
            "restricoes",
            "integracoes",
            "codigo_existente",
            "riscos_escalonar",
            "duvidas_para_samuel",
        ):
            self.assertIn(campo, ficha)
        self.assertEqual(ficha["projeto"], "plataforma-projetos")
        self.assertEqual(ficha["tipo_principal"], "sistema-web-saas")
        self.assertEqual(ficha["modulos"], ["agente-ia"])
        self.assertFalse(ficha["codigo_existente"])
        self.assertTrue(ficha["duvidas_para_samuel"])

    def test_prd_cobre_definicao_triagem_e_decisao(self):
        prd = ler(PROJETO, "docs", "produto", "PRD.md")
        for secao in (
            "## 1. Definição do projeto",
            "## 2. Triagem do tipo (guia VTX-066)",
            "## 5. Escopo do MVP aprovado",
            "## 6. Histórias de usuário (MoSCoW)",
            "## 7. Requisitos não funcionais",
            "## 10. Decisão do Samuel (portão da etapa 1) — aprovada",
        ):
            self.assertIn(secao, prd)
        self.assertIn("sistema-web-saas", prd)
        self.assertIn("aprovados por Samuel em 2026-12-16", prd)
        self.assertIn("A2-2026-009", prd)

    def test_links_do_prd_existem(self):
        for alvo in (
            os.path.join(PROJETO, "ficha.md"),
            os.path.join(PROJETO, "docs", "lacunas-vtx.md"),
            os.path.join(PROJETO, "conhecimento", "bim-ifc.md"),
            os.path.join(PROJETO, "conhecimento", "tekto-ferramentas.md"),
            os.path.join(
                RAIZ, "knowledge", "processos", "fluxos", "sistema-web-saas.md"
            ),
            os.path.join(
                RAIZ, "docs", "decisoes", "2026-12-11-decisoes-samuel.md"
            ),
        ):
            self.assertTrue(os.path.exists(alvo), alvo)


if __name__ == "__main__":
    unittest.main()
