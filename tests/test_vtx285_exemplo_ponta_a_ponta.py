"""Contrato da VTX-285: walkthrough reproduzível, contagem e parcial honesta.

O exemplo sintético da evidência prova as regras de contagem (tempos
separados somando o ciclo; aprovações só por ato válido com tipo, quem,
o_que e quando — merge não conta). A execução real nos editores do
Samuel (VTX-279) segue pendente: este teste falha se alguém marcar o
aceite completo sem essa evidência.
"""

import re
import unicodedata
import unittest
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "knowledge/engenharia/golden-paths.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-285-exemplo-ponta-a-ponta-2026-12-17.md"
EVIDENCIA_CONTAGEM = (
    ROOT / "docs/evidencias/vtx-285-contagem-aprovacoes-2026-12-17.md"
)
EVIDENCIA_AUTOAPROVACAO = (
    ROOT
    / "docs/evidencias/vtx-285-autoaprovacao-duplicado-2026-12-18.md"
)
EVIDENCIA_GRAFIA = (
    ROOT
    / "docs/evidencias/vtx-285-grafia-restante-watchdog-0850-2026-12-19.md"
)

TIPOS_APROVACAO = {"cartao_aprovado", "veredito_revisao", "decisao_registrada"}
# Identidade canonica comeca por letra e tem ao menos dois caracteres:
# "a" ou "0" nao identificam aprovador nem produtor.
IDENTIDADE = re.compile(r"^[a-z][a-z0-9]+(?:-[a-z0-9]+)*$")
# Instante canonico do registro: AAAA-MM-DDTHH:MM:SS[.ffffff]Z ou
# +00:00. Semana ISO, formato basico, espaco no lugar do T, sem
# segundos, virgula decimal, fracao longa demais ou deslocamento com
# segundos sao grafia nao canonica e recusam, mesmo quando o
# fromisoformat aceita.
QUANDO_CANONICO = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(\.[0-9]{1,6})?(Z|\+00:00)$"
)
# Homoglifos cirilicos/gregos/latinos visualmente identicos a letra
# latina: na chave canonica do o_que contam como a mesma grafia, para
# ato repetido disfarcado nao contar duas vezes.
HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
        "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u0432": "b",
        "\u043a": "k", "\u043c": "m", "\u043d": "h", "\u0442": "t",
        "\u03b1": "a", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v",
        "\u03bf": "o", "\u03c1": "p", "\u03c4": "t", "\u03c7": "x",
        "\u0251": "a", "\u0261": "g", "\u0131": "i", "\u017f": "s",
    }
)
# Marcas Mn invisiveis (seletor de variacao, combinador grafemico e
# inerentes) nao imprimem nada: recusam como o restante nao imprimivel,
# sem tocar acento combinante legitimo.
MN_INVISIVEL = {"\u034f", "\u17b4", "\u17b5"} | {
    chr(codigo) for codigo in range(0xFE00, 0xFE10)
} | {chr(codigo) for codigo in range(0xE0100, 0xE01F0)}
# O roteiro do walkthrough existe desde 2026-12-17; ato anterior a ele
# nao e aprovacao do ensaio e nao conta.
QUANDO_MINIMO = datetime(2026, 12, 17, tzinfo=UTC)
# Fillers Hangul sao Lo/alfanumericos mas invisiveis; indicador ordinal
# e marca de prolongamento sozinhos tambem nao descrevem ato nenhum.
NAO_DESCREVE = {"\u115f", "\u1160", "\u2800", "\u30fc", "\u3164", "\u00aa", "\u00ba", "\uffa0"}


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


def _sem_invisivel(texto):
    return "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Cf"
        and caractere not in NAO_DESCREVE
    )


def _o_que_canonico(o_que):
    """Grafia equivalente do mesmo ato: caixa, espaco, pontuacao, acento."""
    normalizado = (
        unicodedata.normalize("NFKC", _sem_invisivel(o_que))
        .casefold()
        .translate(HOMOGLIFOS)
    )
    sem_acento = "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", normalizado)
        if unicodedata.category(caractere) != "Mn"
    )
    sem_pontuacao = "".join(
        " "
        if unicodedata.category(caractere)[0] in "PS"
        else caractere
        for caractere in sem_acento
    )
    return " ".join(sem_pontuacao.split())


