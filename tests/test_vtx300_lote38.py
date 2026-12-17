"""Contrato da reconciliação pós-lote 37 da VTX-300, lote 38."""

import csv
import unittest
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MATRIZ = (
    ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
)
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-38-reconciliacao-pos-lote37-2026-12-15.md"
)
REFERENCIA_LOTE_36 = (
    "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md"
)


class TestVtx300Lote38(unittest.TestCase):
    def test_catalogo_pendente_continua_totalmente_coberto(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        pendentes = {
            item["caminho"]
            for item in catalogo["documentos"]
            if item.get("curadoria") == "pendente"
        }
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))

        caminhos = [linha["caminho"] for linha in linhas]
        self.assertEqual(len(pendentes), 10)
        self.assertEqual(len(linhas), 104)
        self.assertEqual(len(caminhos), len(set(caminhos)))
        # Matriz histórica de 104 = 10 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62 + 8 no lote 63 + 1 no lote 64 + 1 no lote 65.
        promovidos_lote53 = {
            "knowledge/processos/pontos-de-aprovacao.md",
            "knowledge/engenharia/ia/medicao-tokens-byok.md",
            "knowledge/engenharia/ia/orquestracao-llm.md",
            "knowledge/seguranca/lgpd-por-projeto.md",
            "knowledge/seguranca/cofre-de-segredos.md",
            "knowledge/seguranca/rotacao-de-segredos.md",
        }
        promovidos_lote54 = {
            "knowledge/operacao/devops-sre.md",
            "knowledge/gestao/estimativas.md",
            "knowledge/operacao/contas-e-acessos.md",
            "knowledge/seguranca/auditoria-de-acessos.md",
            "knowledge/engenharia/padroes-de-projeto-ddd.md",
            "knowledge/ferramentas/ci-cd/github-actions.md",
            "knowledge/processos/evals-agentes.md",
        }
        promovidos_lote55 = {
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
        promovidos_lote56 = {
            "knowledge/processos/governanca-e-aprovacoes.md",
            "knowledge/processos/atualizacao-dependencias.md",
        }
        promovidos_lote57 = {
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
        promovidos_lote58 = {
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
        promovidos_lote59 = {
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
        promovidos_lote60 = {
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
        promovidos_lote61 = {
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
        promovidos_lote62 = {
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
        promovidos_lote63 = {
            "knowledge/engenharia/pagamentos.md",
            "knowledge/ferramentas/mobile/expo.md",
            "knowledge/ferramentas/observabilidade/sentry.md",
            "knowledge/ferramentas/pagamentos/stripe-mercado-pago.md",
            "knowledge/ferramentas/radar.md",
            "knowledge/ferramentas/revisao-periodica.md",
            "knowledge/organizacao/papeis-de-agentes.md",
            "knowledge/processos/pesquisa-de-dominio.md",
        }
        promovidos_lote64 = {
            "knowledge/processos/fluxo-entre-agentes.md",
        }
        promovidos_lote65 = {
            "knowledge/seguranca/lgpd-compliance.md",
        }
        self.assertEqual(set(caminhos), pendentes | promovidos_lote53 | promovidos_lote54 | promovidos_lote55 | promovidos_lote56 | promovidos_lote57 | promovidos_lote58 | promovidos_lote59 | promovidos_lote60 | promovidos_lote61 | promovidos_lote62 | promovidos_lote63 | promovidos_lote64 | promovidos_lote65)

        contagens = Counter(linha["status"] for linha in linhas)
        self.assertEqual(
            contagens,
            {
                "auditoria_anterior": 97,
                "auditado_lote_36": 1,
                "exclusao_escopo": 6,
            },
        )
        registro_lote_36 = [
            linha
            for linha in linhas
            if linha["status"] == "auditado_lote_36"
        ]
        self.assertEqual(
            [linha["caminho"] for linha in registro_lote_36],
            ["knowledge/seguranca/rotacao-de-segredos.md"],
        )
        self.assertEqual(
            [linha["referencia"] for linha in registro_lote_36],
            [REFERENCIA_LOTE_36],
        )

    def test_relatorio_nao_inventa_novo_conjunto_e_preserva_limites(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for trecho in (
            "1d0920abe5d4c973f86087a275a0512ebf8c1e42",
            "104/104",
            "97",
            "rotacao-de-segredos.md",
            "Novos registros elegíveis disjuntos identificados após o lote 37: **0**",
            "Nenhuma promoção de curadoria",
            "VTX-010 permanece parcial e fora do escopo",
            "ROADMAP não editado manualmente",
            "Produtor não mescla.",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
