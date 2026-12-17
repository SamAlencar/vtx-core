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


if __name__ == "__main__":
    unittest.main()
