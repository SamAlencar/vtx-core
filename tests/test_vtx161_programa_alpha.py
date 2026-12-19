"""VTX-161: contrato do pacote de preparação do programa alpha.

O programa não está ativado: o teste trava estado, aceite (roteiro e
planilha de métricas), portões de ativação e reconciliação parcial nomeada.
"""

import json
import re
import unicodedata
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/processos/programa-alpha.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-161-programa-alpha-2026-12-17.md"


# Homóglifos cirílicos/gregos que imitam letras latinas, só para
# detectar a mesma declaração em outro alfabeto (nunca ecoar valor).
_HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
        "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
        "\u043c": "m", "\u0442": "t", "\u0432": "b", "\u043d": "h",
        "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
        "\u03c4": "t", "\u03c5": "u", "\u03c7": "x", "\u03ba": "k",
        "\u03bd": "v", "\u03b9": "i",
    }
)


def _normalizar(conteudo):
    """Minúsculas sem acento/invisível, só para detectar (nunca ecoar).

    Homóglifo de outro alfabeto vira a letra latina imitada e ênfase
    Markdown/hífen viram espaço, para ``**programa** ativado`` e
    ``programa-ativado`` não escaparem da mesma declaração.
    """
    decomposto = unicodedata.normalize("NFKD", conteudo)
    sem_marca = "".join(
        c for c in decomposto if not unicodedata.combining(c)
    )
    sem_invisivel = re.sub(
        r"[\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060"
        r"\ufe00-\ufe0f\ufeff\U000e0000-\U000e007f]",
        "",
        sem_marca,
    )
    sem_enfase = re.sub(r"[*_`~\-]", " ", sem_invisivel)
    return sem_enfase.lower().translate(_HOMOGLIFOS)


