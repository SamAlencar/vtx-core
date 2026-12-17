"""Contratos opcionais de classe de uso e carga do catálogo VTX-300."""
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# Lote 53 (2026-12-16) promoveu estes registros com evidência formal;
# a classificação de uso dos lotes históricos foi preservada.
PROMOVIDOS_LOTE53 = {
    "knowledge/processos/pontos-de-aprovacao.md",
    "knowledge/engenharia/ia/medicao-tokens-byok.md",
    "knowledge/engenharia/ia/orquestracao-llm.md",
    "knowledge/seguranca/lgpd-por-projeto.md",
    "knowledge/seguranca/cofre-de-segredos.md",
    "knowledge/seguranca/rotacao-de-segredos.md",
}
# Lote 54 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-231/248/281/293/016/101/254.
PROMOVIDOS_LOTE54 = {
    "knowledge/operacao/devops-sre.md",
    "knowledge/gestao/estimativas.md",
    "knowledge/operacao/contas-e-acessos.md",
    "knowledge/seguranca/auditoria-de-acessos.md",
    "knowledge/engenharia/padroes-de-projeto-ddd.md",
    "knowledge/ferramentas/ci-cd/github-actions.md",
    "knowledge/processos/evals-agentes.md",
}
# Lote 55 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-253/013/199+232/012/011/015/019/258/276.
PROMOVIDOS_LOTE55 = {
    "knowledge/processos/handoff.md",
    "knowledge/processos/operacao-de-agentes.md",
    "knowledge/operacao/suporte-e-sla.md",
    "knowledge/processos/scrum-kanban-agentes.md",
    "knowledge/processos/engenharia-de-requisitos.md",
    "knowledge/engenharia/arquitetura-de-software.md",
    "knowledge/engenharia/git-e-ci-cd.md",
    "knowledge/operacao/incidentes.md",
    "knowledge/ferramentas/versoes-pinadas.md",
}
# Lote 56 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-286/259.
PROMOVIDOS_LOTE56 = {
    "knowledge/processos/governanca-e-aprovacoes.md",
    "knowledge/processos/atualizacao-dependencias.md",
}
# Lote 57 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE57 = {
    "knowledge/processos/cartao-de-partida.md",
    "knowledge/processos/metricas-software-house.md",
    "knowledge/processos/reducao-de-aprovacoes.md",
    "knowledge/processos/topologia-de-agentes.md",
    "knowledge/seguranca/isolamento-clientes.md",
    "knowledge/tecnologia/stack-de-referencia.md",
    "knowledge/templates/retrospectiva.md",
    "knowledge/seguranca/desenvolvimento-seguro.md",
    "knowledge/seguranca/auditoria-de-skills.md",
    "knowledge/seguranca/supply-chain.md",
}
# Lote 58 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE58 = {
    "knowledge/processos/memoria-de-projeto.md",
    "knowledge/processos/versionamento-templates.md",
    "knowledge/processos/onboarding-agente.md",
    "knowledge/templates/historia-de-usuario.md",
    "knowledge/templates/relatorios.md",
    "knowledge/templates/cursor/README.md",
    "knowledge/templates/projeto.md",
    "knowledge/engenharia/evals-de-ambiente.md",
    "knowledge/operacao/observabilidade.md",
    "knowledge/templates/memoria-projeto/README.md",
}
# Lote 59 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE59 = {
    "knowledge/templates/memoria-projeto/contexto-ativo.md",
    "knowledge/templates/memoria-projeto/decisions.md",
    "knowledge/templates/memoria-projeto/observacoes.md",
    "knowledge/templates/memoria-projeto/padroes.md",
    "knowledge/templates/memoria-projeto/troubleshooting.md",
    "knowledge/gestao/gestao-de-projetos.md",
    "knowledge/engenharia/verificacao-rapida.md",
    "knowledge/processos/porta-para-producao.md",
    "knowledge/processos/pacote-de-contexto.md",
    "knowledge/tecnologia/design-de-apis.md",
}
# Lote 60 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE60 = {
    "knowledge/engenharia/padroes-de-codigo.md",
    "knowledge/engenharia/testes-e-qualidade.md",
    "knowledge/tecnologia/modelagem-de-dados.md",
    "knowledge/tecnologia/frontend-web.md",
    "knowledge/tecnologia/mobile.md",
    "knowledge/tecnologia/ux-ui-acessibilidade.md",
    "knowledge/operacao/hospedagem-por-cliente.md",
    "knowledge/processos/fluxos/agente-ia.md",
    "knowledge/processos/fluxos/site-landing-page.md",
    "knowledge/processos/fluxos/app-mobile.md",
}
# Lote 61 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE61 = {
    "knowledge/processos/fluxos/triagem.md",
    "knowledge/processos/fluxos/manutencao-evolucao.md",
    "knowledge/processos/fluxos/mvp-poc.md",
    "knowledge/processos/fluxos/sistema-web-saas.md",
    "knowledge/processos/fluxos/entrevista-cliente.md",
    "knowledge/processos/fluxos/api-integracoes.md",
    "knowledge/processos/orientacoes-agentes-ia.md",
    "knowledge/engenharia/mapa-de-codebase.md",
    "knowledge/ferramentas/bibliotecas-e-recursos.md",
    "knowledge/design/principios-de-ux.md",
}
# Lote 62 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE62 = {
    "knowledge/ferramentas/README.md",
    "knowledge/ferramentas/backend/appwrite.md",
    "knowledge/ferramentas/backend/firebase.md",
    "knowledge/ferramentas/backend/supabase.md",
    "knowledge/ferramentas/ci-cd/cloudflare.md",
    "knowledge/ferramentas/ci-cd/docker.md",
    "knowledge/ferramentas/comunicacao/google-workspace.md",
    "knowledge/ferramentas/design/figma.md",
    "knowledge/ferramentas/hospedagem/vercel.md",
    "knowledge/ferramentas/ia-dev/cursor.md",
}
# Lote 63 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE63 = {
    "knowledge/engenharia/pagamentos.md",
    "knowledge/ferramentas/mobile/expo.md",
    "knowledge/ferramentas/observabilidade/sentry.md",
    "knowledge/ferramentas/pagamentos/stripe-mercado-pago.md",
    "knowledge/ferramentas/radar.md",
    "knowledge/ferramentas/revisao-periodica.md",
    "knowledge/organizacao/papeis-de-agentes.md",
    "knowledge/processos/pesquisa-de-dominio.md",
}
# Lote 64 (2026-12-16): VTX-010 concluída (PR #611) desbloqueou o
# registro; evidência retrospectiva verificável (A2-2026-003).
PROMOVIDOS_LOTE64 = {
    "knowledge/processos/fluxo-entre-agentes.md",
}
# Lote 65 (2026-12-17): VTX-031 concluída (PR #650) desbloqueou o
# registro; evidência retrospectiva verificável (A2-2026-003).
PROMOVIDOS_LOTE65 = {
    "knowledge/seguranca/lgpd-compliance.md",
}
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

