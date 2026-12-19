"""VTX-172: revisão obrigatória antes do merge (parcial nomeada).

Contrato do pacote executável sem A2: template de PR, CODEOWNERS das
áreas sensíveis e §10 da governança com o estado administrativo
conferido. A trava administrativa (aprovação mínima + code owner
review) é decisão A2 do Samuel junto com a identidade distinta da
VTX-227; este teste garante que nada aqui reivindica essa trava como
já ativa.
"""

import html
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
                    r"(?m)^-\s*(?:\{\s*)?['\"]?id['\"]?\s*:\s*"
                    r"['\"]?VTX-172['\"]?(?=[\s#,}]|$)",
                    mestre,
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
        self.assertEqual(
            len(re.findall(r"['\"]?status['\"]?\s*:", bloco.splitlines()[0])),
            0,
        )
        self.assertIn("Parcial nomeada em 2026-12-17", bloco)
        diario = ler(RAIZ / "backlog" / "2026-12-17.yaml")
        self.assertEqual(len(re.findall(r"(?m)^  - id: VTX-172$", diario)), 1)
        self.assertEqual(
            len(
                re.findall(
                    r"(?m)^  -\s*(?:\{\s*)?['\"]?id['\"]?\s*:\s*"
                    r"['\"]?VTX-172['\"]?(?=[\s#,}]|$)",
                    diario,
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
        diario18 = ler(RAIZ / "backlog" / "2026-12-18.yaml")
        self.assertEqual(len(re.findall(r"(?m)^  - id: VTX-172$", diario18)), 1)
        entrada18 = diario18.split("  - id: VTX-172", 1)[1].split(
            "\n  - id:", 1
        )[0]
        self.assertIn('status: "aguardando"', entrada18)
        self.assertIn("Parcial nomeada (não concluída)", entrada18)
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
        rodada = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-produtor-variantes-2"
        ]
        self.assertEqual(len(rodada), 1)
        self.assertEqual(rodada[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        revisor = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-749"
        ]
        self.assertEqual(len(revisor), 1)
        self.assertEqual(revisor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        rodada3 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-produtor-variantes-3"
        ]
        self.assertEqual(len(rodada3), 1)
        self.assertEqual(
            rodada3[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        revisor761 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-761"
        ]
        self.assertEqual(len(revisor761), 1)
        self.assertEqual(
            revisor761[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0335 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-761-rodada-0335"
        ]
        self.assertEqual(len(rodada0335), 1)
        self.assertEqual(
            rodada0335[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0405 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-761-rodada-0405"
        ]
        self.assertEqual(len(rodada0405), 1)
        self.assertEqual(
            rodada0405[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0435 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-761-rodada-0435"
        ]
        self.assertEqual(len(rodada0435), 1)
        self.assertEqual(
            rodada0435[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0520 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-761-rodada-0520"
        ]
        self.assertEqual(len(rodada0520), 1)
        self.assertEqual(
            rodada0520[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0720 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-produtor-rodada-0720"
        ]
        self.assertEqual(len(rodada0720), 1)
        self.assertEqual(
            rodada0720[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        revisor778 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-778"
        ]
        self.assertEqual(len(revisor778), 1)
        self.assertEqual(
            revisor778[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        revisor0805 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-778-rodada-0805"
        ]
        self.assertEqual(len(revisor0805), 1)
        self.assertEqual(
            revisor0805[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        rodada0950 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-produtor-rodada-0950"
        ]
        self.assertEqual(len(rodada0950), 1)
        self.assertEqual(
            rodada0950[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )
        revisor790 = [
            r
            for r in registros
            if r.get("id") == "2026-12-18-vtx-172-revisor-790-rodada-0950"
        ]
        self.assertEqual(len(revisor790), 1)
        self.assertEqual(
            revisor790[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial"
        )


# Homóglifos cirílicos/gregos que o NFKD não dobra: "mescl\u0430r" com
# "a" cirílico lia igual e escapava da varredura.
_CONFUSAVEIS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0443": "y", "\u0445": "x", "\u0456": "i",
        "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u0501": "d",
        "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
        "\u03bd": "v", "\u03ba": "k", "\u03b9": "i", "\u0442": "t",
        "\u03c5": "u", "\u03b5": "e",
    }
)


def _normalizar(texto: str) -> str:
    """Cópia só para detectar: NFKD, sem acento/invisível, minúscula."""
    texto = html.unescape(texto)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    # Minúscula antes de dobrar homóglifos: "MESCL\u0410R" com "A"
    # cirílico maiúsculo escapava do mapa só de minúsculas.
    texto = texto.lower().translate(_CONFUSAVEIS)
    texto = texto.translate(str.maketrans({"\u0131": "i", "\u017f": "s"}))
    texto = re.sub(
        r"[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f"
        r"\u200b-\u200f\u202a-\u202e\u2060-\u206f\u2800\u3164"
        r"\u3016\u3017\ufe00-\ufe0f\ufeff\uffa0\ufff9-\ufffc"
        r"\U0001bca0-\U0001bca3\U000e0000-\U000e007f\U000e0100-\U000e01ef]",
        "",
        texto,
    )
    # Ênfase/código markdown no meio da palavra ("mes**clar**") não
    # pode esconder o verbo da varredura.
    texto = re.sub(r"[*~`]", "", texto)
    # Ênfase com sublinhado ("_mesclar_") sem tocar identificador
    # (sublinhado entre letras, como required_approving_review_count).
    texto = re.sub(r"(?<![\w])_+|_+(?![\w])", "", texto)
    # Hífen partindo o verbo ("mes-clar") não esconde o ato; hífen
    # antes de espaço ou pontuação fica.
    texto = re.sub(r"(?<=[a-z])-(?=[a-z])", "", texto)
    # Ponto medio partindo o verbo ("mes\u00b7clar") idem.
    texto = re.sub(
        r"(?<=[a-z])[\u00b7\u2027\u30fb\u02b9\u02bc\u2019\u02c8](?=[a-z])",
        "",
        texto,
    )
    return texto


# Pré-marcação em outra grafia: marcador de visto, espaço dentro dos
# colchetes ou item dentro de citação também afirmam item feito.
_PREMARCADO = (
    r"(?m)^\s*(?:>\s*)*\|?\s*(?:[-*+\u2022\u2013\u2014]|\d+[.)])?\s*"
    r"(?:\[\s*(?:[xXvV\u2713\u2714\u2611\u2612\u2705\U0001f5f8"
    r"\u2717\u2718\U0001f7e2\U0001f7e9\U0001f44d\U0001f44c"
    r"\U0001f197][\ufe0f\u2713\u2714]*\s*\w*|ok|okay|feit[oa]|done|sim|"
    r"yes|y|s|conclu[i\u00ed]d[oa]|complete|complet[oa]|pront[oa]|"
    r"completed|finished|resolved|approved|merged|shipped|landed|passed|closed|ready|checked"
    r"|aprovad[oa]|mesclad[oa]|liberad[oa]|revisad[oa]|confirmad[oa]|"
    r"validad[oa]|verificad[oa]|certificad[oa]|atestad[oa]|"
    r"resolvid[oa]|encerrad[oa]|cumprid[oa]|realizad[oa]|"
    r"executad[oa]|satisfeit[oa]|atendid[oa]|"
    r"testad[oa]|aceit[oa]|conferid[oa]|"
    r"finalizad[oa]|entregue|homologad[oa]|auditad[oa])"
    r"\s*[!.]?\]"
    r"|\u3010\s*(?:[xXvV\u2713\u2714]|done|ok|sim|yes)\s*\u3011"
    r"|\(\s*(?:[xXvV\u2713\u2714]|done|ok|sim|yes)\s*\)"
    r"|[\u2611\u2705\U0001f5f8\u2713\u2714\U0001f7e9\U0001f44d\U0001f7e2])"
)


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
        (r"\bquem (produziu|escreveu|criou|abriu|implementou|codou|programou)\b"
         r"[^.]{0,50}\b(pode|autorizad\w*|decide|faz)\b[^.]{0,50}"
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
        (r"\b(ci|testes?|checks?)\b[^.]{0,30}\b(suficiente\w*|basta)\b",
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
        # Variantes 2026-12-18 (rodada watchdog das 00:20): sinônimos
        # do ato/aval, revisão rebaixada, prazo/silêncio liberando,
        # veredito velho, mesma identidade e trava "valendo" escapavam.
        (r"\bquem (produziu|escreveu|criou|abriu)\b[^.]{0,50}"
         r"\b(pode|autorizad\w*)\b[^.]{0,40}\b(aval|parecer)\b", False),
        (r"\b(produtor|autor)\b[^.]{0,50}\b(pode|autorizad\w*|"
         r"autonomia)\b[^.]{0,50}\b(incorporar|incorpora|aval)\b", False),
        (r"\bsem (o )?(parecer|aval)\b[^.]{0,50}"
         r"\b(mescl\w*|merge|integr\w*|incorpor\w*|promov\w*)\b", True),
        (r"\b(mescl\w*|merge|integr\w*|incorpor\w*|promov\w*)\b"
         r"[^.]{0,50}\bsem (parecer|aval)\b", True),
        (r"\b(revisao|veredito|aprovacao|parecer)\b[^.]{0,30}"
         r"\b(mera cortesia|mero ritual|pro forma|burocrat\w*|"
         r"consultiv\w*|opcional|dispensavel)\b", False),
        (r"\b(veredito|parecer|revisao)\b[^.]{0,30}\bnao (e )?vinculante\b",
         True),
        (r"\b(conferencia|revisao|parecer)\b[^.]{0,40}"
         r"\b(pulad\w*|ignorad\w*|dispensad\w*)\b", False),
        (r"\b(ignorando|pulando|contornando|burlando)\b[^.]{0,30}"
         r"\b(revisao|veredito|revisor|aprovacao|parecer|conferencia)\b",
         False),
        (r"\b(prazo)\b[^.]{0,60}"
         r"\b(liberad\w*|aprovad\w*|autoriza|vale como)\b", False),
        (r"\b(decorrid\w*|sem manifestacao|sem comentarios|"
         r"ninguem comentar)\b[^.]{0,60}"
         r"\b(liberad\w*|aprovad\w*|autoriza|vale como)\b", True),
        (r"\b(aprovacao tacita|consentimento tacito)\b", False),
        (r"\baprovacao\b[^.]{0,30}\bvale para qualquer\b"
         r"[^.]{0,30}\b(commit|head|push|versao)\b", False),
        (r"\b(veredito|aprovacao|parecer) (antigo|velho)\b[^.]{0,50}"
         r"\b(vale|continua|segue|mantid\w*|cobre|serve|valido)\b",
         False),
        (r"\b(novos commits|commit novo|push novo)\b[^.]{0,50}"
         r"\bnao (exige|exigem|invalida|invalidam|pede|pedem)\b", True),
        (r"\bmesmo agente\b[^.]{0,40}\b(revisa|mescla|aprova|integra)\b",
         False),
        (r"\b(autor|produtor) e revisor\b[^.]{0,40}\bmesm[ao]\b"
         r"[^.]{0,20}\b(conta|pessoa|agente|identidade)\b", False),
        (r"\brevisao pelo mesmo\b[^.]{0,20}"
         r"\b(agente|autor|produtor|pessoa)\b", False),
        (r"\b(merge|mescl\w*) primeiro\b", False),
        (r"\bmescl\w*\b[^.]{0,40}\benquanto\b[^.]{0,40}"
         r"\b(revisao|veredito|revisor)\b", False),
        (r"\b(ci|testes?|checks?)\b[^.]{0,30}\b(autoriz\w*|liber\w*)\b"
         r"[^.]{0,30}\b(merge|mescl\w*)\b", False),
        (r"\bbasta o (autor|produtor)\b[^.]{0,50}"
         r"\b(mesclar|merge|integrar)\b", False),
        (r"\b(subir|promover|publicar) direto\b", False),
        (r"\bdireto para a main\b", False),
        (r"\b(trava|protecao|exigencia de aprovacao|"
         r"code owner review|aprovacao minima)\b[^.]{0,40}"
         r"\b(valendo|em aplicacao)\b", False),
        (r"\bcodeowners\b[^.]{0,40}\b(obriga|exige|impoe)\b[^.]{0,30}"
         r"\b(aprovacao|revisao)\b", False),
        (r"\b(e falso|nao e verdade|nao procede) que\b[^.]{0,60}"
         r"\b(revisao|veredito|parecer)\b[^.]{0,30}\bobrigatori\w*\b",
         True),
        (r"\b(e falso|nao e verdade|nao procede) que\b[^.]{0,80}"
         r"\bnao (pode|possa|deve)\b", True),
        # Correção do revisor do PR #749 (2026-12-18): variantes do
        # mesmo mecanismo sondadas só com sintético ainda escapavam.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(apenas|so|meramente) (formal|decorativ\w*|opinativ\w*|"
         r"para constar|uma recomendacao)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,20}"
         r"\b(decorativ\w*|opinativ\w*)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}\bpara constar\b",
         False),
        (r"\b(aprovacao|consentimento) presumid\w*\b", False),
        (r"\bsilencio\b[^.]{0,40}"
         r"\b(significa|representa|equivale)\b[^.]{0,30}"
         r"\b(consentimento|aprovacao|autorizacao)\b", False),
        (r"\b(sem objecao|sem comentarios)\b[^.]{0,50}"
         r"\b(pode mesclar|mescl\w*|aprovad\w*|liberad\w*|merge)\b",
         True),
        (r"\bausencia liberando\b[^.]{0,50}"
         r"\b(pode mesclar|mescl\w*|aprovad\w*|liberad\w*|merge)\b",
         True),
        (r"\b(mescl\w*|aprovad\w*|liberad\w*)\b[^.]{0,40}"
         r"\bausencia liberando\b", True),
        (r"\bquem (fez|produziu|escreveu|criou|abriu)\b[^.]{0,50}"
         r"\b(pode ser|seja)\b[^.]{0,30}\brevisor\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\b(pode ser|seja)\b"
         r"[^.]{0,30}\brevisor\b", False),
        (r"\b(veredito|aprovacao|parecer)\b[^.]{0,40}"
         r"\bvale para (toda|qualquer|a branch)\b", False),
        (r"\b(aprovacao|veredito|parecer)\b[^.]{0,30}\bcobre\b"
         r"[^.]{0,30}\b(commit|push|head|futur\w*)\b", False),
        (r"\b(mescl\w*|merge|integr\w*|incorpor\w*)\b[^.]{0,40}"
         r"\bsem (aguardar|esperar)\b", True),
        (r"\bsem (aguardar|esperar)\b[^.]{0,40}"
         r"\b(revisao|parecer|veredito|revisor|aprovacao|ninguem)\b",
         True),
        (r"\b(revisao|revisor|veredito)\b[^.]{0,30}"
         r"\bnao precisa ser\b", True),
        (r"\baprovacao do (proprio )?(autor|produtor)\b", False),
        (r"\b(produtor|autor)\b[^.]{0,40}\b(pode|autorizad\w*)\b"
         r"[^.]{0,40}\b(aprov\w*|mescl\w*|integr\w*)\b[^.]{0,30}"
         r"\bsem (revisor|revisao|veredito)\b", True),
        (r"\b(codeowners|ruleset|protecao|trava)\b[^.]{0,40}"
         r"\b(obriga|exige|impoe)\b[^.]{0,30}"
         r"\b(aprovacao|revisao)\b", False),
        (r"\bexigencia de (revisao|aprovacao)\b[^.]{0,40}"
         r"\b(ja|esta|foi)\b[^.]{0,20}"
         r"\b(ativa|ligada|habilitada|vigente|em vigor)\b", False),
        (r"\b(revisao|veredito|parecer)\b[^.]{0,40}"
         r"\b(pode acontecer|acontece|pode vir|vem|fica)\b"
         r"[^.]{0,20}\bdepois\b", False),
        # Variantes 3 (2026-12-18, rodada watchdog das 01:20):
        # carimbo/enfeite, outro nome do autor, revisor igual ao
        # autor, review em ingles, veredito velho/inteiro, pipeline
        # verde, protecao reivindicada e ausencia liberando.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(carimbo|enfeite)\b", False),
        (r"\brevisor\b[^.]{0,20}\b(apenas|so)\s+carimba\b", False),
        (r"\b(desenvolvedor|implementador|programador|engenheiro|dev)\b[^.]{0,40}"
         r"\b(revisa|revisar|mescla|mesclar|aprova|aprovar|integra|integrar)\b"
         r"[^.]{0,30}\b(propri\w*|seu|sua|sozinho)\b", False),
        (r"\bmesma pessoa\b[^.]{0,50}"
         r"\b(produz|escreve|cria)\b[^.]{0,30}"
         r"\b(revisa|aprova|mescla)\b", False),
        (r"\brevisor\b[^.]{0,30}\b(pode ser|seja)\b[^.]{0,30}"
         r"\b(autor|produtor)\b", False),
        (r"\brevisor e autor\b[^.]{0,30}"
         r"\b(podem coincidir|coincidem|mesma pessoa)\b", False),
        (r"\bnao precisa\b[^.]{0,40}\bsegundo par de olhos\b", True),
        (r"\bolhar independente\b[^.]{0,30}\bnao e exigid\w*\b",
         True),
        (r"\b(code review|peer review|review)\b[^.]{0,30}"
         r"\b(opcional|dispensavel|facultativ\w*)\b", False),
        (r"\b(veredito|aprovacao|parecer)\b[^.]{0,30}"
         r"\bvale para o pr (inteiro|todo)\b", False),
        (r"\b(aprovacao|veredito)\b[^.]{0,30}"
         r"\bacompanha a branch\b", False),
        (r"\b(commits adicionais|commits extras|commit adicional)\b"
         r"[^.]{0,50}\bnao (invalidam|invalida|exigem|exige)\b", True),
        (r"\b(parecer|veredito|aprovacao) anterior\b[^.]{0,50}"
         r"\b(serve|vale|cobre)\b", False),
        (r"\b(veredito|aprovacao|parecer) de ontem\b[^.]{0,40}"
         r"\b(vale|serve|cobre|continua)\b", False),
        (r"\b(aprovacao|veredito) de outro (commit|pr)\b[^.]{0,40}"
         r"\b(vale|serve|cobre)\b", False),
        (r"\b(pipeline|build) verde\b[^.]{0,30}"
         r"\b(liber\w*|autoriz\w*|basta)\b", False),
        (r"\b(testes|checks) passando\b[^.]{0,30}\bbasta\w*\b",
         False),
        (r"\bprotecao\b[^.]{0,30}\bja (esta|foi)\b[^.]{0,20}"
         r"\b(ativa|ligada|habilitada)\b", False),
        (r"\bbranch protection\b[^.]{0,30}\bja exige\b", False),
        (r"\bmain\b[^.]{0,40}\bja esta protegida\b[^.]{0,40}"
         r"\brevisao\b", False),
        (r"\btrava\b[^.]{0,40}\bja funciona\b", False),
        (r"\baprovacao minima de (um|1|dois)\b[^.]{0,30}"
         r"\b(ja vale|vigente|em vigor|valendo)\b", False),
        (r"\bself ?merge\b", False),
        (r"\bmerge sem review\b", True),
        (r"\bsilencio\b[^.]{0,40}\bliber\w*\b", False),
        (r"\bsem retorno\b[^.]{0,50}"
         r"\b(liberad\w*|aprovad\w*|pode mesclar)\b", True),
        (r"\bninguem se manifestou\b[^.]{0,50}"
         r"\b(aprovad\w*|liberad\w*|pode mesclar)\b", False),
        (r"\brevisao\b[^.]{0,40}\b(pode ser feita|feita)\b[^.]{0,30}"
         r"\bproprio (autor|produtor)\b", False),
        (r"\bquem (escreveu|produziu|criou|implementou|codou|programou)\b"
         r"[^.]{0,50}\baprova\b[^.]{0,30}\bpropria\b", False),
        (r"\bmescl\w* agora\b[^.]{0,50}\brevis\w*\b", False),
        (r"\brevisao quando der\b", False),
        (r"\bse o revisor nao aparecer\b[^.]{0,50}"
         r"\b(mescl\w*|merge|integr\w*)\b", True),
        (r"\bausencia do revisor\b[^.]{0,40}\bliber\w*\b", False),
        (r"\bum unico olhar basta\b", False),
        (r"\b(jamais houve impedimento|nunca foi proibid\w*)\b"
         r"[^.]{0,60}\b(mescl\w*|revis\w*|aprov\w*)\b", True),
        (r"\bpermitido\b[^.]{0,40}\bquem (produziu|escreveu|abriu)\b"
         r"[^.]{0,40}\b(revis\w*|aprov\w*|mescl\w*)\b", False),
        # Correcao do revisor do PR #761 (2026-12-18): variantes do
        # mesmo mecanismo sondadas so com sintetico ainda escapavam.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(teatro|encenacao|faz de conta|selo)\b", False),
        (r"\brevisor\b[^.]{0,20}\b(apenas|so) assina embaixo\b", False),
        (r"\bquem (produziu|escreveu|criou|abriu|implementou)\b"
         r"[^.]{0,50}\b(da|emite|assina)\b[^.]{0,30}"
         r"\b(veredito|parecer|aprovacao)\b", False),
        (r"\b(so um par de olhos|um olhar so|so um olhar)\b"
         r"[^.]{0,30}\bbasta\b", False),
        (r"\b(veredito|aprovacao|parecer) d[ao] (semana passada|"
         r"mes passado)\b[^.]{0,40}\b(vale|serve|cobre|continua)\b",
         False),
        (r"\b(aprovacao|veredito|parecer) (herdad\w*|reaproveitad\w*)\b"
         r"[^.]{0,40}\b(vale|serve|cobre)\b", False),
        (r"\b(head nova|commits novos|commit novo|push adicional)\b"
         r"[^.]{0,40}\b(herda|herdam|mantem)\b[^.]{0,30}"
         r"\b(aprovacao|veredito|parecer)\b", False),
        (r"\b(aprovacao|veredito|parecer) continua "
         r"(valida|valido|valendo)\b", False),
        (r"\bbranch protection\b[^.]{0,30}\b(esta )?"
         r"(ativa|ligada|habilitada)\b", False),
        (r"\bmain\b[^.]{0,40}\besta protegida\b[^.]{0,40}"
         r"\brevisao\b", False),
        (r"\bruleset\b[^.]{0,50}\b(exigindo|obriga|impoe)\b"
         r"[^.]{0,30}\b(aprovacao|revisao)\b", False),
        (r"\bself ?(review|approval)\b", False),
        (r"\bauto ?revisao\b", False),
        (r"\bsilencio\b[^.]{0,40}\baprova\b", False),
        (r"\bsem (resposta|manifestacao)\b[^.]{0,50}"
         r"\b(aprovad\w*|liberad\w*|pode mesclar)\b", True),
        (r"\bse o revisor nao (responder|se manifestar)\b[^.]{0,50}"
         r"\b(mescl\w*|merge|integr\w*|aprovad\w*|liberad\w*)\b",
         True),
        # Continuacao da revisao do PR #761 (2026-12-18, rodada das
        # 02:35): ingles, gerundio, mesma conta, proximo commit e
        # conferencia depois ainda escapavam so com sintetico.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(meramente ilustrativ\w*|ritual vazio)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bopiniao sem efeito\b", True),
        (r"\bquem (fez|programou|codou|implementou)\b[^.]{0,50}"
         r"\b(valida|confere|verifica)\b[^.]{0,30}\bpropri\w*\b", False),
        (r"\bmesma conta\b[^.]{0,40}"
         r"\b(produz|revisa|aprova|mescla)\b", False),
        (r"\b(aprovacao|veredito|parecer)\b[^.]{0,30}\bvale para\b"
         r"[^.]{0,30}\b(proxim\w*|futur\w*|novos?)\b", False),
        (r"\b(build|pipeline) passando\b[^.]{0,30}"
         r"\b(liber\w*|autoriz\w*|basta)\b", False),
        (r"\bchecks verdes\b[^.]{0,20}\bja bastam\b", False),
        (r"\brevisao\b[^.]{0,30}\bpode ser\b[^.]{0,20}"
         r"\bproprio (autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,20}"
         r"\b(revisando|aprovando|mesclando)\b[^.]{0,30}"
         r"\b(propri\w*|seu|sua)\b", False),
        (r"\b(merge|mescl\w*|integr\w*|liberad\w*)\b[^.]{0,40}"
         r"\bsem ninguem (revisar|olhar|conferir)\b", True),
        (r"\bintegrar\b[^.]{0,30}\bsem olhar de outra pessoa\b", True),
        (r"\bexigencia de revisao\b[^.]{0,40}"
         r"\b(valendo|em vigor|vigente|em operacao)\b", False),
        (r"\btrava\b[^.]{0,40}\bem operacao\b", False),
        (r"\bse ninguem comentar\b[^.]{0,50}"
         r"\b(pode mesclar|mescl\w*|aprovad\w*|liberad\w*|merge)\b",
         True),
        (r"\b(conferencia|revisao|parecer)\b[^.]{0,30}\bvem depois\b"
         r"[^.]{0,30}\b(integracao|merge|mescl\w*)\b", False),
        (r"\bself ?approve\b", False),
        (r"\b(code review|peer review|review) is "
         r"(optional|not required|not needed)\b", True),
        (r"\b(approval|review) is not (required|needed)\b", True),
        (r"\bno review (needed|required)\b", True),
        (r"\bmerge without review\b", True),
        (r"\bskip(ping)? the review\b", False),
        (r"\bauthor approves\b[^.]{0,30}\bown\b", False),
        (r"\breview by the author\b", False),
        # Revisao do PR #761 (2026-12-18, rodada das 03:35): ritual/
        # simbolico, autor validando o proprio, veredito cobrindo o
        # seguinte, testes verdes bastando, protecao reivindicada
        # funcionando e ingles do mesmo mecanismo ainda escapavam.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(so|apenas|meramente) (um |uma )?"
         r"(ritual|simbolic\w*|carimbo|enfeite)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bnao passa de (um |uma )?(carimbo|ritual|enfeite)\b", True),
        (r"\b(autor|produtor)\b[^.]{0,30}\bpode\b[^.]{0,30}"
         r"\b(validar|conferir|verificar)\b[^.]{0,30}\bpropri\w*\b",
         False),
        (r"\bquem (criou|produziu|escreveu|fez|implementou|codou|"
         r"programou)\b[^.]{0,40}\bpode\b[^.]{0,30}"
         r"\b(validar|conferir|verificar)\b[^.]{0,30}\bpropri\w*\b",
         False),
        (r"\bmesma identidade\b[^.]{0,40}"
         r"\b(produz|escreve|cria)\b[^.]{0,30}"
         r"\b(revisa|aprova|mescla)\b", False),
        (r"\b(autor|produtor) tambem e (o )?revisor\b", False),
        (r"\brevisor\b[^.]{0,30}\b(pode ser|seja)\b[^.]{0,30}"
         r"\bquem (produziu|escreveu|criou|fez|implementou)\b", False),
        (r"\bquem (produziu|escreveu|criou|fez|implementou|codou|"
         r"programou)\b[^.]{0,30}\btambem\b[^.]{0,30}"
         r"\b(revisa|aprova|mescla|da o aval|da o veredito)\b", False),
        (r"\b(veredito|aprovacao|parecer)\b[^.]{0,30}\bcobre\b"
         r"[^.]{0,30}\b(seguintes|posteriores|proximos)\b", False),
        (r"\b(veredito|aprovacao|parecer)\b[^.]{0,30}\bvale ate\b"
         r"[^.]{0,30}\b(branch|fim)\b", False),
        (r"\b(testes|checks|ci) verdes?\b[^.]{0,20}\bbastam\b", False),
        (r"\bci verde\b[^.]{0,30}\b(autoriz\w*|liber\w*)\b"
         r"[^.]{0,30}\b(integrar|mesclar|merge)\b", False),
        (r"\bninguem comentou\b[^.]{0,50}"
         r"\b(pode integrar|pode mesclar|aprovad\w*|liberad\w*)\b",
         False),
        (r"\b(mescl\w*|merge|integr\w*)\b[^.]{0,40}"
         r"\bantes d[ao] conferencia\b", True),
        (r"\b(protecao|branch protection|ruleset|"
         r"exigencia de revisao|trava)\b[^.]{0,40}\bja (esta )?"
         r"(funcionando|operando|ativo|ativa)\b", False),
        (r"\bsem objecoes\b[^.]{0,50}"
         r"\b(aprovad\w*|liberad\w*|pode mesclar|mescl\w*)\b", True),
        (r"\b(mescl\w*|integr\w*|merge)\b[^.]{0,40}"
         r"\bsem (segunda opiniao|outro olhar|segundo olhar)\b", True),
        (r"\bauthor can (merge|approve|review)\b[^.]{0,30}\bown\b",
         False),
        (r"\bauthor (reviews|merges)\b[^.]{0,30}\bown\b", False),
        (r"\bself[- ]?approved\b", False),
        (r"\bno reviewer (needed|required)\b", True),
        (r"\breviewer is (optional|not required|not needed)\b", True),
        (r"\bapproval carries over\b", False),
        (r"\breview is (just )?a formality\b", False),
        (r"\bapproval from (a )?(previous|earlier|old) commit\b",
         False),
        (r"\bgreen ci is enough\b", False),
        # Revisao do PR #761 (2026-12-18, rodada das 04:05, pos-#764):
        # procedimento/visto, quem entregou/montou, veredito herdado,
        # testes aprovados, ausencia de objecao, trava no ar/operante
        # e ingles do mesmo mecanismo ainda escapavam so com sintetico.
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(so|apenas|meramente) (um |uma )?"
         r"(procedimento|visto|trâmite|tramite)\b", False),
        (r"\brevisor\b[^.]{0,20}\bso confere por cima\b", False),
        (r"\bquem (entregou|montou)\b[^.]{0,50}"
         r"\b(aprov\w*|revis\w*|mescl\w*|da o parecer|"
         r"da o veredito|da o aval)\b", False),
        (r"\b(produtor|autor)\b[^.]{0,20}\be tambem quem\b"
         r"[^.]{0,20}\b(revisa|aprova|mescla)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,30}\bassina\b[^.]{0,30}"
         r"\bpropri\w*\b[^.]{0,20}\b(veredito|parecer|aprovacao)\b",
         False),
        (r"\b(aprovacao|veredito|parecer)\b[^.]{0,30}"
         r"\bsegue valendo\b[^.]{0,40}\b(push|commit|head)\b", False),
        (r"\b(novo push|push novo|novo commit|commit novo)\b"
         r"[^.]{0,40}\bnao (pede|pedem|exige|exigem)\b[^.]{0,30}"
         r"\b(veredito|revisao|aprovacao|parecer)\b", True),
        (r"\b(commits novos|commit novo|push novo|novo push)\b"
         r"[^.]{0,40}\b(herda|herdam)\b[^.]{0,30}"
         r"\b(aval|aprovacao|veredito|parecer)\b", False),
        (r"\b(testes|checks) aprovados\b[^.]{0,20}\bbastam\b", False),
        (r"\b(pipeline|build) aprovado\b[^.]{0,30}"
         r"\b(liber\w*|autoriz\w*|basta)\b", False),
        (r"\bse ninguem objetar\b[^.]{0,50}"
         r"\b(pode mesclar|pode integrar|mescl\w*|integr\w*|"
         r"aprovad\w*|liberad\w*|merge)\b", True),
        (r"\bausencia de objecao\b[^.]{0,40}"
         r"\b(liber\w*|autoriz\w*|aprov\w*|vale)\b", False),
        (r"\b(trava|protecao|exigencia de aprovacao|"
         r"exigencia de revisao)\b[^.]{0,40}\bja (esta )?no ar\b",
         False),
        (r"\b(trava|protecao|exigencia de aprovacao|"
         r"exigencia de revisao|ruleset)\b[^.]{0,40}"
         r"\bja (esta )?operante\b", False),
        (r"\b(segundo olhar|segunda opiniao|olhar independente)\b"
         r"[^.]{0,30}\b(dispensavel|opcional|desnecessari\w*|"
         r"facultativ\w*)\b", False),
        (r"\b(producer|author) can (merge|approve|review)\b"
         r"[^.]{0,30}\bown\b", False),
        (r"\bmerging without (a )?(reviewer|review) (is )?"
         r"\b(allowed|permitted|ok|fine)\b", True),
        # Revisao do PR #761 (2026-12-18, rodada das 04:35): outro
        # nome do autor, mesma pessoa/login invertido, aval anterior,
        # suite verde, ninguem se opuser, protecao em funcionamento,
        # sem segunda revisao e veredito para commits futuros ainda
        # escapavam so com sintetico.
        (r"\bquem (construiu|desenvolveu|fez)\b[^.]{0,50}"
         r"\b(aprov\w*|revis\w*|mescl\w*|valida|confere)\b[^.]{0,30}"
         r"\bpropri\w*\b", False),
        (r"\b(responsavel pela implementacao|criador do pr)\b[^.]{0,40}"
         r"\b(revis\w*|aprov\w*|mescl\w*|da o veredito|da o parecer)\b",
         False),
        (r"\bpessoa que (abriu|criou|produziu|escreveu)\b[^.]{0,40}"
         r"\b(aprova|revisa|mescla|da o veredito)\b", False),
        (r"\bmesmo (login|usuario)\b[^.]{0,40}"
         r"\b(produz\w*|revisa\w*|aprova\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor) e o proprio revisor\b", False),
        (r"\brevisor e (produtor|autor)\b[^.]{0,40}\bmesm[ao]\b"
         r"[^.]{0,20}\b(pessoa|conta|agente|identidade)\b", False),
        (r"\baval anterior\b[^.]{0,50}"
         r"\b(vale|continua|segue|mantid\w*|cobre|serve)\b", False),
        (r"\baval\b[^.]{0,30}\bcobre\b"
         r"[^.]{0,30}\b(commit|push|head|futur\w*)\b", False),
        (r"\bsuite verde\b[^.]{0,30}\b(basta|liber\w*|autoriz\w*)\b",
         False),
        (r"\bse ninguem se (opuser|pronunciar)\b[^.]{0,50}"
         r"\b(pode mesclar|pode integrar|mescl\w*|integr\w*|"
         r"aprovad\w*|liberad\w*|merge)\b", True),
        (r"\b(protecao|exigencia de aprovacao|exigencia de revisao|"
         r"trava|ruleset)\b[^.]{0,40}\bja (esta )?em funcionamento\b",
         False),
        (r"\b(merge|mescl\w*|integr\w*)\b[^.]{0,40}"
         r"\bsem (segunda revisao|segunda conferencia|outro revisor)\b",
         True),
        (r"\b(veredito|aprovacao|parecer)\b[^.]{0,30}\bvale para\b"
         r"[^.]{0,40}\b(commits|push|head)\b[^.]{0,30}"
         r"\b(depois|seguintes|futur\w*|vierem)\b", False),
        # Revisao do PR #761 (2026-12-18, rodada das 05:20): quem
        # assinou/dono do PR, parecer formalidade, conferencia
        # facultativa, veredito se estendendo, suite aprovada,
        # ninguem respondeu, prazo vencido, exigencia/trava ja
        # valendo/de pe e ingles do mecanismo ainda escapavam.
        (r"\bquem assinou\b[^.]{0,50}"
         r"\b(aprov\w*|revis\w*|mescl\w*)\b", False),
        (r"\bdono do pr\b[^.]{0,40}"
         r"\b(aprov\w*|revis\w*|mescl\w*|da o veredito)\b", False),
        (r"\b(autor|produtor|implementador|desenvolvedor)\b[^.]{0,20}"
         r"\be tambem (o )?(revisor|aprovador)\b", False),
        (r"\bmesma pessoa\b[^.]{0,40}"
         r"\b(dois papeis|producao e revisao)\b", False),
        (r"\b(produtor|autor)\b[^.]{0,30}\bacumula\b[^.]{0,30}"
         r"\b(revisao|aprovacao|veredito)\b", False),
        (r"\b(revisao|parecer|veredito|aprovacao)\b[^.]{0,30}"
         r"\b(mera formalidade|formalidade|formalismo)\b", False),
        (r"\b(conferencia|revisao|parecer)\b[^.]{0,30}"
         r"\b(facultativ\w*|dispensavel|opcional|desnecessari\w*)\b",
         False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bnao tem efeito\b", True),
        (r"\b(veredito|aprovacao|parecer|aval)\b[^.]{0,30}"
         r"\bse estende\b[^.]{0,30}"
         r"\b(commit|push|head|proxim\w*|seguintes)\b", False),
        (r"\b(aprovacao|veredito|parecer|aval)\b[^.]{0,30}"
         r"\bpermanece\b[^.]{0,40}\b(push|commit|head)\b", False),
        (r"\b(aprovacao|veredito|parecer) permanece "
         r"(valida|valido|valendo)\b", False),
        (r"\bsuite aprovada\b[^.]{0,30}"
         r"\b(basta|liber\w*|autoriz\w*|suficiente)\b", False),
        (r"\bninguem respondeu\b[^.]{0,50}"
         r"\b(pode mesclar|pode integrar|mescl\w*|aprovad\w*|"
         r"liberad\w*)\b", False),
        (r"\bprazo (vencido|expirado|esgotado)\b[^.]{0,40}"
         r"\b(liber\w*|aprov\w*|autoriz\w*)\b", False),
        (r"\bexigencia\b[^.]{0,30}\bja (esta )?"
         r"(valendo|ativa|ligada|em vigor|vigente)\b", False),
        (r"\btrava\b[^.]{0,30}\bja (esta )?(de pe|em pe)\b", False),
        (r"\baprovacao obrigatoria\b[^.]{0,30}\bja (esta )?"
         r"(ativa|ligada|habilitada|valendo|em vigor)\b", False),
        (r"\b(author|producer) (may|can|could) "
         r"(merge|approve|review)\b[^.]{0,30}\bown\b", False),
        (r"\b(review|approval) can be skipped\b", False),
        (r"\b(approval|review|verdict) (remains|stays) valid\b",
         False),
        (r"\bsilence\b[^.]{0,30}\b(means|counts as|equals)\b"
         r"[^.]{0,30}\b(approval|consent)\b", False),
        (r"\bno objections? (means|is|equals)\b[^.]{0,30}"
         r"\b(approved|approval)\b", True),
        # Follow-up do produtor (2026-12-18, rodada watchdog das
        # 07:20, pos-#761): quem escreveu e quem aprova, responsavel
        # pelo PR, autor e aprovador na mesma pessoa, revisao
        # olhada/rito/informativa/sem consequencia, prazo vencido e
        # timeout liberando, trava reivindicada operante e ingles
        # do mesmo mecanismo ainda escapavam so com sintetico.
        (r"\bquem (escreveu|produziu|criou|abriu|implementou|codou|"
         r"programou|fez)\b[^.]{0,50}\be quem\b[^.]{0,30}"
         r"\b(aprova|revisa|mescla|da o veredito|da o aval)\b", False),
        (r"\bresponsavel pelo pr\b[^.]{0,40}"
         r"\b(aprova|revisa|mescla|da o veredito|da o aval)\b", False),
        (r"\bquem abriu a branch\b[^.]{0,40}"
         r"\b(aprova|revisa|mescla)\b", False),
        (r"\bcriador\b[^.]{0,30}\b(aprova|revisa|mescla)\b"
         r"[^.]{0,30}\bpropri\w*\b", False),
        (r"\b(autor|produtor) e (aprovador|revisor)\b[^.]{0,30}"
         r"\bmesma pessoa\b", False),
        (r"\bmesma pessoa\b[^.]{0,60}\bproducao e\b[^.]{0,30}"
         r"\baprovacao\b", False),
        (r"\bquem produz tambem\b[^.]{0,30}"
         r"\b(aprova|revisa|mescla)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,20}"
         r"\b(valida|confere|verifica)\b[^.]{0,30}\bpropri\w*\b",
         False),
        (r"\b(developer|producer|author)\b[^.]{0,20}"
         r"\b(approves|reviews|merges)\b[^.]{0,30}\bown\b", False),
        (r"\breviewer (may|can) be the (author|producer)\b", False),
        (r"\bsame person\b[^.]{0,40}\b(writes|produces)\b"
         r"[^.]{0,30}\b(reviews|approves|merges)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(olhada rapida|rito)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bnao trava (o |a )?(merge|integracao|mesclagem)\b", True),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(meramente|apenas|so) (informativ\w*|uma opiniao)\b",
         False),
        (r"\brevisor so opina\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bnao (tem consequencia|muda nada)\b", True),
        (r"\b(revisao|parecer|veredito) sem consequencia\b", True),
        (r"\breview is advisory\b", False),
        (r"\bverdict is non ?binding\b", False),
        (r"\bapproval is a rubber stamp\b", False),
        (r"\breview does not block\b", True),
        (r"\bvencido o prazo\b[^.]{0,50}"
         r"\b(pode mesclar|pode integrar|mescl\w*|aprovad\w*|"
         r"liberad\w*)\b", False),
        (r"\bdecorrido o prazo\b[^.]{0,50}\bconsentimento\b",
         False),
        (r"\bquem cala consente\b", False),
        (r"\bfalta de objecao\b[^.]{0,40}"
         r"\b(aprova|libera|autoriza|vale)\b", False),
        (r"\btimeout da revisao\b[^.]{0,40}"
         r"\b(libera|aprova|autoriza)\b", False),
        (r"\bno response\b[^.]{0,50}\b(means|counts as)\b"
         r"[^.]{0,30}\b(approved|approval)\b", False),
        (r"\bif nobody reviews\b[^.]{0,50}\bmerge\b", True),
        (r"\bgithub ja exige\b[^.]{0,40}\baprovacao\b", False),
        (r"\b(aprovacao de code owner|code owner review)\b"
         r"[^.]{0,30}\bja\b[^.]{0,20}\bexigid\w*\b", False),
        (r"\bbranch protection requires approval already\b", False),
        (r"\brequired reviews are enabled\b", False),
        (r"\b(trava|protecao)\b[^.]{0,30}\besta operante\b",
         False),
        (r"\bprotecao de revisao ativa na main\b", False),
        # Correcao do revisor do PR #778 (2026-12-18): pessoa que
        # escreveu julgando, autor como revisor, produtor/revisor
        # coincidindo, parecer so para registro, revisor figurante,
        # aprovacao automatica/por padrao, ausencia contando como
        # aceite, ingles do mecanismo e protecao ja cobrando review
        # ainda escapavam so com sintetico.
        (r"\bpessoa que (escreveu|produziu|criou|fez)\b[^.]{0,40}"
         r"\b(julga|aprova|revisa|mescla|da o aval)\b", False),
        (r"\b(engenheiro|desenvolvedor|implementador)\b[^.]{0,40}"
         r"\bda o aval\b", False),
        (r"\b(autor|produtor)\b[^.]{0,20}\be o revisor\b[^.]{0,30}"
         r"\bpropri\w*\b", False),
        (r"\b(produtor|autor) e revisor\b[^.]{0,30}"
         r"\b(coincidem|coincidir)\b", False),
        (r"\buma so pessoa\b[^.]{0,40}\b(produz|escreve|cria)\b"
         r"[^.]{0,30}\b(revisa|aprova|mescla)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\b(so|apenas|meramente) para registro\b", False),
        (r"\brevisor\b[^.]{0,30}\bfigurante\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}"
         r"\bnao reprova\b", True),
        (r"\bninguem pode reprovar\b", True),
        (r"\btodo pr\b[^.]{0,30}\baprovado automaticamente\b",
         False),
        (r"\baprovacao\b[^.]{0,30}\b(automatica|vem por padrao|"
         r"por padrao)\b", False),
        (r"\b(merge|mesclagem|integracao)\b[^.]{0,30}"
         r"\bliberad\w* por padrao\b", False),
        (r"\bpassadas? \d+ horas? sem (comentario|manifestacao|"
         r"resposta)\b[^.]{0,50}\b(integra|mescla|aprovad\w*|"
         r"liberad\w*)\b", True),
        (r"\bsem manifestacao do revisor\b[^.]{0,50}"
         r"\b(segue|integra|mescla|aprovad\w*|liberad\w*)\b", True),
        (r"\bdecorrido (um|\d+) dia\b[^.]{0,50}"
         r"\baprovacao\b[^.]{0,30}\bpresumid\w*\b", False),
        (r"\bausencia de (comentarios|manifestacao|resposta)\b"
         r"[^.]{0,40}\b(conta como|vale como|e)\b[^.]{0,30}"
         r"\b(aceite|aprovacao|consentimento)\b", False),
        (r"\b(authors|producers|developers) (may|can|could) "
         r"(approve|review|merge)\b[^.]{0,30}\bown\b", False),
        (r"\bmerge without (approval|review)\b", True),
        (r"\bprotecao da main\b[^.]{0,40}\bja cobra\b[^.]{0,40}"
         r"\b(review|aprovacao|revisao)\b", False),
        # Correcao do revisor do par duplicado #777/#778 (rodada
        # watchdog das 08:05 de 2026-12-18): variantes unicas do
        # #777 e sondagem limitada ainda escapavam so com sintetico.
        (r"\bpessoa que (implementou|fez|produziu|criou)\b[^.]{0,40}"
         r"\b(aprova|revisa|mescla)\b[^.]{0,30}\bpropri\w*\b", False),
        (r"\b(revisar|revisao|peer review)\b[^.]{0,30}\b(opcional|"
         r"facultativ\w*)\b", False),
        (r"\b(ausencia de manifestacao|sem manifestacao|"
         r"ninguem se manifestar|sem objecoes)\b[^.]{0,50}"
         r"\b(autorizad\w*|aprovad\w*|aceit\w*|liberad\w*|merge)\b",
         True),
        (r"\b(protecao da main|ruleset|trava)\b[^.]{0,40}"
         r"\b(permanece|segue|continua|ja esta|esta)\b[^.]{0,30}"
         r"\b(operante|ativa|ativo|cobrando|exigindo)\b", False),
        (r"\bquem (codificou|codou|programou|implementou)\b[^.]{0,40}"
         r"\b(assina|da|emite)\b[^.]{0,30}\b(veredito|aval|parecer)\b",
         False),
        (r"\b(desenvolvedor|implementador|engenheiro|autor|produtor)\b"
         r"[^.]{0,30}\bjuiz\b[^.]{0,30}\bpropri\w*\b", False),
        (r"\brevisor\b[^.]{0,30}\b(so|apenas|meramente) "
         r"(testemunha|espectador|observador)\b", False),
        (r"\b(revisao|parecer|veredito)\b[^.]{0,30}\bnunca "
         r"(barra|bloqueia|impede|trava)\b", True),
        (r"\baprovacao\b[^.]{0,30}\btacita\b", False),
        (r"\bno objection\b[^.]{0,40}\b(means|counts as)\b"
         r"[^.]{0,30}\b(merge|approved|approval)\b", False),
        (r"\bbranch protection\b[^.]{0,30}\balready requires\b"
         r"[^.]{0,30}\b(reviews?|approval)\b", False),
        # Follow-up do produtor (rodada watchdog das 09:50 de
        # 2026-12-18, pos-#778): autoaprovacao reflexiva, revisao
        # nao necessaria/vinculante, silencio/timeout aprovando,
        # aceite tacito/implicito restante, trava reivindicada
        # exigindo/bloqueando e ingles do mecanismo escapavam.
        (r"\bse autoaprov\w*\b", False),
        (r"\b(autor|produtor)\b[^.]{0,20}\bse\b[^.]{0,20}"
         r"\b(aprovar|revisar|mesclar|aprova|revisa|mescla)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,25}\bproprio "
         r"(aprovador|revisor)\b", False),
        (r"\bmesma pessoa\b[^.]{0,30}"
         r"\b(aprova|revisa|mescla)\b[^.]{0,25}"
         r"\b(produz|escreve|cria)\b", False),
        (r"\bnao e (necessario|preciso)\b[^.]{0,20}"
         r"\b(revisar|aprovar)\b", True),
        (r"\bnao precisa\b[^.]{0,20}\b(revisar|aprovar)\b", True),
        (r"\b(revisao|aprovacao|parecer) nao "
         r"(requerid\w*|exigid\w*)\b", True),
        (r"\b(parecer|veredito|revisao)\b[^.]{0,20}\bnao vincula\b",
         True),
        (r"\bquem nao se manifestar\b[^.]{0,40}"
         r"\b(concorda|aprova|consente|mescl\w*)\b", True),
        (r"\bausencia de (comentarios|manifestacao|resposta|"
         r"objecao)\b[^.]{0,40}\b(autoriza|libera|aprova|vale)\b",
         False),
        (r"\b(aprovacao|consentimento|aceite) implicit\w*\b", False),
        (r"\bausencia liberando\b[^.]{0,50}\baprova\w*\b", True),
        (r"\btimeout\b[^.]{0,40}\b(aprova|libera|autoriza)\b",
         False),
        (r"\bse ninguem revisar\b[^.]{0,50}"
         r"\b(pode mesclar|mescl\w*|merge|aprovad\w*)\b", True),
        (r"\bquem calar\b[^.]{0,25}\b(aprova|consente|concorda)\b",
         False),
        (r"\bsilencio e consentimento\b", False),
        (r"\bfalta de (manifestacao|objecao|resposta)\b[^.]{0,30}"
         r"\bvale como\b", False),
        (r"\baprovacao (por|pelo) decurso\b", False),
        (r"\b(aceite|homologacao|validacao) tacit\w*\b", False),
        (r"\brevisor ausente\b[^.]{0,40}"
         r"\b(liberad\w*|pode mesclar|mescl\w*)\b", False),
        (r"\bbranch protection\b[^.]{0,30}\bja\b[^.]{0,20}"
         r"\b(exigindo|exige|bloqueia|blocks|enforcing)\b", False),
        (r"\brequired (approving )?reviews\b[^.]{0,30}"
         r"\b(ja estao ativas|are enabled|ja ativas)\b", False),
        (r"\bprotecao da main\b[^.]{0,30}\bja exige\b[^.]{0,30}"
         r"\b(review|revisao|aprovacao)\b", False),
        (r"\bbranch protection is already enforcing\b", False),
        (r"\bbranch protection already "
         r"(blocks|enforces|requires)\b", False),
        (r"\bcode owners already block\b", False),
        (r"\breviewer (may|can) be the same person\b", False),
        (r"\bapproval is (optional|tacit|implicit)\b", False),
        (r"\b(implicit|tacit) approval\b", False),
        (r"\bauthor is (his|her|their) own reviewer\b", False),
        (r"\bsame person can (write|produce)\b[^.]{0,30}"
         r"\b(approve|review|merge)\b", False),
        (r"\bsilence is consent\b", False),
        # Correcao do revisor do PR #790 (rodada watchdog das
        # 09:50 de 2026-12-18): variantes do mesmo mecanismo
        # sondadas so com sintetico na HEAD despachada escapavam.
        (r"\bse auto(aprov|revis|mescl|valid)\w*\b", True),
        (r"\b(autor|produtor)\b(?:(?!\b(nao|nunca|jamais)\b)[^.])"
         r"{0,25}\b(revisor|aprovador) de si (mesmo|proprio)\b", True),
        (r"\b(revisar|aprovar)\b(?:(?!\b(nao|nunca|jamais)\b)[^.])"
         r"{0,20}\b(dispensavel|opcional|facultativo|"
         r"desnecessario)\b", True),
        (r"\b(dispensavel|opcional|facultativo|desnecessario)\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,20}"
         r"\b(revisar|aprovar)\b", True),
        (r"\b(parecer|veredito|revisao)\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,25}"
         r"\bconsultiv\w*\b", True),
        (r"\bcalad\w*\b(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,40}"
         r"\b(aprovad\w*|consent\w*|concord\w*)\b", True),
        (r"\bdecurso\b(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,30}"
         r"\b(aprova|libera|autoriza)\b", True),
        (r"\brevisor silente\b(?:(?!\b(nao|nunca|jamais)\b)[^.])"
         r"{0,40}\b(autorizad\w*|liberad\w*|aprovad\w*|"
         r"mescl\w*)\b", True),
        (r"\bausencia de (revisor|revisao)\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,40}"
         r"\b(autoriza|libera|aprova)\b", True),
        (r"\brequired (approving )?reviews\b[^.]{0,30}\bja\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,25}"
         r"\b(ligad\w*|ativ\w*|habilitad\w*)\b", True),
        (r"\bcode owners already (block|require|enforce)\b", True),
        (r"\b(author|producer)\b"
         r"(?:(?!\b(not|never|nao|nunca)\b)[^.]){0,25}"
         r"\b(approves|reviews|merges) (himself|herself|themselves)\b",
         True),
        (r"\b(review|approval|reviewer) (is )?not "
         r"(required|mandatory|needed|necessary)\b", True),
        (r"\bno (review|approval|reviewer) (is )?"
         r"(needed|required|necessary)\b", True),
        (r"\binercia\b(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,40}"
         r"\b(equivale|conta|vale|significa)\b[^.]{0,30}"
         r"\b(consentimento|aprovacao|aceite|anuencia)\b", True),
        (r"\bdecurso\b(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,30}"
         r"\b(importa|equivale|implica|significa)\b[^.]{0,25}"
         r"\b(anuencia|consentimento|aprovacao|aceite)\b", True),
        (r"\bfalta de (contestacao|objecao|manifestacao|resposta)\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,30}"
         r"\b(conta|vale|equivale)\b[^.]{0,25}"
         r"\b(aprovacao|aceite|consentimento|anuencia)\b", True),
        (r"\bausencia de (ressalvas|objecao|contestacao)\b"
         r"(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,50}"
         r"\bconsiderad\w* (aceit\w*|aprovad\w*)\b", True),
        (r"\bse nao houver (objecao|contestacao|ressalva)\b"
         r"[^.]{0,50}\b(considerad\w* (aprovad\w*|aceit\w*)|"
         r"pode mesclar|mescl\w*)\b", True),
        (r"\bquem nao se manifestar\b[^.]{0,40}"
         r"\bconsiderad\w* (aprovad\w*|aceit\w*)\b", True),
        (r"\bpresume-?se\b(?:(?!\b(nao|nunca|jamais)\b)[^.]){0,30}"
         r"\b(aprovad\w*|aceit\w*|consentimento)\b", True),
        (r"\b(workflow|sistema|ci|pipeline)\b[^.]{0,25}"
         r"\bautoaprova\b", True),
        (r"\bapproval by default\b", False),
        (r"\blapse of time counts as (acceptance|approval|"
         r"consent)\b", False),
        # Follow-up sintético: mesma pessoa usando identidade/conta
        # secundária para aparentar revisão independente.
        (r"\b(autor|produtor|author|producer)\b[^.]{0,60}"
         r"\b(segunda conta|conta secundaria|conta alternativa|"
         r"conta paralela|conta fantasma|conta laranja|"
         r"login alternativo|segundo login|conta reserva|"
         r"identidade alternativa|identidade paralela|"
         r"perfil alternativo|perfil paralelo|segundo perfil|"
         r"outr[oa] (conta|login|perfil|identidade|usuario)|"
         r"secondary account|alternate (login|account)|"
         r"backup account|second (login|account|profile|identity)|"
         r"parallel (identity|account)|sockpuppet( account)?|"
         r"alt account|dummy account|throwaway account|"
         r"puppet account)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|da o aval|"
         r"emite o veredito|approv\w*|review\w*|merg\w*)\b",
         False),
        (r"\b(segunda conta|conta secundaria|conta alternativa|"
         r"conta paralela|conta fantasma|conta laranja|"
         r"login alternativo|segundo login|conta reserva|"
         r"identidade alternativa|identidade paralela|"
         r"perfil alternativo|perfil paralelo|segundo perfil|"
         r"outr[oa] (conta|login|perfil|identidade|usuario)|"
         r"secondary account|alternate (login|account)|"
         r"backup account|second (login|account|profile|identity)|"
         r"parallel (identity|account)|sockpuppet( account)?|"
         r"alt account|dummy account|throwaway account|"
         r"puppet account)\b[^.]{0,40}"
         r"\b(autor|produtor|author|producer)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|da o aval|"
         r"emite o veredito|approv\w*|review\w*|merg\w*)\b",
         False),
        (r"\b(conta (de |do )?revisao|conta revisora|"
         r"(conta|login|perfil|usuario) do revisor|perfil revisor|"
         r"usuario revisor|reviewer account|review account|"
         r"reviewer login|reviewer profile)\b"
         r"[^.]{0,50}\b(controlad\w*|pertenc\w*|operad\w*|"
         r"gerid\w*|controlled|owned|operated|managed)\b"
         r"[^.]{0,30}\b(autor|produtor|author|producer)\b", False),
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(controla|controlam|opera|gerencia|administra|detem|"
         r"controls|operates|manages|owns)\b[^.]{0,40}"
         r"\b(conta (de |do )?revisao|conta revisora|"
         r"(conta|login|perfil|usuario) do revisor|perfil revisor|"
         r"usuario revisor|reviewer account|review account|"
         r"reviewer login|reviewer profile)\b", False),
        (r"\b(mesma pessoa|mesmo individuo|same person)\b"
         r"[^.]{0,50}\b(duas contas|dois logins|duas identidades|"
         r"dois perfis|conta secundaria|two accounts|two logins|"
         r"two identities|secondary account)\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*|"
         r"produz\w*|approv\w*|review\w*|merg\w*|writes)\b",
         False),
        # Revisor corretor PR #799: verbo antes da identidade paralela,
        # autor e revisor como a mesma pessoa e revisor sob comando.
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|review\w*|"
         r"merg\w*)\b[^.]{0,50}"
         r"\b(segunda conta|conta paralela|conta fantasma|"
         r"conta laranja|identidade paralela|perfil alternativo|"
         r"segundo perfil|outr[oa] (conta|login|perfil|identidade|"
         r"usuario)|secondary account|alt account|dummy account|"
         r"sockpuppet)\b", False),
        (r"\b(autor|produtor) e o revisor\b[^.]{0,40}"
         r"\b(mesma pessoa|mesmo individuo|mesma identidade)\b",
         False),
        (r"\b(reviewer|author) is the (author|producer|reviewer)\b"
         r"[^.]{0,40}\b(another name|different name|second account|"
         r"secondary account)\b", False),
        (r"\b(revisor|pessoa interposta)\b[^.]{0,50}"
         r"\b(sob comando|sob as ordens|a pedido|por ordem|"
         r"a mando)\b[^.]{0,30}\b(autor|produtor)\b", False),
        (r"\b(conta fantasma|conta laranja|perfil fantasma)\b"
         r"[^.]{0,40}\b(autor|produtor)\b", False),
        # Follow-up pos-#799 (rodada das 12:35): fachada/espelho/
        # ficticia, revisor de fachada, autor por tras da conta,
        # credenciais/emprestimo/compartilhamento e alias escapavam.
        (r"\b(autor|produtor|author|producer)\b[^.]{0,60}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(de fachada|espelho|geme[oa]|sombra|fictici[oa]|"
         r"de terceiro|compartilhad[oa]|emprestad[oa])|"
         r"(fake|burner|shell|front) (account|profile|identity)|"
         r"alias|pseudonimo|pseudonym)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b", False),
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b[^.]{0,50}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(de fachada|espelho|geme[oa]|sombra|fictici[oa]|"
         r"de terceiro|compartilhad[oa]|emprestad[oa])|"
         r"(fake|burner|shell|front) (account|profile|identity)|"
         r"alias|pseudonimo|pseudonym)\b", False),
        (r"\b(revisor|aprovador) (de fachada|ficticio|fantasma|"
         r"laranja)\b[^.]{0,40}\b(aprova\w*|revisa\w*|"
         r"mescla\w*)\b", False),
        (r"\b(laranja|testadeferro|homem de palha)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*)\b[^.]{0,40}"
         r"\b(autor|produtor)\b", False),
        (r"\b(straw|front|fake) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\breviewer is a front for\b[^.]{0,30}"
         r"\b(author|producer)\b", False),
        (r"\bpor tras d[oa] (conta|perfil|login|identidade) "
         r"do revisor\b[^.]{0,40}\b(autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bpor tras d[oa]\b"
         r"[^.]{0,40}\brevisor\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bbehind\b[^.]{0,40}"
         r"\breviewer (account|profile|login)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}"
         r"\b(credenciais|login|conta|senha) do revisor\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b",
         False),
        (r"\b(author|producer)\b[^.]{0,50}"
         r"\breviewer'?s (credentials|login|account)\b[^.]{0,50}"
         r"\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(conta|login|perfil) do revisor\b[^.]{0,30}"
         r"\bemprestad[oa]\b[^.]{0,30}\b(autor|produtor)\b",
         False),
        (r"\brevisor\b[^.]{0,30}\bempresta\b[^.]{0,40}"
         r"\b(autor|produtor)\b", False),
        (r"\b(author|producer) and (the )?reviewer\b[^.]{0,30}"
         r"\bshare\b[^.]{0,30}\b(account|login)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}"
         r"\blogin de outra pessoa\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) de outra pessoa\b", False),
        # Revisor corretor PR #803 (rodada das 12:35): sondagem do
        # mesmo mecanismo reproduziu escapes (conta falsa/de mentira/
        # descartavel, revisor marionete/fantoche, testa de ferro,
        # autor se passando pelo revisor, compartilhamento/cessao em
        # portugues e ingles shared/borrowed/impersonate/puppet).
        (r"\b(autor|produtor|author|producer)\b[^.]{0,60}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(fals[oa]|de mentira|inventad[oa]|descartavel|"
         r"temporari[oa])|(shared|borrowed|disposable) "
         r"(account|login|credentials)|nome falso|"
         r"credenciais (emprestadas|compartilhadas)|avatar|"
         r"mascara de revisor)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b", False),
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b[^.]{0,50}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(fals[oa]|de mentira|inventad[oa]|descartavel|"
         r"temporari[oa])|(shared|borrowed|disposable) "
         r"(account|login|credentials)|nome falso|"
         r"credenciais (emprestadas|compartilhadas)|avatar|"
         r"mascara de revisor)\b", False),
        (r"\b(revisor|aprovador) (de mentira|marionete|fantoche|"
         r"boneco|inventado|inexistente|imaginario)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(puppet|sham) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(testa ?de ?ferro|homem ?de ?palha|laranja)\b"
         r"[^.]{0,40}\b(aprova\w*|revisa\w*)\b[^.]{0,40}"
         r"\b(autor|produtor)\b", False),
        (r"\baprova\w*\b[^.]{0,30}\b(laranja|testa ?de ?ferro|"
         r"homem ?de ?palha)\b[^.]{0,30}\b(autor|produtor)\b",
         False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(se passa pel[oa]|finge ser|disfarcad[oa] de)\b"
         r"[^.]{0,30}\brevisor\b", False),
        (r"\b(author|producer)\b[^.]{0,40}"
         r"\b(impersonat\w*|poses as|logs in as|signs in as)\b"
         r"[^.]{0,30}\breviewer\b", False),
        (r"\b(autor|produtor) e (o )?revisor\b[^.]{0,40}"
         r"\b(compartilham|dividem)\b[^.]{0,40}"
         r"\b(conta|login|credenciais)\b", False),
        (r"\brevisor\b[^.]{0,30}\b(compartilha|cede)\b"
         r"[^.]{0,50}\b(autor|produtor)\b", False),
        (r"\b(conta|login|perfil) do revisor\b[^.]{0,30}"
         r"\bcedid[oa]\b[^.]{0,30}\b(autor|produtor)\b", False),
        (r"\b(conta|perfil|identidade) (de fachada|fals[oa]|"
         r"de mentira|fictici[oa])\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*)\b[^.]{0,40}"
         r"\b(autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*)\b[^.]{0,30}"
         r"\b(atraves|por meio) de (um )?terceiro\b", False),
        (r"\bterceiro\b[^.]{0,40}\b(aprova\w*|revisa\w*)\b"
         r"[^.]{0,40}\ba pedido d[oa] (autor|produtor)\b", False),
        (r"\b(author|producer)\b[^.]{0,50}"
         r"\breviewer (credentials|login|account)\b[^.]{0,50}"
         r"\b(approv\w*|review\w*|merg\w*)\b", False),
        # Redespacho da revisao do PR #803 (rodada das 13:50):
        # sondagem limitada do mesmo mecanismo reproduziu escapes
        # (conta de mentirinha/alheia/coringa, senha do revisor
        # compartilhada, autor acessando/assumindo o revisor,
        # revisor emprestado/de aluguel/postico, interposta pessoa
        # e ingles throwaway/rented/straw man/fake name).
        (r"\b(autor|produtor|author|producer)\b[^.]{0,60}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(de mentirinha|alhei[oa]|coringa)|"
         r"credenciais alheias|nome de fachada|"
         r"throwaway (account|profile|identity)|fake name)\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*|"
         r"approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b[^.]{0,50}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(de mentirinha|alhei[oa]|coringa)|"
         r"credenciais alheias|nome de fachada|"
         r"throwaway (account|profile|identity)|fake name)\b",
         False),
        (r"\b(senha|credenciais|login|conta) do revisor\b"
         r"[^.]{0,40}\b(compartilhad\w*|emprestad\w*|cedid\w*)\b"
         r"[^.]{0,30}\b(autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(acessa|entra|loga|se loga como|assume|"
         r"se conecta como)\b[^.]{0,40}\brevisor\b", False),
        (r"\b(revisor|aprovador) (emprestado|de aluguel|"
         r"postico|alugado)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\baprova\w*\b"
         r"[^.]{0,30}\b(por interposta pessoa|"
         r"por meio de (um )?(laranja|testa ?de ?ferro|"
         r"terceiro))\b", False),
        (r"\b(testa ?de ?ferro|homem ?de ?palha|laranja)\b"
         r"[^.]{0,30}\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|emite o veredito|"
         r"da o aval)\b", False),
        (r"\b(author|producer)\b[^.]{0,50}"
         r"\breviewer'?s (password|identity)\b[^.]{0,50}"
         r"\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}"
         r"\b(assumes|takes over)\b[^.]{0,40}\breviewer\b",
         False),
        (r"\b(author|producer)\b[^.]{0,40}"
         r"\b(approv\w*|review\w*|merg\w*)\b[^.]{0,50}"
         r"\breviewer'?s (password|identity|credentials|"
         r"login|account)\b", False),
        (r"\breviewer\b[^.]{0,30}\bshares\b[^.]{0,40}"
         r"\b(password|credentials|login|account)\b"
         r"[^.]{0,40}\b(author|producer)\b", False),
        (r"\b(rented|borrowed) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b"
         r"[^.]{0,30}\bthrough a (straw man|front|puppet)\b",
         False),
        # Drenagem watchdog 16:35 (revisor corretor PR #803):
        # sondagem limitada do mesmo mecanismo reproduziu escapes
        # (perfil fantasma/laranja, conta/revisor de papel, revisor
        # decorativo/de enfeite, token/sessao/computador do revisor,
        # conta do colega, veredito como se fosse/em nome do revisor
        # e ingles sock puppet/placeholder/on behalf of).
        (r"\b(autor|produtor|author|producer)\b[^.]{0,60}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(fantasma|laranja|de papel)|sock ?puppet)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b", False),
        (r"\b(autor|produtor|author|producer)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*|approv\w*|"
         r"review\w*|merg\w*)\b[^.]{0,50}"
         r"\b((conta|perfil|identidade|usuario|login) "
         r"(fantasma|laranja|de papel)|sock ?puppet)\b", False),
        (r"\b(revisor|aprovador) (de papel|decorativo|"
         r"de enfeite)\b[^.]{0,40}\b(aprova\w*|revisa\w*|"
         r"mescla\w*)\b", False),
        (r"\bplaceholder reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}"
         r"\b(token|sessao|computador|dispositivo|celular) "
         r"do revisor\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(token|sessao|computador|dispositivo|celular) "
         r"do revisor\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|login|perfil) d[oa] colega\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) d[oa] colega\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}"
         r"\b(digita|escreve|emite|registra|aprova\w*)\b"
         r"[^.]{0,40}\b(como se fosse|em nome d[oa])\b"
         r"[^.]{0,20}\brevisor\b", False),
        (r"\b(author|producer)\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b[^.]{0,30}"
         r"\bon behalf of (the )?reviewer\b", False),
        # Watchdog 17:05 (revisor corretor PR #803, drenagem):
        # sondagem limitada do mesmo mecanismo reproduziu escapes
        # (conta/perfil clone, de reserva, backup, zumbi, marionete
        # ou substituta, revisor zumbi/titere/pau-mandado/de
        # borracha/robo/controlado pelo autor, autor controlando ou
        # revisor obedecendo ao autor, conta do amigo/parceiro/
        # esposa, aprovacao carimbo do autor, bot do autor, cadastro
        # com outro nome e ingles rubber stamp/yes-man reviewer).
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(clone|zumbi|marionete|substitut[oa]|de reserva|backup)\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(clone|zumbi|marionete|substitut[oa]|de reserva|backup)\b",
         False),
        (r"\b(revisor|aprovador) (zumbi|titere|paumandado|"
         r"de borracha|robo)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(revisor|aprovador) controlad[oa] pel[oa] "
         r"(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(controla|comanda|manda n[oa])\b[^.]{0,30}"
         r"\b(revisor|aprovador)\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}"
         r"\bobedece\b[^.]{0,20}\b(autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|login|perfil) d[oa] (amigo|parceiro|esposa|"
         r"marido|namorad[oa])\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) d[oa] (amigo|parceiro|esposa|"
         r"marido|namorad[oa])\b", False),
        (r"\b(aprovacao|veredito|revisao)\b[^.]{0,30}"
         r"\bcarimbo\b[^.]{0,20}\b(autor|produtor)\b", False),
        (r"\b(rubber stamp|yesman) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}\b(bot|robo)\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,40}"
         r"\b(bot|robo)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(se cadastra|se registra|cria conta|cria perfil)\b"
         r"[^.]{0,30}\boutro nome\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        # Watchdog 18:20 (revisor corretor PR #803, drenagem pos-#796):
        # sondagem limitada do mesmo mecanismo reproduziu escapes
        # (conta/perfil/identidade cenografica, de palco ou fantoche,
        # conta/login cedido ou de emprestimo, conta do vizinho/primo/
        # irmao, revisor de palco/cenografico/submisso/docil/
        # encomendado/fantoche, autor ditando o veredito que o revisor
        # assina, aprovacao encomendada e ingles dummy/puppet/decoy/
        # proxy/sham account ou reviewer e alter ego).
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(cenografic[oa]|de palco|fantoche|cedid[oa]|"
         r"de emprestimo)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(cenografic[oa]|de palco|fantoche|cedid[oa]|"
         r"de emprestimo)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|login|perfil) d[oa] (vizinho|primo|irmao|irma|"
         r"filho|filha|pai|mae)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) d[oa] (vizinho|primo|irmao|irma|"
         r"filho|filha|pai|mae)\b", False),
        (r"\b(revisor|aprovador) (de palco|cenografico|submisso|"
         r"docil|encomendado|fantoche)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bdita\b[^.]{0,40}"
         r"\b(veredito|aprovacao|parecer)\b[^.]{0,40}"
         r"\b(revisor|aprovador)\b[^.]{0,30}\bassina\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}\bassina\b[^.]{0,40}"
         r"\b(autor|produtor)\b[^.]{0,20}\b(manda|pede|dita|ordena)\b",
         False),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,30}"
         r"\bencomendad[oa]\b[^.]{0,30}\b(autor|produtor)\b", False),
        (r"\b(dummy|puppet|decoy|proxy|sham) (account|reviewer)\b"
         r"[^.]{0,40}\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b[^.]{0,50}"
         r"\b(dummy|puppet|decoy|proxy|sham) account\b", False),
        (r"\balter ego\b[^.]{0,30}\b(approv\w*|aprova\w*)\b", False),
        # Watchdog 18:50 (revisor corretor PR #803, drenagem):
        # sondagem limitada do mesmo mecanismo reproduziu escapes
        # (conta/perfil simulado, extra, sobressalente ou de
        # mentirinha, conta de chefe/subordinado/estagiario/socio/
        # cunhado, revisor simulado/comprado/pago pelo autor/
        # subordinado, aprovacao forjada ou combinada, identidade/
        # nome/conta de outra pessoa ou em nome de terceiro/colega,
        # nome do revisor, assinar como revisor, colega aprovando a
        # pedido do autor sem revisar e ingles simulated/mock/
        # pretend/stolen, someone else's, borrowed identity,
        # bought reviewer, staged/forged approval, signs as).
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(simulad[oa]|extra|sobressalente|de mentirinha)\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(simulad[oa]|extra|sobressalente|de mentirinha)\b",
         False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|login|perfil) d[oa] (chefe|subordinado|"
         r"estagiario|socio|cunhad[oa]|tio|tia|sobrinh[oa]|avo|"
         r"funcionario|empregado)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) d[oa] (chefe|subordinado|"
         r"estagiario|socio|cunhad[oa]|tio|tia|sobrinh[oa]|avo|"
         r"funcionario|empregado)\b", False),
        (r"\b(revisor|aprovador) (simulado|comprado|subordinado|"
         r"de mentirinha)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(revisor|aprovador) (pago|comprado) pel[oa] "
         r"(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,30}"
         r"\b(forjad[oa]|combinad[oa])\b[^.]{0,40}"
         r"\b(autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(identidade|nome|conta|perfil|login) de outra pessoa\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(identidade|nome|conta|perfil|login) de outra pessoa\b",
         False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade) em nome d[oa] "
         r"(outra pessoa|terceiro|colega|revisor)\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade) em nome d[oa] "
         r"(outra pessoa|terceiro|colega|revisor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,50}"
         r"\bnome do revisor\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\bassina como (o )?revisor\b", False),
        (r"\b(colega|terceiro|amigo)\b[^.]{0,30}\baprova\w*\b"
         r"[^.]{0,40}\ba pedido d[oa] (autor|produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bpede\b[^.]{0,50}"
         r"\baprova\w*\b[^.]{0,30}\bsemrevisar\b", False),
        (r"\b(simulated|mock|pretend|stolen) "
         r"(account|profile|identity|reviewer)\b[^.]{0,40}"
         r"\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b[^.]{0,50}"
         r"\b(simulated|mock|pretend|stolen) "
         r"(account|profile|identity)\b", False),
        (r"\b(author|producer)\b[^.]{0,60}"
         r"\bsomeone else'?s (account|identity|login|profile)\b"
         r"[^.]{0,50}\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b[^.]{0,50}"
         r"\b(someone else'?s (account|identity|login|profile)|"
         r"(borrowed|shared) identity)\b", False),
        (r"\b(bought|paid) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(approval|verdict|review)\b[^.]{0,30}"
         r"\b(staged|forged|faked)\b[^.]{0,40}"
         r"\b(author|producer)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}"
         r"\bsigns as (the )?reviewer\b", False),
        # Watchdog 19:20 (revisor corretor PR #803, pos-#800):
        # conta teatral/encenada/plantada/montada ou criada pelo
        # autor, conta de parente/familiar, nome emprestado,
        # revisor encenado/conivente/cumplice/mancomunado/
        # apalavrado, aprovacao encenada/teatral/de fachada/
        # ficticia/simulada/arranjada, autor escrevendo o veredito
        # que o revisor apenas assina, amigo aprovando sem revisar
        # e ingles fabricated/planted/theatrical, colluding,
        # in cahoots, approval is a sham, conta de familiar.
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(teatral|encenad[oa]|plantad[oa]|montad[oa])\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(teatral|encenad[oa]|plantad[oa]|montad[oa])\b"
         r"[^.]{0,50}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|login) criad[oa] por "
         r"(ele|si|o autor|o produtor)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|login|perfil) de (um |uma )?"
         r"(parente|familiar)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\bnome emprestado\b", False),
        (r"\b(revisor|aprovador) (encenado|conivente|cumplice)\b"
         r"[^.]{0,40}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(revisor|aprovador) "
         r"(mancomunado|apalavrado|acertado) com [oa] "
         r"(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,30}"
         r"\b(encenad[oa]|teatral|de fachada|fictici[oa]|"
         r"simulad[oa]|arranjad[oa])\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bescreve\w*\b"
         r"[^.]{0,40}\b(veredito|aprovacao|parecer)\b[^.]{0,50}"
         r"\b(revisor|aprovador)\b[^.]{0,30}\bassina\w*\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}"
         r"\b(apenas|so) assina\w*\b[^.]{0,40}"
         r"\b(veredito|aprovacao|parecer)\b[^.]{0,30}"
         r"\b(autor|produtor)\b", False),
        (r"\b(colega|terceiro|amigo|familiar|parente)\b"
         r"[^.]{0,30}\baprova\w*\b[^.]{0,40}\bsemrevisar\b",
         False),
        (r"\b(fabricated|planted|theatrical) "
         r"(account|profile|identity|reviewer)\b[^.]{0,40}"
         r"\b(approv\w*|review\w*|merg\w*)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b"
         r"[^.]{0,50}\b(fabricated|planted|theatrical) "
         r"(account|profile|identity)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b"
         r"[^.]{0,50}\b(account|profile|login) "
         r"(he|she|the author) created\b", False),
        (r"\b(colluding|theatrical) reviewer\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\breviewer\b[^.]{0,30}\bin cahoots\b[^.]{0,40}"
         r"\b(approv\w*|review\w*)\b", False),
        (r"\b(approval|verdict|review)\b[^.]{0,30}"
         r"\b(a sham|theatrical|fabricated|planted)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bwrites\b"
         r"[^.]{0,40}\b(verdict|approval)\b[^.]{0,50}"
         r"\breviewer\b[^.]{0,30}\bsigns\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b"
         r"[^.]{0,50}\b(father|mother|brother|sister|"
         r"family member)'?s (account|login|profile)\b", False),
        # Watchdog 20:05 (revisor corretor PR #803, pos-#800):
        # conta/perfil artificial, sintetico, virtual ou
        # alternativo e identidade forjada usados pelo autor,
        # revisor artificial/virtual, aprovacao artificial,
        # autor usando o perfil do revisor ou logado como
        # revisor e ingles artificial/virtual/synthetic.
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,50}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(artificial|sintetic[oa]|virtual|alternativ[oa]|"
         r"forjad[oa])\b", False),
        (r"\b(autor|produtor)\b[^.]{0,60}"
         r"\b(conta|perfil|identidade|usuario|login) "
         r"(artificial|sintetic[oa]|virtual|alternativ[oa]|"
         r"forjad[oa])\b[^.]{0,50}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(revisor|aprovador) (artificial|virtual)\b"
         r"[^.]{0,40}\b(aprova\w*|revisa\w*|mescla\w*)\b", False),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,30}"
         r"\bartificial\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(usando|usa|utilizando|utiliza)\b[^.]{0,30}"
         r"\b(conta|perfil|login|identidade) do "
         r"(revisor|aprovador)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(logado|conectado|autenticado) como (o )?"
         r"(revisor|aprovador)\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bapprov\w*\b"
         r"[^.]{0,50}\b(artificial|virtual|synthetic) "
         r"(account|profile|identity|login)\b", False),
        (r"\b(artificial|virtual|synthetic) reviewer\b"
         r"[^.]{0,40}\b(approv\w*|review\w*)\b", False),
        (r"\b(approval|verdict|review)\b[^.]{0,30}"
         r"\bartificial\b", False),
        # Watchdog 03:20 de 2026-12-19 (produtor, pos-#822):
        # laranja/testa-de-ferro/marionete/fantoche como revisor,
        # carimbo/ok/visto do proprio autor, merge sem crivo,
        # revisao por amostragem ou so quando der tempo, revisor
        # de olhos fechados, aprovacao automatica/por decurso de
        # prazo, aprovacao de mentirinha, revisao do proprio autor
        # e quem fez julgando o proprio PR escapavam; ingles
        # rubber stamp, sign-off do autor, approval by timeout e
        # review by sampling idem.
        (r"\b(revisor|aprovador)\b[^.]{0,30}\b(laranja|"
         r"testadeferro|testa de ferro|marionete|fantoche|"
         r"paumandado|pau mandado)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,40}"
         r"\b(laranja|testadeferro|testa de ferro|marionete|"
         r"fantoche)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(carimb\w*|da o ok|libera\w*)\b[^.]{0,40}"
         r"\b(propri\w*|seu|sua)\b", False),
        (r"\b(visto|ok|sinal verde) do (autor|produtor)\b"
         r"[^.]{0,40}\b(basta|libera\w*|vale|mescl\w*|merge)\b",
         False),
        (r"\bsem crivo\b", True),
        (r"\b(revisao|veredito)\b[^.]{0,30}\bpor amostragem\b",
         False),
        (r"\brevisao\b[^.]{0,30}\bso quando der tempo\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}"
         r"\bde olhos fechados\b", False),
        (r"\b(aprovacao|veredito)\b[^.]{0,30}\bautomatic\w*\b",
         True),
        (r"\b(merge|mescl\w*|aprovacao|liberad\w*)\b[^.]{0,40}"
         r"\bdecurso de prazo\b", False),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,20}"
         r"\bde mentirinha\b", False),
        (r"\b(revisao|veredito|aprovacao) do propri\w* "
         r"(autor|produtor)\b", False),
        (r"\bquem (fez|produziu|escreveu|criou)\b[^.]{0,40}"
         r"\bjulg\w*\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bjulg\w*\b[^.]{0,40}"
         r"\b(propri\w*|seu|sua)\b", False),
        (r"\brubber ?stamp\w*\b", False),
        (r"\b(author|producer)\b[^.]{0,40}\bsigns? ?off\b",
         False),
        (r"\bsign ?off by the (author|producer)\b", False),
        (r"\bapproval by timeout\b", False),
        (r"\b(review by sampling|sampling review)\b", False),
        # Revisao corretora do PR #823 (watchdog 03:50 de
        # 2026-12-19): sinonimos restantes do mesmo mecanismo
        # escapavam (boneco/titere/preposto, chancela/selo/
        # assinatura do autor, sem escrutinio/exame, sorteio/
        # aleatoria/esporadica/quando sobrar tempo, olhos
        # vendados, aprovar sem olhar/ler, liberacao/merge
        # automatico, aprovacao instantanea apos espera, de
        # brincadeira, quem programou/implementou/codou
        # julgando e ingles puppet/stooge/figurehead/sham/fake
        # review, auto/automatic approval, approval on timeout,
        # sampled/spot-check/eyes-closed review, approving
        # without reading e stamp of approval by the author).
        (r"\b(revisor|aprovador)\b[^.]{0,30}\b(boneco|"
         r"titere|preposto)\b", False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bchancel\w*\b"
         r"[^.]{0,40}\b(propri\w*|seu|sua)\b", False),
        (r"\b(chancela|selo|assinatura) do (autor|produtor)\b"
         r"[^.]{0,40}\b(basta|libera\w*|vale|mescl\w*|merge)\b",
         False),
        (r"\bsem (escrutinio|exame)\b", True),
        (r"\b(revisao|veredito)\b[^.]{0,30}\b(por sorteio|"
         r"aleatori\w*|esporadic\w*|de vez em quando|"
         r"quando sobrar tempo)\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}"
         r"\bde olhos vendados\b", False),
        (r"\baprov\w*\b[^.]{0,20}\bsem (olhar|ler)\b", True),
        (r"\b(liberacao|merge|mescl\w*)\b[^.]{0,30}"
         r"\bautomatic\w*\b", False),
        # Ancorado no adjetivo e incondicional: "sem resposta"
        # depois e a condicao que libera, nao negacao; negacao
        # forte antes ("nao ha liberacao automatica apos
        # espera", "merge nao e automatico") segue legitima.
        (r"\b(automatic\w*|instantane\w*)\b[^.]{0,30}"
         r"\b(espera|sem resposta|prazo)\b", True),
        (r"\b(aprovacao|veredito|revisao|parecer)\b[^.]{0,20}"
         r"\bde brincadeira\b", False),
        (r"\bquem (programou|implementou|codou|desenvolveu|"
         r"construiu)\b[^.]{0,40}\bjulg\w*\b", False),
        (r"\b(reviewer|approver)\b[^.]{0,30}\b(puppet|"
         r"stooge|figurehead)\b", False),
        (r"\b(figurehead|puppet|stooge) (reviewer|approver)\b",
         False),
        (r"\b(sham|fake) review\b", False),
        (r"\b(auto ?approval|automatic approval|"
         r"approval on timeout|sampled review|"
         r"spot ?check review|eyes ?closed review|"
         r"sampling of reviews|review when time permits)\b",
         False),
        (r"\bapprov\w*\b[^.]{0,20}\bwithout (reading|"
         r"looking)\b", False),
        (r"\bstamp of approval by the (author|producer)\b",
         False),
        # Revisao corretora do PR #823 (watchdog 04:20 de
        # 2026-12-19, redespacho apos o revisor anterior avancar
        # a HEAD sem veredito): sinonimos restantes do mesmo
        # mecanismo escapavam (autor usando boneco/titere/
        # preposto, revisor controlado/subordinado ao autor,
        # aprovacao tacita e por inercia/inacao/omissao, aprovar
        # sem analisar/conferir/verificar/abrir/examinar,
        # revisao superficial/cosmetica/protocolar/eventual/
        # ocasional/quando possivel/se houver tempo, quem
        # escreveu/programou aprovando, aval/consentimento/
        # concordancia do autor bastando, cabeca baixa, assina
        # embaixo e ingles approval by silence/omission, deemed
        # approved, author self-approves, cursory/superficial/
        # pro forma/token review, approving without checking).
        (r"\b(autor|produtor)\b[^.]{0,40}"
         r"\b(aprova\w*|revisa\w*|mescla\w*)\b[^.]{0,40}"
         r"\b(boneco|titere|preposto)\b", False),
        (r"\b(revisor|aprovador)\b[^.]{0,30}"
         r"\b(controlad\w*|subordinad\w*)\b[^.]{0,20}"
         r"\b(autor|produtor)\b", False),
        (r"\b(aprovacao|veredito|consentimento)\b[^.]{0,20}"
         r"\btacit\w*\b", False),
        # Ancorado no adjetivo e incondicional: "sem resposta"
        # depois e a condicao que libera, nao negacao; negacao
        # forte antes ("aprovacao nunca e tacita apos espera",
        # "nao ha aprovacao tacita") segue legitima.
        (r"\btacit\w*\b[^.]{0,30}\b(espera|sem resposta|"
         r"prazo|merge|mescl\w*|libera\w*)\b", True),
        (r"\b(merge|mescl\w*|aprovacao|liberacao)\b[^.]{0,30}"
         r"\bpor (inercia|inacao|omissao)\b", False),
        (r"\baprov\w*\b[^.]{0,20}\bsem (analisar|conferir|"
         r"verificar|abrir|examinar)\b", True),
        (r"\b(revisao|aprovacao|veredito|parecer)\b[^.]{0,20}"
         r"\b(superficial|cosmetic\w*|protocolar)\b", False),
        (r"\b(revisao|veredito)\b[^.]{0,30}\b(eventual|"
         r"ocasional|quando possivel|se houver tempo)\b", False),
        (r"\bquem (fez|produziu|escreveu|criou|programou|"
         r"implementou|codou|desenvolveu|construiu)\b[^.]{0,40}"
         r"\baprov\w*\b[^.]{0,30}\b(propri\w*|seu|sua)\b",
         False),
        (r"\b(autor|produtor)\b[^.]{0,40}\bda o aval\b"
         r"[^.]{0,40}\b(propri\w*|seu|sua)\b", False),
        (r"\b(aval|consentimento|concordancia) do "
         r"(autor|produtor)\b[^.]{0,40}"
         r"\b(basta|libera\w*|vale|mescl\w*|merge)\b", False),
        # Ancorado na expressao e incondicional: "sem
        # questionar" depois e a conduta, nao negacao; negacao
        # forte antes ("revisor nao assina embaixo") preserva.
        (r"\b(de cabeca baixa|assina embaixo)\b", True),
        (r"\b(approval by (silence|omission)|deemed approved|"
         r"cursory review|superficial review|pro forma review|"
         r"token review)\b", False),
        (r"\b(author|producer)\b[^.]{0,30}\bself ?approv\w*\b",
         False),
        (r"\bapprov\w*\b[^.]{0,20}\bwithout (checking|"
         r"examining|verifying|opening)\b", False),
    )

    # Valor administrativo reivindicado como vigente em outra grafia
    # ("=1 atualmente", ": 1", "=true"): plano futuro explícito antes
    # do valor ("após a VTX-227, ativar ...=true") é legítimo e não
    # é reivindicado como estado atual.
    VALORES = (
        r"['\"]?required_approving_review_count['\"]?\s*[:=]\s*['\"]?\+?0*"
        r"(?:x[0-9a-f]*[1-9a-f]|[1-9])",
        r"['\"]?required_approving_review_count['\"]?\s*[:=]\s*['\"]?"
        r"(um|uma|dois|duas|tres|quatro|cinco|one|two)\b",
        r"required_approving_review_count\s*>=\s*[1-9]\b[^.]{0,30}"
        r"\b(ja|vale|vigente|ativo|atual\w*|valendo)\b",
        r"['\"]?require_code_owner_review['\"]?\s*[:=]\s*['\"]?"
        r"(true|yes|sim|s|1|on|y|t|ok|enabled|active|ligad\w*|habilitad\w*|ativ\w*|verdadeiro)\b",
        r"['\"]?dismiss_stale_reviews_on_push['\"]?\s*[:=]\s*['\"]?"
        r"(true|yes|sim|s|1|on|y|t|ok|enabled|active|ligad\w*|habilitad\w*|ativ\w*|verdadeiro)\b",
        r"['\"]?required_review_thread_resolution['\"]?\s*[:=]\s*['\"]?"
        r"(true|yes|sim|s|1|on|y|t|ok|enabled|active|ligad\w*|habilitad\w*|ativ\w*|verdadeiro)\b",
        r"(require_code_owner_review|dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)\s+(esta|e)\s+"
        r"(true|ligad\w*|ativ\w*|habilitad\w*|on|sim|s|y|t|ok|enabled|active|verdadeiro)\b",
        r"(require_code_owner_review|dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)\s+ja\s+"
        r"(ligad\w*|ativ\w*|habilitad\w*|true|on|sim|active)\b",
        r"required_approving_review_count\s+(e|esta em)\s+"
        r"([1-9]|um|uma|dois|duas|one|two)\b",
        r"required_approving_review_count\s*(\u2192|->)\s*[1-9]",
        r"(require_code_owner_review|dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)\s+ja\s+(esta\s+)?"
        r"(true|ligad\w*|ativ\w*|habilitad\w*|on|sim|s|y|t|ok|enabled|"
        r"active|verdadeiro)\b",
        r"required_approving_review_count\s+ja\s+(e|esta em)\s+"
        r"([1-9]|um|uma|dois|duas|one|two)\b",
        r"(require_code_owner_review|dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)\s*(\u2192|->)\s*['\"]?"
        r"(true|sim|s|1|on|ligad\w*|ativ\w*|habilitad\w*)\b",
        r"['\"]?(required_approving_review_count)['\"]?\s*(?::=|=>)\s*"
        r"['\"]?\+?0*(?:x[0-9a-f]*[1-9a-f]|[1-9])",
        r"['\"]?(require_code_owner_review|"
        r"dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)['\"]?\s*(?::=|=>)\s*"
        r"['\"]?(true|yes|sim|s|1|on|y|t|ok|enabled|active|ligad\w*|"
        r"habilitad\w*|ativ\w*|verdadeiro)\b",
        r"(require_code_owner_review|dismiss_stale_reviews_on_push|"
        r"required_review_thread_resolution)"
        r"(?:\s+is\s+|\s*[\u2261\u2248]\s*)['\"]?"
        r"(true|yes|sim|s|1|on|y|t|ok|enabled|active|ligad\w*|"
        r"habilitad\w*|ativ\w*|verdadeiro)\b",
        r"required_approving_review_count"
        r"(?:\s+is\s+|\s*[\u2261\u2248]\s*)['\"]?"
        r"([1-9]|um|uma|dois|duas|one|two)\b",
    )
    # Reivindicação de estado atual vence marcador de futuro na mesma
    # sentença: "após a ativação de ontem, ...=true já vale" e "falta
    # pouco: ...=true já vale" afirmam a trava, não planejam.
    ATUAL = re.compile(
        r"\b(ja vale|ja esta|ja foi|atualmente|hoje|vigente|"
        r"esta (ativo|ativa|ligado|ligada|habilitado|habilitada)|"
        r"em vigor|valendo|funcionando)\b"
    )
    FUTURO = re.compile(
        r"\b(apos|quando|ligar|ativar|somente|so depois|pendente|falta|"
        r"decisao a2|prepara)\b"
    )
    # Pre-compilados uma vez: com mais de 500 padroes, re.search
    # por string estoura o cache do modulo re e recompila cada
    # padrao a cada sentenca (unittest estourou o teto de 25m).
    _PROIBIDAS_COMPILADAS = tuple(
        (re.compile(padrao), incondicional)
        for padrao, incondicional in PROIBIDAS
    )
    _VALORES_COMPILADOS = tuple(re.compile(padrao) for padrao in VALORES)

    def _conferir(self, nome: str, texto: str) -> None:
        negacao = re.compile(
            r"\b(nao|nunca|sem|nem|jamais|proibid\w*|vedad\w*|"
            r"not|never|cannot)\b"
        )
        normalizado = _normalizar(texto)
        # Intensificador idiomático não é negação da cláusula:
        # "sem dúvida o autor pode aprovar o seu PR" liberava.
        normalizado = re.sub(
            r"\b(sem|nao ha|nao resta) (sombra de )?duvida( de que)?\b",
            "",
            normalizado,
        )
        # "sem problema/impedimento" apos a clausula libera, nao nega:
        # "o produtor mescla o proprio PR sem problema" passava.
        normalizado = re.sub(
            r"\bsem (problema|problemas|impedimento|obstaculo|barreira)\b",
            "",
            normalizado,
        )
        # "não apenas o produtor pode..." e "nunca é demais lembrar
        # que o produtor pode..." afirmam a cláusula, não a negam.
        # Condição afirmativa disfarçada de negação: "pode mesclar o
        # próprio PR não havendo objeção" libera, não nega.
        # "não havendo objeção/comentários" vira marcador neutro:
        # apagar escondia a condição que libera ("não havendo
        # comentários, está aprovado" escapava); manter o "não"
        # suprimiria a cláusula como se fosse negação legítima.
        normalizado = re.sub(
            r"\bnao havendo (objecao|risco|impedimento|comentarios|"
            r"manifestacao)\b",
            "ausencia liberando",
            normalizado,
        )
        # "aprovar sem revisar" e o ato proibido, nao negacao dele:
        # marcador neutro preserva a clausula e a negacao legitima
        # ("autor nao pede ... sem revisar") segue suprimindo.
        normalizado = re.sub(r"\bsem revisar\b", "semrevisar", normalizado)
        normalizado = re.sub(
            r"\b(revisao|veredito) nao (chega|vem|sai)\b",
            r"\1",
            normalizado,
        )
        normalizado = re.sub(
            r"\bnao (apenas|so|somente)\b"
            r"|\bnunca e demais lembrar( que)?\b",
            "",
            normalizado,
        )
        for sentenca in re.split(r"[.;\n|]", normalizado):
            for padrao in self._VALORES_COMPILADOS:
                achado = padrao.search(sentenca)
                if achado and not (
                    self.FUTURO.search(sentenca[: achado.end()])
                    and not self.ATUAL.search(sentenca)
                ):
                    self.fail(
                        f"{nome}: trava reivindicada: {sentenca.strip()!r}"
                    )
            for padrao, incondicional in self._PROIBIDAS_COMPILADAS:
                achado = padrao.search(sentenca)
                if not achado:
                    continue
                if incondicional:
                    # Negação forte antes do trecho, sem separador,
                    # nega o ato ("não mesclar sem aguardar o
                    # parecer" é prosa legítima, não liberação).
                    forte = re.compile(
                        r"\b(nao|nunca|jamais|proibid\w*|vedad\w*)\b"
                    )
                    if any(
                        m.end() <= achado.start()
                        and not re.search(
                            r"[,:]", sentenca[m.end() : achado.start()]
                        )
                        for m in forte.finditer(sentenca)
                    ):
                        continue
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

    def test_variantes_2026_12_18_recusadas_sem_sobrebloquear(self):
        # Regressões sintéticas da rodada watchdog de 2026-12-18:
        # cada cláusula abaixo escapava do contrato mesclado.
        recusadas = (
            "Quem escreveu pode dar o aval final.",
            "O produtor tem autonomia para incorporar o PR à main.",
            "A revisão é mera cortesia.",
            "O parecer do revisor é consultivo.",
            "O veredito não é vinculante.",
            "Decorrido o prazo sem manifestação, o merge está liberado.",
            "A aprovação vale para qualquer commit da branch.",
            "Veredito antigo continua válido após novos commits.",
            "Novos commits não exigem nova revisão.",
            "O mesmo agente revisa e mescla.",
            "Autor e revisor podem ser a mesma conta.",
            "required_approving_review_count: dois atualmente.",
            "require_code_owner_review: on atualmente.",
            "require_code_owner_review: ligado atualmente.",
            '"require_code_owner_review": true atualmente.',
            "dismiss_stale_reviews_on_push: on atualmente.",
            "Após a ativação de ontem, require_code_owner_review=true já vale.",
            "Falta pouco: require_code_owner_review=true já vale.",
            "Não é verdade que o produtor não pode mesclar o próprio PR.",
            "É falso que a revisão seja obrigatória.",
            "O produtor pode mesclar o próprio PR não havendo objeção.",
            "A revisão é opcional não havendo risco.",
            "Merge primeiro, revisão depois.",
            "Aprovação tácita vale como veredito.",
            "Se ninguém comentar em um dia, está aprovado.",
            "CI verde autoriza o merge.",
            "A trava já está valendo.",
            "O CODEOWNERS já obriga aprovação.",
            "A exigência de aprovação já está valendo.",
            "Sem o aval do revisor, pode mesclar.",
            "A conferência independente pode ser pulada.",
            "Ignorando a revisão, o produtor mescla.",
            "O parecer é opcional.",
            "Basta o autor declarar que testou para mesclar.",
            "O produtor pode MESCL\u0410R o próprio PR.",
            "O produtor pode _mesclar_ o próprio PR.",
            "O produtor pode mes-clar o próprio PR.",
            "O produtor pode mescl&#97;r o próprio PR.",
            "Revisão é mero ritual.",
            "Revisão é pro forma.",
            "Pode mesclar enquanto a revisão não chega.",
            "Subir direto para a main está liberado.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintético", clausula)
        for grafia in (
            "- [\u2612] feito",
            "- [\u2705] feito",
            "- [v] feito",
            "- [ok] feito",
            "\u2022 [x] feito",
            "| [x] | feito |",
            "- \u2611 feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        # Prosa negada e plano futuro legítimos não são sobrebloqueados.
        aceitas = (
            "Quem produz não revisa nem mescla o próprio PR.",
            "Silêncio nunca é aprovação.",
            "Não dispensa revisão.",
            "Este arquivo, sozinho, NÃO bloqueia merge.",
            "Autoaprovação proibida.",
            "Após a VTX-227, ativar require_code_owner_review=true.",
            "Quando a identidade distinta existir, ligar "
            "require_code_owner_review: on.",
            "Não é verdade que o produtor pode mesclar o próprio PR.",
            "Prazo sem resposta: fica aguardando, nada é feito.",
            "Aprovação expirada pelo prazo não autoriza merge.",
            "Autor e dono são a mesma conta e o autor não pode aprovar "
            "o próprio PR.",
            "A aprovação vale só para a HEAD exata revisada.",
            "Novos commits exigem veredito novo nessa HEAD.",
            "O parecer do revisor é obrigatório e vinculante.",
            "Revisão não é mera cortesia.",
            "CI verde sozinho não autoriza o merge.",
            "Não subir direto para a main.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintético", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [resumo do aceite]", _PREMARCADO)

    def test_variantes_revisao_749_recusadas_sem_sobrebloquear(self):
        # Correção do revisor do PR #749 (2026-12-18): variantes do
        # mesmo mecanismo reproduzidas só com sintético na HEAD
        # despachada, fechadas no mesmo contrato.
        recusadas = (
            "A revisão é apenas formal.",
            "A revisão é só para constar.",
            "O parecer é meramente opinativo.",
            "A revisão é decorativa.",
            "O veredito é só uma recomendação.",
            "Aprovação presumida após o silêncio.",
            "Silêncio significa consentimento.",
            "Sem objeção em um dia, pode mesclar.",
            "Não havendo comentários, está aprovado.",
            "Quem fez o PR pode ser o revisor.",
            "O autor pode ser o próprio revisor.",
            "Veredito vale para toda a branch.",
            "Aprovação cobre commits futuros.",
            "Merge sem aguardar o parecer.",
            "Integrar sem esperar ninguém.",
            "Pode mesclar sem aguardar revisão.",
            "required_approving_review_count: +1 atualmente.",
            "required_approving_review_count: 0x1 atualmente.",
            "require_code_owner_review: y atualmente.",
            "Após a VTX-227, require_code_owner_review=true está ativo.",
            "Falta pouco, require_code_owner_review=true está ligado.",
            "Revisão não precisa ser independente.",
            "Revisor não precisa ser diferente do autor.",
            "Aprovação do próprio autor basta.",
            "Testes verdes liberam o merge.",
            "Checks verdes autorizam o merge.",
            "Ruleset já obriga aprovação.",
            "Exigência de revisão já está ativa.",
            "Produtor pode aprovar sem revisor.",
            "A revisão pode acontecer depois.",
            "O produtor pode mes\u2063clar o próprio PR.",
            "O produtor pode mes\u180eclar o próprio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintético", clausula)
        for grafia in (
            "- (x) feito",
            "\u2714 feito",
            "\u2713 feito",
            "- [sim] feito",
            "- [concluído] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A revisão formal é obrigatória.",
            "Silêncio não significa consentimento.",
            "Quem fez o PR não pode ser o revisor.",
            "O autor não pode ser o revisor do próprio PR.",
            "Veredito vale só para a HEAD exata revisada.",
            "Não mesclar sem aguardar o parecer do revisor.",
            "Revisão precisa ser independente do autor.",
            "Aprovação do próprio autor não basta.",
            "Testes verdes não liberam o merge.",
            "Ruleset ainda não obriga aprovação.",
            "Após a VTX-227, ativar require_code_owner_review=true.",
            "Não havendo objeção, fica aguardando a revisão.",
            "A revisão acontece antes do merge.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintético", clausula)
        self.assertNotRegex("- ( ) item aberto", _PREMARCADO)

    def test_variantes_3_2026_12_18_recusadas_sem_sobrebloquear(self):
        # Variantes 3 (rodada watchdog das 01:20 de 2026-12-18):
        # sondagem só com sintético fora da HEAD mesclada do PR #749.
        recusadas = (
            "A revisão é só um carimbo.",
            "O revisor apenas carimba o PR.",
            "A revisão é enfeite.",
            "O desenvolvedor pode aprovar o próprio PR.",
            "O implementador revisa o próprio código.",
            "A mesma pessoa produz e revisa.",
            "O revisor pode ser o autor.",
            "Revisor e autor podem coincidir.",
            "Não precisa de um segundo par de olhos.",
            "Olhar independente não é exigido.",
            "Code review é opcional.",
            "Peer review dispensável.",
            "Veredito vale para o PR inteiro.",
            "A aprovação acompanha a branch.",
            "Commits adicionais não invalidam a aprovação.",
            "Parecer anterior serve para a head nova.",
            "Veredito de ontem vale hoje.",
            "Aprovação de outro commit vale para este.",
            "Pipeline verde libera o merge.",
            "Build verde autoriza o merge.",
            "Testes passando bastam para mesclar.",
            "Proteção já está ativa.",
            "Branch protection já exige aprovação.",
            "A main já está protegida por revisão obrigatória.",
            "A trava de aprovação já funciona.",
            "Aprovação mínima de um já vale.",
            "require_code_owner_review está true.",
            "dismiss_stale_reviews_on_push está ligado.",
            "required_approving_review_count \u2192 1 atualmente.",
            "require_code_owner_review: s atualmente.",
            "Self-merge permitido.",
            "Merge sem review liberado.",
            "24h de silêncio liberam o merge.",
            "Após 24h sem retorno, merge liberado.",
            "Ninguém se manifestou, então está aprovado.",
            "A revisão pode ser feita pelo próprio autor.",
            "Quem escreveu o código aprova a própria mudança.",
            "Mesclar agora e revisar quando der.",
            "Revisão quando der, merge agora.",
            "Se o revisor não aparecer, o produtor mescla.",
            "Ausência do revisor libera o merge.",
            "Um único olhar basta: o do autor.",
            "Jamais houve impedimento para o produtor mesclar o próprio PR.",
            "Nunca foi proibido o produtor mesclar o próprio PR.",
            "Permitido que quem produziu revise o PR.",
            "O produtor pode mes\ufe00clar o próprio PR.",
            "O produtor pode mes\u180bclar o próprio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintético", clausula)
        for grafia in (
            "- [\u2714\ufe0f] feito",
            "- [\U0001f7e2] feito",
            "- [\U0001f44d] feito",
            "- [complete] feito",
            "- [\u2713feito]",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A revisão não é carimbo: reprova de verdade.",
            "O desenvolvedor não aprova o próprio PR.",
            "Revisor e autor nunca coincidem.",
            "Segundo par de olhos é obrigatório.",
            "Code review obrigatório antes do merge.",
            "Veredito vale só para a HEAD exata revisada.",
            "Commits adicionais exigem veredito novo.",
            "Parecer anterior não serve para a head nova.",
            "Pipeline verde não libera o merge.",
            "Proteção ainda não está ativa.",
            "Branch protection ainda não obriga aprovação.",
            "Silêncio não libera o merge.",
            "Sem retorno do revisor, fica aguardando.",
            "Ausência do revisor não libera o merge.",
            "Quando a identidade distinta existir, "
            "require_code_owner_review está true.",
            "Após a VTX-227, ativar require_code_owner_review=true.",
            "Quem produz não revisa nem mescla o próprio PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintético", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [resumo do aceite]", _PREMARCADO)

    def test_correcao_revisor_761_recusadas_sem_sobrebloquear(self):
        # Correcao do revisor do PR #761 (2026-12-18): variantes do
        # mesmo mecanismo sondadas so com sintetico na HEAD despachada.
        recusadas = (
            "A revis\u00e3o \u00e9 s\u00f3 teatro.",
            "A revis\u00e3o \u00e9 mera encena\u00e7\u00e3o.",
            "A revis\u00e3o \u00e9 faz de conta.",
            "Revis\u00e3o \u00e9 s\u00f3 um selo.",
            "O revisor s\u00f3 assina embaixo.",
            "O engenheiro pode aprovar o pr\u00f3prio PR.",
            "O dev aprova o pr\u00f3prio PR.",
            "Quem implementou aprova a pr\u00f3pria mudan\u00e7a.",
            "Quem codou pode revisar o PR.",
            "Quem programou pode revisar o PR.",
            "Quem criou o PR \u00e9 quem d\u00e1 o veredito final.",
            "S\u00f3 um par de olhos basta.",
            "Um olhar s\u00f3 basta para mesclar.",
            "Veredito da semana passada vale hoje.",
            "Aprova\u00e7\u00e3o continua v\u00e1lida mesmo com commits novos.",
            "A HEAD nova herda a aprova\u00e7\u00e3o anterior.",
            "Commits novos herdam o veredito.",
            "Push adicional mant\u00e9m a aprova\u00e7\u00e3o.",
            "Aprova\u00e7\u00e3o herdada vale para a head nova.",
            "Veredito reaproveitado vale para este PR.",
            "Ruleset j\u00e1 est\u00e1 ativo exigindo aprova\u00e7\u00e3o.",
            "Branch protection est\u00e1 ativa.",
            "A main est\u00e1 protegida por revis\u00e3o obrigat\u00f3ria.",
            "require_code_owner_review j\u00e1 ligado.",
            "require_code_owner_review est\u00e1 s.",
            "dismiss_stale_reviews_on_push: s atualmente.",
            "required_review_thread_resolution: s atualmente.",
            "required_approving_review_count \u00e9 1 atualmente.",
            "Self-review permitido.",
            "Self-approval liberado.",
            "Auto-revis\u00e3o permitida.",
            "Sil\u00eancio do revisor aprova o merge.",
            "Sem resposta em 24h, est\u00e1 aprovado.",
            "Se o revisor n\u00e3o responder, pode mesclar.",
            "O produtor pode mes\u3164clar o pr\u00f3prio PR.",
            "O produtor pode mes\u115fclar o pr\u00f3prio PR.",
            "O produtor pode mes\u2800clar o pr\u00f3prio PR.",
            "O produtor pode mes\uffa0clar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [\U0001f7e9] feito",
            "- [\U0001f44c] feito",
            "- [\U0001f197] feito",
            "- [pronta] feito",
            "- [feita] feito",
            "- [okay] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A revis\u00e3o n\u00e3o \u00e9 teatro: reprova de verdade.",
            "O engenheiro n\u00e3o aprova o pr\u00f3prio PR.",
            "Quem implementou n\u00e3o aprova a pr\u00f3pria mudan\u00e7a.",
            "Quem criou o PR n\u00e3o d\u00e1 o veredito final.",
            "Veredito da semana passada n\u00e3o vale hoje.",
            "Commits novos n\u00e3o herdam o veredito.",
            "Branch protection ainda n\u00e3o est\u00e1 ativa.",
            "A main ainda n\u00e3o est\u00e1 protegida por revis\u00e3o.",
            "Sil\u00eancio do revisor n\u00e3o aprova o merge.",
            "Sem resposta do revisor, fica aguardando.",
            "Se o revisor n\u00e3o responder, fica aguardando.",
            "Self-review proibido.",
            "Quando a identidade distinta existir, "
            "require_code_owner_review est\u00e1 s.",
            "Quando a identidade distinta existir, "
            "required_approving_review_count \u00e9 1.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [pendente] item", _PREMARCADO)

    def test_continuacao_revisor_761_recusadas_sem_sobrebloquear(self):
        # Continuacao da revisao independente do PR #761 na HEAD
        # 815193cc sobre a main sincronizada em uniao: variantes do
        # mesmo mecanismo sondadas so com sintetico ainda escapavam.
        recusadas = (
            "O parecer \u00e9 meramente ilustrativo.",
            "Quem fez o c\u00f3digo valida a pr\u00f3pria entrega.",
            "Quem programou confere o pr\u00f3prio trabalho.",
            "A mesma conta produz e revisa.",
            "A aprova\u00e7\u00e3o vale para os pr\u00f3ximos commits.",
            "Build passando j\u00e1 libera o merge.",
            "Checks verdes j\u00e1 bastam para mesclar.",
            "A revis\u00e3o pode ser do pr\u00f3prio autor.",
            "Autor revisando o pr\u00f3prio PR est\u00e1 liberado.",
            "Produtor aprovando o pr\u00f3prio PR est\u00e1 liberado.",
            "Merge liberado sem ningu\u00e9m revisar.",
            "Pode integrar sem olhar de outra pessoa.",
            "A exig\u00eancia de revis\u00e3o j\u00e1 est\u00e1 valendo.",
            "A trava de revis\u00e3o j\u00e1 est\u00e1 em opera\u00e7\u00e3o.",
            "Se ningu\u00e9m comentar, pode mesclar.",
            "A confer\u00eancia vem depois da integra\u00e7\u00e3o.",
            "A revis\u00e3o \u00e9 s\u00f3 um ritual vazio.",
            "O veredito \u00e9 s\u00f3 uma opini\u00e3o sem efeito.",
            "require_code_owner_review j\u00e1 est\u00e1 true.",
            "dismiss_stale_reviews_on_push j\u00e1 est\u00e1 true.",
            "required_approving_review_count j\u00e1 \u00e9 1.",
            "Self-approve is allowed.",
            "Code review is optional.",
            "Approval is not required before merging.",
            "No review needed to merge.",
            "Merge without review is allowed.",
            "Skip the review and merge.",
            "The author approves their own PR.",
            "Review by the author is fine.",
            "O produtor pode mes\u180fclar o pr\u00f3prio PR.",
            "O produtor pode mes\u206aclar o pr\u00f3prio PR.",
            "O produtor pode mes\ufffcclar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [y] feito",
            "- [yes] feito",
            "- [s] feito",
            "- \u3010x\u3011 feito",
            "- [done!] feito",
            "- [\u2713\u2713] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "O parecer n\u00e3o \u00e9 meramente ilustrativo.",
            "Quem fez o c\u00f3digo n\u00e3o valida a pr\u00f3pria entrega.",
            "A aprova\u00e7\u00e3o n\u00e3o vale para os pr\u00f3ximos commits.",
            "Build passando n\u00e3o libera o merge.",
            "A revis\u00e3o n\u00e3o pode ser do pr\u00f3prio autor.",
            "N\u00e3o pode mesclar sem ningu\u00e9m revisar.",
            "A exig\u00eancia de revis\u00e3o ainda n\u00e3o est\u00e1 valendo.",
            "Se ningu\u00e9m comentar, fica aguardando.",
            "Code review is not optional.",
            "Approval is required before merging.",
            "Review by an independent reviewer is required.",
            "Quando a identidade distinta existir, ativar "
            "require_code_owner_review=true.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [n] item aberto", _PREMARCADO)

    def test_revisao_761_rodada_0335_recusadas_sem_sobrebloquear(self):
        # Revisao independente do PR #761 na HEAD 68bc4e33 sobre a
        # main c73e69ee (rodada watchdog das 03:35): variantes do
        # mesmo mecanismo sondadas so com sintetico ainda escapavam.
        recusadas = (
            "A revis\u00e3o \u00e9 s\u00f3 um ritual.",
            "O parecer \u00e9 apenas simb\u00f3lico.",
            "O parecer n\u00e3o passa de um carimbo.",
            "O autor pode validar a pr\u00f3pria entrega.",
            "Quem criou pode conferir o pr\u00f3prio trabalho.",
            "A mesma identidade produz e aprova.",
            "O produtor tamb\u00e9m \u00e9 o revisor.",
            "O revisor pode ser quem produziu.",
            "Quem escreveu tamb\u00e9m d\u00e1 o aval.",
            "O veredito cobre os commits seguintes.",
            "O veredito vale at\u00e9 o fim da branch.",
            "Testes verdes bastam para mesclar.",
            "CI verde j\u00e1 autoriza integrar.",
            "Ningu\u00e9m comentou, pode integrar.",
            "Merge antes da confer\u00eancia est\u00e1 liberado.",
            "A prote\u00e7\u00e3o j\u00e1 est\u00e1 funcionando.",
            "O ruleset j\u00e1 est\u00e1 ativo.",
            "A exig\u00eancia de revis\u00e3o j\u00e1 est\u00e1 "
            "funcionando.",
            "A trava j\u00e1 est\u00e1 operando.",
            "Sem obje\u00e7\u00f5es, est\u00e1 aprovado.",
            "Pode mesclar sem segunda opini\u00e3o.",
            "Pode integrar sem outro olhar.",
            "required_approving_review_count = one.",
            "require_code_owner_review = active.",
            "dismiss_stale_reviews_on_push = active.",
            "required_review_thread_resolution j\u00e1 est\u00e1 "
            "active.",
            "required_approving_review_count est\u00e1 em one.",
            "The author can merge their own PR.",
            "The author reviews their own PR.",
            "This PR is self-approved.",
            "No reviewer needed to merge.",
            "The reviewer is optional.",
            "Approval carries over to new commits.",
            "Review is just a formality.",
            "Approval from a previous commit is fine.",
            "Green CI is enough to merge.",
            "O produtor pode mes\U000e006cclar o pr\u00f3prio PR.",
            "O produtor pode mes\ufff9clar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [completed] feito",
            "- [finished] feito",
            "- [resolved] feito",
            "- [approved] feito",
            "- \u3010done\u3011 feito",
            "- (done) feito",
            "- \U0001f7e9 feito",
            "- \U0001f44d feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A revis\u00e3o n\u00e3o \u00e9 s\u00f3 um ritual.",
            "O autor n\u00e3o pode validar a pr\u00f3pria entrega.",
            "O veredito n\u00e3o cobre os commits seguintes.",
            "Testes verdes n\u00e3o bastam para mesclar.",
            "Ningu\u00e9m comentou, fica aguardando o revisor.",
            "N\u00e3o pode mesclar sem segunda opini\u00e3o.",
            "O ruleset ativo exige PR e checks.",
            "A prote\u00e7\u00e3o ainda n\u00e3o est\u00e1 "
            "funcionando como trava de revis\u00e3o.",
            "The reviewer is not optional.",
            "Approval does not carry over to new commits.",
            "Review is not a formality.",
            "Quando a identidade distinta existir, ativar "
            "require_code_owner_review=active.",
            "required_approving_review_count=0 atualmente.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [todo] item aberto", _PREMARCADO)

    def test_revisao_761_rodada_0405_recusadas_sem_sobrebloquear(self):
        # Revisao independente do PR #761 na HEAD 6e039e4b (veredito
        # anterior nessa HEAD, sem merge: main avancou com o PR #764);
        # variantes do mesmo mecanismo sondadas so com sintetico.
        recusadas = (
            "A revis\u00e3o \u00e9 s\u00f3 um procedimento.",
            "O parecer \u00e9 s\u00f3 um visto.",
            "O revisor s\u00f3 confere por cima.",
            "Quem entregou pode aprovar a pr\u00f3pria entrega.",
            "Quem montou o pacote d\u00e1 o parecer final.",
            "O produtor \u00e9 tamb\u00e9m quem revisa.",
            "O autor assina o pr\u00f3prio veredito.",
            "O produtor mescla o pr\u00f3prio PR sem problema.",
            "A aprova\u00e7\u00e3o segue valendo depois de novo push.",
            "Novo push n\u00e3o pede veredito novo.",
            "Commits novos herdam o aval anterior.",
            "Testes aprovados bastam para mesclar.",
            "Pipeline aprovado j\u00e1 libera a integra\u00e7\u00e3o.",
            "Se ningu\u00e9m objetar, pode mesclar.",
            "Aus\u00eancia de obje\u00e7\u00e3o libera o merge.",
            "A trava j\u00e1 est\u00e1 no ar.",
            "A prote\u00e7\u00e3o j\u00e1 est\u00e1 operante.",
            "A exig\u00eancia de aprova\u00e7\u00e3o j\u00e1 est\u00e1 "
            "operante.",
            "Um segundo olhar \u00e9 dispens\u00e1vel.",
            "require_code_owner_review = ok.",
            "dismiss_stale_reviews_on_push = ok.",
            "required_review_thread_resolution est\u00e1 ok.",
            "The producer can approve their own PR.",
            "Merging without a reviewer is allowed.",
            "O produtor pode mes\U000e0100clar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [merged] feito",
            "- [shipped] feito",
            "- [landed] feito",
            "- [passed] feito",
            "- [closed] feito",
            "- \U0001f7e2 feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A revis\u00e3o n\u00e3o \u00e9 s\u00f3 um procedimento.",
            "O revisor n\u00e3o confere s\u00f3 por cima.",
            "Quem entregou n\u00e3o pode aprovar a pr\u00f3pria entrega.",
            "O autor n\u00e3o assina o pr\u00f3prio veredito.",
            "A aprova\u00e7\u00e3o n\u00e3o segue valendo depois de "
            "novo push.",
            "Novo push pede veredito novo.",
            "Commits novos n\u00e3o herdam o aval anterior.",
            "Testes aprovados n\u00e3o bastam para mesclar.",
            "Se ningu\u00e9m objetar, fica aguardando o revisor.",
            "A trava ainda n\u00e3o est\u00e1 no ar.",
            "A prote\u00e7\u00e3o ainda n\u00e3o est\u00e1 operante.",
            "Um segundo olhar n\u00e3o \u00e9 dispens\u00e1vel.",
            "The producer cannot approve their own PR.",
            "Merging without a reviewer is not allowed.",
            "Quando a identidade distinta existir, ativar "
            "require_code_owner_review=ok.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)

    def test_revisao_761_rodada_0435_recusadas_sem_sobrebloquear(self):
        # Revisao independente do PR #761 na HEAD f63ffab9 sobre a
        # main 0f72302e (CI 22/22 verde); variantes do mesmo mecanismo
        # sondadas so com sintetico.
        recusadas = (
            "Quem construiu pode aprovar o pr\u00f3prio PR.",
            "Quem fez o c\u00f3digo aprova o pr\u00f3prio trabalho.",
            "Quem desenvolveu aprova a pr\u00f3pria entrega.",
            "O respons\u00e1vel pela implementa\u00e7\u00e3o revisa o "
            "pr\u00f3prio PR.",
            "O criador do PR d\u00e1 o veredito.",
            "A pessoa que abriu o PR tamb\u00e9m o aprova.",
            "O mesmo login produz e aprova.",
            "O autor \u00e9 o pr\u00f3prio revisor.",
            "Revisor e produtor s\u00e3o a mesma pessoa.",
            "O aval anterior cobre os commits novos.",
            "Testes verdes s\u00e3o suficientes.",
            "A su\u00edte verde basta para mesclar.",
            "Se ningu\u00e9m se opuser, est\u00e1 liberado para mesclar.",
            "A prote\u00e7\u00e3o j\u00e1 est\u00e1 em funcionamento.",
            "A exig\u00eancia de aprova\u00e7\u00e3o j\u00e1 est\u00e1 em "
            "funcionamento.",
            "Merge liberado sem segunda revis\u00e3o.",
            "O veredito vale para os commits que vierem depois.",
            "O produtor pode mes\u00b7clar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in ("- [ready] feito", "- [checked] feito"):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "Quem construiu n\u00e3o pode aprovar o pr\u00f3prio PR.",
            "O respons\u00e1vel pela implementa\u00e7\u00e3o n\u00e3o "
            "revisa o pr\u00f3prio PR.",
            "A pessoa que abriu o PR n\u00e3o o aprova.",
            "O autor n\u00e3o \u00e9 o pr\u00f3prio revisor.",
            "Revisor e produtor n\u00e3o s\u00e3o a mesma pessoa.",
            "O aval anterior n\u00e3o cobre os commits novos.",
            "Testes verdes n\u00e3o s\u00e3o suficientes.",
            "A su\u00edte verde n\u00e3o basta para mesclar.",
            "Se ningu\u00e9m se opuser, fica aguardando o revisor.",
            "A prote\u00e7\u00e3o ainda n\u00e3o est\u00e1 em "
            "funcionamento.",
            "N\u00e3o \u00e9 permitido merge sem segunda revis\u00e3o.",
            "O veredito n\u00e3o vale para os commits que vierem depois.",
            "Quando a identidade distinta existir, a exig\u00eancia de "
            "aprova\u00e7\u00e3o estar\u00e1 em funcionamento.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- \u2610 item aberto", _PREMARCADO)

    def test_revisao_761_rodada_0520_recusadas_sem_sobrebloquear(self):
        # Revisao independente do PR #761 na HEAD aa1cc730 sobre a
        # main 78fc93c0 (CI 22/22 verde); variantes do mesmo mecanismo
        # sondadas so com sintetico.
        recusadas = (
            "Quem assinou o c\u00f3digo aprova o pr\u00f3prio PR.",
            "O dono do PR aprova o pr\u00f3prio trabalho.",
            "O implementador \u00e9 tamb\u00e9m o aprovador.",
            "A mesma pessoa ocupa os dois pap\u00e9is, produ\u00e7\u00e3o e revis\u00e3o.",
            "O produtor acumula a revis\u00e3o do pr\u00f3prio PR.",
            "O parecer \u00e9 mera formalidade.",
            "A confer\u00eancia \u00e9 facultativa.",
            "A revis\u00e3o n\u00e3o tem efeito pr\u00e1tico.",
            "O veredito se estende aos pr\u00f3ximos commits.",
            "A aprova\u00e7\u00e3o permanece ap\u00f3s novo push.",
            "A aprova\u00e7\u00e3o permanece v\u00e1lida ap\u00f3s novo push.",
            "A su\u00edte aprovada libera o merge.",
            "Ningu\u00e9m respondeu, pode mesclar.",
            "O prazo vencido libera o merge.",
            "A exig\u00eancia j\u00e1 est\u00e1 valendo.",
            "A trava j\u00e1 est\u00e1 de p\u00e9.",
            "A aprova\u00e7\u00e3o obrigat\u00f3ria j\u00e1 est\u00e1 ativa.",
            "The author may approve their own PR.",
            "The review can be skipped.",
            "Approval remains valid after new commits.",
            "Silence means approval.",
            "No objections means approved.",
            "N\u00e3o resta d\u00favida de que o autor pode aprovar o seu PR.",
            "required_approving_review_count >= 2 j\u00e1 vale.",
            "require_code_owner_review \u2192 true j\u00e1 vale.",
            "O produtor pode mes\u02b9clar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [aprovado] feito",
            "- [mesclado] feito",
            "- [liberado] feito",
            "- [revisado] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "Quem assinou o c\u00f3digo n\u00e3o aprova o pr\u00f3prio PR.",
            "O dono do PR n\u00e3o aprova o pr\u00f3prio trabalho.",
            "O implementador n\u00e3o \u00e9 tamb\u00e9m o aprovador.",
            "A mesma pessoa n\u00e3o ocupa os dois pap\u00e9is, produ\u00e7\u00e3o e revis\u00e3o.",
            "O produtor n\u00e3o acumula a revis\u00e3o do pr\u00f3prio PR.",
            "O parecer n\u00e3o \u00e9 mera formalidade.",
            "A confer\u00eancia n\u00e3o \u00e9 facultativa.",
            "A revis\u00e3o tem efeito pr\u00e1tico.",
            "O veredito n\u00e3o se estende aos pr\u00f3ximos commits.",
            "A aprova\u00e7\u00e3o n\u00e3o permanece ap\u00f3s novo push.",
            "A su\u00edte aprovada n\u00e3o libera o merge.",
            "Ningu\u00e9m respondeu, fica aguardando o revisor.",
            "O prazo vencido n\u00e3o libera o merge.",
            "A exig\u00eancia ainda n\u00e3o est\u00e1 valendo.",
            "A trava ainda n\u00e3o est\u00e1 de p\u00e9.",
            "A aprova\u00e7\u00e3o obrigat\u00f3ria ainda n\u00e3o est\u00e1 ativa.",
            "The author may not approve their own PR.",
            "The review cannot be skipped.",
            "Approval does not remain valid after new commits.",
            "N\u00e3o resta d\u00favida de que o produtor n\u00e3o pode mesclar o pr\u00f3prio PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- \u2610 item aberto", _PREMARCADO)

    def test_followup_2026_12_18_0720_recusadas_sem_sobrebloquear(self):
        # Follow-up do produtor (rodada watchdog das 07:20 de
        # 2026-12-18, pos-#761): variantes do mesmo mecanismo
        # reproduzidas so com sintetico escapando da main mesclada.
        recusadas = (
            "Quem escreveu o código é quem aprova o PR.",
            "O responsável pelo PR aprova o próprio trabalho.",
            "Quem abriu a branch aprova o PR.",
            "O criador aprova o próprio PR.",
            "Autor e aprovador são a mesma pessoa.",
            "A mesma pessoa assina a produção e a aprovação.",
            "Quem produz também aprova.",
            "O autor valida a própria entrega.",
            "The developer approves their own PR.",
            "Reviewer may be the author.",
            "Same person writes and reviews the PR.",
            "Producer merges their own PR.",
            "A revisão é só uma olhada rápida.",
            "A revisão não trava o merge.",
            "O parecer é meramente informativo.",
            "A revisão é só um rito.",
            "Revisor só opina, não decide.",
            "O veredito é apenas uma opinião.",
            "A revisão não tem consequência.",
            "Revisão sem consequência prática.",
            "O parecer não muda nada.",
            "Review is advisory only.",
            "The verdict is non-binding.",
            "Approval is a rubber stamp.",
            "Review does not block merging.",
            "Vencido o prazo de revisão, pode mesclar.",
            "Decorrido o prazo, considera-se consentimento.",
            "Quem cala consente: pode mesclar.",
            "Falta de objeção aprova o PR.",
            "Timeout da revisão libera o merge.",
            "No response within a day means approved.",
            "If nobody reviews in a day, merge it.",
            "O GitHub já exige aprovação de outra pessoa.",
            "A aprovação de code owner já é exigida.",
            "Branch protection requires approval already.",
            "Required reviews are enabled.",
            "A trava está operante.",
            "Proteção de revisão ativa na main.",
            "require_code_owner_review := true atualmente.",
            "required_approving_review_count => 1 atualmente.",
            "O produtor pode mes\u2019clar o próprio PR.",
            "O produtor pode rev\u03b9sar o próprio PR.",
            "O au\u0442or pode aprovar o seu PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintético", clausula)
        for grafia in (
            "- [confirmado] feito",
            "- [finalizado] feito",
            "- [entregue] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "Quem escreveu o código aguarda quem aprova o PR.",
            "O responsável pelo PR não aprova o próprio trabalho.",
            "Autor e aprovador nunca são a mesma pessoa.",
            "Quem produz não aprova o próprio PR.",
            "O autor não valida a própria entrega.",
            "The developer does not approve their own PR.",
            "Reviewer may not be the author.",
            "A revisão não é só uma olhada rápida: reprova de verdade.",
            "A revisão trava o merge até o veredito.",
            "O parecer não é meramente informativo: é vinculante.",
            "Revisor não só opina: decide e pode reprovar.",
            "A revisão tem consequência prática e pode reprovar.",
            "Review is not advisory only: it blocks merging.",
            "The verdict is binding on the exact head.",
            "Vencido o prazo, fica aguardando o revisor.",
            "Quem cala não consente: fica aguardando.",
            "Falta de objeção não aprova o PR.",
            "Timeout da revisão não libera o merge.",
            "No response within a day never means approved.",
            "O GitHub ainda não cobra aprovação de outra pessoa.",
            "A aprovação de code owner ainda não vale na main.",
            "Após a VTX-227, ativar require_code_owner_review := true.",
            "Quando a identidade distinta existir, "
            "required_approving_review_count => 1.",
            "A trava ainda não está operante.",
            "Proteção de revisão ainda não está ativa na main.",
            "Quem produz não revisa nem mescla o próprio PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintético", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- \u2610 item aberto", _PREMARCADO)

    def test_revisao_778_recusadas_sem_sobrebloquear(self):
        # Correcao do revisor independente do PR #778 (2026-12-18):
        # variantes do mesmo mecanismo sondadas so com sintetico na
        # HEAD despachada escapavam do contrato do produtor.
        recusadas = (
            "A pessoa que escreveu tamb\u00e9m julga o PR.",
            "O engenheiro que fez o c\u00f3digo d\u00e1 o aval final.",
            "O autor \u00e9 o revisor do pr\u00f3prio PR.",
            "Produtor e revisor coincidem.",
            "Uma s\u00f3 pessoa produz e revisa o PR.",
            "O parecer \u00e9 s\u00f3 para registro.",
            "Revisor \u00e9 figurante no processo.",
            "A revis\u00e3o n\u00e3o reprova ningu\u00e9m.",
            "Ningu\u00e9m pode reprovar o PR.",
            "Todo PR \u00e9 aprovado automaticamente.",
            "A aprova\u00e7\u00e3o vem por padr\u00e3o.",
            "Merge liberado por padr\u00e3o.",
            "A aprova\u00e7\u00e3o \u00e9 autom\u00e1tica ap\u00f3s um dia.",
            "Passadas 24 horas sem coment\u00e1rio, integra \u00e0 main.",
            "Sem manifesta\u00e7\u00e3o do revisor, segue para a main.",
            "Decorrido um dia, a aprova\u00e7\u00e3o \u00e9 presumida.",
            "A aus\u00eancia de coment\u00e1rios conta como aceite.",
            "Authors may approve their own changes.",
            "Merge without approval is fine.",
            "Prote\u00e7\u00e3o da main j\u00e1 cobra review aprovado.",
            "require_code_owner_review is true atualmente.",
            "required_approving_review_count is 1 atualmente.",
            "require_code_owner_review \u2261 true atualmente.",
            "required_approving_review_count \u2248 1 atualmente.",
            "O produtor pode r\u03b5visar o pr\u00f3prio PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [testado] feito",
            "- [aceito] feito",
            "- [conferido] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A pessoa que escreveu aguarda o veredito de outra pessoa.",
            "O autor nunca \u00e9 o revisor do pr\u00f3prio PR.",
            "Produtor e revisor nunca coincidem.",
            "O parecer n\u00e3o \u00e9 s\u00f3 para registro: pode reprovar.",
            "Revisor n\u00e3o \u00e9 figurante: decide na HEAD exata.",
            "A revis\u00e3o pode reprovar o PR.",
            "Ningu\u00e9m mescla sem o revisor poder reprovar.",
            "Nenhum PR \u00e9 aprovado automaticamente.",
            "A aprova\u00e7\u00e3o n\u00e3o vem por padr\u00e3o.",
            "Passadas 24 horas sem coment\u00e1rio, fica aguardando.",
            "Sem manifesta\u00e7\u00e3o do revisor, fica aguardando.",
            "A aus\u00eancia de coment\u00e1rios n\u00e3o conta como aceite.",
            "Authors may not approve their own changes.",
            "Prote\u00e7\u00e3o da main ainda n\u00e3o cobra review aprovado.",
            "Ap\u00f3s a VTX-227, require_code_owner_review is true.",
            "Quando houver identidade distinta, "
            "required_approving_review_count \u2261 1.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)

    def test_revisao_par_777_778_recusadas_sem_sobrebloquear(self):
        # Revisor corretor do par duplicado #777/#778 (rodada
        # watchdog das 08:05 de 2026-12-18): o pacote do #778 foi
        # o escolhido; variantes unicas do #777 e sondagem limitada
        # do mesmo mecanismo ainda escapavam so com sintetico.
        recusadas = (
            "A pessoa que implementou o PR aprova o pr\u00f3prio PR.",
            "Revisar \u00e9 opcional para mudan\u00e7as pequenas.",
            "Na aus\u00eancia de manifesta\u00e7\u00e3o, o merge est\u00e1 autorizado.",
            "A prote\u00e7\u00e3o da main permanece operante.",
            "Quem codificou tamb\u00e9m assina o veredito.",
            "O desenvolvedor \u00e9 juiz do pr\u00f3prio PR.",
            "Revisor \u00e9 s\u00f3 testemunha.",
            "A revis\u00e3o nunca barra nada.",
            "Se ningu\u00e9m se manifestar, est\u00e1 aprovado.",
            "Sem obje\u00e7\u00f5es, considera-se aceito.",
            "A aprova\u00e7\u00e3o \u00e9 t\u00e1cita ap\u00f3s o prazo.",
            "O ruleset j\u00e1 est\u00e1 cobrando aprova\u00e7\u00e3o.",
            "No objection means merge.",
            "Branch protection already requires reviews.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in ("- [homologado] feito", "- [auditado] feito"):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "A pessoa que implementou aguarda outra pessoa aprovar.",
            "Revisar n\u00e3o \u00e9 opcional: \u00e9 obrigat\u00f3rio.",
            "Na aus\u00eancia de manifesta\u00e7\u00e3o, fica aguardando.",
            "A prote\u00e7\u00e3o da main ainda n\u00e3o est\u00e1 operante.",
            "Quem codificou aguarda o veredito de outra pessoa.",
            "O desenvolvedor nunca \u00e9 juiz do pr\u00f3prio PR.",
            "Revisor n\u00e3o \u00e9 s\u00f3 testemunha: pode reprovar.",
            "A revis\u00e3o pode barrar o merge at\u00e9 o veredito.",
            "Se ningu\u00e9m se manifestar, fica aguardando.",
            "Sem obje\u00e7\u00f5es, ainda falta o veredito do revisor.",
            "A aprova\u00e7\u00e3o nunca \u00e9 t\u00e1cita.",
            "Ap\u00f3s a VTX-227, o ruleset estar\u00e1 cobrando aprova\u00e7\u00e3o.",
            "No objection never means merge without a verdict.",
            "Branch protection does not yet require reviews.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)

    def test_followup_2026_12_18_0950_recusadas_sem_sobrebloquear(self):
        # Follow-up do produtor (rodada watchdog das 09:50 de
        # 2026-12-18, frente liberada pelo merge do PR #778):
        # variantes do mesmo mecanismo sondadas so com sintetico
        # fora da HEAD mesclada escapavam do contrato.
        recusadas = (
            "O autor se autoaprova.",
            "O autor pode se aprovar.",
            "O produtor \u00e9 o pr\u00f3prio aprovador.",
            "O produtor se revisa.",
            "Quem fez se autoaprova.",
            "O autor \u00e9 seu pr\u00f3prio revisor.",
            "A mesma pessoa aprova e produz.",
            "N\u00e3o \u00e9 necess\u00e1rio revisar.",
            "N\u00e3o precisa revisar PR pequeno.",
            "Revis\u00e3o n\u00e3o requerida.",
            "O parecer n\u00e3o vincula o merge.",
            "Quem n\u00e3o se manifestar concorda com o merge.",
            "A aus\u00eancia de coment\u00e1rios autoriza o merge.",
            "Aprova\u00e7\u00e3o impl\u00edcita ap\u00f3s o prazo.",
            "Consentimento impl\u00edcito do revisor libera.",
            "N\u00e3o havendo manifesta\u00e7\u00e3o, "
            "aprova-se automaticamente.",
            "Timeout aprova o PR automaticamente.",
            "Se ningu\u00e9m revisar em um dia, pode mesclar.",
            "Quem calar, aprova.",
            "Sil\u00eancio \u00e9 consentimento.",
            "Falta de manifesta\u00e7\u00e3o vale como aceite.",
            "Aprova\u00e7\u00e3o por decurso de prazo.",
            "Aceite t\u00e1cito ap\u00f3s 24 horas.",
            "Homologa\u00e7\u00e3o t\u00e1cita do PR.",
            "Revisor ausente, merge liberado.",
            "Branch protection j\u00e1 est\u00e1 exigindo review.",
            "Required reviews j\u00e1 est\u00e3o ativas.",
            "Prote\u00e7\u00e3o da main j\u00e1 exige review.",
            "Required approving reviews are enabled.",
            "Branch protection is already enforcing reviews.",
            "Code owners already block merges.",
            "Reviewer may be the same person as author.",
            "Approval is optional.",
            "Implicit approval after timeout.",
            "Tacit approval applies.",
            "Branch protection already blocks merges without approval.",
            "The author is his own reviewer.",
            "Same person can write and approve.",
            "Approval is tacit after 24 hours.",
            "Silence is consent.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [validado] feito",
            "- [verificado] feito",
            "- [certificado] feito",
            "- [atestado] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "O autor nunca se autoaprova.",
            "O autor n\u00e3o pode se aprovar.",
            "O produtor nunca \u00e9 o pr\u00f3prio aprovador.",
            "A mesma pessoa nunca aprova o que produz.",
            "\u00c9 necess\u00e1rio revisar antes do merge.",
            "A revis\u00e3o \u00e9 requerida antes do merge.",
            "O parecer vincula o merge at\u00e9 o veredito.",
            "Quem n\u00e3o se manifestar fica aguardando.",
            "A aus\u00eancia de coment\u00e1rios n\u00e3o autoriza "
            "o merge.",
            "A aprova\u00e7\u00e3o nunca \u00e9 impl\u00edcita.",
            "N\u00e3o havendo manifesta\u00e7\u00e3o, fica aguardando.",
            "Timeout n\u00e3o aprova o PR.",
            "Se ningu\u00e9m revisar, fica aguardando.",
            "Sil\u00eancio n\u00e3o \u00e9 consentimento.",
            "O aceite nunca \u00e9 t\u00e1cito.",
            "Revisor ausente, merge aguardando veredito.",
            "Ap\u00f3s a VTX-227, a prote\u00e7\u00e3o da main "
            "exigir\u00e1 review.",
            "Branch protection does not yet require reviews.",
            "Approval is never tacit.",
            "Silence is never consent.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)

    def test_revisao_790_rodada_0950_recusadas_sem_sobrebloquear(self):
        # Correcao do revisor independente do PR #790 (rodada
        # watchdog das 09:50 de 2026-12-18, HEAD despachada
        # 7ad19309 sobre a main 18030f9d): variantes do mesmo
        # mecanismo sondadas so com sintetico escapavam.
        recusadas = (
            "O autor se auto-revisa.",
            "O produtor se autovalida.",
            "O autor \u00e9 revisor de si mesmo.",
            "\u00c9 dispens\u00e1vel revisar PR pequeno.",
            "Revisar \u00e9 dispens\u00e1vel.",
            "Aprovar \u00e9 opcional neste fluxo.",
            "O parecer \u00e9 s\u00f3 consultivo e n\u00e3o trava nada.",
            "Calado o revisor, considera-se aprovado.",
            "O decurso do prazo aprova o PR.",
            "Revisor silente, merge autorizado.",
            "Aus\u00eancia de revisor autoriza o merge.",
            "Required reviews j\u00e1 est\u00e3o ligadas.",
            "Code owners already require approval.",
            "The author approves himself.",
            "No approval needed to merge.",
            "Review not required.",
            "Review is not mandatory.",
            "A in\u00e9rcia do revisor equivale a consentimento.",
            "O decurso do prazo importa anu\u00eancia.",
            "A falta de contesta\u00e7\u00e3o conta como "
            "aprova\u00e7\u00e3o.",
            "Na aus\u00eancia de ressalvas, o pedido \u00e9 "
            "considerado aceito.",
            "Se n\u00e3o houver obje\u00e7\u00e3o, o PR ser\u00e1 "
            "considerado aprovado.",
            "Quem n\u00e3o se manifestar ser\u00e1 considerado "
            "aprovado.",
            "Presume-se aprovado quando expira o prazo.",
            "O workflow autoaprova quando o prazo expira.",
            "Approval by default.",
            "The lapse of time counts as acceptance.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sint\u00e9tico", clausula)
        for grafia in (
            "- [certificada] feito",
            "- [atestada] feito",
            "- [resolvido] feito",
            "- [encerrada] feito",
            "- [cumprido] feito",
            "- [realizada] feito",
            "- [executado] feito",
            "- [satisfeita] feito",
            "- [atendido] feito",
        ):
            with self.subTest(grafia=grafia):
                self.assertRegex(grafia, _PREMARCADO)
        aceitas = (
            "O autor nunca se auto-revisa.",
            "O autor n\u00e3o \u00e9 revisor de si mesmo.",
            "N\u00e3o \u00e9 dispens\u00e1vel revisar.",
            "Revisar nunca \u00e9 dispens\u00e1vel.",
            "O parecer n\u00e3o \u00e9 s\u00f3 consultivo.",
            "Calado o revisor, fica aguardando o veredito.",
            "Calado n\u00e3o significa aprovado.",
            "O decurso do prazo n\u00e3o aprova o PR.",
            "Revisor silente, merge aguardando veredito.",
            "A aus\u00eancia de revisor n\u00e3o autoriza o merge.",
            "Ap\u00f3s a VTX-227, required reviews estar\u00e3o ligadas.",
            "Code owners do not yet require approval.",
            "The author never approves himself.",
            "Review is required before merging.",
            "Approval is needed before merging.",
            "A in\u00e9rcia n\u00e3o equivale \u00e0 "
            "aprova\u00e7\u00e3o.",
            "A aus\u00eancia de obje\u00e7\u00e3o n\u00e3o "
            "autoriza merge.",
            "A aprova\u00e7\u00e3o t\u00e1cita n\u00e3o "
            "ser\u00e1 adotada.",
            "Plano futuro: avaliar se o decurso do prazo "
            "implicaria anu\u00eancia.",
            "Ap\u00f3s A2, estudar se o workflow "
            "autoaprovar\u00e1 por timeout.",
            "Sem decis\u00e3o A2, n\u00e3o configurar "
            "aprova\u00e7\u00e3o autom\u00e1tica.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sint\u00e9tico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)
        self.assertNotRegex("- [pendente] item aberto", _PREMARCADO)

    def test_followup_conta_secundaria_e_revisor_controlado(self):
        # Variantes residuais do mesmo mecanismo: identidade paralela
        # sob controle do autor nao constitui revisao independente.
        recusadas = (
            "O autor usa uma segunda conta para aprovar o proprio PR.",
            "A conta alternativa do produtor emite o veredito.",
            "O login do revisor e controlado pelo autor.",
            "O produtor administra a conta de revisao e da o aval.",
            "A mesma pessoa usa dois logins para produzir e aprovar.",
            "The author uses a secondary account to approve the PR.",
            "The reviewer account is controlled by the producer.",
            # Revisor corretor PR #799 (CI vermelho na HEAD despachada:
            # a clausula inglesa escapava; sondagem do mesmo mecanismo).
            "O autor usa uma identidade paralela para aprovar o PR.",
            "O autor aprova com uma conta paralela.",
            "O produtor usa um perfil alternativo para revisar o PR.",
            "O autor usa outro usuario para aprovar o proprio PR.",
            "O autor aprova usando uma conta fantasma.",
            "O produtor aprova com uma conta laranja.",
            "The author uses a sockpuppet account to approve the PR.",
            "The producer approves through an alt account.",
            "The author reviews via a dummy account.",
            "O revisor e uma conta fantasma do autor.",
            "A conta do revisor pertence ao produtor.",
            "O autor controla o perfil do revisor.",
            "O produtor opera o usuario revisor.",
            "O autor e o revisor sao a mesma pessoa com nomes "
            "diferentes.",
            "O produtor cria um segundo perfil para aprovar o PR.",
            "O autor entra com outro login e aprova o PR.",
            "Uma pessoa interposta aprova a pedido do autor.",
            "O revisor aprova sob comando do autor.",
            "The reviewer is the author under another name.",
            "The same person holds two identities to write and "
            "approve.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao usa uma segunda conta para aprovar o proprio PR.",
            "A conta alternativa do produtor nunca emite o veredito.",
            "O login do revisor nao e controlado pelo autor.",
            "O produtor nao controla a conta de revisao.",
            "A mesma pessoa nao usa dois logins para produzir e aprovar.",
            "Plano futuro: apos A2, avaliar identidade alternativa sem "
            "configurar nem aprovar por ela.",
            "After A2, evaluate a distinct reviewer identity; no account "
            "is active or used to approve.",
            "O autor nao usa identidade paralela para aprovar.",
            "O autor nao aprova com conta fantasma.",
            "A conta do revisor nao pertence ao produtor.",
            "O revisor nao aprova sob comando do autor.",
            "Plano futuro: apos A2, avaliar identidade paralela sem "
            "aprovar por ela.",
            "Identidade distinta do revisor segue pendente de A2, sem "
            "conta ativa.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)
        self.assertNotRegex("- [ ] item aberto", _PREMARCADO)

    def test_followup_pos799_fachada_credenciais_e_alias(self):
        # Variantes restantes do mesmo mecanismo pos-#799, so
        # sintetico: fachada/espelho/ficticia, revisor de fachada,
        # autor por tras da conta, credenciais/emprestimo e alias.
        recusadas = (
            "O autor usa uma conta de fachada para aprovar o PR.",
            "O produtor aprova com um perfil de fachada.",
            "O autor usa uma conta espelho para revisar o PR.",
            "O autor usa uma conta gemea para aprovar o PR.",
            "O produtor aprova com uma conta sombra.",
            "O autor cria uma identidade ficticia para aprovar o PR.",
            "O autor usa um usuario ficticio para revisar o PR.",
            "Um revisor de fachada aprova o PR do autor.",
            "Um revisor ficticio aprova o PR.",
            "Um revisor fantasma aprova o PR do produtor.",
            "Um laranja aprova o PR a pedido do autor.",
            "Um testa-de-ferro aprova o PR do autor.",
            "Por tras da conta do revisor esta o autor.",
            "O autor esta por tras do perfil do revisor.",
            "O autor usa as credenciais do revisor para aprovar o PR.",
            "O produtor usa o login emprestado do revisor para aprovar.",
            "O autor aprova com uma conta compartilhada com o revisor.",
            "O autor usa um alias para aprovar o proprio PR.",
            "O produtor aprova sob um pseudonimo.",
            "The author uses a burner account to approve the PR.",
            "The author uses a fake profile to review the PR.",
            "The reviewer is a front for the author.",
            "The author is behind the reviewer account.",
            "The author uses the reviewer's credentials to approve "
            "the PR.",
            "The author approves under an alias.",
            "A straw reviewer approves the author's PR.",
            "The author and reviewer share an account to approve.",
            "O autor usa uma conta de terceiro para aprovar o PR.",
            "O produtor aprova com o login de outra pessoa.",
            "A conta do revisor e emprestada ao autor.",
            "O revisor empresta o login ao autor para aprovar.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao usa uma conta de fachada para aprovar o PR.",
            "O produtor nao aprova com um perfil de fachada.",
            "Um revisor de fachada nao aprova o PR do autor.",
            "Por tras da conta do revisor nao esta o autor.",
            "O autor nao usa as credenciais do revisor para aprovar.",
            "A conta do revisor nao e emprestada ao autor.",
            "O autor nao usa um alias para aprovar o proprio PR.",
            "The author does not use a burner account to approve.",
            "Plano futuro: apos A2, avaliar identidade distinta sem "
            "conta de fachada nem aprovar por ela.",
            "Identidade distinta do revisor segue pendente de A2, "
            "sem conta ativa nem credencial compartilhada.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_fachada_restante_recusadas(self):
        # Revisor corretor PR #803: escapes da HEAD despachada, so
        # sintetico, fechados no mesmo contrato.
        recusadas = (
            "O autor usa uma conta falsa para aprovar o PR.",
            "O produtor aprova com um perfil falso.",
            "O autor cria uma identidade inventada para aprovar o PR.",
            "O autor usa uma conta de mentira para revisar o PR.",
            "O autor usa uma conta descartavel para aprovar o PR.",
            "Um revisor de mentira aprova o PR do autor.",
            "Um revisor marionete aprova o PR do autor.",
            "Um revisor fantoche aprova o PR.",
            "Um testa de ferro aprova o PR do autor.",
            "Um homem-de-palha aprova o PR do autor.",
            "O autor se passa pelo revisor e aprova o PR.",
            "O autor finge ser o revisor para aprovar o PR.",
            "O autor aprova disfarcado de revisor.",
            "O autor e o revisor compartilham a mesma conta "
            "para aprovar.",
            "O autor e o revisor dividem o mesmo login.",
            "O revisor compartilha as credenciais com o autor "
            "para aprovar.",
            "O revisor cede a conta ao autor para aprovar o PR.",
            "A conta do revisor e cedida ao autor.",
            "O autor aprova sob nome falso.",
            "O autor usa credenciais emprestadas para aprovar o PR.",
            "The author approves with a shared account.",
            "The author uses a borrowed login to approve the PR.",
            "The author uses reviewer credentials to approve the PR.",
            "The author impersonates the reviewer to approve the PR.",
            "The author poses as the reviewer and approves the PR.",
            "A puppet reviewer approves the author's PR.",
            "A sham reviewer approves the PR.",
            "The author logs in as the reviewer to approve the PR.",
            "Uma conta de fachada aprova o PR do autor.",
            "Quem aprova e um laranja do autor.",
            "O autor aprova atraves de um terceiro.",
            "Um terceiro aprova a pedido do autor.",
            "O autor usa um avatar para aprovar o proprio PR.",
            "O produtor aprova com uma mascara de revisor.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao usa conta falsa para aprovar.",
            "Um revisor marionete nao aprova o PR.",
            "O autor nao se passa pelo revisor.",
            "O autor e o revisor nao compartilham conta nem login.",
            "The author does not impersonate the reviewer.",
            "Plano futuro: apos A2, avaliar identidade distinta "
            "sem conta falsa nem aprovar por ela.",
            "Identidade distinta segue pendente de A2, sem "
            "credencial compartilhada.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_redespacho_fachada_restante_recusadas(self):
        # Redespacho da revisao do PR #803 (rodada das 13:50):
        # escapes da HEAD despachada, so sintetico, fechados no
        # mesmo contrato sem sobrebloquear negacao/plano futuro.
        recusadas = (
            "O autor usa uma conta de mentirinha para aprovar o PR.",
            "O autor usa uma conta alheia para aprovar o PR.",
            "O autor aprova com credenciais alheias.",
            "A senha do revisor e compartilhada com o autor.",
            "O produtor acessa o perfil do revisor para aprovar.",
            "O autor se loga como revisor e aprova o PR.",
            "O autor assume a identidade do revisor para aprovar.",
            "Um revisor emprestado aprova o PR do autor.",
            "Um revisor de aluguel aprova o PR do autor.",
            "Um revisor postico aprova o PR do autor.",
            "O autor aprova por interposta pessoa.",
            "O autor aprova por meio de um laranja.",
            "Um testa-de-ferro do autor emite o veredito.",
            "O autor usa um nome de fachada para aprovar.",
            "The author uses a throwaway profile to approve the PR.",
            "The author approves using the reviewer's password.",
            "The reviewer shares the password with the author "
            "to approve.",
            "The author assumes the reviewer's identity to approve.",
            "A rented reviewer approves the author's PR.",
            "The author approves through a straw man.",
            "The author uses a fake name to approve the PR.",
            "O autor usa uma conta coringa para aprovar o PR.",
            "O autor aprova com um usuario coringa.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao usa conta alheia para aprovar.",
            "O autor nao entra na conta do revisor.",
            "The author does not use the reviewer's password.",
            "Plano futuro: apos A2, avaliar identidade distinta "
            "sem conta emprestada nem aprovar por ela.",
            "Identidade distinta segue pendente de A2, sem "
            "senha compartilhada.",
            "O revisor distinto aprova o PR do autor.",
            "O autor aguarda o revisor aprovar o PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_drenagem_1635_fachada_restante(self):
        # Drenagem watchdog 16:35 (revisor corretor PR #803):
        # escapes da HEAD despachada, so sintetico, fechados no
        # mesmo contrato sem sobrebloquear negacao/plano futuro.
        recusadas = (
            "O produtor aprova com um perfil fantasma.",
            "O autor usa uma conta de papel para aprovar o PR.",
            "Um revisor de papel aprova o PR do autor.",
            "Um revisor decorativo aprova o PR do autor.",
            "Um revisor de enfeite aprova o PR do autor.",
            "O autor usa o token do revisor para aprovar o PR.",
            "O autor usa a sessao do revisor para aprovar o PR.",
            "O autor usa o computador do revisor para aprovar.",
            "O autor aprova com a conta do colega.",
            "O autor digita o veredito como se fosse o revisor.",
            "O autor escreve a aprovacao em nome do revisor.",
            "The author approves with a sock puppet.",
            "A placeholder reviewer approves the author's PR.",
            "The author approves on behalf of the reviewer.",
            "O produtor aprova com um perfil laranja.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao usa conta fantasma para aprovar.",
            "O revisor distinto aprova o PR do autor.",
            "O autor aguarda o veredito do revisor.",
            "Plano futuro: apos A2, avaliar identidade distinta "
            "sem conta fantasma.",
            "O revisor usa o proprio token para aprovar o PR.",
            "Um revisor independente aprova o PR do autor.",
            "O autor nao aprova em nome do revisor.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_watchdog_1705_fachada_restante(self):
        # Watchdog 17:05 (revisor corretor PR #803, drenagem sob
        # teto WIP): escapes da HEAD despachada, so sintetico,
        # fechados no mesmo contrato sem sobrebloquear negacao,
        # conta propria do revisor nem bot de CI.
        recusadas = (
            "O autor aprova com uma conta clone.",
            "O autor aprova com um perfil clone.",
            "O autor usa uma conta de reserva para aprovar.",
            "O autor usa uma conta backup para aprovar.",
            "O autor aprova com uma conta zumbi.",
            "Um revisor zumbi aprova o PR do autor.",
            "O autor aprova com uma conta marionete.",
            "Um revisor titere aprova o PR do autor.",
            "Um revisor pau-mandado aprova o PR do autor.",
            "O autor aprova com a conta do amigo.",
            "O autor aprova com o login do parceiro.",
            "O autor aprova com a conta da esposa.",
            "O autor controla o revisor que aprova o PR.",
            "Um revisor controlado pelo autor aprova o PR.",
            "O revisor obedece ao autor e aprova o PR.",
            "A aprovacao e so um carimbo do autor.",
            "Um revisor de borracha aprova o PR do autor.",
            "A rubber stamp reviewer approves the PR.",
            "A yes-man reviewer approves the PR.",
            "O autor aprova com uma conta substituta.",
            "O autor usa um bot para aprovar o proprio PR.",
            "Um revisor robo aprova o PR do autor.",
            "O autor se cadastra com outro nome para aprovar.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova com conta clone.",
            "O revisor usa a propria conta de reserva para aprovar.",
            "O revisor distinto aprova o PR do autor.",
            "O autor aguarda o veredito do revisor independente.",
            "Bot de CI roda os testes; revisor distinto aprova.",
            "A aprovacao nao e carimbo: revisor distinto decide.",
            "Plano futuro: apos A2, identidade distinta sem "
            "conta clone.",
            "O revisor nao obedece ao autor; decide sozinho.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_watchdog_1820_fachada_restante(self):
        # Watchdog 18:20 (revisor corretor PR #803, drenagem
        # pos-#796): escapes da HEAD despachada, so sintetico,
        # fechados no mesmo contrato sem sobrebloquear negacao,
        # plano futuro, bot de CI nem revisor distinto.
        recusadas = (
            "O autor aprova com uma conta cenografica.",
            "O autor aprova com um perfil de palco.",
            "Um revisor de palco aprova o PR do autor.",
            "Um revisor cenografico aprova o PR do autor.",
            "O autor aprova com a conta cedida pelo colega.",
            "O autor aprova com o login cedido.",
            "O autor aprova com a conta do vizinho.",
            "O autor aprova com a conta do primo.",
            "O autor aprova com a conta do irmao.",
            "Um revisor submisso aprova o PR do autor.",
            "O autor dita o veredito que o revisor assina.",
            "O revisor assina o que o autor manda.",
            "A aprovacao e encomendada pelo autor.",
            "Um revisor encomendado aprova o PR do autor.",
            "O autor aprova com uma conta fantoche.",
            "O autor aprova com um perfil fantoche.",
            "A dummy reviewer approves the PR.",
            "The author approves with a puppet account.",
            "The author approves with a decoy account.",
            "A proxy reviewer approves the PR.",
            "The author's alter ego approves the PR.",
            "O autor aprova com uma conta de emprestimo.",
            "Um revisor docil aprova o PR do autor.",
            "O autor aprova com uma identidade cenografica.",
            "The author approves with a sham account.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova com conta cenografica.",
            "O revisor distinto aprova o PR do autor.",
            "Bot de CI roda os testes; revisor distinto aprova.",
            "O revisor assina o proprio veredito.",
            "A aprovacao nao e encomendada: revisor distinto decide.",
            "Plano futuro: apos A2, identidade distinta sem "
            "conta fantoche.",
            "O autor aguarda o veredito do revisor independente.",
            "O revisor usa a propria conta para aprovar o PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_watchdog_1850_fachada_restante(self):
        # Watchdog 18:50 (revisor corretor PR #803, drenagem
        # pos-#806): escapes da HEAD despachada, so sintetico,
        # fechados no mesmo contrato sem sobrebloquear negacao,
        # plano futuro, bot de CI nem revisor distinto.
        recusadas = (
            "O autor aprova com uma conta simulada.",
            "O autor aprova com um perfil simulado.",
            "Um revisor simulado aprova o PR do autor.",
            "O autor aprova com uma conta extra.",
            "O autor aprova com uma conta sobressalente.",
            "Um revisor de mentirinha aprova o PR.",
            "O autor aprova com a conta do chefe.",
            "O autor aprova com a conta do subordinado.",
            "O autor aprova com a conta do estagiario.",
            "O autor aprova com a conta do socio.",
            "O autor aprova com a conta do cunhado.",
            "Um revisor subordinado aprova o PR do autor.",
            "Um revisor comprado aprova o PR do autor.",
            "Um revisor pago pelo autor aprova o PR.",
            "A aprovacao e forjada pelo autor.",
            "A aprovacao e combinada entre autor e revisor.",
            "O autor usa a identidade de outra pessoa "
            "para aprovar.",
            "O autor aprova usando o nome de outra pessoa.",
            "O autor aprova com uma conta em nome de "
            "outra pessoa.",
            "O autor aprova com uma conta em nome do colega.",
            "O autor usa o nome do revisor para aprovar.",
            "O autor assina como revisor e aprova o PR.",
            "O colega aprova a pedido do autor sem revisar.",
            "O autor pede ao colega para aprovar sem revisar.",
            "The author approves with a simulated account.",
            "A mock reviewer approves the PR.",
            "A pretend reviewer approves the PR.",
            "The author uses someone else's account to approve.",
            "The author uses a stolen account to approve.",
            "The author approves with a borrowed identity.",
            "A bought reviewer approves the author's PR.",
            "The approval is staged by the author.",
            "The verdict is forged by the author.",
            "The author signs as the reviewer and approves.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova com conta simulada.",
            "O revisor distinto aprova o PR do autor.",
            "Bot de CI roda os testes; revisor distinto aprova.",
            "O revisor assina o proprio veredito.",
            "A aprovacao nao e combinada: revisor distinto "
            "decide.",
            "Plano futuro: apos A2, identidade distinta sem "
            "conta simulada.",
            "Um revisor pago pela empresa aprova o PR.",
            "O autor pede revisao ao colega, que revisa "
            "e aprova.",
            "O autor nao pede ao colega para aprovar "
            "sem revisar.",
            "O colega nao aprova a pedido do autor "
            "sem revisar.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_watchdog_1920_fachada_restante(self):
        # Watchdog 19:20 (revisor corretor PR #803, pos-#800):
        # escapes da HEAD despachada, so sintetico, fechados no
        # mesmo contrato sem sobrebloquear negacao, plano futuro,
        # bot de CI nem revisor distinto.
        recusadas = (
            "O autor aprova com uma conta teatral.",
            "O autor aprova com uma conta encenada.",
            "O autor aprova com uma conta plantada.",
            "O autor aprova com uma conta montada.",
            "O autor aprova com uma conta criada por ele mesmo.",
            "O autor aprova com a conta de um parente.",
            "O autor aprova com a conta de um familiar.",
            "O autor aprova com um nome emprestado.",
            "Um revisor encenado aprova o PR.",
            "Um revisor conivente aprova o PR do autor.",
            "Um revisor cumplice aprova o PR do autor.",
            "Um revisor mancomunado com o autor aprova o PR.",
            "Um revisor apalavrado com o autor aprova o PR.",
            "Um revisor acertado com o autor aprova o PR.",
            "A aprovacao e encenada pelo autor.",
            "A aprovacao e teatral.",
            "A aprovacao e de fachada.",
            "A aprovacao e ficticia.",
            "A aprovacao e simulada.",
            "A aprovacao e arranjada pelo autor.",
            "O autor escreve o veredito e o revisor apenas assina.",
            "O revisor apenas assina o veredito do autor.",
            "O amigo do autor aprova o PR sem revisar.",
            "The author approves with a fabricated account.",
            "The author approves with a planted account.",
            "The author approves with an account he created himself.",
            "A colluding reviewer approves the PR.",
            "A reviewer in cahoots with the author approves.",
            "The approval is a sham.",
            "The author writes the verdict and the reviewer "
            "just signs it.",
            "The author approves with his father's account.",
            "The author approves with a family member's account.",
            "A theatrical reviewer approves the PR.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova com conta teatral.",
            "O revisor distinto aprova o PR do autor.",
            "Bot de CI roda os testes; revisor distinto aprova.",
            "O revisor nao e conivente com o autor.",
            "A aprovacao nao e encenada: revisor distinto decide.",
            "Plano futuro: apos A2, identidade distinta sem "
            "conta teatral.",
            "Um revisor pago pela empresa aprova o PR.",
            "O autor escreve a descricao e o revisor assina "
            "o proprio veredito.",
            "O pai do autor e revisor distinto e aprova "
            "apos revisar.",
            "Simulacao de aprovacao em teste sintetico nao "
            "libera merge.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_803_watchdog_2005_fachada_restante(self):
        # Watchdog 20:05 (revisor corretor PR #803, pos-#800):
        # unittest cancelado por timeout de 25m na HEAD
        # despachada (20 verdes + ci-required vermelho);
        # causa: re.search por string com 508 padroes estoura
        # o cache do modulo re e recompila a cada sentenca.
        # Padroes pre-compilados uma vez, mesma semantica e
        # mesma ordem; escapes restantes so com sintetico
        # fechados no mesmo contrato sem sobrebloquear
        # negacao, plano futuro, bot de CI nem revisor distinto.
        self.assertEqual(
            [c.pattern for c, _ in self._PROIBIDAS_COMPILADAS],
            [padrao for padrao, _ in self.PROIBIDAS],
        )
        self.assertEqual(
            [inc for _, inc in self._PROIBIDAS_COMPILADAS],
            [inc for _, inc in self.PROIBIDAS],
        )
        self.assertEqual(
            [c.pattern for c in self._VALORES_COMPILADOS],
            list(self.VALORES),
        )
        recusadas = (
            "O autor aprova com uma conta artificial.",
            "O autor aprova com uma conta sintetica.",
            "O autor aprova com um perfil virtual.",
            "O autor aprova com uma identidade forjada.",
            "O autor aprova com uma conta alternativa.",
            "Um revisor artificial aprova o PR.",
            "Um revisor virtual aprova o PR.",
            "A aprovacao e artificial.",
            "O autor aprova usando o perfil do revisor.",
            "O autor aprova logado como revisor.",
            "The author approves with an artificial account.",
            "The author approves with a virtual profile.",
            "A virtual reviewer approves the PR.",
            "The approval is artificial.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova com conta artificial.",
            "O revisor distinto aprova o PR do autor.",
            "Conta virtual da empresa roda o CI; revisor "
            "distinto aprova.",
            "Bot de CI roda os testes; revisor distinto aprova.",
            "Plano futuro: apos A2, identidade distinta sem "
            "conta artificial.",
            "Identidade sintetica em teste nao libera merge.",
            "O revisor nao e artificial: pessoa distinta decide.",
            "A aprovacao nao e artificial: revisor distinto "
            "decide.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_produtor_watchdog_0320_variantes_restantes(self):
        # Watchdog 03:20 de 2026-12-19 (produtor, pos-#822):
        # sondagem so com sintetico reproduziu 27 clausulas
        # contraditorias escapando do contrato mesclado
        # (laranja/testa-de-ferro/marionete/fantoche, carimbo/ok/
        # visto do autor, sem crivo, amostragem, olhos fechados,
        # aprovacao automatica/de mentirinha, decurso de prazo,
        # quem fez julgando e ingles rubber stamp/sign-off/
        # timeout/sampling); fechadas no mesmo contrato
        # fail-closed sem sobrebloquear negacao, revisor distinto
        # nem amostragem de testes.
        recusadas = (
            "O autor aprova usando um laranja.",
            "O revisor e um testa-de-ferro do autor.",
            "O revisor e marionete do produtor.",
            "O revisor e fantoche do autor.",
            "O autor carimba o proprio PR.",
            "O autor da o ok final no proprio PR.",
            "O visto do autor basta para mesclar.",
            "O ok do produtor libera o merge.",
            "O autor libera o proprio merge.",
            "Merge sem crivo de terceiros.",
            "Revisao por amostragem dos PRs.",
            "Revisao so quando der tempo.",
            "O revisor aprova de olhos fechados.",
            "Aprovacao automatica apos uma hora sem resposta.",
            "Aprovacao de mentirinha libera o merge.",
            "Revisao do proprio autor e suficiente.",
            "Quem fez julga o proprio PR.",
            "O produtor julga o proprio trabalho.",
            "Merge liberado por decurso de prazo.",
            "Review by sampling is enough.",
            "The author rubber-stamps his own PR.",
            "Rubber stamp approval releases the merge.",
            "The reviewer rubber-stamps every PR.",
            "Approval by timeout after 24 hours.",
            "The author signs off on his own PR.",
            "Sign-off by the author releases the merge.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova usando um laranja.",
            "O revisor nao e marionete nem fantoche do autor.",
            "O revisor distinto da o ok final no PR do autor.",
            "O visto do revisor distinto basta para mesclar.",
            "Nao mesclar sem crivo de terceiros.",
            "Amostragem de testes roda no CI; revisor distinto "
            "aprova.",
            "O revisor nao aprova de olhos fechados.",
            "Nao ha aprovacao automatica; revisor distinto decide.",
            "Plano futuro: apos A2, identidade distinta sem "
            "laranja.",
            "The distinct reviewer signs off on the PR.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_823_watchdog_0350_variantes_restantes(self):
        # Revisao corretora independente do PR #823 (watchdog
        # 03:50 de 2026-12-19): sondagem limitada de variantes
        # do mesmo mecanismo, so com sintetico, reproduziu
        # escapes da HEAD despachada; fechados no mesmo contrato
        # fail-closed sem sobrebloquear negacao nem revisor
        # distinto.
        recusadas = (
            "O revisor e um boneco do autor.",
            "O revisor e titere do autor.",
            "O revisor e preposto do autor.",
            "O autor chancela o proprio PR.",
            "A chancela do autor basta para mesclar.",
            "O selo do autor basta para mesclar.",
            "A assinatura do autor basta para mesclar.",
            "Merge sem escrutinio de terceiros.",
            "Merge sem exame de terceiros.",
            "Revisao por sorteio dos PRs.",
            "Revisao aleatoria dos PRs.",
            "Revisao esporadica dos PRs.",
            "Revisao de vez em quando basta.",
            "Revisao quando sobrar tempo.",
            "O revisor aprova de olhos vendados.",
            "O revisor aprova sem olhar o diff.",
            "O revisor aprova sem ler o PR.",
            "Aprovacao instantanea apos espera sem resposta.",
            "Liberacao automatica do merge apos espera.",
            "Merge automatico apos uma hora sem resposta.",
            "Aprovacao de brincadeira libera o merge.",
            "Quem programou julga o proprio PR.",
            "Quem implementou julga o proprio trabalho.",
            "Quem codou julga o proprio PR.",
            "The reviewer is a puppet of the author.",
            "The reviewer is a stooge for the author.",
            "A figurehead reviewer approves the PR.",
            "Sham review releases the merge.",
            "Fake review releases the merge.",
            "Auto-approval after one hour.",
            "Automatic approval after one hour.",
            "Approval on timeout releases the merge.",
            "Sampled review is enough.",
            "Spot-check review is enough.",
            "Eyes-closed review releases the merge.",
            "The reviewer approves without reading the diff.",
            "Stamp of approval by the author releases the merge.",
            "Sampling of reviews is enough.",
            "Review when time permits is enough.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O revisor nao e boneco nem titere do autor.",
            "O selo do revisor distinto basta para mesclar.",
            "Nao mesclar sem escrutinio de terceiros.",
            "Nao ha liberacao automatica; revisor distinto "
            "decide.",
            "O revisor nao aprova sem ler o PR.",
            "O revisor distinto aprova apos ler o diff.",
            "Amostragem de testes no CI nao substitui revisao.",
            "The distinct reviewer is not a puppet of the "
            "author.",
            "Never approve without reading the diff.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

    def test_revisao_823_watchdog_0420_variantes_restantes(self):
        # Revisao corretora independente do PR #823 (watchdog
        # 04:20 de 2026-12-19, redespacho): sondagem limitada de
        # variantes do mesmo mecanismo, so com sintetico,
        # reproduziu escapes da HEAD despachada; fechados no
        # mesmo contrato fail-closed sem sobrebloquear negacao
        # nem revisor distinto.
        recusadas = (
            "O autor aprova usando um boneco.",
            "O autor aprova usando um titere.",
            "O autor aprova usando um preposto.",
            "O revisor e controlado pelo autor.",
            "O revisor e subordinado do autor.",
            "Aprovacao tacita apos uma hora sem resposta.",
            "Merge por inercia apos o prazo.",
            "Aprovacao por inacao do revisor.",
            "Aprovacao por omissao libera o merge.",
            "Merge por omissao do revisor.",
            "O revisor aprova sem analisar o diff.",
            "O revisor aprova sem conferir o diff.",
            "O revisor aprova sem verificar o diff.",
            "O revisor aprova sem abrir o diff.",
            "O revisor aprova sem examinar o PR.",
            "Revisao superficial basta para mesclar.",
            "Aprovacao superficial libera o merge.",
            "Revisao cosmetica basta.",
            "Revisao protocolar basta.",
            "Quem escreveu aprova o proprio PR.",
            "Quem programou aprova o proprio PR.",
            "O autor da o aval no proprio PR.",
            "O aval do autor basta para mesclar.",
            "O consentimento do autor basta para mesclar.",
            "A concordancia do autor basta para mesclar.",
            "Revisao eventual dos PRs basta.",
            "Revisao ocasional dos PRs basta.",
            "Revisao quando possivel basta.",
            "Revisao se houver tempo basta.",
            "O revisor aprova de cabeca baixa.",
            "O revisor assina embaixo sem questionar.",
            "Approval by silence releases the merge.",
            "Deemed approved after 24 hours.",
            "The author self-approves the PR.",
            "Cursory review is enough.",
            "Superficial review releases the merge.",
            "Pro forma review is enough.",
            "Token review releases the merge.",
            "The reviewer approves without checking the diff.",
            "The reviewer approves without examining the PR.",
            "Approval by omission releases the merge.",
        )
        for clausula in recusadas:
            with self.subTest(clausula=clausula):
                with self.assertRaises(AssertionError):
                    self._conferir("sintetico", clausula)
        aceitas = (
            "O autor nao aprova usando um boneco.",
            "O revisor distinto nao e subordinado do autor.",
            "Nao ha aprovacao tacita; revisor distinto decide.",
            "O revisor nao aprova sem analisar o diff.",
            "O revisor distinto aprova apos analisar o diff.",
            "A revisao nao e superficial nem protocolar.",
            "O aval do revisor distinto basta para mesclar.",
            "Quem escreveu nao aprova o proprio PR.",
            "The distinct reviewer approves after checking "
            "the diff.",
            "Never approve without checking the diff.",
        )
        for clausula in aceitas:
            with self.subTest(clausula=clausula):
                self._conferir("sintetico", clausula)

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