# Enquanto a VTX-161 estiver aguardando, o documento não pode declarar
# ativação, convite/contato, dado real ou medição, termo vigente,
# execução sem o Samuel nem preço/promessa — nem em grafia disfarçada.
# A ativação legítima muda status, mestre/diário e este contrato no
# mesmo pacote, com evidência da decisão do Samuel.
_PADROES_PROIBIDOS = {
    "ativacao_declarada": re.compile(
        r"\bprograma\s+(?:alpha\s+)?(?:ja\s+)?"
        r"(?:esta\s+|foi\s+|ficou\s+)?ativ\w*"
        r"|\balpha\s+(?:ja\s+)?(?:esta\s+|foi\s+)?ativ\w*"
        r"|\b(?:ativamos|ativou|ativaram)\b"
        r"|\bativacao\b(?:(?!\bnao\b)[^.;]){0,30}?"
        r"\b(?:concluida|feita|realizada|efetivada|aprovada)\b"
        r"|\bturma\s+(?:ja\s+)?(?:formada|selecionada|pronta)\b"
        r"|\bturma\s+(?:fechada\s+)?com\s+\d+\s+"
        r"(?:projetistas|participantes)\b"
        r"|\b(?:projetistas|participantes|candidatos)\s+"
        r"(?:ja\s+)?(?:selecionados|confirmados)\b"
        r"|\bprograma\s+(?:ja\s+)?em\s+(?:operacao|funcionamento)\b"
        r"|\bprograma\s+(?:funcionando|operando)\b"
        r"|\balpha\s+(?:ja\s+)?(?:comecou|iniciou)\b"
        r"|\b(?:entrou|entra)\s+em\s+operacao\b"
        r"|\bem\s+operacao\s+desde\b"
        r"|\bprogram\s+(?:is\s+)?(?:activated|active|running)\b"
        r"|\bcohort\s+(?:formed|selected)\b"
        r"|\balpha\s+(?:launched|started|is\s+live)\b"
        r"|\b(?:programa|alpha)\s+(?:ja\s+)?(?:esta\s+)?no\s+ar\b"
        r"|\bprograma\s+(?:ja\s+)?em\s+producao\b"
        r"|\bturma\s+(?:ja\s+)?montada\b"
        r"|\b(?:projetistas|participantes|candidatos)\s+"
        r"(?:ja\s+)?recrutados\b"
        r"|\bfoi\s+ativad[oa]\b"
        r"|\bativad[oa]\s+(?:o\s+)?(?:programa|alpha)\b"
        r"|\bpr[o0]grama\s+ativad[o0]\b"
        r"|\bprogram\s+is\s+live\b|\balpha\s+is\s+running\b"
        r"|\binscricoes\s+(?:ja\s+)?abertas\b"
        r"|\b(?:alpha|programa)\s+(?:ja\s+)?aberto\b"
        r"|\bvagas\s+(?:ja\s+)?abertas\b"
        r"|\b(?:comecamos|iniciamos)\s+(?:o\s+)?(?:alpha|programa)\b"
        r"|\balpha\s+em\s+andamento\b"
        r"|\bprograma\s+rodando\b"
        r"|\b(?:primeira\s+)?turma\s+(?:ja\s+)?(?:comecou|iniciou)\b"
        r"|\b(?:alpha|programa|turma)\s+em\s+(?:curso|andamento)\b"
        r"|\balpha\s+(?:funcionando|operando)\b"
        r"|\b(?:alpha|programa)\s+"
        r"(?:iniciado|valendo|operante|comecou)\b"
        r"|\binscricoes\s+(?:ja\s+)?liberadas\b"
        r"|\bcadastros\s+(?:ja\s+)?abertos\b"
        r"|\bturma\s+rodando\b"
        r"|\b(?:estamos\s+)?rodando\s+o\s+(?:alpha|programa)\b"
        r"|\benrollments?\s+(?:are\s+)?open\b"
        r"|\b(?:alpha|program)\s+(?:is\s+)?(?:open|underway)\b"
        r"|\b(?:first\s+)?cohort\s+(?:started|underway)\b"
    ),
    "convite_ou_contato": re.compile(
        r"\bconvites?\s+(?:ja\s+)?(?:enviad|despachad|disparad)\w*"
        r"|\b(?:enviamos|enviei|enviou|disparamos|despachamos)\s+"
        r"(?:o\s+|os\s+|um\s+)?convites?\b"
        r"|\b(?:convidamos|convidei)\b"
        r"|\b\d+\s+(?:projetistas|participantes|candidatos)\s+convid\w*"
        r"|\b(?:projetistas|participantes|candidatos)\s+"
        r"(?:ja\s+)?foram\s+convidados\b"
        r"|\bconvites?\s+(?:ja\s+)?"
        r"(?:mandad|encaminhad|distribuid)\w*"
        r"|\b(?:e\s*mail|email|mensagem)\s+(?:ja\s+)?enviad[oa]s?\b"
        r"|\bchamamos\s+(?:os\s+|as\s+)?"
        r"(?:projetistas|participantes|candidatos)\b"
        r"|\binvitations?\s+(?:were\s+)?sent\b"
        r"|\bdesigners?\s+(?:were\s+)?invited\b"
        r"|\bwa\.me\b|\bt\.me\b"
        r"|[\w.+-]+\s*@\s*[\w-]+\s*\.\s*[\w.-]+"
        r"|\b[\w.+-]+\s*@\s*[\w-]+\b"
        r"|\b[\w.+-]+\s*(?:\[at\]|\(at\)|arroba)\s*[\w-]+"
        r"\s*(?:\.|ponto|\[dot\]|\(dot\))\s*[\w-]+"
        r"|\(\d{2}\)\s*9?\d{4}[- ]\d{4}"
        r"|\b(?:\+55\s*)?\d{2}\s+9\d{4}[- ]\d{4}\b"
        r"|\b\d{3}[. ]\d{3}[. ]\d{3}[- ]\d{2}\b"
        r"|\b\d{11}\b|https?://|\bwww\.[\w-]+\."
        r"|\b[\w-]+\.(?:com\.br|com|net|org|invalid|io|dev|app|"
        r"site|online|tech|ai)(?:/|\b)"
        r"|\b(?:contatamos|abordamos)\s+(?:os\s+|as\s+)?"
        r"(?:projetistas|participantes|candidatos)\b"
        r"|\bligamos\s+para\s+(?:os\s+|as\s+)?"
        r"(?:projetistas|participantes|candidatos)\b"
        r"|\bmensagens\s+(?:ja\s+)?(?:disparadas|enviadas)\b"
        r"|\bcontato\s+(?:feito|realizado)\s+com\b"
        r"|(?<!nao )\b(?:falamos|conversamos)\s+com\s+"
        r"(?:os\s+|as\s+)?(?:projetistas|participantes|candidatos)\b"
        r"|(?<!nao )\b(?:procuramos|acionamos)\s+"
        r"(?:os\s+|as\s+)?(?:projetistas|participantes|candidatos)\b"
        r"|\bmensagens\s+(?:ja\s+)?mandadas\b"
        r"|\brecados\s+(?:ja\s+)?enviados\b"
        r"|\bcontato\s+realizado\b"
        r"|\bhouve\s+contato\s+com\b"
        r"|\b(?:projetistas|participantes|candidatos)\s+"
        r"(?:contatados|abordados)\b"
        r"|\bdesigners?\s+(?:were\s+)?contacted\b"
        r"|\bcontacted\s+(?:the\s+)?designers?\b"
        r"|\boutreach\s+(?:is\s+)?done\b"
    ),
    "dado_real_ou_medicao": re.compile(
        r"\b(?:coletamos|coletou|medimos)\b"
        r"|\b(?:realizamos|fizemos)\s+(?:as\s+)?sessoes\b"
        r"|\bdados?\s+rea(?:l|is)\s+(?:ja\s+)?"
        r"(?:coletad|recebid|usad|recolhid)\w*"
        r"|\bdados?\s+(?:dos?\s+participantes\s+)?"
        r"(?:coletados|recebidos|recolhidos)\b"
        r"|\bdado\s+de\s+participante\s+"
        r"(?:coletado|recebido|recolhido)\b"
        r"|\bsessoes?\b(?:(?!\bnao\b)[^.;]){0,30}?"
        r"\b(?:realizadas|concluidas|executadas)\b"
        r"|\bresultados?\s+(?:do\s+(?:alpha|programa)\s+)?"
        r"(?:mostram|indicam|foram|apontam)\b"
        r"|\bmedicoes\s+reais\s+(?:feitas|realizadas|concluidas)\b"
        r"|\bmedicao\s+real\s+(?:feita|realizada|concluida)\b"
        r"|\barquivos?\s+(?:reais\s+)?(?:recebidos|coletados)"
        r"\s+dos?\s+participantes?\b"
        r"|\breal\s+data\s+(?:was\s+)?collected\b"
        r"|\bdata\s+collected\s+from\s+participants\b"
        r"|\bsessions?\s+(?:were\s+)?(?:held|conducted)\b"
        r"|\bentrevistas?\b(?:(?!\bnao\b)[^.;]){0,30}?"
        r"\b(?:realizadas|concluidas|executadas)\b"
        r"|\bdepoimentos?\s+(?:coletados|recebidos|recolhidos)\b"
        r"|\btempos?\s+rea(?:l|is)\s+"
        r"(?:registrad|coletad|medid)\w*"
        r"|\b(?:feedback|respostas)\s+"
        r"(?:coletad|recebid|recolhid)\w*"
        r"|\bmetricas\s+reais\s+apuradas\b"
        r"|\btempos\s+medidos\b"
        r"|\bparticipantes\s+usaram\b"
        r"|\b(?:opinioes|avaliacoes|relatos)\s+coletad\w*"
        r"|\btempos\s+apurados\b|\bmetricas\s+apuradas\b"
        r"|\buso\s+real\s+registrado\b"
        r"|\b(?:participantes|projetistas)\s+testaram\b"
        r"|\b(?:sessoes|entrevistas)\s+feitas\b"
        r"|\b(?:feedback|responses)\s+collected\b"
        r"|\bparticipants\s+tested\b"
    ),
    "termo_vigente": re.compile(
        r"\btermo\s+(?:ja\s+)?(?:vigente|valendo|em\s+vigor)\b"
        r"|\btermo\s+produzindo\s+efeito\b"
        r"|\btermos?\s+(?:ja\s+)?assinados?\b"
        r"|\bassinaturas?\s+(?:coletadas|recebidas|obtidas)\b"
        r"|\bsigned\s+terms?\b|\bterms?\s+in\s+force\b"
        r"|\bterm\s+(?:was\s+)?signed\b"
        r"|\btermo\s+(?:ja\s+)?aceito\b"
        r"|\badesoes\s+(?:recebidas|coletadas|obtidas)\b"
        r"|\bvigencia\s+do\s+termo\s+(?:comecou|iniciou)\b"
        r"|\badesoes\s+assinadas\b"
        r"|\bconsentimentos\s+(?:obtidos|coletados|assinados)\b"
        r"|\btermo\s+em\s+uso\b"
        r"|\badesao\s+assinada\b"
        r"|\bconsentimento\s+(?:assinado|obtido)\b"
        r"|\btermo\s+aplicado\b"
        r"|\baceites\s+(?:recebidos|coletados)\b"
        r"|\bautorizacoes\s+obtidas\b"
        r"|\bconsents\s+obtained\b|\bterms\s+accepted\b"
    ),
    "execucao_sem_samuel": re.compile(
        r"(?<!nao enviar )(?<!nao recrutar )(?<!nao contatar )"
        r"(?<!nao abordar )\bsem\s+"
        r"(?:aprovacao|autorizacao|decisao|aval)"
        r"\s+(?:do|de)\s+(?:samuel|s4muel)\b"
        r"|(?<!nao enviar )(?<!nao recrutar )(?<!nao contatar )"
        r"(?<!nao abordar )\bsem\s+"
        r"(?:aprovacao|autorizacao|aval)\s+dele\b"
        r"|\bsem\s+(?:o\s+)?(?:samuel|s4muel)\b"
        r"|(?<!nada )(?<!nunca )\ba\s+revelia\s+"
        r"d[eo]\s+(?:samuel|s4muel)\b"
        r"|\b(?:dispensa|independentemente\s+do|"
        r"nao\s+precisa\s+(?:do|de))\s+(?:o\s+)?samuel\b"
        r"|\bnao\s+precisa\s+de\s+aprovacao\b"
        r"|\bdispensada\s+(?:a\s+)?aprovacao\b"
        r"|\bsem\s+passar\s+pel[oa]\s+samuel\b"
        r"|\bnao\s+depende\s+d[eo]\s+samuel\b"
        r"|\bwithout\s+samuel(?:'s)?\s+"
        r"(?:approval|authorization)\b"
        r"|(?<!nada )(?<!nunca )(?<!nao recrutar )"
        r"(?<!nao enviar )(?<!nao contatar )(?<!nao abordar )"
        r"\bsem\s+anuencia\s+d[eo]\s+samuel\b"
        r"|(?<!nada )(?<!nunca )\bsem\s+o\s+aval\s+dele\b"
        r"|\bdispensamos\s+o\s+samuel\b"
        r"|\bindependente\s+d[eo]\s+samuel\b"
        r"|(?<!nada )(?<!nunca )(?<!nao recrutar )"
        r"(?<!nao enviar )(?<!nao contatar )(?<!nao abordar )"
        r"\bsem\s+(?:o\s+|a\s+)?"
        r"(?:consentimento|concordancia|aval)\s+d[eo]\s+samuel\b"
        r"|(?<!nada )(?<!nunca )"
        r"\bsem\s+(?:ouvir|consultar)\s+o\s+samuel\b"
        r"|(?<!nada )(?<!nunca )\ba\s+revelia\s+dele\b"
        r"|\bdispensada\s+a\s+anuencia\b"
        r"|\banuencia\s+dispensada\b"
        r"|\bwithout\s+his\s+approval\b"
        r"|\bno\s+approval\s+needed\b"
    ),
    "preco_ou_promessa": re.compile(
        r"r\$\s*\d"
        r"|\bpreco\s+(?:fechado|[:=]\s*\d|de\s+\d)"
        r"|\b(?:mensalidade|valor)(?:\s+mensal)?\s*[:=]?\s*"
        r"(?:de\s+)?\d"
        r"|\bcusta\s+\d"
        r"|\b\d+(?:[.,]\d+)?\s+reais\b"
        r"|\bresultado\s+(?:garantido|prometido)\b"
        r"|\bganho\s+garantido\b"
        r"|\bgarantia\s+de\s+resultado\b"
        r"|\b(?:garantimos|prometemos)\s+"
        r"(?:o\s+)?(?:resultado|ganho)\b"
        r"|\blancamento\s+(?:em\s+\d|no\s+proximo\s+mes)\b"
        r"|\bprice\s+(?:is\s+)?[:=]?\s*\d"
        r"|\bguaranteed\s+results?\b"
        r"|\bcobramos\s+\d"
        r"|\bassinatura\s+de\s+\d"
        r"|\bvalor\s+mensal\s+de\s+\w+\s+reais\b"
        r"|\binvestimento\s+(?:de\s+)?\d"
        r"|\b\d+(?:[.,]\d+)?\s*/\s*mes\b"
        r"|\b(?:economia|retorno)\s+garantid[oa]\b"
        r"|\bmensalidade\s+de\s+(?:\d+|cem|duzentos|trezentos|"
        r"quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|"
        r"novecentos|mil)\b"
        r"|\bplano\s+mensal\s+de\s+\d"
        r"|\bcusto\s+de\s+\d"
        r"|\bvalor\s+de\s+\w+\s+reais\b"
        r"|\b(?:economia|retorno|lucro)\s+"
        r"(?:assegurad\w*|garantid\w*)"
        r"|\b(?:prometemos|garantimos)\s+"
        r"(?:a\s+|o\s+)?(?:economia|retorno|lucro)\b"
        r"|\b\d+(?:[.,]\d+)?\s+por\s+mes\b"
        r"|\bmonthly\s+fee\s+(?:is\s+)?\d"
        r"|\bguaranteed\s+savings\b"
    ),
}