ESPERADOS_LOTE_15 = {
    "knowledge/templates/historia-de-usuario.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/relatorios.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/cursor/README.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/vscode/README.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/README.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/contexto-ativo.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/decisions.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/observacoes.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/padroes.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/templates/memoria-projeto/troubleshooting.md": ("desenvolvimento", "sob_demanda"),
}


ESPERADOS_LOTE_16 = {
    "knowledge/processos/porta-para-producao.md": ("operacional", "sob_demanda"),
    "knowledge/processos/governanca-e-aprovacoes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/handoff.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/backup-e-restauracao.md": ("operacional", "sob_demanda"),
    "knowledge/processos/versionamento-templates.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/pacote-de-contexto.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/engenharia/mapa-de-codebase.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/engenharia/arquitetura-de-software.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/tecnologia/stack-de-referencia.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/bibliotecas-e-recursos.md": ("desenvolvimento", "sob_demanda"),
}


ESPERADOS_LOTE_17 = {
    "knowledge/processos/pontos-de-aprovacao.md": ("operacional", "sob_demanda"),
    "knowledge/processos/atualizacao-dependencias.md": ("operacional", "sob_demanda"),
    "knowledge/processos/operacao-de-agentes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/fluxos/triagem.md": ("operacional", "sob_demanda"),
    "knowledge/processos/onboarding-agente.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/cartao-de-partida.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/memoria-de-projeto.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/topologia-de-agentes.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/fluxos/agente-ia.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/orientacoes-agentes-ia.md": ("desenvolvimento", "sob_demanda"),
}


