"""Formulários dinâmicos de concepção de UI (etapa 1.5, VTX-051).

Validação fail-closed, geração segura/acessível do HTML autônomo,
exemplo genérico válido cobrindo todos os blocos e contrato com o
fluxo (SOP etapa 1.5 e fluxo sistema-web-saas citam formulário e
artefato exportado no checklist de saída).
"""

import copy
import json
import unittest
from pathlib import Path

from scripts.formulario_concepcao_ui import (
    BLOCOS_CONCEPCAO_COMPLETA,
    ConfigInvalida,
    blocos_ausentes,
    gerar_html,
    validar_config,
)

ROOT = Path(__file__).resolve().parents[1]
EXEMPLO = ROOT / "knowledge/processos/concepcao-ui/exemplo-generico.json"
EXEMPLO_HTML = ROOT / "knowledge/processos/concepcao-ui/exemplo-generico.html"


def _config_minima():
    return {
        "versao": 1,
        "id": "teste",
        "titulo": "Teste",
        "descricao": "Descrição",
        "projeto": {
            "nome": "Projeto",
            "tipo": "sistema-web-saas",
            "objetivo": "Objetivo",
            "publico": "Público",
        },
        "secoes": [
            {
                "id": "navegacao",
                "bloco": "navegacao",
                "titulo": "Navegação",
                "descricao": "Menu e barra lateral",
                "objetivo": "Padrão único",
                "conceito_ux": "consistencia",
                "perguntas": [
                    {
                        "id": "menu",
                        "tipo": "escolha_unica",
                        "titulo": "Onde fica o menu?",
                        "obrigatoria": True,
                        "objetivo": "Fixar navegação",
                        "conceito_ux": "lei-de-jakob",
                        "opcoes": [
                            {"id": "lateral", "titulo": "Lateral", "descricao": "Barra lateral fixa."},
                            {"id": "topo", "titulo": "Topo", "descricao": "Menu horizontal."},
                        ],
                    }
                ],
            }
        ],
    }


class TestValidacaoFailClosed(unittest.TestCase):
    def _rejeita(self, config, trecho):
        with self.assertRaises(ConfigInvalida) as ctx:
            validar_config(config)
        self.assertTrue(
            any(trecho in erro for erro in ctx.exception.erros),
            f"esperava erro com {trecho!r}, veio {ctx.exception.erros}",
        )

    def test_config_minima_valida_e_blocos_ausentes_nomeados(self):
        config = _config_minima()
        self.assertIs(validar_config(config), config)
        ausentes = blocos_ausentes(config)
        self.assertIn("identidade-visual", ausentes)
        self.assertNotIn("navegacao", ausentes)

    def test_chave_desconhecida_rejeitada(self):
        config = _config_minima()
        config["surpresa"] = True
        self._rejeita(config, "chave desconhecida 'surpresa'")

    def test_tipo_e_conceito_desconhecidos_rejeitados(self):
        config = _config_minima()
        config["secoes"][0]["perguntas"][0]["tipo"] = "arrastar"
        self._rejeita(config, "tipo de pergunta desconhecido")
        config = _config_minima()
        config["secoes"][0]["perguntas"][0]["conceito_ux"] = "achismo"
        self._rejeita(config, "conceito_ux")

    def test_sem_objetivo_rejeitado(self):
        config = _config_minima()
        del config["secoes"][0]["perguntas"][0]["objetivo"]
        self._rejeita(config, "'objetivo' é obrigatório")

    def test_id_duplicado_e_opcao_sem_descricao_rejeitados(self):
        config = _config_minima()
        pergunta = copy.deepcopy(config["secoes"][0]["perguntas"][0])
        config["secoes"][0]["perguntas"].append(pergunta)
        self._rejeita(config, "id de pergunta duplicado")
        config = _config_minima()
        del config["secoes"][0]["perguntas"][0]["opcoes"][0]["descricao"]
        self._rejeita(config, "'descricao' é obrigatório")

    def test_cor_e_fonte_inseguras_rejeitadas(self):
        config = _config_minima()
        pergunta = config["secoes"][0]["perguntas"][0]
        pergunta["tipo"] = "cor"
        pergunta["opcoes"][0]["valor"] = "red; background:url(x)"
        pergunta["opcoes"][1]["valor"] = "#0b4ea2"
        self._rejeita(config, "hexadecimal #RRGGBB")
        pergunta["tipo"] = "fonte"
        pergunta["opcoes"][0]["valor"] = "Inter; } body{display:none"
        pergunta["opcoes"][1]["valor"] = "system-ui, sans-serif"
        self._rejeita(config, "família tipográfica simples")

    def test_escala_e_limites_de_selecao_rejeitados(self):
        config = _config_minima()
        pergunta = config["secoes"][0]["perguntas"][0]
        pergunta.update(
            tipo="escala", escala_min=5, escala_max=5,
            rotulo_min="pouco", rotulo_max="muito",
        )
        del pergunta["opcoes"]
        self._rejeita(config, "escala exige")
        config = _config_minima()
        pergunta = config["secoes"][0]["perguntas"][0]
        pergunta.update(tipo="escolha_multipla", minimo_selecoes=3, maximo_selecoes=2)
        self._rejeita(config, "maior que")
        # Mínimo impossível (acima do total de opções) e mínimo positivo
        # em pergunta opcional também são rejeitados (fail-closed).
        config = _config_minima()
        pergunta = config["secoes"][0]["perguntas"][0]
        pergunta.update(tipo="escolha_multipla", minimo_selecoes=99)
        self._rejeita(config, "maior que o total de opções")
        config = _config_minima()
        pergunta = config["secoes"][0]["perguntas"][0]
        pergunta.update(tipo="escolha_multipla", minimo_selecoes=1, obrigatoria=False)
        self._rejeita(config, "exige 'obrigatoria'")
        # versao booleana não passa por igualdade com 1.
        config = _config_minima()
        config["versao"] = True
        self._rejeita(config, "'versao' deve ser")


