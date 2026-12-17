"""VTX-172: revisão obrigatória antes do merge (parcial nomeada).

Contrato do pacote executável sem A2: template de PR, CODEOWNERS das
áreas sensíveis e §10 da governança com o estado administrativo
conferido. A trava administrativa (aprovação mínima + code owner
review) é decisão A2 do Samuel junto com a identidade distinta da
VTX-227; este teste garante que nada aqui reivindica essa trava como
já ativa.
"""

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / ".github" / "pull_request_template.md"
CODEOWNERS = RAIZ / ".github" / "CODEOWNERS"
GOVERNANCA = RAIZ / "knowledge" / "processos" / "governanca-e-aprovacoes.md"
EVIDENCIA = RAIZ / "docs" / "evidencias" / "vtx-172-revisao-obrigatoria-2026-12-17.md"


def ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8")


class TestTemplatePullRequest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = ler(TEMPLATE)

    def test_declara_revisao_independente_obrigatoria(self):
        self.assertIn("Revisão independente obrigatória antes do merge", self.texto)
        self.assertIn("não revisa nem mescla o próprio PR", self.texto)
        self.assertIn("HEAD", self.texto)
        self.assertIn("governanca-e-aprovacoes.md", self.texto)

    def test_checklist_do_pacote_inteiro(self):
        for trecho in (
            "## Tarefa e aceite",
            "## Evidência por critério de aceite",
            "## Reconciliação e registros",
            "## Limites e bloqueios",
            "## Para o revisor",
            "declaração de",
            "Registro de frequência de acesso",
            "somente pelo gerador",
            "Bloqueio nomeado",
            "precisa do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_nao_autoriza_a2_nem_amplia_escopo_do_revisor(self):
        self.assertIn("Sem A2 executado sem decisão do Samuel", self.texto)
        self.assertIn("sem ampliar escopo nem executar A2", self.texto)


class TestCodeowners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.linhas = [
            linha.strip()
            for linha in ler(CODEOWNERS).splitlines()
            if linha.strip() and not linha.strip().startswith("#")
        ]
        cls.texto = ler(CODEOWNERS)

    def test_areas_sensiveis_com_dono(self):
        for padrao in (
            "/.github/ @SamAlencar",
            "/backlog/ @SamAlencar",
            "/knowledge/processos/governanca-e-aprovacoes.md @SamAlencar",
            "/knowledge/processos/porta-para-producao.md @SamAlencar",
            "/scripts/mesclar_pr.sh @SamAlencar",
        ):
            self.assertIn(padrao, self.linhas)

    def test_sem_curinga_global(self):
        for linha in self.linhas:
            self.assertFalse(linha.startswith("*"), linha)

    def test_avisa_que_sozinho_nao_bloqueia_e_exige_identidade_distinta(self):
        self.assertIn("NÃO bloqueia merge", self.texto)
        self.assertIn("require_code_owner_review=false", self.texto)
        self.assertIn("VTX-227", self.texto)
        self.assertIn("não pode", self.texto)


class TestGovernancaSecao10(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = ler(GOVERNANCA)

    def test_secao_registra_estado_conferido_sem_reivindicar_trava(self):
        self.assertIn("## 10. Revisão obrigatória antes do merge (VTX-172)", self.texto)
        self.assertIn("required_approving_review_count=0", self.texto)
        self.assertIn("require_code_owner_review=false", self.texto)
        self.assertIn("não trava", self.texto)
        self.assertIn("Nenhuma configuração administrativa foi alterada", self.texto)

    def test_ativacao_e_a2_com_identidade_distinta(self):
        self.assertIn("decisão A2 do Samuel", self.texto)
        self.assertIn("VTX-227", self.texto)
        self.assertIn("parcial nomeada", self.texto)


class TestReconciliacao(unittest.TestCase):
    def test_mestre_e_diario_mantem_parcial_nomeada(self):
        mestre = ler(RAIZ / "backlog" / "projeto.yaml")
        inicio = mestre.index("- id: VTX-172")
        bloco = mestre[inicio : mestre.index("\n- id: VTX-", inicio + 10)]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("Parcial nomeada em 2026-12-17", bloco)
        diario = ler(RAIZ / "backlog" / "2026-12-17.yaml")
        self.assertEqual(diario.count("id: VTX-172"), 1)
        self.assertIn("Parcial nomeada (não concluída)", diario)

    def test_evidencia_com_reuso_e_frequencia_do_produtor(self):
        evidencia = ler(EVIDENCIA)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("parcial nomeada", evidencia.lower())
        linhas = ler(RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        do_produtor = [r for r in registros if r.get("id") == "2026-12-17-vtx-172-produtor"]
        self.assertEqual(len(do_produtor), 1)
        self.assertEqual(do_produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")


if __name__ == "__main__":
    unittest.main()