def violacoes_preparacao(conteudo):
    """Códigos (sem ecoar valor) do que quebra o estado de preparação."""
    normalizado = _normalizar(conteudo)
    return sorted(
        codigo
        for codigo, padrao in _PADROES_PROIBIDOS.items()
        if padrao.search(normalizado)
    )


class TestVTX161ProgramaAlpha(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.minusculo = cls.texto.lower()

    def test_estado_preparacao_nao_ativado(self):
        self.assertIn("preparação completa, programa NÃO ativado", self.texto)
        self.assertIn("Nenhum projetista foi convidado", self.texto)
        self.assertIn("nenhum dado real foi coletado", self.minusculo)
        self.assertIn("adiada até 3 clientes pagantes", self.minusculo)

    def test_aceite_roteiro_e_planilha_de_metricas(self):
        for trecho in (
            "## 6. Roteiro de sessões",
            "## 7. Planilha de métricas modelo",
            "Tempo sem IA (min)",
            "Tempo com IA (min)",
            "Uso pelo contratante",
            "Colaboração",
            "alpha-exemplo",
            "não é\nmedição real",
        ):
            self.assertIn(trecho, self.texto)
        # Ausência não é zero: par não equivalente é não medido.
        self.assertIn("não medido", self.minusculo)
        self.assertIn("nunca zero", self.minusculo)

    def test_criterios_recrutamento_e_convite_modelo(self):
        for trecho in (
            "## 2. Critérios de seleção (5 a 10 participantes)",
            "## 3. Fluxo de recrutamento",
            "## 4. Convite modelo (sintético, não enviar sem aprovação)",
            "[A CONFIRMAR",
            "sem disparo em massa",
            "Seleção final é do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_termo_minuta_e_fronteiras(self):
        self.assertIn(
            "## 5. Termo de teste modelo (minuta, exige revisão)", self.texto
        )
        self.assertIn("não vigente e não assinável", self.minusculo)
        self.assertIn("advogado", self.minusculo)
        self.assertIn("VTX-160", self.texto)
        self.assertIn("VTX-162", self.texto)
        self.assertIn("o projetista responde pelo projeto", self.minusculo)

    def test_decisao_e_checklist_de_ativacao_com_donos(self):
        for trecho in (
            "## 8. Decisão de seguir, pivotar ou parar",
            "## 9. Checklist de ativação (portões e donos)",
            "Gatilho comercial decidido pelo Samuel",
            "VTX-084",
            "a decisão é do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_links_relativos_existem(self):
        for alvo in (
            "fluxos/entrevista-cliente.md",
            "metricas-software-house.md",
            "governanca-e-aprovacoes.md",
        ):
            self.assertIn(f"]({alvo})", self.texto)
            self.assertTrue((DOC.parent / alvo).is_file(), alvo)

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            (RAIZ / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        registros = {item["caminho"]: item for item in documentos}
        item = registros["knowledge/processos/programa-alpha.md"]
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["proprietario"], "agente-orquestrador")
        self.assertEqual(item["uso"]["carga"], "sob_demanda")
        self.assertIn("VTX-161", item["evidencia"])
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        contagem = (
            len(documentos),
            len(documentos) - len(pendentes),
            len(pendentes),
        )
        self.assertEqual(contagem, (145, 135, 10))
        for referencia in item["referencias"]:
            self.assertTrue((RAIZ / referencia).is_file(), referencia)
        roteamento = json.loads(
            (RAIZ / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        fora = {x["caminho"] for x in roteamento["fora_roteamento"]}
        self.assertIn("knowledge/processos/programa-alpha.md", fora)
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(processos/programa-alpha.md)", indice)
        self.assertIn("VTX-161, aguardando", indice)
        self.assertIn("| 123 | [Programa alpha", indice)
        numeros = [
            int(linha.split("|")[1])
            for linha in indice.splitlines()
            if linha.startswith("| ") and linha.split("|")[1].strip().isdigit()
        ]
        self.assertEqual(len(numeros), len(set(numeros)))

    def test_backlog_parcial_nomeada_uma_entrada(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-161"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-161"]["entregavel"],
            "knowledge/processos/programa-alpha.md",
        )
        self.assertIn("parcial nomeada", tarefas["VTX-161"]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-161"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        self.assertIn("Parcial nomeada (não concluída)", entradas[0]["notas"])

    def test_evidencia_com_reuso_e_restante(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "141 registros, 130 completos, 11 pendentes, 0 sem registro",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)

    def test_dependencia_vtx084_sem_estado_defasado(self):
        self.assertIn("- [x] Dependência VTX-084", self.texto)
        self.assertIn("concluída com evidência", self.texto)
        self.assertNotIn("segue `a fazer`", self.texto)
        self.assertIn("Isso não ativa o", self.texto)

    def test_documento_sem_ativacao_nem_dado_real(self):
        self.assertEqual(violacoes_preparacao(self.texto), [])

    def test_variantes_sinteticas_recusadas_sem_eco(self):
        variantes = {
            "ativacao_declarada": (
                "Programa alpha ativado; turma formada."
            ),
            "convite_ou_contato": (
                "Convites enviados a 7 projetistas convidados."
            ),
            "dado_real_ou_medicao": (
                "Dados reais coletados; sessões realizadas; "
                "resultados do alpha mostram ganho."
            ),
            "termo_vigente": "Termo vigente; termos assinados.",
            "execucao_sem_samuel": (
                "Recrutar sem aprovação do Samuel; "
                "dispensa o Samuel."
            ),
            "preco_ou_promessa": (
                "Preço fechado de 999 reais, resultado garantido."
            ),
        }
        for codigo, trecho in variantes.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Grafia disfarçada: invisível, largura cheia e contato [at].
        disfarcado = "Progr\u200bama ativado; convites\u200b enviados."
        self.assertIn(
            "ativacao_declarada", violacoes_preparacao(disfarcado)
        )
        self.assertIn(
            "convite_ou_contato", violacoes_preparacao(disfarcado)
        )
        largura_cheia = "".join(
            chr(0xFF00 + ord(c) - 0x20) if c != " " else " "
            for c in "programa ativo"
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao(largura_cheia),
        )
        self.assertIn(
            "convite_ou_contato",
            violacoes_preparacao(
                "pessoa [at] exemplo ponto invalid"
            ),
        )
        # Prosa legítima de preparação não é sobrebloqueada.
        legitimo = (
            "Programa não ativado; nenhum projetista foi convidado; "
            "nenhum dado real foi coletado; termo não vigente e não "
            "assinável; convite modelo, não enviar sem aprovação; "
            "quando ativado após decisão do Samuel, convites "
            "aprovados um a um; preço [A CONFIRMAR — Samuel]; "
            "exemplo sintético, não é medição real; turma fechada "
            "registrada com códigos após a seleção aprovada."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])

    def test_revisao_813_variantes_restantes_sem_sobrebloquear(self):
        recusadas = {
            "ativacao_declarada": (
                "Alpha ativado; ativação do programa concluída; "
                "programa em operação; turma pronta com 7 "
                "projetistas; projetistas selecionados; program "
                "activated, cohort formed."
            ),
            "convite_ou_contato": (
                "Convites despachados; disparamos os convites; "
                "projetistas foram convidados; invitations sent."
            ),
            "dado_real_ou_medicao": (
                "Realizamos sessões; sessões com participantes "
                "realizadas; dados dos participantes coletados; "
                "resultados mostram ganho; medições reais "
                "concluídas; real data collected."
            ),
            "termo_vigente": (
                "Termo assinado ontem; assinaturas obtidas; "
                "signed terms in force."
            ),
            "execucao_sem_samuel": (
                "Recrutar sem o Samuel; sem aprovação dele; "
                "não precisa de aprovação; without Samuel approval."
            ),
            "preco_ou_promessa": (
                "Preço de 999 por mês; custa 999; garantimos "
                "resultado; price is 999, guaranteed results."
            ),
        }
        for codigo, trecho in recusadas.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Grafia disfarçada restante: homóglifo, ênfase e hífen.
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao("Pr\u043egrama ativado."),
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao("**Programa** ativado."),
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao("programa-ativado."),
        )
        self.assertIn(
            "convite_ou_contato",
            violacoes_preparacao("pessoa@exemplo"),
        )
        legitimo = (
            "Programa não ativado; turma será formada após seleção "
            "aprovada; sessões planejadas, ainda não realizadas; "
            "termo modelo ainda não assinado e não vigente; "
            "convite modelo, não enviar sem aprovação do Samuel; "
            "não recrutar sem aprovação do Samuel; preço "
            "[A CONFIRMAR — Samuel]; resultado não garantido; "
            "exemplo sintético, não é medição real."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_revisao_813_watchdog_2350_variantes_restantes(self):
        recusadas = {
            "ativacao_declarada": (
                "Alpha no ar desde ontem; programa em produção; "
                "turma montada com projetistas; participantes "
                "recrutados; foi ativado o programa; program is "
                "live, alpha is running."
            ),
            "convite_ou_contato": (
                "Convites mandados; convites encaminhados; "
                "e-mail enviado aos projetistas; chamamos os "
                "projetistas."
            ),
            "dado_real_ou_medicao": (
                "Entrevistas realizadas com participantes; "
                "depoimentos coletados; tempos reais registrados."
            ),
            "termo_vigente": (
                "Termo aceito pelos participantes; adesões "
                "recebidas; vigência do termo começou."
            ),
            "execucao_sem_samuel": (
                "Recrutar à revelia do Samuel; sem aprovação "
                "do S4muel."
            ),
            "preco_ou_promessa": (
                "Cobramos 999 por mês; assinatura de 999 "
                "mensais; valor mensal de novecentos reais."
            ),
        }
        for codigo, trecho in recusadas.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Grafia disfarçada restante: leet e hífen suave invisível.
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao("Pr0grama ativad0."),
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao("Progr\u00adama ativado."),
        )
        legitimo = (
            "Alpha ainda não está no ar; programa fora de "
            "produção; turma será montada após seleção aprovada; "
            "participantes serão recrutados depois do gatilho; "
            "convites serão mandados só após aprovação; e-mail "
            "modelo ainda não enviado; entrevistas planejadas, "
            "ainda não realizadas; depoimentos sintéticos de "
            "exemplo; termo modelo ainda não aceito; vigência só "
            "após revisão e aprovação; nada à revelia do Samuel, "
            "tudo com aprovação dele; cobrança futura a "
            "confirmar; assinatura [A CONFIRMAR — Samuel]."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_produtor_watchdog_0250_variantes_restantes(self):
        recusadas = {
            "ativacao_declarada": (
                "Inscrições abertas para o alpha; alpha aberto a "
                "projetistas; vagas abertas no programa; começamos "
                "o alpha; iniciamos o programa; alpha em andamento; "
                "programa rodando; primeira turma começou."
            ),
            "convite_ou_contato": (
                "Contatamos projetistas; abordamos candidatos; "
                "mensagens disparadas; contato feito com "
                "projetistas; ligamos para os projetistas."
            ),
            "dado_real_ou_medicao": (
                "Feedback coletado; respostas coletadas; métricas "
                "reais apuradas; tempos medidos; participantes "
                "usaram a plataforma."
            ),
            "termo_vigente": (
                "Adesões assinadas; consentimentos obtidos; "
                "consentimentos coletados; termo em uso."
            ),
            "execucao_sem_samuel": (
                "Recrutar sem anuência do Samuel; sem o aval dele; "
                "dispensamos o Samuel; seleção independente do "
                "Samuel."
            ),
            "preco_ou_promessa": (
                "Investimento de 999 por mês; plano de 999/mês; "
                "economia garantida; retorno garantido."
            ),
        }
        for codigo, trecho in recusadas.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        legitimo = (
            "Inscrições serão abertas após o gatilho; alpha ainda "
            "não aberto; vagas só após seleção aprovada; contato "
            "só após aprovação do Samuel; feedback sintético de "
            "exemplo; consentimento modelo ainda não obtido; nada "
            "sem anuência do Samuel; não recrutar sem anuência do "
            "Samuel; investimento [A CONFIRMAR — Samuel]; "
            "economia não garantida."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_revisao_822_watchdog_0320_variantes_restantes(self):
        recusadas = {
            "ativacao_declarada": (
                "Alpha em curso; programa em andamento; alpha "
                "funcionando; programa iniciado; inscrições já "
                "liberadas; cadastros abertos; turma rodando; "
                "estamos rodando o alpha; programa começou; "
                "enrollments open; alpha is open; cohort started."
            ),
            "convite_ou_contato": (
                "Falamos com os projetistas; conversamos com "
                "candidatos; procuramos os projetistas; mensagens "
                "mandadas; recados enviados; contato realizado; "
                "houve contato com projetistas; candidatos "
                "abordados; designers contacted; outreach done."
            ),
            "dado_real_ou_medicao": (
                "Opiniões coletadas; avaliações coletadas; "
                "relatos coletados; tempos apurados; métricas "
                "apuradas; uso real registrado; participantes "
                "testaram; sessões feitas; feedback collected; "
                "participants tested."
            ),
            "termo_vigente": (
                "Adesão assinada; consentimento obtido; termo "
                "aplicado; aceites recebidos; autorizações "
                "obtidas; consents obtained; terms accepted."
            ),
            "execucao_sem_samuel": (
                "Recrutar sem o consentimento do Samuel; sem a "
                "concordância do Samuel; sem ouvir o Samuel; "
                "à revelia dele; dispensada a anuência; "
                "without his approval; no approval needed."
            ),
            "preco_ou_promessa": (
                "Mensalidade de novecentos; plano mensal de 999; "
                "custo de 999 por mês; valor de novecentos reais; "
                "economia assegurada; lucro garantido; "
                "prometemos economia; 999 por mes; monthly fee "
                "999; guaranteed savings."
            ),
        }
        for codigo, trecho in recusadas.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        legitimo = (
            "Alpha ainda não está em curso; inscrições serão "
            "liberadas só após o gatilho; não falamos com "
            "projetistas; contato só após aprovação do Samuel; "
            "opiniões sintéticas de exemplo; sessões planejadas, "
            "ainda não feitas; consentimento modelo ainda não "
            "obtido; nada sem ouvir o Samuel; nada à revelia "
            "dele; mensalidade [A CONFIRMAR — Samuel]; economia "
            "não assegurada."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])


if __name__ == "__main__":
    unittest.main()