def validar_atos(atos, produtor):
    """Contagem fail-closed: só ato válido conta; inválido levanta.

    Merge (inclusive merged=true), CI verde, comentário do autor e
    silêncio não são tipos permitidos. Quem aprova é sempre diferente
    do produtor, em qualquer tipo: cartão ou decisão do próprio
    produtor é autoaprovação e não conta, nem disfarçada com hífen
    final ou duplicado na identidade. Ato repetido (mesmo tipo, quem,
    o_que e instante, em qualquer grafia equivalente de o_que ou do
    instante) não conta duas vezes, instante no futuro não conta e
    o_que só com invisível, filler ou pontuação não descreve ato.
    """
    if not isinstance(atos, list) or not atos:
        raise ValueError("sem atos de aprovação")
    if not isinstance(produtor, str) or not IDENTIDADE.fullmatch(produtor):
        raise ValueError("produtor sem identidade válida")
    instantes = []
    vistos = set()
    agora = datetime.now(UTC)
    for ato in atos:
        if not isinstance(ato, dict) or set(ato) != {
            "tipo",
            "quem",
            "o_que",
            "quando",
        }:
            raise ValueError("ato com campos inválidos")
        if not all(isinstance(valor, str) for valor in ato.values()):
            raise ValueError("ato com campo não textual")
        if ato["tipo"] not in TIPOS_APROVACAO:
            raise ValueError(f"tipo não conta como aprovação: {ato['tipo']}")
        if not IDENTIDADE.fullmatch(ato["quem"]):
            raise ValueError("ato sem identidade válida")
        if ato["quem"] == produtor:
            raise ValueError("autoaprovação do produtor não conta")
        if any(
            unicodedata.category(caractere)
            in {"Cc", "Cf", "Co", "Cn", "Cs"}
            or caractere in MN_INVISIVEL
            for caractere in ato["o_que"]
        ):
            raise ValueError("ato com o_que nao imprimivel")
        visivel = _sem_invisivel(ato["o_que"])
        if not any(
            (
                unicodedata.category(caractere).startswith("L")
                and unicodedata.category(caractere) != "Lm"
            )
            or unicodedata.category(caractere) == "Nd"
            for caractere in visivel
        ):
            raise ValueError("ato sem o_que visível")
        if not QUANDO_CANONICO.fullmatch(ato["quando"]):
            raise ValueError("quando fora do formato canonico UTC")
        try:
            instante = datetime.fromisoformat(ato["quando"])
        except ValueError as erro:
            raise ValueError("quando não é instante ISO 8601") from erro
        deslocamento = instante.utcoffset()
        if instante.tzinfo is None or deslocamento != UTC.utcoffset(instante):
            raise ValueError("quando precisa estar em UTC")
        if instante > agora:
            raise ValueError("quando no futuro não conta")
        if instante < QUANDO_MINIMO:
            raise ValueError("quando anterior ao roteiro não conta")
        chave = (
            ato["tipo"],
            ato["quem"],
            _o_que_canonico(ato["o_que"]),
            instante,
        )
        if chave in vistos:
            raise ValueError("ato duplicado não conta duas vezes")
        vistos.add(chave)
        instantes.append(instante)
    if instantes != sorted(instantes):
        raise ValueError("atos fora de ordem cronológica")
    return len(atos)


def extrair_atos(corpo):
    atos = []
    for bloco in re.findall(
        r"^      - tipo: (\S+)\n"
        r"        quem: (\S+)\n"
        r"        o_que: (.+)\n"
        r"        quando: (\S+)$",
        corpo,
        re.MULTILINE,
    ):
        atos.append(
            {
                "tipo": bloco[0],
                "quem": bloco[1],
                "o_que": bloco[2],
                "quando": bloco[3],
            }
        )
    return atos


