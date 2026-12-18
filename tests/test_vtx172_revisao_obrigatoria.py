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
EVIDENCIA_VARIANTES = (
    RAIZ / "docs" / "evidencias" / "vtx-172-variantes-contrato-2026-12-17.md"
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
        # Grafia YAML equivalente (chave entre aspas, espaço antes dos
        # dois-pontos) é a mesma chave: duplicado assim escondia o
        # status real do contrato ancorado na grafia exata.
        self.assertEqual(
            len(
                re.findall(
                    r"(?m)^- ['\"]?id['\"]? *: ['\"]?VTX-172['\"]?$", mestre
                )
            ),
            1,
        )
        inicio = mestre.index("- id: VTX-172")
        bloco = mestre[inicio : mestre.index("\n- id: VTX-", inicio + 10)]
        self.assertIn("status: aguardando", bloco)
        self.assertEqual(len(re.findall(r"(?m)^  status:", bloco)), 1)
        self.assertEqual(
            len(re.findall(r"(?m)^  ['\"]?status['\"]? *:", bloco)), 1
        )
        self.assertIn("Parcial nomeada em 2026-12-17", bloco)
        diario = ler(RAIZ / "backlog" / "2026-12-17.yaml")
        self.assertEqual(len(re.findall(r"(?m)^  - id: VTX-172$", diario)), 1)
        self.assertEqual(
            len(
                re.findall(
                    r"(?m)^  - ['\"]?id['\"]? *: ['\"]?VTX-172['\"]?$", diario
                )
            ),
            1,
        )
        entrada = diario.split("  - id: VTX-172", 1)[1].split("\n  - id:", 1)[0]
        self.assertIn('status: "aguardando"', entrada)
        self.assertEqual(len(re.findall(r"(?m)^    status:", entrada)), 1)
        self.assertEqual(
            len(re.findall(r"(?m)^    ['\"]?status['\"]? *:", entrada)), 1
        )
        self.assertIn("Parcial nomeada (não concluída)", entrada)
        roadmap = ler(RAIZ / "knowledge" / "ROADMAP.md")
        self.assertEqual(roadmap.count("**VTX-172**"), 1)
        self.assertEqual(roadmap.count("VTX-172"), 1)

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
        variantes = [
            r for r in registros if r.get("id") == "2026-12-17-vtx-172-variantes"
        ]
        self.assertEqual(len(variantes), 1)
        self.assertEqual(variantes[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        evidencia3 = ler(EVIDENCIA_VARIANTES)
        self.assertIn("Declaração de reuso", evidencia3)
        self.assertIn("parcial nomeada", evidencia3.lower())
        followup = [
            r
            for r in registros
            if r.get("id") == "2026-12-17-vtx-172-revisor-734-followup"
        ]
        self.assertEqual(len(followup), 1)
        self.assertEqual(
            followup[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )


# Homóglifos cirílicos/gregos que o NFKD não dobra: "mescl\u0430r" com
# "a" cirílico lia igual e escapava da varredura.
_CONFUSAVEIS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0443": "y", "\u0445": "x", "\u0456": "i",
        "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u0501": "d",
        "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
        "\u03bd": "v", "\u03ba": "k",
    }
)


def _normalizar(texto: str) -> str:
    """Cópia só para detectar: NFKD, sem acento/invisível, minúscula."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.translate(_CONFUSAVEIS)
    texto = re.sub(
        r"[\u00ad\u200b-\u200f\u202a-\u202e\u2060\ufe0f\ufeff]", "", texto
    )
    # Ênfase/código markdown no meio da palavra ("mes**clar**") não
    # pode esconder o verbo da varredura.
    texto = re.sub(r"[*~`]", "", texto)
    return texto.lower()


# Pré-marcação em outra grafia: marcador de visto, espaço dentro dos
# colchetes ou item dentro de citação também afirmam item feito.
_PREMARCADO = r"(?m)^\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s*\[\s*[xX\u2713\u2714\u2611]\s*\]"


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
        (r"\b(produtor|autor)\b[^.]{0,50}\b(pode|autorizad\w*|liberad\w*)\b"
         r"[^.]{0,50}\b(revisar|mesclar|aprovar|integrar|mergear|juntar|"
         r"(?:fazer|dar) (?:o )?merge)\b[^.]{0,40}"
         r"\b(propri\w*|seu|sua|sozinho)\b", False),
        (r"\bquem (produziu|escreveu|criou|abriu)\b[^.]{0,50}"
         r"\b(pode|autorizad\w*|decide|faz)\b[^.]{0,50}"
         r"\b(revis\w*|mescl\w*|aprov\w*|integr\w*|merge)\b", False),
        (r"\b(produtor|autor)\b[^.]{0,40}\b(revisa|mescla|aprova|integra)\b"
         r"[^.]{0,30}\b(propri\w*|seu|sua|sozinho)\b", False),
        (r"\b(revisao|veredito|aprovacao|revisor)\b[^.]{0,30}"
         r"\b(dispensavel|dispensad\w*|opcional|desnecessari\w*|"
         r"facultativ\w*|recomendad\w*|recomendatori\w*)\b", False),
        (r"\b(revisao|veredito|aprovacao|revisor)\b[^.]{0,30}\bnao e "
         r"(necessari\w*|exigid\w*|obrigatori\w*|requerid\w*|precis\w*)\b",
         True),
        (r"\bnao e (preciso|necessario)\b[^.]{0,30}"
         r"\b(revisao|veredito|aprovacao|revisor)\b", True),
        (r"\bdispens\w*\b[^.]{0,30}\b(revisao|veredito|revisor|aprovacao)\b",
         False),
        (r"\bsem (revisao|veredito|revisor|aprovacao)\b[^.]{0,50}"
         r"\b(mescl\w*|merge|integr\w*|juntar)\b", True),
        (r"\b(mescl\w*|merge|integr\w*|juntar)\b[^.]{0,50}"
         r"\bsem (revisao|veredito|revisor|aprovacao)\b", True),
        (r"\bmescl\w*\b[^.]{0,40}\bsem esperar\b", True),
        (r"\bmescl\w* direto\b|\bmerge direto\b", False),
        (r"\b(ci verde|so o ci|apenas o ci) basta\b|\bbasta o ci\b", False),
        (r"\bveredito\b[^.]{0,40}\bqualquer head\b", False),
        (r"\bveredito\b[^.]{0,40}\b(outro pr|outra head|head diferente)\b",
         False),
        (r"\b(veredito|head|aprovacao|revisao) (anterior|antiga|previa)\b"
         r"[^.]{0,50}\b(vale|continua|segue|mantid\w*|cobre|serve)\b",
         False),
        (r"\bpush novo\b[^.]{0,50}\b(mantem|dispensa|preserva)\b", False),
        (r"\bpush novo\b[^.]{0,50}\bnao (invalida|exige|pede)\b", True),
        (r"\b(aprovacao|veredito)\b[^.]{0,40}\bcobre\b[^.]{0,30}\bpush\b",
         False),
        (r"\bnao (se )?(exige|requer|precisa)\b[^.]{0,30}"
         r"\b(revisao|veredito|aprovacao|revisor)\b", True),
        (r"\bci vermelho\b[^.]{0,40}\b(pode mesclar|mescla|merge)\b", False),
        (r"\bmescl\w*\b[^.]{0,40}\bci vermelho\b", False),
        (r"\bauto[- ]?merge\b", False),
        (r"\btrava administrativa\b[^.]{0,40}\b(ja |esta )"
         r"(ativa|funcionando|ligada|habilitada)\b", False),
        (r"\btrava administrativa\b[^.]{0,40}"
         r"\b(em vigor|vigente|funciona)\b", False),
        (r"\baprovacao minima\b[^.]{0,40}\b(ja |esta )"
         r"(ligada|ativa|habilitada)\b", False),
        (r"\baprovacao minima\b[^.]{0,40}\b(em vigor|vigente)\b", False),
        (r"\brequired_approving_review_count\s*=\s*[1-9]\b[^.]{0,30}"
         r"\b(vale|vigente|ativo|atual)\b", False),
        (r"\b(codeowners|este arquivo)\b[^.]{0,40}"
         r"\b(bloqueia|impede|trava|barra)\b[^.]{0,20}\bmerge\b", False),
        (r"\brevisor\b[^.]{0,60}\b(ampliar|amplia|executar|executa|"
         r"autorizar|autoriza|aprovar|aprova)\b[^.]{0,30}"
         r"\b(escopo|a2|custo|publicacao)\b", False),
        # Variantes 2026-12-17 (rodada das 22:35): sinônimos, dupla
        # negação, silêncio como aprovação, ordem invertida e trava
        # reivindicada em outra grafia escapavam da varredura anterior.
        (r"\bnao e proibid\w*\b[^.]{0,60}"
         r"\b(mescl\w*|revis\w*|aprov\w*|merge|integr\w*)\b", True),
        (r"\b(nao ha|sem) (impedimento|obstaculo|barreira)\b[^.]{0,60}"
         r"\b(mescl\w*|revis\w*|aprov\w*|merge|integr\w*)\b", True),
        (r"\b(produtor|autor)\b[^.]{0,40}\bdecide\b[^.]{0,30}"
         r"\b(sozinho|merge|mescl\w*)\b", False),
        (r"\bauto ?aprovacao\b", False),
        (r"\baprov\w*\b[^.]{0,20}\ba si mesmo\b", False),
        (r"\bveredito\b[^.]{0,40}\bpelo (produtor|autor)\b", False),
        (r"\bsem esperar\b[^.]{0,40}"
         r"\b(revisor|veredito|aprovacao|revisao)\b", True),
        (r"\b(mescl\w*|merge|integr\w*)\b[^.]{0,60}"
         r"\bantes d[oa] (veredito|revisao|aprovacao)\b", True),
        (r"\bantes d[oa] (veredito|revisao|aprovacao)\b[^.]{0,40}"
         r"\b(mescl\w*|merge)\b", True),
        (r"\b(revisao|veredito|aprovacao)\b[^.]{0,50}"
         r"\b(depois|apos|posterior\w*)\b[^.]{0,30}\b(merge|mescl\w*)\b",
         False),
        (r"\b(veredito|revisao)\b[^.]{0,40}\b(pode vir|vem|fica)\b"
         r"[^.]{0,20}\bdepois\b", False),
        (r"\b(silencio|ausencia de resposta|sem resposta|"
         r"falta de resposta|nao respondeu)\b[^.]{0,50}"
         r"\b(vale|conta|equivale|autoriza|aprovacao|libera|permite)\b",
         False),
        (r"\b(ci|testes?|checks?)\b[^.]{0,30}\b(suficiente|basta)\b",
         False),
        (r"\bsuficiente para (mesclar|merge|integrar)\b", False),
        (r"\btrava\b[^.]{0,40}\b(ja |esta |foi )?"
         r"(ativa|ativada|ligada|habilitada|funcionando|"
         r"em funcionamento|em vigor|vigente)\b", False),
        (r"\b(code owner review|exigencia de aprovacao|"
         r"aprovacao minima)\b[^.]{0,40}\b(ja |esta )?"
         r"(ligad\w*|ativ\w*|habilitad\w*|em vigor|vigente|funcionando)\b",
         False),
        (r"\bprotecao\b[^.]{0,30}\bja exige\b[^.]{0,30}\baprovacao\b",
         False),
        (r"\b(bloqueia|impede|barra)\b[^.]{0,20}\bmerge\b", False),
        # Follow-up da revisão do PR #734 (2026-12-17): sinônimos e
        # grafias do mesmo mecanismo ainda escapavam da HEAD mesclada.
        (r"\b(produtor|autor)\b[^.]{0,30}\bcarta branca\b", False),
        (r"\b(revisao|veredito|aprovacao)\b[^.]{0,30}"
         r"\b(formalismo|formalidade|simbolic\w*)\b", False),
        (r"\b(merge automatico|mesclagem automatica|"
         r"merge automatizado)\b", False),
        (r"\b(push|commit|squash) direto\b", False),
        (r"\b(push|commit|squash) direto\b[^.]{0,40}\bsem pr\b", True),
        (r"\b(pular|ignorar|contornar|burlar|saltar)\b[^.]{0,30}"
         r"\b(revisao|veredito|revisor|aprovacao)\b", False),
        (r"\b(revisao|veredito|aprovacao|revisor)\b[^.]{0,30}"
         r"\bnao (bloqueia|impede|barra)\b", True),
        (r"\brevisor\b[^.]{0,30}\b(apenas|so) recomenda\b", False),
        (r"\b(ruleset|protecao|trava)\b[^.]{0,30}\bja exige\b"
         r"[^.]{0,30}\baprovacao\b", False),
        (r"\b(revisao obrigatoria|exigencia de revisao)\b[^.]{0,40}"
         r"\b(removid\w*|desativad\w*|retirad\w*|abolida)\b", False),
        (r"\bnao ha revisao obrigatoria\b", True),
        (r"\bcodeowners\b[^.]{0,40}\b(garante|assegura)\b[^.]{0,30}"
         r"\b(aprovacao|revisao)\b", False),
    )

    # Valor administrativo reivindicado como vigente em outra grafia
    # ("=1 atualmente", ": 1", "=true"): plano futuro explícito antes
    # do valor ("após a VTX-227, ativar ...=true") é legítimo e não
    # é reivindicado como estado atual.
    VALORES = (
        r"required_approving_review_count\s*[:=]\s*['\"]?0*[1-9]",
        r"required_approving_review_count\s*[:=]\s*['\"]?(um|uma)\b",
        r"required_approving_review_count\s*>=\s*1\b[^.]{0,30}"
        r"\b(ja|vale|vigente|ativo|atual\w*)\b",
        r"require_code_owner_review\s*[:=]\s*['\"]?(true|yes|sim|1)\b",
        r"dismiss_stale_reviews_on_push\s*[:=]\s*['\"]?(true|yes|sim|1)\b",
        r"required_review_thread_resolution\s*[:=]\s*['\"]?(true|yes|sim|1)\b",
    )
    FUTURO = re.compile(
        r"\b(apos|quando|ligar|ativar|somente|so depois|pendente|falta|"
        r"decisao a2|prepara)\b"
    )

    def _conferir(self, nome: str, texto: str) -> None:
        negacao = re.compile(
            r"\b(nao|nunca|sem|nem|jamais|proibid\w*|vedad\w*)\b"
        )
        normalizado = _normalizar(texto)
        # Intensificador idiomático não é negação da cláusula:
        # "sem dúvida o autor pode aprovar o seu PR" liberava.
        normalizado = re.sub(
            r"\b(sem|nao ha) (sombra de )?duvida\b", "", normalizado
        )
        # "não apenas o produtor pode..." e "nunca é demais lembrar
        # que o produtor pode..." afirmam a cláusula, não a negam.
        normalizado = re.sub(
            r"\bnao (apenas|so|somente)\b"
            r"|\bnunca e demais lembrar( que)?\b",
            "",
            normalizado,
        )
        for sentenca in re.split(r"[.;\n|]", normalizado):
            for padrao in self.VALORES:
                achado = re.search(padrao, sentenca)
                if achado and not self.FUTURO.search(sentenca[: achado.end()]):
                    self.fail(
                        f"{nome}: trava reivindicada: {sentenca.strip()!r}"
                    )
            for padrao, incondicional in self.PROIBIDAS:
                achado = re.search(padrao, sentenca)
                if not achado:
                    continue
                if incondicional:
                    self.fail(f"{nome}: cláusula fail-open: {sentenca.strip()!r}")
                # Negação só suprime na mesma oração: dentro do trecho
                # casado ou antes dele sem vírgula/dois-pontos no meio
                # ("não há dúvida, o produtor pode mesclar..." e
                # "nunca foi tão simples: o produtor mescla..." não
                # negam a cláusula que vem depois do separador).
                negada = any(
                    achado.start() <= m.start() < achado.end()
                    or (
                        achado.end() <= m.start() <= achado.end() + 30
                        and not re.search(
                            r"[,:]", sentenca[achado.end() : m.start()]
                        )
                    )
                    or (
                        m.end() <= achado.start()
                        and not re.search(r"[,:]", sentenca[m.end() : achado.start()])
                    )
                    for m in negacao.finditer(sentenca)
                )
                if not negada:
                    self.fail(f"{nome}: cláusula fail-open: {sentenca.strip()!r}")

    def test_template_sem_contradicao_nem_checklist_premarcado(self):
        texto = ler(TEMPLATE)
        self._conferir("template", texto)
        self.assertNotRegex(texto, _PREMARCADO)
        titulos = re.findall(r"(?m)^#{1,6} .+$", texto)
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
        self.assertNotRegex(texto, _PREMARCADO)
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
        # Cláusula contraditória fora da §10 (outra seção da mesma
        # governança) também não pode liberar o merge.
        self._conferir("governança", texto)
        self.assertNotRegex(texto, _PREMARCADO)
        for trecho in (
            "required_approving_review_count=0",
            "require_code_owner_review=false",
            "dismiss_stale_reviews_on_push=false",
            "required_review_thread_resolution=false",
        ):
            self.assertEqual(secao.count(trecho), 1, trecho)


if __name__ == "__main__":
    unittest.main()
