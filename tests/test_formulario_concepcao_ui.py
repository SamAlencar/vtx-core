"""Formulários dinâmicos de concepção de UI (etapa 1.5, VTX-051).

Validação fail-closed, geração segura/acessível do HTML autônomo,
exemplo genérico válido cobrindo todos os blocos e contrato com o
fluxo (SOP etapa 1.5 e fluxo sistema-web-saas citam formulário e
artefato exportado no checklist de saída).
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.formulario_concepcao_ui import (
    BLOCOS_CONCEPCAO_COMPLETA,
    TIPOS_TRIAGEM,
    ConfigInvalida,
    aplicar_direcionamento,
    blocos_ausentes,
    config_da_etapa,
    etapas_do_assistente,
    gerar_html,
    main,
    regras_do_assistente,
    validar_config,
    validar_descoberta,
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
            'id="copiar-json"',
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

    def test_exportacao_robusta_sem_download(self):
        # Regressão 2026-12-17: em webview/iframe o download via blob é
        # bloqueado em silêncio; exportar precisa exibir o conteúdo na
        # página e copiar JSON/Markdown, sem afirmar sucesso incondicional.
        pagina = gerar_html(_config_minima())
        for trecho in (
            'id="exportacao-manual"',
            'id="conteudo-exportado" readonly',
            'id="selecionar-exportado"',
            "mostrarConteudo(nome,conteudo)",
            "copiarConteudo(nome,conteudo,rotulo)",
            "ok=document.execCommand",
            "Se o arquivo não baixar neste aparelho",
            "copie o conteúdo exibido abaixo",
        ):
            self.assertIn(trecho, pagina)
        self.assertNotIn('status("JSON exportado', pagina)
        self.assertNotIn('status("Markdown exportado', pagina)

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
            "nunca responde pelo cliente",
        ):
            self.assertIn(trecho.lower(), " ".join(sop.lower().split()))
        saas = (
            ROOT / "knowledge/processos/fluxos/sistema-web-saas.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "formulário dinâmico de concepção",
            "artefato de decisão exportado",
            "concepcao-ui-formularios.md",
        ):
            self.assertIn(trecho.lower(), saas.lower())


class TestDescobertaEmEtapas(unittest.TestCase):
    """Insight de Samuel (2026-12-16 23:12): descoberta em múltiplos
    formulários em etapas antes do HTML final, do simples ao profundo,
    com respostas direcionando a próxima etapa e a configuração final."""

    EXEMPLO_DESC = ROOT / "knowledge/processos/concepcao-ui/exemplo-descoberta-etapas.json"
    EXEMPLO_RESP = ROOT / "knowledge/processos/concepcao-ui/exemplo-descoberta-respostas.json"
    EXEMPLO_RESP_APROF = (
        ROOT
        / "knowledge/processos/concepcao-ui/exemplo-descoberta-respostas-aprofundamento.json"
    )

    def _descoberta(self):
        return json.loads(self.EXEMPLO_DESC.read_text(encoding="utf-8"))

    def _respostas(self):
        # Só o artefato da triagem: gerar a etapa seguinte não pode exigir
        # resposta de etapa que ainda não aconteceu.
        return [json.loads(self.EXEMPLO_RESP.read_text(encoding="utf-8"))]

    def _respostas_todas(self):
        return [
            *self._respostas(),
            json.loads(self.EXEMPLO_RESP_APROF.read_text(encoding="utf-8")),
        ]

    def test_exemplo_generico_etapas_validas_e_triagem_simples(self):
        descoberta = self._descoberta()
        validar_descoberta(descoberta)
        self.assertEqual(
            [e["id"] for e in descoberta["etapas"]],
            ["triagem", "aprofundamento", "direcionamento"],
        )
        for etapa in descoberta["etapas"]:
            self.assertTrue(etapa["criterio_saida"])
            self.assertTrue(etapa["objetivo"])
        triagem = descoberta["etapas"][0]
        tipos = {p["tipo"] for s in triagem["secoes"] for p in s["perguntas"]}
        self.assertTrue(tipos <= TIPOS_TRIAGEM)
        self.assertIn("sim_nao", tipos)
        texto = self.EXEMPLO_DESC.read_text(encoding="utf-8").lower()
        self.assertNotIn("plataforma-projetos", texto)

    def test_direcionamento_com_trilha_auditavel(self):
        descoberta, respostas = self._descoberta(), self._respostas()
        resultado = aplicar_direcionamento(descoberta, self._respostas_todas())
        # Etapa seguinte direcionada: sem referências some a pergunta de
        # detalhe; sem marca entra o aprofundamento de identidade.
        etapa2 = config_da_etapa(descoberta, "aprofundamento", respostas)
        ids2 = {p["id"] for s in etapa2["secoes"] for p in s["perguntas"]}
        self.assertNotIn("referencias-detalhe", ids2)
        self.assertIn("territorio-visual", ids2)
        # Final direcionado: celular exclui densidade, com motivo nomeado.
        final = resultado["configuracao_final"]
        ids_final = {p["id"] for s in final["secoes"] for p in s["perguntas"]}
        self.assertNotIn("densidade", ids_final)
        self.assertIn("personalizacao", ids_final)
        removidos = {r["id"]: r["motivo"] for r in resultado["removidos_final"]}
        self.assertIn("celular", removidos["densidade"])
        # Trilha registra regra disparada e não disparada, com a resposta.
        trilha = {t["regra"]: t for t in resultado["trilha"]}
        self.assertTrue(trilha["celular-excluir-densidade-densa"]["disparou"])
        self.assertFalse(trilha["sem-ferramentas-excluir-secao"]["disparou"])
        self.assertEqual(trilha["celular-excluir-densidade-densa"]["resposta"], "sim")

    def test_fail_closed_regra_invalida_e_resposta_ausente(self):
        descoberta = self._descoberta()
        descoberta["etapas"][0]["regras"][0]["quando"]["pergunta"] = "nao-existe"
        with self.assertRaises(ConfigInvalida):
            validar_descoberta(descoberta)
        descoberta = self._descoberta()
        descoberta["etapas"][0]["regras"][0]["alvo"] = "secao-fantasma"
        descoberta["etapas"][0]["regras"][0]["escopo"] = "final"
        with self.assertRaises(ConfigInvalida):
            validar_descoberta(descoberta)
        # Triagem com pergunta profunda é rejeitada: simples primeiro.
        descoberta = self._descoberta()
        descoberta["etapas"][0]["secoes"][0]["perguntas"][0]["tipo"] = "texto_livre"
        with self.assertRaises(ConfigInvalida):
            validar_descoberta(descoberta)
        # Sem resposta, direcionamento não adivinha pelo cliente.
        with self.assertRaises(ConfigInvalida):
            aplicar_direcionamento(self._descoberta(), [{"respostas": []}])
        # Etapa seguinte sem as respostas anteriores também é fail-closed:
        # gerar sem direcionamento seria o formulário isolado de novo.
        with self.assertRaises(ConfigInvalida):
            config_da_etapa(self._descoberta(), "aprofundamento")
        # Resposta fora do domínio ou de pergunta desconhecida não direciona.
        respostas = self._respostas_todas()
        respostas[0]["respostas"][0]["resposta"] = {"id": "talvez"}
        with self.assertRaises(ConfigInvalida):
            aplicar_direcionamento(self._descoberta(), respostas)
        with self.assertRaises(ConfigInvalida):
            aplicar_direcionamento(
                self._descoberta(),
                [*self._respostas_todas(), {"respostas": [{"id": "fantasma", "resposta": "sim"}]}],
            )

    def test_resposta_multipla_e_ordenacao_fora_dos_limites_rejeitada(self):
        # Artefato editado à mão não pode contornar os limites que o HTML
        # impõe: territorio-visual aceita de 1 a 3 seleções sem repetição.
        for resposta in (
            [{"id": "confianca"}, {"id": "confianca"}],
            [{"id": opcao} for opcao in
             ("confianca", "agilidade", "acolhimento", "precisao")],
        ):
            respostas = self._respostas_todas()
            for item in respostas[1]["respostas"]:
                if item["id"] == "territorio-visual":
                    item["resposta"] = resposta
            with self.assertRaises(ConfigInvalida):
                aplicar_direcionamento(self._descoberta(), respostas)
        # Ordenação só vale como permutação completa das opções.
        descoberta = self._descoberta()
        descoberta["etapas"][2]["secoes"][0]["perguntas"].append({
            "id": "prioridade", "tipo": "ordenacao",
            "titulo": "Ordene as prioridades", "obrigatoria": True,
            "objetivo": "Priorizar", "conceito_ux": "lei-de-miller",
            "opcoes": [
                {"id": "rapidez", "titulo": "Rapidez", "descricao": "Entregar antes."},
                {"id": "qualidade", "titulo": "Qualidade", "descricao": "Errar menos."},
            ],
        })
        for resposta in (["rapidez"], ["rapidez", "rapidez"]):
            respostas = self._respostas_todas()
            respostas.append({"respostas": [{"id": "prioridade", "resposta": resposta}]})
            with self.assertRaises(ConfigInvalida):
                aplicar_direcionamento(descoberta, respostas)
        respostas = self._respostas_todas()
        respostas.append(
            {"respostas": [{"id": "prioridade", "resposta": ["qualidade", "rapidez"]}]}
        )
        aplicar_direcionamento(descoberta, respostas)
        # Abaixo do mínimo também é recusado (não só repetição/máximo).
        descoberta_min = self._descoberta()
        for etapa in descoberta_min["etapas"]:
            for secao in etapa["secoes"]:
                for pergunta in secao["perguntas"]:
                    if pergunta["id"] == "territorio-visual":
                        pergunta["minimo_selecoes"] = 3
                        pergunta["maximo_selecoes"] = 3
        respostas = self._respostas_todas()
        for item in respostas[1]["respostas"]:
            if item["id"] == "territorio-visual":
                item["resposta"] = [{"id": "confianca"}]
        with self.assertRaises(ConfigInvalida):
            aplicar_direcionamento(descoberta_min, respostas)
        # Item aninhado/não textual é erro nomeado, não TypeError da CLI:
        # artefato editado à mão com lista dentro da lista (revisor).
        for pid, resposta in (
            ("territorio-visual", [["confianca"]]),
            ("prioridade", [["rapidez"], "qualidade"]),
        ):
            respostas = self._respostas_todas()
            if pid == "prioridade":
                respostas.append({"respostas": [{"id": pid, "resposta": resposta}]})
            else:
                for item in respostas[1]["respostas"]:
                    if item["id"] == pid:
                        item["resposta"] = resposta
            with self.assertRaises(ConfigInvalida):
                aplicar_direcionamento(descoberta, respostas)

    def test_cli_json_estrito_sem_chave_duplicada_nan_ou_aninhamento(self):
        # json.loads padrão aceitaria os três em silêncio (último valor
        # vence; NaN/Infinity não são JSON; aninhamento derruba a CLI).
        casos = (
            '{"versao": 1, "versao": 1}',
            '{"versao": NaN}',
            '{"versao": Infinity}',
            "[" * 20000 + "]" * 20000,
        )
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "config.json"
            for conteudo in casos:
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(main([str(caminho), "--validar"]), 2, conteudo[:40])

    def test_sim_nao_renderiza_e_fluxo_cita_etapas(self):
        pagina = gerar_html(config_da_etapa(self._descoberta(), "triagem"))
        self.assertIn('data-tipo="sim_nao"', pagina)
        self.assertIn('value="sim"', pagina)
        self.assertIn('value="nao"', pagina)
        guia = (ROOT / "knowledge/processos/concepcao-ui-formularios.md").read_text(encoding="utf-8")
        for trecho in (
            "divulgação progressiva",
            "funil de perguntas",
            "triagem",
            "aprofundamento",
            "direcionamento",
            "trilha",
            "critério de saída",
        ):
            self.assertIn(trecho.lower(), guia.lower())
        sop = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        self.assertIn("descoberta em etapas", sop.lower())
        saas = (ROOT / "knowledge/processos/fluxos/sistema-web-saas.md").read_text(encoding="utf-8")
        self.assertIn("descoberta em etapas", saas.lower())


class TestAssistenteEmEtapasHtml(unittest.TestCase):
    """Insight de Samuel (2026-12-17): o formulário HTML também é em
    etapas, para ser mais personalizável — cada etapa personaliza a
    seguinte (visual e ferramentas), com voltar/avançar, progresso,
    validação por etapa, prévia viva e trilha auditável na exportação."""

    def _config_duas_secoes(self):
        config = _config_minima()
        config["secoes"].insert(0, {
            "id": "identidade", "bloco": "identidade-visual",
            "titulo": "Identidade", "descricao": "Cor principal",
            "objetivo": "Identidade legível", "conceito_ux": "wcag-acessibilidade",
            "perguntas": [{
                "id": "cor-principal", "tipo": "cor", "titulo": "Cor principal?",
                "obrigatoria": True, "objetivo": "Fixar cor",
                "conceito_ux": "hierarquia-visual",
                "opcoes": [
                    {"id": "azul", "titulo": "Azul", "descricao": "Confiança.",
                     "valor": "#0b4ea2"},
                    {"id": "verde", "titulo": "Verde", "descricao": "Acolhimento.",
                     "valor": "#146c2e"},
                ],
            }],
        })
        return config

    def test_sem_assistente_cada_secao_e_uma_etapa(self):
        config = self._config_duas_secoes()
        etapas = etapas_do_assistente(config)
        self.assertEqual([e["id"] for e in etapas], ["identidade", "navegacao"])
        pagina = gerar_html(config)
        for trecho in (
            "Etapa 1 de 2", "Etapa 2 de 2", 'id="voltar"', 'id="avancar"',
            'id="lista-etapas"', 'id="previa"', "Prévia viva",
            "trilha_assistente", "validada", "data-etapa-bloco",
        ):
            self.assertIn(trecho, pagina)

    def test_assistente_declarado_com_regras_personaliza_etapas_seguintes(self):
        config = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        etapas = etapas_do_assistente(config)
        self.assertEqual(
            [e["id"] for e in etapas],
            ["contexto", "visual", "ferramentas", "conteudo-referencias", "fechamento"],
        )
        regras = regras_do_assistente(config)
        self.assertTrue(regras)
        pagina = gerar_html(config)
        self.assertIn("Etapa 1 de 5", pagina)
        self.assertIn("painel-destaca-grafico", pagina)
        self.assertIn("Recomendada a partir da etapa anterior", pagina)
        self.assertIn("direcionada_fora", pagina)

    def test_fail_closed_assistente_invalido(self):
        base = self._config_duas_secoes()
        # Seção fora de qualquer etapa seria inalcançável.
        config = copy.deepcopy(base)
        config["assistente"] = {"etapas": [
            {"id": "a", "titulo": "A", "descricao": "A", "secoes": ["identidade"]},
            {"id": "b", "titulo": "B", "descricao": "B", "secoes": ["identidade"]},
        ]}
        with self.assertRaises(ConfigInvalida):
            validar_config(config)
        # Regra que mira a mesma etapa não personaliza etapa seguinte.
        config = copy.deepcopy(base)
        config["assistente"] = {
            "etapas": [
                {"id": "visual", "titulo": "Visual", "descricao": "V",
                 "secoes": ["identidade"]},
                {"id": "ferramentas", "titulo": "Ferramentas", "descricao": "F",
                 "secoes": ["navegacao"]},
            ],
            "regras": [{
                "id": "verde-menu", "quando": {"pergunta": "cor-principal",
                "operador": "igual", "valor": "verde"},
                "acao": "destacar_proposta", "alvo": "menu:lateral",
                "motivo": "verde combina com barra lateral",
            }],
        }
        validar_config(config)  # etapa posterior: válida
        config["assistente"]["regras"][0]["alvo"] = "cor-principal:azul"
        with self.assertRaises(ConfigInvalida):
            validar_config(config)
        # Alvo/valor desconhecido e ação desconhecida são rejeitados.
        config["assistente"]["regras"][0].update(
            acao="apagar_tudo", alvo="menu:lateral")
        with self.assertRaises(ConfigInvalida):
            validar_config(config)
        config["assistente"]["regras"][0].update(
            acao="ocultar_pergunta", alvo="fantasma")
        with self.assertRaises(ConfigInvalida):
            validar_config(config)

    def test_tipos_invalidos_na_regra_sao_erro_nomeado_nao_traceback(self):
        # Fail-closed: ação/pergunta/valor com tipo errado (lista/objeto)
        # é ConfigInvalida nomeada, nunca TypeError escapando da validação.
        config = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        for campo, valor in (("acao", []), ("alvo", [])):
            mutada = copy.deepcopy(config)
            mutada["assistente"]["regras"][0][campo] = valor
            with self.assertRaises(ConfigInvalida):
                validar_config(mutada)
        for campo in ("pergunta", "valor", "operador"):
            mutada = copy.deepcopy(config)
            mutada["assistente"]["regras"][0]["quando"][campo] = []
            with self.assertRaises(ConfigInvalida):
                validar_config(mutada)

    def test_direcionamento_poda_assistente_da_configuracao_final(self):
        # Configuração final com assistente declarado + direcionamento que
        # exclui seção/pergunta citada: o HTML final nasce em etapas com o
        # assistente podado e nomeado, em vez de falhar na validação.
        descoberta = json.loads(
            (ROOT / "knowledge/processos/concepcao-ui/"
             "exemplo-descoberta-etapas.json").read_text(encoding="utf-8"))
        descoberta["configuracao_final"] = json.loads(
            EXEMPLO.read_text(encoding="utf-8"))
        # Regra da descoberta passa a excluir a seção 'referencias'
        # (etapa conteudo-referencias) e a pergunta 'primeira-tela'
        # (origem de regras do assistente) do formulário final.
        descoberta["etapas"][0]["regras"].extend([
            {"id": "sem-referencias", "quando": {"pergunta": "referencias-prontas",
             "operador": "igual", "valor": "nao"},
             "acao": "excluir_secao", "escopo": "final", "alvo": "referencias",
             "motivo": "sem referências a julgar"},
            {"id": "sem-primeira-tela", "quando": {"pergunta": "referencias-prontas",
             "operador": "igual", "valor": "nao"},
             "acao": "excluir_pergunta", "escopo": "final",
             "alvo": "primeira-tela", "motivo": "primeira tela já decidida"},
        ])
        respostas = [
            json.loads((ROOT / "knowledge/processos/concepcao-ui/"
                        "exemplo-descoberta-respostas.json").read_text(encoding="utf-8")),
            json.loads((ROOT / "knowledge/processos/concepcao-ui/"
                        "exemplo-descoberta-respostas-aprofundamento.json"
                        ).read_text(encoding="utf-8")),
        ]
        resultado = aplicar_direcionamento(descoberta, respostas)
        final = resultado["configuracao_final"]
        validar_config(final)
        etapas = etapas_do_assistente(final)
        self.assertEqual(
            [e["id"] for e in etapas],
            ["contexto", "visual", "ferramentas", "conteudo-referencias", "fechamento"],
        )
        self.assertNotIn(
            "referencias",
            [sid for etapa in etapas for sid in etapa["secoes"]],
        )
        regras = regras_do_assistente(final)
        self.assertNotIn("painel-destaca-grafico", [r["id"] for r in regras])
        removidos = {(r["tipo"], r["id"]) for r in resultado["removidos_final"]}
        self.assertIn(("regra_assistente", "painel-destaca-grafico"), removidos)
        self.assertIn("Etapa 1 de 5", gerar_html(final))

    def test_texto_controle_invisivel_e_teto_rejeitados_sem_eco(self):
        # Sondagem sintética (watchdog 2026-12-19): título/resposta com
        # controle, bidi, invisível, não atribuído/uso privado ou sem
        # teto passavam verdes e entravam no HTML/trilha; o erro ainda
        # ecoava a resposta inválida verbatim.
        for valor in ("Loja\x00", "Loja\u202egnp", "Loja\u200b",
                      "Loja\u0378", "Loja\ue000", "Loja\nFalsa",
                      "a" * 2001):
            config = _config_minima()
            config["titulo"] = valor
            with self.assertRaises(ConfigInvalida, msg=repr(valor[:20])):
                validar_config(config)
        for valor in ("a" * 2000, "Atenção ao menu \u2764\ufe0f",
                      "cafe\u0301"):
            config = _config_minima()
            config["titulo"] = valor
            validar_config(config)  # controle: não sobrebloqueia
        descoberta = json.loads(
            (ROOT / "knowledge/processos/concepcao-ui/"
             "exemplo-descoberta-etapas.json").read_text(encoding="utf-8"))
        # Resposta livre multilinha legítima e no teto exato passa;
        # bidi/controle/acima do teto recusam sem ecoar o valor.
        for valor, aceita in (("linha1\nlinha2\tfim", True),
                              ("a" * 10000, True),
                              ("a" * 10001, False),
                              ("ok\u202eabc", False),
                              ("ok\x07", False)):
            artefato = {"job-principal": valor}
            if aceita:
                resultado = aplicar_direcionamento(
                    descoberta, [artefato], escopos=set())
                self.assertEqual(resultado["respostas"]["job-principal"],
                                 valor)
            else:
                with self.assertRaises(ConfigInvalida) as ctx:
                    aplicar_direcionamento(
                        descoberta, [artefato], escopos=set())
                self.assertNotIn("ok\u202eabc", str(ctx.exception))
                self.assertNotIn("a" * 100, str(ctx.exception))
        config = _config_minima()
        config["chave\u202e-sintetica"] = True
        with self.assertRaises(ConfigInvalida) as ctx:
            validar_config(config)
        self.assertTrue(any("<omitido>" in erro
                            for erro in ctx.exception.erros))
        self.assertFalse(any("\u202e" in erro
                             for erro in ctx.exception.erros))

    def test_refinamento_texto_no_chat_html_so_visual(self):
        """Refinamento de Samuel (2026-12-19): pergunta e resposta
        textual no chat em etapas, sem formulário externo; HTML só
        para escolha visual/interativa com prévia viva."""
        for caminho in (
            "knowledge/processos/concepcao-ui-formularios.md",
            "knowledge/processos/fluxo-entre-agentes.md",
            "knowledge/processos/fluxos/sistema-web-saas.md",
            "templates/projeto/AGENTS.md",
        ):
            texto = " ".join((ROOT / caminho).read_text(encoding="utf-8").lower().split())
            for trecho in ("no chat", "sem formulário externo",
                           "visual ou interativ", "prévia viva"):
                self.assertIn(trecho, texto, caminho)
        guia = (ROOT / "knowledge/processos/concepcao-ui-formularios.md").read_text(
            encoding="utf-8").lower()
        self.assertIn("desenho aprovado pelo cliente", guia)
        self.assertIn("nunca responde pelo cliente", guia)

    def test_guia_e_fluxo_citam_assistente_em_etapas(self):
        guia = (ROOT / "knowledge/processos/concepcao-ui-formularios.md").read_text(
            encoding="utf-8")
        for trecho in ("assistente em etapas", "prévia viva", "voltar/avançar",
                       "validação por etapa", "trilha do assistente"):
            self.assertIn(trecho.lower(), guia.lower())
        sop = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(
            encoding="utf-8")
        self.assertIn("assistente em etapas", sop.lower())
        saas = (ROOT / "knowledge/processos/fluxos/sistema-web-saas.md").read_text(
            encoding="utf-8")
        self.assertIn("assistente em etapas", saas.lower())


if __name__ == "__main__":
    unittest.main()