ESPERADOS_LOTE_18 = {
    "knowledge/processos/auditoria-periodica.md": ("operacional", "sob_demanda"),
    "knowledge/processos/roteador-de-papel.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/busca-de-repositorios.md": ("operacional", "sob_demanda"),
    "knowledge/processos/capacidade-e-escalacao.md": ("operacional", "sob_demanda"),
    "knowledge/processos/fluxo-entre-agentes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/metricas-software-house.md": ("operacional", "sob_demanda"),
    "knowledge/processos/reducao-de-aprovacoes.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/suporte-e-sla.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/hospedagem-por-cliente.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/devops-sre.md": ("operacional", "sob_demanda"),
}


ESPERADOS_LOTE_19 = {
    "knowledge/processos/fluxos/manutencao-evolucao.md": ("operacional", "sob_demanda"),
    "knowledge/seguranca/supply-chain.md": ("operacional", "sob_demanda"),
    "knowledge/processos/fluxos/mvp-poc.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/fluxos/sistema-web-saas.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/fluxos/site-landing-page.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/fluxos/entrevista-cliente.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/isolamento-clientes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/fluxos/api-integracoes.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/fluxos/app-mobile.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/lgpd-compliance.md": ("operacional", "sob_demanda"),
}

# Registros que completam a classificação estrutural sem promover curadoria.
ESPERADOS_LOTE_20 = {
    "knowledge/gestao/gestao-de-projetos.md": ("operacional", "sob_demanda"),
    "knowledge/gestao/estimativas.md": ("operacional", "sob_demanda"),
    "knowledge/processos/scrum-kanban-agentes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/engenharia-de-requisitos.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/lgpd-por-projeto.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/contas-e-acessos.md": ("operacional", "sob_demanda"),
    "knowledge/engenharia/ia/medicao-tokens-byok.md": ("operacional", "sob_demanda"),
    "knowledge/engenharia/ia/orquestracao-llm.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/sandbox-codigo-ia.md": ("operacional", "sob_demanda"),
    "knowledge/seguranca/desenvolvimento-seguro.md": ("operacional", "sob_demanda"),
    "knowledge/ferramentas/README.md": ("desenvolvimento", "sob_demanda"),
}


ESPERADOS_LOTE_22 = {
    "knowledge/ferramentas/backend/appwrite.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/backend/firebase.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/backend/supabase.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/ci-cd/cloudflare.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/ci-cd/docker.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/ci-cd/github-actions.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/comunicacao/google-workspace.md": ("operacional", "sob_demanda"),
    "knowledge/ferramentas/design/figma.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/hospedagem/vercel.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/ia-dev/cursor.md": ("desenvolvimento", "sob_demanda"),
}


