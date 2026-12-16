import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CATALOGO = (RAIZ / "knowledge/processos/metricas-software-house.md").read_text(encoding="utf-8")

INDICADORES = (
    "Tempo de ciclo de PR",
    "CI vermelho evitável",
    "Custo por entrega",
    "Capacidade e WIP",
    "Vazão de fechamento",
)

CAMPOS_OBRIGATORIOS = (
    "**Definição:**",
    "**Fórmula:**",
    "**Fonte:**",
    "**Janela:**",
    "**Responsável:**",
    "**Baseline:**",
    "**Limiar de ação:**",
    "**Decisão operacional:**",
)


def secao(titulo: str) -> str:
    """Retorna o texto da seção numerada do indicador, até o próximo título."""
    padrao = re.compile(rf"^## \d+\. {re.escape(titulo)}\s*$", re.MULTILINE)
    inicio = padrao.search(CATALOGO)
    if inicio is None:
        raise AssertionError(f"seção do indicador ausente: {titulo}")
    resto = CATALOGO[inicio.end() :]
    proximo = re.search(r"^## ", resto, re.MULTILINE)
    return resto[: proximo.start()] if proximo else resto


class TestMetricasSoftwareHouse(unittest.TestCase):
    def test_cada_indicador_tem_campos_do_aceite(self):
        # Aceite VTX-288: fórmula, numerador/denominador quando razão,
        # fonte, janela, responsável, baseline, limiar e decisão.
        for indicador in INDICADORES:
            texto = secao(indicador)
            for campo in CAMPOS_OBRIGATORIOS:
                self.assertIn(campo, texto, f"{indicador} sem {campo}")

    def test_indicadores_do_escopo_presentes(self):
        # Escopo exclusivo da VTX-288 no backlog mestre.
        for termo in ("tempo de ciclo", "ci vermelho evitável", "custo por entrega", "capacidade"):
            self.assertIn(termo, CATALOGO.lower())

    def test_fronteira_com_evals_vtx_254(self):
        self.assertIn("VTX-254", CATALOGO)
        self.assertIn("evals-agentes.md", CATALOGO)
        self.assertIn("não é redefinido aqui", CATALOGO)

    def test_fontes_identificadas(self):
        self.assertIn("API do GitHub", secao("Tempo de ciclo de PR"))
        self.assertIn("check runs do GitHub", secao("CI vermelho evitável"))
        self.assertIn("decisão A2", secao("Custo por entrega"))
        self.assertIn("PRs abertos", secao("Capacidade e WIP"))
        self.assertIn("backlog/AAAA-MM-DD.yaml", secao("Vazão de fechamento"))

    def test_ausencia_nao_e_zero(self):
        self.assertIn("não medido", CATALOGO)
        self.assertIn("Ausência não é zero", CATALOGO)
        self.assertIn("não classificado", secao("CI vermelho evitável"))
        self.assertIn("sem custo direto registrado", secao("Custo por entrega"))

    def test_fechamento_nao_e_merge(self):
        self.assertIn("Fechamento, não merge", CATALOGO)
        vazao = secao("Vazão de fechamento")
        self.assertIn("concluídas_com_evidência", vazao)
        self.assertIn("dias_ativos", vazao)
        self.assertIn("nunca o número de merges", secao("Custo por entrega"))

    def test_consolidacao_mensal_e_decisao(self):
        self.assertIn("docs/evidencias/metricas-AAAA-MM.md", CATALOGO)
        self.assertIn("Métrica sem decisão é vaidade", CATALOGO)
        self.assertIn("vira tarefa no backlog, com dono e prazo", CATALOGO)
        for indicador in INDICADORES:
            self.assertIn(indicador, CATALOGO.split("## Consolidação mensal", 1)[0])


if __name__ == "__main__":
    unittest.main()
