import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RUNBOOK = RAIZ / "knowledge/operacao/incidentes.md"


class TestVTX258RunbookIncidentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = RUNBOOK.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()

    def test_cobre_ciclo_completo_e_severidade(self):
        for termo in ("severidade", "triagem", "contenção", "escalação",
                      "recuperação", "encerramento", "pós-morte"):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)
        for nivel in ("sev-1", "sev-2", "sev-3", "sev-4"):
            self.assertIn(nivel, self.normalizado)

    def test_quatro_cenarios_tem_responsavel_primeiro_passo_e_criterio(self):
        secoes = ("6.1 painel central parado", "6.2 ci quebrado",
                  "6.3 segredo vazado", "6.4 conta operacional bloqueada")
        for secao in secoes:
            with self.subTest(secao=secao):
                inicio = self.normalizado.index(secao)
                proximo = self.normalizado.find("\n### ", inicio + len(secao))
                trecho = self.normalizado[inicio:] if proximo < 0 else self.normalizado[inicio:proximo]
                for requisito in ("responsável", "primeiro passo", "escalação",
                                  "recuperação/encerramento", "exemplo de registro sanitizado",
                                  "exemplo fictício, sem segredo, dado pessoal"):
                    self.assertIn(requisito, trecho)

    def test_modelo_registra_tempos_decisao_e_evidencia_sanitizada(self):
        for campo in ("incidente_id:", "detectado_em:", "linha_do_tempo:",
                      "tempos_observados:", "triagem_segundos:", "contencao_segundos:",
                      "recuperacao_segundos:", "decisao_a2_id:", "evidencia_sanitizada:"):
            self.assertIn(campo, self.texto)
        self.assertIn("nunca inclua segredo", self.normalizado)
        self.assertIn("dados pessoais", self.normalizado)
        self.assertIn("permanecem nulos", self.normalizado)

    def test_nao_inventa_sla_ou_autorizacao(self):
        self.assertIn("não há tempos-alvo ou sla definidos", self.normalizado)
        self.assertIn("não os apresente como metas aprovadas", self.normalizado)
        self.assertIn("não substituem aprovação", self.normalizado)

    def test_referencias_locais_existentes(self):
        for caminho in ("knowledge/operacao/observabilidade.md",
                        "knowledge/operacao/backup-e-restauracao.md",
                        "knowledge/seguranca/rotacao-de-segredos.md",
                        "knowledge/processos/governanca-e-aprovacoes.md",
                        "knowledge/processos/pontos-de-aprovacao.md"):
            self.assertTrue((RAIZ / caminho).is_file(), caminho)


if __name__ == "__main__":
    unittest.main()
