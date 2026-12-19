"""VTX-010: valida handoff e o SOP de integração em duas fases."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestFluxoEntreAgentes(unittest.TestCase):
    def test_fluxo_cobre_handoff_qa_e_duas_fases(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Passagem por artefato",
            "Definition of Ready",
            "Definition of Done",
            "QA verifica",
            "fase atual",
            "desenvolvimento excepcional do repositório-base",
            "fase futura",
            "operação com clientes",
            "verificador autorizado",
            "produtor não integra o próprio PR",
            "VTX-227",
            "meta futura",
        ):
            self.assertIn(trecho.lower(), texto.lower())
        self.assertNotIn("nenhum agente executa merge manual", texto.lower())
        self.assertNotIn("permanece aberto até configuração", texto.lower())

    def test_porta_de_producao_duas_fases_e_estado_real(self):
        texto = (ROOT / "knowledge/processos/porta-para-producao.md").read_text(encoding="utf-8")
        self.assertIn("allow_auto_merge=false", texto)
        self.assertIn("main.protected=true", texto)
        self.assertIn("29515867", texto)
        self.assertIn("required_approving_review_count=0", texto)
        self.assertIn("required_review_thread_resolution=false", texto)
        self.assertIn("ci-required", texto)
        self.assertNotIn("rulesets=[]", texto)
        self.assertNotIn("proteção desabilitada", texto.lower())
        self.assertIn("VTX-250", texto)
        self.assertIn("VTX-227", texto)
        self.assertIn("fase atual", texto.lower())
        self.assertIn("fase futura", texto.lower())
        self.assertIn("verificador autorizado", texto.lower())
        self.assertNotIn("não executam merge manual", texto.lower())
        self.assertNotIn("permanece aberto", texto.lower())
        self.assertNotIn("\ufffd", texto)

    def test_plano_vtx250_registra_estado_parcial_sem_inferir_push_bloqueado(self):
        texto = (ROOT / "docs/planos/2026-12-13-vtx-250.md").read_text(encoding="utf-8")
        self.assertIn("ruleset 29515867", texto)
        self.assertIn("required_approving_review_count=0", texto)
        self.assertIn("required_review_thread_resolution=false", texto)
        self.assertIn("recusa de push direto não foi ensaiada", texto)
        self.assertIn("VTX-250 permanece parcial", texto)



class TestContratoEntreFatiasVTX052(unittest.TestCase):
    """VTX-052: ajustes da retrospectiva do piloto VTX-051 no SOP."""

    def test_sop_exige_contrato_com_dono_e_isolamento_transversal(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Contrato entre fatias tem dono",
            "dono do contrato entre fatias",
            "Representação única de entidade compartilhada",
            "isolamento",
            "requisito transversal",
            "autor nunca é texto livre",
            "Unidades, relógio, ids e erros comuns",
            "Transação e idempotência entre elos",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_checklist_revisao_cobre_achados_do_piloto(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Checklist de revisão",
            "NaN e infinito",
            "Aprovação humana não forjável",
            "nunca referência",
            "nem sobrescreve",
            "tentativa cruzada entre escopos",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_retrospectiva_piloto_registrada_com_tres_ajustes(self):
        caminho = (
            ROOT
            / "projects/plataforma-projetos/docs/retrospectivas/2026-12-16-piloto-vtx051.md"
        )
        if not caminho.is_file():
            ponteiro = (
                ROOT / "projects/plataforma-projetos/README.md"
            ).read_text(encoding="utf-8")
            self.assertIn("2026-12-16-piloto-vtx051.md", ponteiro)
            self.assertIn("privado", ponteiro)
            return
        texto = caminho.read_text(encoding="utf-8")
        for trecho in ("VTX-052", "89", "4 produtores e 4 revisores", "VTX-051 segue"):
            self.assertIn(trecho, texto)


class TestReusoBaseEContratoFrontVTX051(unittest.TestCase):
    """Front do piloto VTX-051: declaração de reuso e forma dos valores."""

    def _sop(self):
        return (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")

    def test_sop_exige_declaracao_de_reuso_no_pr(self):
        texto = self._sop()
        for trecho in (
            "Reuso da base: consultar antes e declarar no PR",
            "declaram no PR",
            "com o caminho de cada item",
            "nada reaproveitável",
            "frequência de acesso aos arquivos da base",
            "frontend-web.md",
            "sistema-web-saas.md",
            "frontend-seguranca",
            "ifc-web",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_contrato_unico_fixa_forma_dos_valores(self):
        texto = self._sop()
        for trecho in (
            "Forma dos valores que cruzam fatias",
            "antes/depois",
            "{presente, valor}",
            "diff.problemas",
            "upload por versão",
            "mapa autor id→nome",
            "não é inventada pela fatia",
        ):
            self.assertIn(trecho.lower(), texto.lower())


class TestConcepcaoUIComClienteVTX051(unittest.TestCase):
    """Feedback do Samuel como cliente (2026-12-16): concepção de UI
    obrigatória com o cliente antes de codar o front definitivo."""

    def _sop(self):
        return (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")

    def test_sop_exige_concepcao_de_ui_com_cliente(self):
        texto = self._sop()
        for trecho in (
            "Interface se concebe com o cliente",
            "Etapa 1.5",
            "Descoberta com o cliente",
            "Referências",
            "Jornada e telas-chave",
            "Protótipo/wireframe navegável",
            "Rodada de feedback",
            "Alinhamento de expectativas e necessidades",
            "Aprovação do desenho pelo cliente",
            "antes de codar o front definitivo",
            "nunca um agente no lugar dele",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_saas_portao_da_ui_e_aprovacao_do_cliente(self):
        texto = (
            ROOT / "knowledge/processos/fluxos/sistema-web-saas.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "Concepção de UI com o cliente",
            "Cliente aprova o desenho",
            "Aprovar o MVP não aprova a tela",
            "feedback registrado",
            "expectativas alinhadas",
        ):
            self.assertIn(trecho.lower(), texto.lower())


class TestFrequenciaAcessoVTX076(unittest.TestCase):
    """VTX-076: obrigação do registro de acesso no SOP, prompts e papéis."""

    def test_sop_prompts_e_papeis_exigem_registro(self):
        fluxo = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(
            encoding="utf-8"
        )
        for trecho in (
            "Registro de frequência de acesso (VTX-076)",
            "registro/frequencia-acesso/AAAA-MM.jsonl",
            "sucesso do fluxo",
            "plataforma de acompanhamento (F11)",
            "nunca exclusão automática",
            "2027-01-13",
        ):
            self.assertIn(trecho, fluxo)
        executar = (
            ROOT / ".github/prompts/executar-tarefa.prompt.md"
        ).read_text(encoding="utf-8")
        revisar = (ROOT / ".github/prompts/revisar-pr.prompt.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Registro de frequência de acesso", executar)
        self.assertIn("Registro de frequência de acesso do produtor", revisar)
        orquestrador = (ROOT / "agents/orquestrador.md").read_text(
            encoding="utf-8"
        )
        revisor = (ROOT / "agents/revisor.md").read_text(encoding="utf-8")
        self.assertIn("registro de frequência de acesso", orquestrador)
        self.assertIn("registro de frequência de acesso do produtor", revisor)

    def test_registro_real_valida_e_esquema_existe(self):
        import json as _json

        from scripts.arsenal.medir_uso import ler_registros_acesso

        esquema = _json.loads(
            (ROOT / "registro/frequencia-acesso/esquema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(esquema["properties"]["versao"]["const"], 1)
        validos, invalidos = ler_registros_acesso(
            ROOT / "registro/frequencia-acesso", ROOT
        )
        self.assertEqual(invalidos, 0)
        self.assertGreaterEqual(len(validos), 5)
        for registro in validos:
            if registro["origem"] == "retrospectivo":
                self.assertTrue((ROOT / registro["fonte"]).is_file())
            self.assertIn("projeto", registro)
            self.assertIn("sucesso_fluxo", registro)

    def test_fixture_sintetica_f11_valida_no_mesmo_contrato(self):
        import json as _json

        from scripts.arsenal.medir_uso import validar_registro_acesso

        fixture = _json.loads(
            (
                ROOT
                / "registro/frequencia-acesso/fixture-sintetica.exemplo.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(validar_registro_acesso(fixture), [])
        readme = (ROOT / "registro/frequencia-acesso/README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("plataforma de acompanhamento (F11)", readme)
        self.assertIn("VTX-087", readme)


class TestFechamentoVTX010(unittest.TestCase):
    """VTX-010: fechamento do SOP sem apagar VTX-227/VTX-250."""

    def test_sop_declara_limite_do_aceite_e_tarefas_seguintes(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(
            encoding="utf-8"
        )
        for trecho in (
            "Fechamento da VTX-010 e limites do aceite",
            "vtx-010-fechamento-sop-2026-12-16.md",
            "VTX-227",
            "VTX-250",
            "recusa de push direto não foi ensaiada",
            "produtor não integra o próprio PR",
        ):
            self.assertIn(trecho, texto)

    def test_evidencia_cobre_exercicio_e_reverificacao(self):
        texto = (
            ROOT / "docs/evidencias/vtx-010-fechamento-sop-2026-12-16.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "Exercício sintético ponta a ponta",
            "entrada incompleta",
            "tentativa cruzada",
            "main.protected=true",
            "29515867",
            "required_approving_review_count=0",
            "required_review_thread_resolution=false",
            "Nenhum push direto foi ensaiado",
            "VTX-227",
            "VTX-250",
        ):
            self.assertIn(trecho, texto)

    def test_backlog_reconciliado_sem_fechar_seguintes(self):
        import re

        mestre = (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")

        def status(tarefa):
            bloco = re.search(
                rf"^- id: {tarefa}\n(.*?)(?=^- id: |\Z)",
                mestre,
                flags=re.MULTILINE | re.DOTALL,
            )
            self.assertIsNotNone(bloco, tarefa)
            achado = re.search(r"^  status: (.+)$", bloco.group(1), re.MULTILINE)
            self.assertIsNotNone(achado, tarefa)
            return achado.group(1).strip()

        self.assertEqual(status("VTX-010"), "concluído")
        self.assertEqual(status("VTX-227"), "em andamento")
        self.assertEqual(status("VTX-250"), "em andamento")
        diario = (ROOT / "backlog/2026-12-16.yaml").read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-010"), 1)


if __name__ == "__main__":
    unittest.main()
