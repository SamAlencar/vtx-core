"""Contrato da reconciliação da fila VTX-300, lote 36."""

import csv
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md"
)
MATRIZ = (
    ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
)
STATUS_VALIDOS = {"auditoria_anterior", "auditado_lote_36", "exclusao_escopo"}
RELATORIOS_ANTERIORES = {
    f"docs/evidencias/vtx-300-lote-{lote}-auditoria-curadoria-2026-12-15.md"
    for lote in range(25, 36)
}
EXCLUSOES_ESPERADAS = {
    "knowledge/engenharia/bim/versionamento-ifc.md": ("f13", "ifc"),
    "knowledge/engenharia/ia/funcoes-de-dominio.md": ("f13", "ifc"),
    "knowledge/ferramentas/avaliacoes/graphify.md": ("piloto", "graphify"),
    "knowledge/ferramentas/piloto-trail-code.md": ("piloto", "trail-code"),
    "knowledge/projetos-internos/plataforma-acompanhamento.md": ("f11",),
    "knowledge/tecnologia/competencias-especializadas.md": ("f13", "especializad"),
}


def secao_registros_verificados(texto):
    """Retorna somente a seção tabular de registros verificados individualmente."""
    linhas = texto.splitlines()
    inicio = next(
        (
            indice
            for indice, linha in enumerate(linhas)
            if linha.strip() == "## Registros verificados individualmente"
        ),
        None,
    )
    if inicio is None:
        raise AssertionError(
            "relatório sem seção de registros verificados individualmente"
        )

    fim = next(
        (
            indice
            for indice in range(inicio + 1, len(linhas))
            if linhas[indice].startswith("## ")
        ),
        len(linhas),
    )
    return "\n".join(linhas[inicio + 1 : fim])


class TestVtx300Lote36(unittest.TestCase):
    def test_matriz_cobre_exatamente_todos_os_pendentes(self):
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
        self.assertEqual(len(linhas), 104)
        self.assertEqual(len(caminhos), len(set(caminhos)))
        # Matriz histórica de 104 = 10 pendentes atuais + 6 promovidos no
        # lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 com evidência formal e 10 no lote 57, 10 no lote 58 e 10 no lote 59 e 10 no lote 60 com evidência retrospectiva (2026-12-16).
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
        self.assertEqual(len(pendentes), 10)

        exclusoes = {
            linha["caminho"]: linha
            for linha in linhas
            if linha["status"] == "exclusao_escopo"
        }
        self.assertEqual(set(exclusoes), set(EXCLUSOES_ESPERADAS))

        for linha in linhas:
            with self.subTest(caminho=linha["caminho"]):
                self.assertIn(linha["status"], STATUS_VALIDOS)
                self.assertTrue(linha["referencia"])
                self.assertTrue(linha["justificativa"])
                if linha["status"] == "auditoria_anterior":
                    self.assertIn(linha["referencia"], RELATORIOS_ANTERIORES)
                    relatorio = (ROOT / linha["referencia"]).read_text(
                        encoding="utf-8"
                    )
                    registros_verificados = secao_registros_verificados(relatorio)
                    referencias = {
                        trecho.strip()
                        for trecho in registros_verificados.split("\x60")[1::2]
                        if trecho.strip()
                    }
                    correspondencias = {
                        caminho
                        for caminho in caminhos
                        if any(
                            caminho == referencia
                            or caminho.endswith(f"/{referencia}")
                            for referencia in referencias
                        )
                    }
                    self.assertIn(
                        linha["caminho"],
                        correspondencias,
                        msg=(
                            f"{linha['referencia']} não identifica "
                            f"{linha['caminho']} na seção de registros verificados"
                        ),
                    )
                    referencias_correspondentes = [
                        referencia
                        for referencia in referencias
                        if linha["caminho"] == referencia
                        or linha["caminho"].endswith(f"/{referencia}")
                    ]
                    self.assertEqual(
                        len(referencias_correspondentes),
                        1,
                        msg=(
                            "relatório deve identificar o documento por uma "
                            f"única referência: {linha['caminho']}"
                        ),
                    )
                    referencia_documento = referencias_correspondentes[0]
                    caminhos_correspondentes = [
                        caminho
                        for caminho in caminhos
                        if caminho == referencia_documento
                        or caminho.endswith(f"/{referencia_documento}")
                    ]
                    self.assertEqual(
                        caminhos_correspondentes,
                        [linha["caminho"]],
                        msg=f"referência ambígua para {linha['caminho']}",
                    )
                elif linha["status"] == "auditado_lote_36":
                    self.assertEqual(
                        linha["caminho"],
                        "knowledge/seguranca/rotacao-de-segredos.md",
                    )
                    self.assertEqual(
                        linha["referencia"],
                        "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md",
                    )
                    self.assertIn(
                        "cinco etapas", RELATORIO.read_text(encoding="utf-8")
                    )
                else:
                    justificativa = linha["justificativa"].casefold()
                    for marcador in EXCLUSOES_ESPERADAS[linha["caminho"]]:
                        self.assertIn(
                            marcador,
                            justificativa,
                            msg=(
                                f"Exclusão {linha['caminho']} sem motivo "
                                f"específico {marcador!r}"
                            ),
                        )
                    self.assertEqual(
                        linha["referencia"],
                        "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md",
                    )

        contagens = {
            status: sum(linha["status"] == status for linha in linhas)
            for status in STATUS_VALIDOS
        }
        self.assertEqual(
            contagens,
            {
                "auditoria_anterior": 97,
                "auditado_lote_36": 1,
                "exclusao_escopo": 6,
            },
        )

    def test_relatorio_preserva_limites_e_contagens(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        self.assertIn("104/104", texto)
        self.assertIn("**97**", texto)
        self.assertIn("**1**", texto)
        self.assertIn("**6**", texto)
        self.assertIn("**0**", texto)
        self.assertIn("110 registros; 104 pendentes; 6 completos; 0 sem registro", texto)
        self.assertIn("VTX-010 permanece parcial e fora do escopo", texto)
        self.assertIn("Produtor não mescla.", texto)


if __name__ == "__main__":
    unittest.main()
