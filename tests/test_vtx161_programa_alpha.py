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


def _normalizar(conteudo):
    """Minúsculas sem acento/invisível, só para detectar (nunca ecoar)."""
    decomposto = unicodedata.normalize("NFKD", conteudo)
    sem_marca = "".join(
        c for c in decomposto if not unicodedata.combining(c)
    )
    sem_invisivel = re.sub(
        r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]", "", sem_marca
    )
    return sem_invisivel.lower()


# Enquanto a VTX-161 estiver aguardando, o documento não pode declarar
# ativação, convite/contato, dado real ou medição, termo vigente,
# execução sem o Samuel nem preço/promessa — nem em grafia disfarçada.
# A ativação legítima muda status, mestre/diário e este contrato no
# mesmo pacote, com evidência da decisão do Samuel.
_PADROES_PROIBIDOS = {
    "ativacao_declarada": re.compile(
        r"\bprograma\s+(?:ja\s+)?(?:esta\s+|foi\s+|ficou\s+)?ativ\w*"
        r"|\b(?:ativamos|ativou|ativaram)\b"
        r"|\bativacao\s+(?:concluida|feita|realizada|efetivada|aprovada)\b"
        r"|\bturma\s+(?:ja\s+)?(?:formada|selecionada)\b"
        r"|\bturma\s+fechada\s+com\s+\d"
        r"|\b(?:entrou|entra)\s+em\s+operacao\b"
        r"|\bem\s+operacao\s+desde\b"
    ),
    "convite_ou_contato": re.compile(
        r"\bconvites?\s+(?:ja\s+)?enviad\w*"
        r"|\b(?:enviamos|enviei|enviou)\s+(?:o\s+|os\s+|um\s+)?convites?\b"
        r"|\b(?:convidamos|convidei)\b"
        r"|\b\d+\s+(?:projetistas|participantes|candidatos)\s+convid\w*"
        r"|\bparticipantes?\s+(?:ja\s+)?(?:selecionados|confirmados)\b"
        r"|[\w.+-]+\s*@\s*[\w-]+\s*\.\s*[\w.-]+"
        r"|\b[\w.+-]+\s*(?:\[at\]|\(at\)|arroba)\s*[\w-]+"
        r"\s*(?:\.|ponto|\[dot\]|\(dot\))\s*[\w-]+"
        r"|\(\d{2}\)\s*9?\d{4}[- ]\d{4}"
        r"|\b(?:\+55\s*)?\d{2}\s+9\d{4}[- ]\d{4}\b"
        r"|\b\d{3}[. ]\d{3}[. ]\d{3}[- ]\d{2}\b"
        r"|\b\d{11}\b|https?://|\bwww\.[\w-]+\."
        r"|\b[\w-]+\.(?:com\.br|com|net|org|invalid|io|dev|app|"
        r"site|online|tech|ai)(?:/|\b)"
    ),
    "dado_real_ou_medicao": re.compile(
        r"\b(?:coletamos|coletou|medimos)\b"
        r"|\bdados?\s+rea(?:l|is)\s+(?:ja\s+)?"
        r"(?:coletad|recebid|usad)\w*"
        r"|\bsessoes?\s+(?:ja\s+)?(?:realizadas|concluidas|executadas)\b"
        r"|\bresultados?\s+do\s+(?:alpha|programa)\s+"
        r"(?:mostram|indicam|foram|apontam)\b"
        r"|\bmedicao\s+real\s+(?:feita|realizada|concluida)\b"
        r"|\barquivos?\s+(?:reais\s+)?(?:recebidos|coletados)"
        r"\s+dos?\s+participantes?\b"
    ),
    "termo_vigente": re.compile(
        r"\btermo\s+(?:ja\s+)?(?:vigente|valendo|em\s+vigor)\b"
        r"|\btermos\s+assinados\b"
        r"|\btermo\s+assinado\s+por\s+\d"
        r"|\bassinaturas?\s+(?:coletadas|recebidas)\b"
    ),
    "execucao_sem_samuel": re.compile(
        r"\bsem\s+(?:aprovacao|autorizacao|decisao|aval)"
        r"\s+(?:do|de)\s+samuel\b"
        r"|\b(?:dispensa|independentemente\s+do|"
        r"nao\s+precisa\s+(?:do|de))\s+(?:o\s+)?samuel\b"
        r"|\bsem\s+passar\s+pel[oa]\s+samuel\b"
        r"|\bnao\s+depende\s+d[eo]\s+samuel\b"
    ),
    "preco_ou_promessa": re.compile(
        r"r\$\s*\d"
        r"|\bpreco\s+(?:fechado|[:=]\s*\d)"
        r"|\b(?:mensalidade|valor)(?:\s+mensal)?\s*[:=]?\s*"
        r"(?:de\s+)?\d"
        r"|\b\d+(?:[.,]\d+)?\s+reais\b"
        r"|\bresultado\s+garantido\b"
        r"|\bgarantia\s+de\s+resultado\b"
        r"|\blancamento\s+em\s+\d"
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


if __name__ == "__main__":
    unittest.main()