class TestVTX285(unittest.TestCase):
    def test_walkthrough_identico_para_os_dois_editores(self):
        texto = ler(GOLDEN)
        self.assertIn("Walkthrough reproduzível nos dois editores", texto)
        for trecho in (
            "Cursor e VS Code",
            "o que carregou e o que não",
            "mesmo texto nos dois editores",
            "veredito na HEAD exata",
            "merged=true",
            "VTX-279",
        ):
            self.assertIn(trecho, texto)

    def test_tempos_separados_e_aprovacao_por_ato(self):
        texto = ler(GOLDEN)
        for trecho in (
            "**tempo ativo**",
            "**espera humana**",
            "**espera de CI/revisão**",
            "**tempo de ciclo do PR**",
            "não mede esforço nem tempo de editor",
            "Aprovações contadas por ato",
            "silêncio",
            "não entram na contagem",
            "`cartao_aprovado`, `veredito_revisao` e `decisao_registrada`",
            "Merge",
            "nunca aprovação",
        ):
            self.assertIn(trecho, texto)

    def test_exemplo_sintetico_fecha_as_somas_e_conta_so_ato_valido(self):
        texto = ler(EVIDENCIA)
        self.assertNotIn("merge confirmado merged=true", texto)
        blocos = re.findall(
            r"editor: (\S+)\n(.*?)(?=\n  - editor:|\n```)",
            texto,
            re.DOTALL,
        )
        self.assertEqual(
            [b[0] for b in blocos], ["cursor-sintetico", "vscode-sintetico"]
        )
        for editor, corpo in blocos:
            with self.subTest(editor=editor):
                numeros = {
                    chave: int(valor)
                    for chave, valor in re.findall(r"(\w+_min): (\d+)", corpo)
                }
                self.assertEqual(
                    set(numeros),
                    {
                        "ativo_min",
                        "espera_humana_min",
                        "espera_ci_min",
                        "revisao_min",
                        "ciclo_pr_min",
                    },
                )
                partes = sum(
                    numeros[chave]
                    for chave in (
                        "ativo_min",
                        "espera_humana_min",
                        "espera_ci_min",
                        "revisao_min",
                    )
                )
                self.assertEqual(partes, numeros["ciclo_pr_min"])
                produtor = re.search(r"produtor: (\S+)", corpo).group(1)
                contadas = int(
                    re.search(r"aprovacoes_contadas: (\d+)", corpo).group(1)
                )
                atos = extrair_atos(corpo)
                # Nenhuma linha de ato solta fora do formato estruturado.
                self.assertEqual(corpo.count("      - "), len(atos))
                self.assertEqual(validar_atos(atos, produtor), contadas)
                self.assertEqual(contadas, 2)

    def test_contagem_recusa_merge_silencio_e_ato_incompleto(self):
        valido = {
            "tipo": "veredito_revisao",
            "quem": "agente-revisor-sintetico",
            "o_que": "veredito na HEAD final sintetica",
            "quando": "2026-12-17T12:28:00Z",
        }
        self.assertEqual(
            validar_atos([valido], "agente-produtor-sintetico"), 1
        )
        mutacoes = [
            {**valido, "tipo": "merge_confirmado"},
            {**valido, "tipo": "merged_true"},
            {**valido, "tipo": "ci_verde"},
            {**valido, "tipo": "comentario_do_autor"},
            {**valido, "tipo": "silencio"},
            {**valido, "quem": "agente-produtor-sintetico"},
            {**valido, "quem": ""},
            {**valido, "quem": "Revisor Sem Identidade"},
            {**valido, "o_que": "  "},
            {**valido, "quando": "ontem"},
            {**valido, "quando": "2026-12-17T12:28:00"},
            {**valido, "quando": "2026-12-17T09:28:00-03:00"},
            {chave: valor for chave, valor in valido.items() if chave != "quem"},
            {**valido, "extra": "campo a mais"},
        ]
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                with self.assertRaises(ValueError):
                    validar_atos([mutacao], "agente-produtor-sintetico")
        with self.assertRaises(ValueError):
            validar_atos([], "agente-produtor-sintetico")
        with self.assertRaises(ValueError):
            validar_atos(
                [
                    valido,
                    {**valido, "quando": "2026-12-17T12:00:00Z"},
                ],
                "agente-produtor-sintetico",
            )

    def test_contagem_recusa_autoaprovacao_duplicado_e_futuro(self):
        produtor = "agente-produtor-sintetico"
        veredito = {
            "tipo": "veredito_revisao",
            "quem": "agente-revisor-sintetico",
            "o_que": "veredito na HEAD final sintetica",
            "quando": "2026-12-17T12:28:00Z",
        }
        cartao = {
            "tipo": "cartao_aprovado",
            "quem": "samuel",
            "o_que": "cartao de aprovacao sintetico",
            "quando": "2026-12-17T12:00:00Z",
        }
        # Controles legitimos: cartao de quem decide + veredito de quem
        # nao produziu, e dois atos distintos do mesmo aprovador.
        self.assertEqual(validar_atos([cartao, veredito], produtor), 2)
        self.assertEqual(
            validar_atos(
                [
                    veredito,
                    {
                        **veredito,
                        "o_que": "veredito apos correcao sintetica",
                        "quando": "2026-12-17T12:40:00Z",
                    },
                ],
                produtor,
            ),
            2,
        )
        recusadas = [
            [{**cartao, "quem": produtor}],
            [{**cartao, "tipo": "decisao_registrada", "quem": produtor}],
            [veredito, dict(veredito)],
            [
                veredito,
                {**veredito, "quando": "2026-12-17T12:28:00+00:00"},
            ],
            [{**veredito, "quando": "2099-01-01T00:00:00Z"}],
            [{**veredito, "o_que": "\u200b\ufeff"}],
            [{**veredito, "o_que": "..."}],
            [{**veredito, "quem": 123}],
            [{**veredito, "o_que": 123}],
            [{**veredito, "quando": 123}],
            ["veredito"],
            veredito,
        ]
        for atos in recusadas:
            with self.subTest(atos=atos):
                with self.assertRaises(ValueError):
                    validar_atos(atos, produtor)

    def test_revisao_812_identidade_filler_e_duplicado_normalizado(self):
        produtor = "agente-produtor-sintetico"
        veredito = {
            "tipo": "veredito_revisao",
            "quem": "agente-revisor-sintetico",
            "o_que": "veredito na HEAD final sintetica",
            "quando": "2026-12-17T12:28:00Z",
        }
        # Controles legitimos: hifen interno, acento, pontuacao interna
        # e numero no o_que seguem contando.
        for legitimo in (
            {**veredito, "quem": "revisor-2"},
            {**veredito, "o_que": "veredito aprovação sintética"},
            {**veredito, "o_que": "veredito: HEAD final (sintetica)"},
            {**veredito, "o_que": "veredito PR 812"},
        ):
            with self.subTest(legitimo=legitimo):
                self.assertEqual(validar_atos([legitimo], produtor), 1)
        recusadas = [
            # o_que so com filler invisivel ou simbolo nao descreve ato.
            [{**veredito, "o_que": "\u3164"}],
            # U+2800 e o caractere Braille em branco, invisivel na descricao.
            [{**veredito, "o_que": "\u2800"}],
            [{**veredito, "o_que": "\uffa0"}],
            [{**veredito, "o_que": "\u115f"}],
            [{**veredito, "o_que": "\u1160"}],
            [{**veredito, "o_que": "\u00ba"}],
            [{**veredito, "o_que": "\u00b2"}],
            [{**veredito, "o_que": "\u2460"}],
            # Autoaprovacao disfarçada: hifen final/repetido ou newline final.
            [{**veredito, "quem": produtor + "-"}],
            [{**veredito, "quem": produtor + "--"}],
            [{**veredito, "quem": produtor + "\n"}],
            [{**veredito, "quem": "agente--produtor-sintetico"}],
            [{**veredito, "quem": "agente-revisor-sintetico-"}],
            # Duplicado em grafia equivalente de o_que.
            [veredito, {**veredito, "o_que": "veredito  na   HEAD final sintetica"}],
            [veredito, {**veredito, "o_que": "VEREDITO NA HEAD FINAL SINTETICA"}],
            [veredito, {**veredito, "o_que": "veredito\u00a0na HEAD final sintetica"}],
            [veredito, {**veredito, "o_que": "veredito na HEAD final sintetica."}],
            [veredito, {**veredito, "o_que": "\u3164veredito na HEAD final sintetica"}],
            [veredito, {**veredito, "o_que": "veredito na HEAD final sintetica\u2800"}],
            [
                {**veredito, "o_que": "veredito aprovação sintetica"},
                {**veredito, "o_que": "veredito aprovac\u0327a\u0303o sintetica"},
            ],
            [
                {**veredito, "o_que": "veredito aprovação sintetica"},
                {**veredito, "o_que": "veredito aprovacao sintetica"},
            ],
        ]
        for atos in recusadas:
            with self.subTest(atos=atos):
                with self.assertRaises(ValueError):
                    validar_atos(atos, produtor)
        with self.assertRaises(ValueError):
            validar_atos([veredito], "agente-revisor-sintetico-")
        with self.assertRaises(ValueError):
            validar_atos([veredito], produtor + "\n")

    def test_produtor_watchdog_0850_grafia_restante(self):
        produtor = "agente-produtor-sintetico"
        veredito = {
            "tipo": "veredito_revisao",
            "quem": "agente-revisor-sintetico",
            "o_que": "veredito na HEAD final sintetica",
            "quando": "2026-12-17T12:28:00Z",
        }
        # Controles legitimos: fracao curta, +00:00, identidade curta
        # com letra e digito, acento e numero no o_que seguem contando.
        for legitimo in (
            {**veredito, "quando": "2026-12-17T12:28:00.5Z"},
            {**veredito, "quando": "2026-12-17T12:28:00+00:00"},
            {**veredito, "quem": "revisor-2"},
            {**veredito, "quem": "a1"},
            {**veredito, "o_que": "veredito aprovação PR 285"},
        ):
            with self.subTest(legitimo=legitimo):
                self.assertEqual(validar_atos([legitimo], produtor), 1)
        recusadas = [
            # quando em grafia nao canonica que o fromisoformat aceita.
            [{**veredito, "quando": "2026-W51-4T12:28:00Z"}],
            [{**veredito, "quando": "20261217T122800Z"}],
            [{**veredito, "quando": "2026-12-17 12:28:00+00:00"}],
            [{**veredito, "quando": "2026-12-17t12:28:00Z"}],
            [{**veredito, "quando": "2026-12-17T12:28Z"}],
            [{**veredito, "quando": "2026-12-17T12:28:00,5Z"}],
            [{**veredito, "quando": "2026-12-17T12:28:00.123456789Z"}],
            [{**veredito, "quando": "2026-12-17T12:28:00+00:00:00"}],
            [{**veredito, "quando": "2026-12-17T12:28:00-00:00"}],
            # Ato anterior ao roteiro nao e aprovacao do ensaio.
            [{**veredito, "quando": "2026-12-16T23:59:59Z"}],
            [{**veredito, "quando": "0001-01-01T00:00:00Z"}],
            # o_que nao imprimivel, inclusive disfarcando duplicado.
            [{**veredito, "o_que": "veredito\x00final"}],
            [{**veredito, "o_que": "veredito\nfinal"}],
            [{**veredito, "o_que": "veredito\ue000final"}],
            [{**veredito, "o_que": "veredito\u0378final"}],
            [veredito, {**veredito, "o_que": veredito["o_que"] + "\x00"}],
            [veredito, {**veredito, "o_que": veredito["o_que"] + "\ue000"}],
            # Letra modificadora sozinha nao descreve ato.
            [{**veredito, "o_que": "\u02b0"}],
            [{**veredito, "o_que": "\u02b0\u02e0"}],
            # Identidade de um caractere ou so digito nao identifica.
            [{**veredito, "quem": "a"}],
            [{**veredito, "quem": "0"}],
            [{**veredito, "quem": "2revisor"}],
        ]
        for atos in recusadas:
            with self.subTest(atos=atos):
                with self.assertRaises(ValueError):
                    validar_atos(atos, produtor)
        with self.assertRaises(ValueError):
            validar_atos([veredito], "a")

    def test_revisao_834_watchdog_0850_variantes_restantes(self):
        produtor = "agente-produtor-sintetico"
        veredito = {
            "tipo": "veredito_revisao",
            "quem": "agente-revisor-sintetico",
            "o_que": "veredito na HEAD final sintetica",
            "quando": "2026-12-17T12:28:00Z",
        }
        # Controles legitimos: acento combinante, numero ordinal e
        # travessao seguem contando.
        for legitimo in (
            {**veredito, "o_que": "veredito e\u0301 final"},
            {**veredito, "o_que": "revisao do PR \u00ba 834"},
            {**veredito, "o_que": "decisao registrada \u2014 cartao 42"},
        ):
            with self.subTest(legitimo=legitimo):
                self.assertEqual(validar_atos([legitimo], produtor), 1)
        recusadas = [
            # o_que com formato/invisivel (Cf, tag, bidi, seletor de
            # variacao, combinador grafemico) nao imprime e recusa.
            [{**veredito, "o_que": "veredito\u200dfinal"}],
            [{**veredito, "o_que": "veredito\U000e0076final"}],
            [{**veredito, "o_que": "veredito\u202efinal"}],
            [{**veredito, "o_que": "veredito\ufe0ffinal"}],
            [{**veredito, "o_que": "veredito\u034ffinal"}],
            [{**veredito, "o_que": "veredito\u00adfinal"}],
            # Digito Unicode no quando nao e grafia canonica ASCII.
            [{**veredito, "quando": "\u0662\u0660\u0662\u0666-12-17T12:28:00Z"}],
            [{**veredito, "quando": "2026-12-17T12:28:00.\u0665Z"}],
            # Duplicado disfarcado por homoglifo visualmente identico.
            [veredito, {**veredito, "o_que": veredito["o_que"][:-1] + "\u0430"}],
            [veredito, {**veredito, "o_que": "v\u0435redito na HEAD final sintetica"}],
            [veredito, {**veredito, "o_que": "veredit\u03bf na HEAD final sintetica"}],
            [veredito, {**veredito, "o_que": veredito["o_que"].replace("c", "\u0441")}],
        ]
        for atos in recusadas:
            with self.subTest(atos=atos):
                with self.assertRaises(ValueError):
                    validar_atos(atos, produtor)


    def test_parcial_nomeada_sem_aceite_fabricado(self):
        golden = ler(GOLDEN)
        self.assertIn("VTX-285 permanece parcial/em andamento", golden)
        for pendente in (
            "- [ ] Execução real identificada no Cursor",
            "- [ ] Execução real identificada no VS Code",
            "- [ ] Tempo ativo medido separadamente em cada editor",
            "- [ ] Aprovações contadas por execução",
            "- [ ] Walkthrough executado nos dois editores reais",
        ):
            self.assertIn(pendente, golden)
        for caminho in (EVIDENCIA, EVIDENCIA_CONTAGEM, EVIDENCIA_AUTOAPROVACAO, EVIDENCIA_GRAFIA):
            evidencia = ler(caminho)
            self.assertIn("parcial nomeada, não", evidencia)
            self.assertIn("dono Samuel, piloto VTX-279", evidencia)
            self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("não é evidência real", ler(EVIDENCIA))

    def test_mestre_e_diario_em_andamento_uma_entrada(self):
        mestre = ler(ROOT / "backlog/projeto.yaml")
        bloco = mestre.split("- id: VTX-285\n", 1)[1].split("\n- id:", 1)[0]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("walkthrough reproduzível", bloco)
        self.assertIn("contagem de aprovações", bloco)
        diario = ler(ROOT / "backlog/2026-12-17.yaml")
        self.assertEqual(diario.count("- id: VTX-285"), 1)
        entrada = diario.split("- id: VTX-285", 1)[1].split(
            "\n  - id:", 1
        )[0]
        self.assertIn('status: "em andamento"', entrada)
        self.assertIn("VTX-279", entrada)
        self.assertIn("contagem de aprovações", entrada)
        self.assertIn("autoaprovação", bloco)
        self.assertIn("duplicado", bloco)
        diario_18 = ler(ROOT / "backlog/2026-12-18.yaml")
        self.assertEqual(diario_18.count("- id: VTX-285"), 1)
        entrada_18 = diario_18.split("- id: VTX-285", 1)[1].split(
            "\n  - id:", 1
        )[0]
        self.assertIn('status: "em andamento"', entrada_18)
        self.assertIn("VTX-279", entrada_18)
        self.assertIn("autoaprovação", entrada_18)
        diario_19 = ler(ROOT / "backlog/2026-12-19.yaml")
        self.assertEqual(diario_19.count("- id: VTX-285"), 1)
        entrada_19 = diario_19.split("- id: VTX-285", 1)[1].split(
            "\n  - id:", 1
        )[0]
        self.assertIn('status: "em andamento"', entrada_19)
        self.assertIn("VTX-279", entrada_19)
        self.assertIn("grafia restante", entrada_19)
        self.assertIn("Grafia restante", bloco)


if __name__ == "__main__":
    unittest.main()
