import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MAPA = (RAIZ / "knowledge/operacao/contas-e-acessos.md").read_text(encoding="utf-8")


class TestVTX281MapaContasAcessos(unittest.TestCase):
    def test_campos_minimos_e_contas_relevantes(self):
        for campo in (
            "| Conta ou serviço | Dono | Finalidade | Acesso vive em | Estado da evidência |",
            "GitHub SamAlencar",
            "painel-central",
            "Google (Gmail, Drive, Agenda e Meet)",
            "Supabase dev",
            "Cloudflare Pages",
            "Bitwarden",
        ):
            with self.subTest(campo=campo):
                self.assertIn(campo, MAPA)

    def test_inventario_de_clientes_tem_estado_e_fonte(self):
        self.assertIn("Nenhum cliente gerado registrado em 15/12/2026", MAPA)
        self.assertIn("inventário operacional vazio é válido", MAPA)
        self.assertIn("VTX-255 (PR #467)", MAPA)
        self.assertIn("fora dos projetos-piloto", MAPA)
        self.assertIn("inventário privado", MAPA)

    def test_contas_de_servico_nao_sao_inferidas_como_ativas(self):
        self.assertIn("Nenhuma provisionada ou confirmada", MAPA)
        self.assertIn("VTX-292 (PR #464)", MAPA)
        self.assertIn("não criou conta, sessão, credencial, integração ou permissão", MAPA)

    def test_limites_de_verificacao_e_a2_sao_explicitos(self):
        self.assertIn("Permissões efetivas", MAPA)
        self.assertIn("não foram auditadas", MAPA)
        self.assertIn("A2 individual do Samuel", MAPA)
        self.assertIn("não substitui a conferência de permissões ativas", MAPA)

    def test_documento_nao_contem_formatos_comuns_de_segredo(self):
        padroes = (
            r"gh[pousr]_[A-Za-z0-9]{20,}",
            r"sk_live_[A-Za-z0-9]+",
            r"AIza[0-9A-Za-z_-]{20,}",
            r"github_pat_[A-Za-z0-9_]{20,}",
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        )
        for padrao in padroes:
            with self.subTest(padrao=padrao):
                self.assertIsNone(re.search(padrao, MAPA))

    def test_repositorios_verificados_com_visibilidade_e_branch(self):
        for trecho in (
            "`SamAlencar/vtx-core`",
            "`SamAlencar/painel-central`",
            "`SamAlencar/vtx-acompanhamento`",
            "`SamAlencar/plataforma-projetos`",
            "`SamAlencar/4medco-med-hub`",
            "`SamAlencar/vtx-systems-site`",
            "`SamAlencar/4medco-website`",
            "público temporariamente",
            "branch padrão `master`",
            "Verificação somente-leitura pela API do GitHub em 15/12/2026",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, MAPA)
        self.assertNotIn("nome provisório", MAPA)
        self.assertNotIn("externo a confirmar", MAPA)

    def test_contas_em_uso_e_manutencao_do_mapa(self):
        for trecho in (
            "ChatGPT",
            "Cursor e VS Code",
            "## Manutenção do mapa",
            "Dono do mapa: Samuel",
            "só entra no mapa quando o Samuel informar",
            "Nomes dos projetos Supabase Free e Cloudflare Pages seguem pendentes",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, MAPA)


if __name__ == "__main__":
    unittest.main()