ESPERADOS_LOTE_24 = {
    "knowledge/operacao/incidentes.md": ("operacional", "sob_demanda"),
    "knowledge/operacao/observabilidade.md": ("operacional", "sob_demanda"),
    "knowledge/organizacao/papeis-de-agentes.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/processos/evals-agentes.md": ("operacional", "sob_demanda"),
    "knowledge/processos/pesquisa-de-dominio.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/projetos-internos/plataforma-acompanhamento.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/seguranca/auditoria-de-skills.md": ("operacional", "sob_demanda"),
    "knowledge/tecnologia/competencias-especializadas.md": ("desenvolvimento", "sob_demanda"),
    "knowledge/ferramentas/versoes-pinadas.md": ("desenvolvimento", "sob_demanda"),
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
                if "relatorio-gitleaks" in caminho or caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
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

    def test_lote_quinze_classifica_modelos_com_gatilhos_e_exclusoes(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertTrue(set(ESPERADOS_LOTE_15).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_15.items():
            with self.subTest(caminho=caminho):
                uso = registros[caminho]["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(registros[caminho]), [])
        pendentes = (
            set(ESPERADOS_LOTE_15)
            - {"knowledge/templates/vscode/README.md"}
            - PROMOVIDOS_LOTE58  # lote 58 retrospectivo
        - PROMOVIDOS_LOTE59 - PROMOVIDOS_LOTE60 - PROMOVIDOS_LOTE61 - PROMOVIDOS_LOTE62 - PROMOVIDOS_LOTE63 - PROMOVIDOS_LOTE64 - PROMOVIDOS_LOTE65  # lotes retrospectivos
        )
        for caminho in pendentes:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")
            for campo in (
                "maturidade",
                "proprietario",
                "revisado_em",
                "revisar_em_dias",
            ):
                self.assertNotIn(campo, registros[caminho])
        self.assertEqual(
            registros["knowledge/templates/vscode/README.md"].get("maturidade"),
            "experimental",
        )

    def test_lote_dezesseis_classifica_processos_com_gatilhos_e_exclusoes(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertTrue(set(ESPERADOS_LOTE_16).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_16.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade",
                    "proprietario",
                    "revisado_em",
                    "revisar_em_dias",
                    ):
                        self.assertNotIn(campo, item)

    def test_lote_dezessete_classifica_registros_com_proveniencia_pendente(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertTrue(set(ESPERADOS_LOTE_17).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_17.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_lote_dezoito_classifica_registros_com_criterios_e_referencias(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertTrue(set(ESPERADOS_LOTE_18).issubset(registros))
        completos_antes = {
            "knowledge/processos/auditoria-periodica.md",
            "knowledge/processos/roteador-de-papel.md",
            "knowledge/processos/busca-de-repositorios.md",
            "knowledge/processos/capacidade-e-escalacao.md",
        }
        for caminho, (classe, carga) in ESPERADOS_LOTE_18.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho in completos_antes or caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertIn("maturidade", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_lote_dezenove_classifica_registros_com_criterios_e_referencias(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertTrue(set(ESPERADOS_LOTE_19).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_19.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_lote_vinte_classifica_os_registros_restantes_sem_promover_curadoria(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertEqual(len(ESPERADOS_LOTE_20), 11)
        self.assertTrue(set(ESPERADOS_LOTE_20).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_20.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_lote_vinte_e_dois_registra_dez_fichas_com_proveniencia_e_curadoria_pendente(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertEqual(len(ESPERADOS_LOTE_22), 10)
        self.assertTrue(set(ESPERADOS_LOTE_22).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_22.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                self.assertTrue(uso["criterio"].strip())
                self.assertTrue(uso["quando"].strip())
                self.assertTrue(uso["nao_carregar_por_padrao"].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_lote_vinte_e_quatro_registra_nove_documentos_sem_promover_curadoria(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertEqual(len(ESPERADOS_LOTE_24), 9)
        self.assertTrue(set(ESPERADOS_LOTE_24).issubset(registros))
        for caminho, (classe, carga) in ESPERADOS_LOTE_24.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                uso = item["uso"]
                self.assertEqual(uso["classe"], classe)
                self.assertEqual(uso["carga"], carga)
                for campo in ("criterio", "quando", "nao_carregar_por_padrao"):
                    self.assertTrue(uso[campo].strip())
                self.assertEqual(validar_uso(item), [])
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertTrue("lote 5" in item["evidencia"] or "lote 63" in item["evidencia"])
                elif caminho == "knowledge/ferramentas/versoes-pinadas.md":
                    self.assertTrue(item["evidencia"].startswith("Histórico verificável do arquivo:"))
                else:
                    self.assertTrue(item["evidencia"].startswith("Origem verificável: commit "))
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_contagens_consolidadas_de_classificacao_e_curadoria(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        self.assertEqual(len({item["caminho"] for item in documentos}), len(documentos))
        classificados = [item for item in documentos if "uso" in item]
        self.assertEqual(len(documentos), 143)
        self.assertEqual(len(classificados), 143)
        classes = {
            nome: 0 for nome in ("operacional", "desenvolvimento", "historico")
        }
        cargas = {nome: 0 for nome in ("prioritaria_enxuta", "sob_demanda")}
        for item in classificados:
            classes[item["uso"]["classe"]] += 1
            cargas[item["uso"]["carga"]] += 1
        self.assertEqual(
            classes, {"operacional": 54, "desenvolvimento": 88, "historico": 1}
        )
        self.assertEqual(
            cargas, {"prioritaria_enxuta": 3, "sob_demanda": 140}
        )
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in documentos), 10
        )
        self.assertEqual(
            sum("curadoria" not in item for item in documentos), 133
        )
        self.assertEqual(len(documentos) - len(classificados), 0
        )


if __name__ == "__main__":
    unittest.main()
