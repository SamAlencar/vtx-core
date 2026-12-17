"""VTX-300 — Parte 3: curadoria final sem inferência de metadados."""

import csv
import unittest
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
MATRIZ = ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
EVIDENCIA = ROOT / "docs/evidencias/vtx-300-parte-3-curadoria-final-2026-12-15.md"
RELATORIOS_ANTERIORES = {
    f"docs/evidencias/vtx-300-lote-{n}-auditoria-curadoria-2026-12-15.md"
    for n in range(25, 36)
}
EXCLUSOES = {
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
}


def carregar_matriz():
    with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        if leitor.fieldnames != [
            "caminho", "classe", "status", "referencia", "justificativa"
        ]:
            raise AssertionError("cabeçalho inesperado na matriz")
        return list(leitor)


class TestVtx300Parte3Curadoria(unittest.TestCase):
    def test_cobertura_exata_e_nenhum_metadado_inferido(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = catalogo["documentos"]
        pendentes = [x for x in registros if x.get("curadoria") == "pendente"]
        completos = [x for x in registros if x.get("curadoria") != "pendente"]
        linhas = carregar_matriz()
        caminhos = [x["caminho"] for x in linhas]
        self.assertEqual((len(registros), len(pendentes), len(completos)), (143, 10, 133))
        self.assertEqual(len(caminhos), 104)
        self.assertEqual(len(caminhos), len(set(caminhos)))
        # Matriz histórica de 104 = 10 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62 + 8 no lote 63 + 1 no lote 64 + 1 no lote 65
        # com evidência formal/retrospectiva posterior à Parte 3.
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
        self.assertEqual(
            set(caminhos),
            {x["caminho"] for x in pendentes} | promovidos_lote53 | promovidos_lote54 | promovidos_lote55 | promovidos_lote56 | promovidos_lote57 | promovidos_lote58 | promovidos_lote59 | promovidos_lote60 | promovidos_lote61 | promovidos_lote62 | promovidos_lote63 | promovidos_lote64 | promovidos_lote65,
        )
        for item in pendentes:
            for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                self.assertNotIn(campo, item, f"{item['caminho']}: {campo} não pode ser inferido")

    def test_distribuicao_auditoria_e_exclusoes(self):
        linhas = carregar_matriz()
        self.assertEqual(Counter(x["status"] for x in linhas), {
            "auditoria_anterior": 97, "auditado_lote_36": 1, "exclusao_escopo": 6
        })
        self.assertEqual(
            {x["caminho"] for x in linhas if x["status"] == "exclusao_escopo"},
            EXCLUSOES,
        )
        novo = [x["caminho"] for x in linhas if x["status"] == "auditado_lote_36"]
        self.assertEqual(novo, ["knowledge/seguranca/rotacao-de-segredos.md"])

    def test_cada_documento_e_relatorio_referenciado_existe(self):
        for item in carregar_matriz():
            with self.subTest(documento=item["caminho"]):
                self.assertTrue((ROOT / item["caminho"]).is_file())
            with self.subTest(referencia=item["referencia"]):
                self.assertTrue((ROOT / item["referencia"]).is_file())
            self.assertTrue(item["justificativa"].strip())
        self.assertEqual(
            {x["referencia"] for x in carregar_matriz()
             if x["status"] == "auditoria_anterior"},
            RELATORIOS_ANTERIORES,
        )

    def test_relatorios_individuais_registram_zero_promocoes(self):
        for caminho in sorted(RELATORIOS_ANTERIORES):
            texto = (ROOT / caminho).read_text(encoding="utf-8")
            with self.subTest(relatorio=caminho):
                self.assertIn("Promovidos", texto)
                self.assertIn("**0**", texto)
                self.assertIn("pendente", texto.lower())
        novo = (ROOT / "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md").read_text(encoding="utf-8")
        self.assertIn("Registros promovidos para curadoria completa: **0**", novo)
        self.assertIn("knowledge/seguranca/rotacao-de-segredos.md", novo)

    def test_evidencia_e_index_registram_decisao_final_e_limites(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for trecho in (
            "20ae2a951e0a087d0a8fc6a82dd3cf1ae0f83092",
            "104/104", "97", "104 permanecem pendentes",
            "responsável formal", "aceite explícito", "intervalo",
            "VTX-010 permanece parcial", "Produtor não mescla",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)
        self.assertIn("vtx-300-parte-3-curadoria-final-2026-12-15.md", index)
        self.assertIn("104 registros permanecem pendentes", index)


if __name__ == "__main__":
    unittest.main()