class TestGeracaoHtml(unittest.TestCase):
    def test_escape_xss_da_config(self):
        config = _config_minima()
        config["titulo"] = '<script>alert("x")</script>'
        config["secoes"][0]["perguntas"][0]["opcoes"][0]["titulo"] = '"><img src=x onerror=alert(1)>'
        pagina = gerar_html(config)
        self.assertNotIn('<script>alert("x")</script>', pagina)
        self.assertNotIn("<img src=x", pagina)
        self.assertIn("&lt;script&gt;", pagina)
        # JS gerado não usa innerHTML com dado da config.
        self.assertNotIn("innerHTML", pagina)

    def test_acessibilidade_e_exportacao_presentes(self):
        pagina = gerar_html(_config_minima())
        for trecho in (
            '<html lang="pt-BR">',
            'name="viewport"',
            "Pular para o formulário",
            "<fieldset",
            "<legend>",
            'for="p-menu-lateral"',
            ":focus-visible",
            "prefers-reduced-motion",
            'id="baixar-json"',
            'id="baixar-md"',
            'id="copiar-md"',
            "application/json",
            "text/markdown",
            "artefato de decisão",
            "gestor humano a partir do cliente",
        ):
            self.assertIn(trecho, pagina)
        # Sem dependência externa: nenhum recurso http(s) carregado.
        self.assertNotIn('src="http', pagina)
        self.assertNotIn('href="http', pagina)

    def test_todos_os_tipos_de_pergunta_renderizam(self):
        config = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        pagina = gerar_html(config)
        for tipo in (
            "escolha_unica", "escolha_multipla", "texto_livre", "escala",
            "cor", "fonte", "ordenacao",
        ):
            self.assertIn(f'data-tipo="{tipo}"', pagina)
        self.assertIn('type="color"', pagina)
        # Cor livre só entra no artefato se o gestor ajustar (sem padrão
        # disfarçado de decisão) e ajuda é ligada ao fieldset.
        self.assertIn("data-ajustada", pagina)
        self.assertIn("amostra-cor", pagina)
        self.assertIn("amostra-fonte", pagina)
        self.assertIn("Proposta A", pagina)
        self.assertIn("Prós:", pagina)
        self.assertIn("Riscos:", pagina)


class TestExemploEContratoFluxo(unittest.TestCase):
    def test_exemplo_generico_valido_cobre_todos_os_blocos(self):
        config = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        validar_config(config)
        self.assertEqual(blocos_ausentes(config), [])
        blocos = {secao["bloco"] for secao in config["secoes"]}
        self.assertEqual(blocos, set(BLOCOS_CONCEPCAO_COMPLETA))
        # Genérico: não é o piloto nem um cliente.
        texto = EXEMPLO.read_text(encoding="utf-8").lower()
        self.assertNotIn("plataforma-projetos", texto)
        self.assertIn("exemplo", texto)

    def test_html_de_exemplo_e_o_gerado_da_config(self):
        config = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        self.assertEqual(EXEMPLO_HTML.read_text(encoding="utf-8"), gerar_html(config))

    def test_guia_liga_blocos_a_conceito_e_objetivo(self):
        guia = (
            ROOT / "knowledge/processos/concepcao-ui-formularios.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "Nielsen",
            "carga cognitiva",
            "hierarquia visual",
            "consistência",
            "WCAG 2.2 AA",
            "Design centrado no usuário",
            "Jobs-to-be-done",
            "gestor humano",
            "artefato de decisão",
            "fail-closed",
            "scripts/formulario_concepcao_ui.py",
        ):
            self.assertIn(trecho.lower(), guia.lower())
        for bloco in BLOCOS_CONCEPCAO_COMPLETA:
            self.assertIn(f"`{bloco}`", guia)

    def test_fluxo_e_saas_exigem_formulario_e_artefato(self):
        sop = (
            ROOT / "knowledge/processos/fluxo-entre-agentes.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "formulário dinâmico de concepção",
            "concepcao-ui-formularios.md",
            "artefato de decisão exportado",
            "gestor humano",
        ):
            self.assertIn(trecho.lower(), sop.lower())
        saas = (
            ROOT / "knowledge/processos/fluxos/sistema-web-saas.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "formulário dinâmico de concepção",
            "artefato de decisão exportado",
            "concepcao-ui-formularios.md",
        ):
            self.assertIn(trecho.lower(), saas.lower())


if __name__ == "__main__":
    unittest.main()
