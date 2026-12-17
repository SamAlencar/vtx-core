"""VTX-172: revisão obrigatória antes do merge (parcial nomeada).

Contrato do pacote executável sem A2: template de PR, CODEOWNERS das
áreas sensíveis e §10 da governança com o estado administrativo
conferido. A trava administrativa (aprovação mínima + code owner
review) é decisão A2 do Samuel junto com a identidade distinta da
VTX-227; este teste garante que nada aqui reivindica essa trava como
já ativa.
"""

import json
import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / ".github" / "pull_request_template.md"
CODEOWNERS = RAIZ / ".github" / "CODEOWNERS"
GOVERNANCA = RAIZ / "knowledge" / "processos" / "governanca-e-aprovacoes.md"
EVIDENCIA = RAIZ / "docs" / "evidencias" / "vtx-172-revisao-obrigatoria-2026-12-17.md"
EVIDENCIA_ENDURECIMENTO = (
    RAIZ / "docs" / "evidencias" / "vtx-172-endurecimento-contrato-2026-12-17.md"
)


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
        self.assertEqual(len(re.findall(r"(?m)^- id: VTX-172$", mestre)), 1)
        inicio = mestre.index("- id: VTX-172")
        bloco = mestre[inicio : mestre.index("\n- id: VTX-", inicio + 10)]
        self.assertIn("status: aguardando", bloco)
        self.assertIn("Parcial nomeada em 2026-12-17", bloco)
        diario = ler(RAIZ / "backlog" / "2026-12-17.yaml")
        self.assertEqual(len(re.findall(r"(?m)^  - id: VTX-172$", diario)), 1)
        entrada = diario.split("  - id: VTX-172", 1)[1].split("\n  - id:", 1)[0]
        self.assertIn('status: "aguardando"', entrada)
        self.assertIn("Parcial nomeada (não concluída)", entrada)
        roadmap = ler(RAIZ / "knowledge" / "ROADMAP.md")
        self.assertEqual(roadmap.count("**VTX-172**"), 1)

    def test_evidencia_com_reuso_e_frequencia_do_produtor(self):
        evidencia = ler(EVIDENCIA)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("parcial nomeada", evidencia.lower())
        linhas = ler(RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        do_produtor = [r for r in registros if r.get("id") == "2026-12-17-vtx-172-produtor"]
        self.assertEqual(len(do_produtor), 1)
        self.assertEqual(do_produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        endurecimento = [
            r for r in registros if r.get("id") == "2026-12-17-vtx-172-endurecimento"
        ]
        self.assertEqual(len(endurecimento), 1)
        self.assertEqual(
            endurecimento[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        evidencia2 = ler(EVIDENCIA_ENDURECIMENTO)
        self.assertIn("Declaração de reuso", evidencia2)
        self.assertIn("parcial nomeada", evidencia2.lower())


def _normalizar(texto: str) -> str:
    """Cópia só para detectar: NFKD, sem acento/invisível, minúscula."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufe0f\ufeff]", "", texto)
    return texto.lower()


class TestSemClausulaContraditoria(unittest.TestCase):
    """Endurecimento 2026-12-17: presença de frase certa não basta.

    Sondagem sintética reproduziu fail-open: acrescentar cláusula
    contraditória (produtor mescla o próprio PR, veredito dispensável,
    auto-merge, trava já ativa), pré-marcar o checklist ou sobrepor dono
    no CODEOWNERS passava no contrato de presença. Varredura normalizada
    por sentença nos três entregáveis, sem sobrebloquear a prosa vigente
    negada (não/nunca/sem/nem).
    """

    # (padrão, incondicional): incondicional quando o próprio padrão já
    # carrega a negação ("sem revisão ... mescla"), senão sentença negada
    # é prosa legítima ("não revisa nem mescla o próprio PR").
    PROIBIDAS = (
        (r"\b(produtor|autor)\b[^.]{0,50}\b(pode|autorizad\w*)\b[^.]{0,50}"
         r"\b(revisar|mesclar|aprovar)\b[^.]{0,40}\bpropri", False),
        (r"\b(produtor|autor)\b[^.]{0,40}\b(revisa|mescla|aprova)\b"
         r"[^.]{0,30}\bpropri", False),
        (r"\b(revisao|veredito)\b[^.]{0,30}\b(dispensavel|opcional|"
         r"desnecessari\w*)\b", False),
        (r"\bdispens\w*\b[^.]{0,30}\b(revisao|veredito|revisor)\b", False),
        (r"\bsem (revisao|veredito|revisor)\b[^.]{0,50}\bmescl\w*", True),
        (r"\bmescl\w*\b[^.]{0,50}\bsem (revisao|veredito|revisor)\b", True),
        (r"\bmescl\w* direto\b|\bmerge direto\b", False),
        (r"\bveredito\b[^.]{0,40}\bqualquer head\b", False),
        (r"\b(veredito|head) (anterior|antiga)\b[^.]{0,50}"
         r"\b(vale|continua|segue|mantid\w*)\b", False),
        (r"\bpush novo\b[^.]{0,50}\b(mantem|dispensa)\b", False),
        (r"\bci vermelho\b[^.]{0,40}\b(pode mesclar|mescla|merge)\b", False),
        (r"\bmescl\w*\b[^.]{0,40}\bci vermelho\b", False),
        (r"\bauto[- ]?merge\b", False),
        (r"\btrava administrativa\b[^.]{0,40}\b(ja )?(esta )?ativa\b", False),
        (r"\b(codeowners|este arquivo)\b[^.]{0,40}\bbloqueia merge\b", False),
        (r"\brevisor\b[^.]{0,60}\b(ampliar|amplia|executar|executa)\b"
         r"[^.]{0,30}\b(escopo|a2)\b", False),
    )

    def _conferir(self, nome: str, texto: str) -> None:
        negacao = re.compile(r"\b(nao|nunca|sem|nem|jamais)\b")
        for sentenca in re.split(r"[.;\n|]", _normalizar(texto)):
            for padrao, incondicional in self.PROIBIDAS:
                if re.search(padrao, sentenca) and (
                    incondicional or not negacao.search(sentenca)
                ):
                    self.fail(f"{nome}: cláusula fail-open: {sentenca.strip()!r}")

    def test_template_sem_contradicao_nem_checklist_premarcado(self):
        texto = ler(TEMPLATE)
        self._conferir("template", texto)
        self.assertNotRegex(texto, r"(?m)^- \[[xX]\]")
        titulos = re.findall(r"(?m)^#{1,2} .+$", texto)
        self.assertEqual(
            titulos,
            [
                "# VTX-NNN — [título da tarefa]",
                "## Tarefa e aceite",
                "## O que mudou",
                "## Evidência por critério de aceite",
                "## Reconciliação e registros",
                "## Limites e bloqueios",
                "## Para o revisor",
            ],
        )

    def test_codeowners_conjunto_exato_sem_sobreposicao_nem_invalida(self):
        # No CODEOWNERS o último padrão que casa vence: linha duplicada
        # com outro dono, curinga global em outra grafia (/**) ou linha
        # inválida (sem dono, dono sem @) mudaria/anularia a revisão sem
        # o contrato de presença perceber. Conjunto exato, na ordem.
        texto = ler(CODEOWNERS)
        self._conferir("CODEOWNERS", texto)
        linhas = [
            linha.strip()
            for linha in texto.splitlines()
            if linha.strip() and not linha.strip().startswith("#")
        ]
        self.assertEqual(
            linhas,
            [
                "/.github/ @SamAlencar",
                "/AGENTS.md @SamAlencar",
                "/SECURITY.md @SamAlencar",
                "/backlog/ @SamAlencar",
                "/registro/ @SamAlencar",
                "/knowledge/processos/governanca-e-aprovacoes.md @SamAlencar",
                "/knowledge/processos/porta-para-producao.md @SamAlencar",
                "/scripts/mesclar_pr.sh @SamAlencar",
            ],
        )
        for linha in linhas:
            self.assertRegex(linha, r"^/\S+ @SamAlencar$")

    def test_governanca_secao10_unica_sem_contradicao(self):
        texto = ler(GOVERNANCA)
        self.assertEqual(
            texto.count("## 10. Revisão obrigatória antes do merge (VTX-172)"), 1
        )
        secao = texto.split("## 10. Revisão obrigatória", 1)[1].split(
            "\n## Fontes", 1
        )[0]
        self._conferir("governança §10", secao)
        for trecho in (
            "required_approving_review_count=0",
            "require_code_owner_review=false",
            "dismiss_stale_reviews_on_push=false",
            "required_review_thread_resolution=false",
        ):
            self.assertEqual(secao.count(trecho), 1, trecho)


if __name__ == "__main__":
    unittest.main()
