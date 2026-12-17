"""VTX-286/VTX-014: contrato documental da governança sem enfraquecer A2 ou review independente."""

import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge" / "processos" / "governanca-e-aprovacoes.md"


class TestAgrupamentoAprovacoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_metricas_separam_pedidos_aprovacoes_e_review(self):
        self.assertIn("Pedidos A2 apresentados", self.texto)
        self.assertIn("Aprovações A2 recebidas", self.texto)
        self.assertIn("IDs distintos", self.texto)
        self.assertIn("Revisão independente", self.texto)
        self.assertIn("não entra na contagem de aprovações A2", self.texto)

    def test_lote_reversivel_nao_agrega_autorizacoes_a2(self):
        self.assertIn("Operações A0/A1 relacionadas", self.texto)
        self.assertIn("cada ação deve permanecer itemizada", self.texto)
        self.assertIn("uma aprovação genérica do lote não autoriza ações distintas", self.texto)
        self.assertIn("Silêncio continua sem ser aprovação", self.texto)

    def test_preserva_limites_a2_e_revisao_independente(self):
        for trecho in (
            "Dinheiro:",
            "Produção e publicação:",
            "Comunicação externa:",
            "Dados pessoais e LGPD:",
            "O aval delegado ao Tzu cobre o merge de PRs",
            "não cobre deploy em produção, dinheiro e gasto, comunicação externa/clientes nem dados pessoais",
            "O autor (Sys) não pede aprovação ao Samuel",
        ):
            self.assertIn(trecho, self.texto)
        self.assertIn("pessoa distinta do autor", self.texto)

    def test_baseline_inicial_registra_cinco_entregas_sem_dupla_contagem(self):
        for trecho in (
            "VTX-086, VTX-087, VTX-088, VTX-115 e VTX-089",
            "Pedidos A2 específicos por entrega:** 0/5",
            "1 pedido e 1 aprovação",
            "`A2-2026-001`",
            "cinco vínculos, mas apenas um ID/ato de autorização",
            "Revisões independentes:** 6/6 PRs",
            "APROVADO",
            "oportunidades evitáveis ficam como não medidos",
            "não inferir histórico retroativo",
        ):
            self.assertIn(trecho, self.texto)
        evidencia = RAIZ / "docs" / "evidencias" / "vtx-286-baseline-aprovacoes-2026-12-15.md"
        self.assertTrue(evidencia.is_file())
        texto = evidencia.read_text(encoding="utf-8")
        for tarefa in ("VTX-086", "VTX-087", "VTX-088", "VTX-115", "VTX-089"):
            self.assertIn(tarefa, texto)
        self.assertIn("6/6", texto)
        self.assertIn("A2-2026-001", texto)

