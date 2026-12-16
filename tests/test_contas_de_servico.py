"""VTX-292: contrato documental para acesso externo por conta de serviço."""

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/operacao/contas-de-servico.md"


class TestContasDeServico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOCUMENTO.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()

    def test_identidade_tecnica_e_proibicao_de_conta_pessoal_compartilhada(self):
        for termo in (
            "identidade técnica dedicada",
            "nunca usar, compartilhar",
            "conta pessoal",
            "cada projeto e ambiente recebe identidade própria",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_aprovacao_por_ferramenta_precede_autenticacao(self):
        for termo in (
            "portão de aprovação por ferramenta",
            "ferramenta, organização/tenant",
            "finalidade concreta",
            "custo, plano, limites",
            "aprovação a2 individual do samuel",
            "sem aprovação documentada, não autenticar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_menor_privilegio_e_separacao_de_ambientes(self):
        for termo in (
            "menor privilégio",
            "somente leitura por padrão",
            "recursos",
            "ações",
            "ambiente",
            "produção não entram em testes",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_metodos_de_autenticacao_nao_contornam_controles_humanos(self):
        for termo in (
            "oidc",
            "oauth",
            "não automatizar fluxo de senha",
            "mfa",
            "não contornar restrições",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_fluxo_inclui_provisionamento_execucao_auditoria_e_offboarding(self):
        for termo in (
            "solicitar",
            "avaliar",
            "aprovar (a2)",
            "provisionar",
            "armazenar",
            "executar",
            "registrar",
            "revisar",
            "encerrar",
            "revogar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_nao_afirma_conta_real_ou_integracao_configurada(self):
        for termo in (
            "não foi criada conta",
            "não houve autenticação",
            "não há evidência de ferramenta aprovada",
            "não verificados",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_checklist_cobre_entrega_e_segredos(self):
        self.assertIn("## 8. checklist de entrada e entrega", self.normalizado)
        self.assertIn("agente não vê valor", self.normalizado)
        self.assertIn("mapa de contas/acessos atualizado", self.normalizado)
        self.assertIn("procedimento e responsável pela revogação", self.normalizado)


if __name__ == "__main__":
    unittest.main()
