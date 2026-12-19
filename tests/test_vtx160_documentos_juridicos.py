import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = RAIZ / "docs/evidencias/vtx-160-minutas-juridicas-2026-12-17.md"
JURIDICO = RAIZ / "projects/plataforma-projetos/docs/juridico"


@unittest.skipUnless(
    (JURIDICO / "README.md").is_file(),
    "minutas migradas em 2026-12-19 (VTX-187) para o repositório privado "
    "SamAlencar/plataforma-projetos; conteúdo conferido lá e no manifesto",
)
class TestVTX160DocumentosJuridicos(unittest.TestCase):
    def ler(self, nome: str) -> str:
        return (JURIDICO / nome).read_text(encoding="utf-8")

    def test_pacote_explicitamente_nao_publicavel(self):
        for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md", "mapa-de-dados.md"):
            with self.subTest(nome=nome):
                texto = self.ler(nome).lower()
                self.assertTrue(
                    any(marca in texto for marca in ("não publicad", "não publicar", "não publicável", "não vigente")),
                    msg=f"{nome} precisa indicar que não é publicação vigente",
                )

    def test_ia_com_nome_e_limite_de_responsabilidade(self):
        termos = self.ler("termos-de-uso.md")
        privacidade = self.ler("politica-de-privacidade.md")
        self.assertIn("Assistente de Modelagem e Extração de Dados", termos)
        self.assertIn("projetista", termos.lower())
        self.assertIn("Assistente de Modelagem e Extração de Dados", privacidade)
        self.assertIn("[A CONFIRMAR]", termos)
        self.assertIn("[A CONFIRMAR]", privacidade)

    def test_mapa_distingue_previsto_de_confirmado(self):
        mapa = self.ler("mapa-de-dados.md")
        self.assertIn("INVENTÁRIO DE DESENHO", mapa)
        self.assertIn("não confirmação", mapa.lower())
        self.assertIn("Base legal", mapa)
        self.assertIn("Retenção", mapa)
        self.assertIn("transferências", mapa.lower())
        self.assertIn("[A CONFIRMAR]", mapa)

    def test_arquivos_de_projeto_sao_tratados_como_dados_pessoais(self):
        for nome in ("README.md", "politica-de-privacidade.md", "mapa-de-dados.md"):
            with self.subTest(nome=nome):
                self.assertIn("dados pessoais", self.ler(nome).lower())

    def test_nao_inventa_fornecedor_ou_dpo(self):
        privacidade = self.ler("politica-de-privacidade.md")
        mapa = self.ler("mapa-de-dados.md")
        self.assertIn("DPO", privacidade)
        self.assertIn("não nomeado", privacidade)
        self.assertIn("conexoes.yaml", mapa)
        self.assertIn("conexoes: []", mapa)
        self.assertIn("Não selecionado/confirmado", mapa)

    def test_gate_de_revisao_e_aprovacao(self):
        for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md"):
            with self.subTest(nome=nome):
                texto = self.ler(nome).lower()
                self.assertIn("advogado", texto)
                self.assertIn("samuel", texto)
        readme = self.ler("README.md")
        self.assertIn("VTX-031", readme)
        self.assertIn("VTX-083", readme)

    def test_dependencias_sem_estado_defasado(self):
        pacote = "\n".join(
            self.ler(nome)
            for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md", "mapa-de-dados.md")
        )
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        for texto in (pacote, evidencia):
            self.assertNotIn("VTX-031 (LGPD e compliance) está a fazer", texto)
            self.assertNotIn("backlog mestre ainda a fazer", texto)
            self.assertIn("PR #650", texto)
        self.assertIn("VTX-031 concluída com evidência", pacote)
        self.assertIn("preparação entregue", pacote)
        self.assertIn("gatilho comercial", pacote)

    def test_pre_revisao_cobre_checklist_vtx031_com_donos(self):
        readme = self.ler("README.md")
        self.assertIn("Pré-revisão interna pós-VTX-031/VTX-083", readme)
        for item in (
            "Tabela de dados",
            "Dado sensível, criança/adolescente ou IA marcados",
            "Papéis por escrito",
            "Isolamento entre organizações",
            "Segredos só no servidor, varredura no CI, dev só com sintético",
            "Logs, prompts e evals sem dado pessoal",
            "Exportar dados e excluir conta",
            "Expurgo por retenção com teste",
            "Fornecedores com país e mecanismo de transferência",
            "LLM: minimização, sem treino, retenção conhecida",
            "Plano de incidente",
            "Decisões jurídicas pedidas ao Samuel (A2)",
        ):
            with self.subTest(item=item):
                self.assertIn(item, readme)
        self.assertIn("Dono do restante", readme)
        self.assertIn("não significa controle implantado", readme)
        self.assertIn("revisão por advogado", readme.lower())
        self.assertIn("aprovação", readme.lower())
        self.assertIn("Samuel", readme)
        for saida in ("mapa/inventário de dados", "minuta de resposta ao titular", "registro de incidente", "achados para o produto", "nem encarregado autodeclarado"):
            with self.subTest(saida=saida):
                self.assertIn(saida, readme)

    def test_checklist_liberacao_reflete_vtx031_concluida(self):
        politica = self.ler("politica-de-privacidade.md")
        self.assertIn("- [x] VTX-031 concluída com evidência (PR #650)", politica)
        self.assertIn("- [ ] VTX-083 ativada", politica)
        self.assertIn("- [ ] Revisão por advogado e aprovação expressa do Samuel.", politica)


if __name__ == "__main__":
    unittest.main()