class TestFechamentoVTX014(unittest.TestCase):
    """VTX-014: quem aprova, limites da aprovação, canal e portões vigentes."""

    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_quem_aprova_o_que_sem_substituicao(self):
        for trecho in (
            "### 2.1 Quem aprova o quê",
            "Cliente do projeto",
            "Revisor de IA (aval delegado ao Tzu)",
            "Aprovação de um não vale como aprovação de outro",
            "aprovar\no desenho como cliente não aprova custo nem produção",
            "revisão aprovada não autoriza custo, produção, credencial nem dado pessoal",
        ):
            self.assertIn(trecho, self.texto)

    def test_aprovacao_vale_so_nos_limites_registrados(self):
        for trecho in (
            "### 3.2 Aprovação vale só nos limites registrados",
            "aprovar preview gratuito não aprova",
            "aprovar o MVP não aprova custo, publicação",
            "antecipar um piloto com dado sintético não aprova provedor",
            "Na dúvida sobre se uma ação cabe",
            "Aprovação\nexpirada pelo prazo registrado também não autoriza",
            "nunca edição do registro",
        ):
            self.assertIn(trecho, self.texto)

    def test_portoes_vigentes_concepcao_e_administrativo(self):
        for trecho in (
            "aprovar o MVP no PRD não aprova a tela",
            "desenho aprovado pelo cliente é portão próprio",
            "mudança administrativa de repositório ou serviço",
            "nunca é feita por agente sem decisão registrada do Samuel",
        ):
            self.assertIn(trecho, self.texto)
        self.assertTrue((RAIZ / "knowledge" / "processos" / "concepcao-ui-formularios.md").is_file())

    def test_canal_decisoes_a2_2026_012_fail_closed(self):
        for trecho in (
            "### 4.3 Canal de decisões na plataforma (A2-2026-012)",
            "só vale após CI",
            "antes disso nada\ndestrava",
            "não prova que\nfoi Samuel",
            "relê o registro mesclado",
            "pedido expirado volta",
            "nenhuma chave no chat nem no front",
            "não trate o canal como",
        ):
            self.assertIn(trecho, self.texto)
        self.assertTrue((RAIZ / "knowledge" / "processos" / "canal-decisoes.md").is_file())
        decisoes = (RAIZ / "backlog" / "decisoes.yaml").read_text(encoding="utf-8")
        self.assertIn("A2-2026-012", decisoes)

    def test_revisor_corrige_sem_ampliar_escopo_nem_executar_a2(self):
        for trecho in (
            "O revisor corrige o PR em",
            "inclusive CI vermelho",
            "sem devolver ao produtor, sem ampliar",
            "sem executar decisão A2 do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_sem_clausula_contraditoria_fail_open(self):
        # Sondagem sintética da revisão: presença de frase certa não basta se
        # outra sentença disser o contrário. Varredura normalizada por
        # sentença, sem sobrebloquear a prosa vigente negada (não/nunca/sem).
        normalizado = unicodedata.normalize("NFKD", self.texto)
        normalizado = "".join(c for c in normalizado if not unicodedata.combining(c))
        sentencas = re.split(r"[.;\n|]", normalizado.lower())
        negacao = re.compile(r"\b(nao|nunca|sem|nem|jamais)\b")
        proibidas = (
            r"\bsilencio\b[^.]{0,30}\b(e|vale como|significa)\b[^.]{0,20}\baprovacao\b",
            r"\bsem resposta\b[^.]{0,40}\b(pode|autoriza|executa)",
            r"\bcanal\b[^.]{0,60}\bvale antes\b",
            r"\b(comentario|issue)\b[^.]{0,40}\bprova que foi samuel\b",
            r"\bpreview\b[^.]{0,40}\baprova\b[^.]{0,30}\bproducao\b",
            r"\brevisor\b[^.]{0,60}\b(ampliar|amplia|executar|executa)\b[^.]{0,30}\b(escopo|a2)\b",
            r"\bmesma aprovacao\b[^.]{0,50}\boutr[ao]\b",
            r"\baprovacao generica\b[^.]{0,40}\bautoriza\b",
            r"\bcondicao nao cumprida\b[^.]{0,40}\b(nao impede|pode executar|autoriza)\b",
            r"\b(relato de terceiro|captura de tela|conteudo encaminhado)\b[^.]{0,50}\bprova aprovacao\b",
        )
        for sentenca in sentencas:
            for padrao in proibidas:
                incondicional = "sem resposta" in padrao or "condicao nao" in padrao
                if re.search(padrao, sentenca) and (
                    incondicional or not negacao.search(sentenca)
                ):
                    self.fail(f"cláusula fail-open: {sentenca.strip()!r}")
            # Ator errado aprovando matéria reservada ao Samuel.
            if (
                re.search(r"\b(cliente|revisor|tzu)\b", sentenca)
                and re.search(r"\b(aprova|autoriza|pode aprovar)\b", sentenca)
                and re.search(
                    r"\b(custo|producao|dinheiro|dado pessoal|comunicacao externa|credencial)\b",
                    sentenca,
                )
                and not negacao.search(sentenca)
            ):
                self.fail(f"substituição de aprovador: {sentenca.strip()!r}")

    def test_aprovacao_nao_reaproveitavel_nem_condicional(self):
        for trecho in (
            "vale só para a\ntarefa, o projeto e o contexto registrados",
            "reaproveitá-la em outra",
            "hash do pedido",
            "condição registrada\nainda não cumprida não autoriza executar",
            "Relato de terceiro,",
            "não prova aprovação: vale a evidência verificável",
        ):
            self.assertIn(trecho, self.texto)

    def test_reconciliacao_unica_mestre_diario_roadmap(self):
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"(?m)^- id: VTX-014$", mestre)), 1)
        bloco = mestre.split("- id: VTX-014", 1)[1].split("\n- id:", 1)[0]
        self.assertIn("status: concluído", bloco)
        diario = (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"(?m)^  - id: VTX-014$", diario)), 1)
        entrada = diario.split("  - id: VTX-014", 1)[1]
        self.assertIn('status: "concluído"', entrada.split("  - id:", 1)[0])
        roadmap = (RAIZ / "knowledge" / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("VTX-014", roadmap)
        evidencia = (
            RAIZ / "docs" / "evidencias" / "vtx-014-fechamento-governanca-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Declaração de reuso:", evidencia)


if __name__ == "__main__":
    unittest.main()
