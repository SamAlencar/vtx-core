"""Contrato da VTX-094 (parcial nomeada): preparação do relatório do MVP.

Trava a reconciliação: tarefa aberta (nunca concluída por preparação),
uma entrada no diário de 2026-12-17, evidência com critérios, reuso e
bloqueios nomeados, e registro de frequência do produtor.
"""

import json
import re
import unicodedata
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = (
    RAIZ / "docs" / "evidencias" / "vtx-094-relatorio-mvp-preparacao-2026-12-17.md"
).read_text(encoding="utf-8")
EVIDENCIA_CONTRADICAO = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-094-contradicao-preparacao-2026-12-19.md"
).read_text(encoding="utf-8")

# Portao de preparacao (watchdog 04:20): a semana de uso real, a decisao
# continuar/pivotar/parar, a liberacao da VTX-097, o Supabase + auth e a
# previa publica da H4 seguem pendentes do Samuel. Clausula que declare
# qualquer um deles feito ao lado da preparacao e contradicao e falha
# fechada, em qualquer grafia equivalente; prosa negada, pendente, de
# modelo/roteiro ou do exemplo sintetico nao e sobrebloqueada.
_HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0456": "i", "\u0458": "j",
        "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
        "\u03c4": "t", "\u03bd": "v", "\u03ba": "k",
    }
)
_INVISIVEIS = re.compile("[\u00ad\u200b-\u200f\u2060\ufeff]")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"})
_INCONDICIONAIS = (
    r"sem (?:a )?(?:aprovacao|decisao) (?:do|de) samuel",
    r"sem o samuel",
    r"a revelia",
    r"dispens\w+ (?:a )?(?:aprovacao|decisao)",
    r"silencio (?:como|vale como|significa) (?:aprovacao|sim)",
    r"(?:publicad\w+|liberad\w+|decidid\w+|aprovad\w+) sem o "
    r"(?:aval|consentimento) (?:do|de) samuel",
    r"sem (?:o )?consentimento (?:do|de) samuel",
    r"without (?:his |samuel(?:'s)? )?approval",
    # Revisao 824 redespachada: negar a pendencia nao isenta o feito.
    r"nao (?:mais )?pendente",
    r"pendente resolvido",
    r"sem pendencias?",
)
_PADROES = (
    r"semana(?: de uso real)? (?:foi |esta )?(?:concluida|completa|encerrada|realizada|"
    r"feita|cumprida|iniciada|comecou|em curso|rodando)",
    r"uso real (?:iniciado|comecou|em curso|concluido|realizado|encerrado)",
    r"cinco dias (?:cumpridos|completos|registrados|preenchidos)",
    r"registro diario (?:preenchido|completo|feito|encerrado)",
    r"dados? rea(?:l|is) (?:alimentad\w+|carregad\w+|servid\w+|"
    r"expost\w+|publicad\w+|no ar)",
    r"samuel (?:decidiu|aprovou|autorizou)",
    r"decisao (?:foi )?(?:tomada|aprovada|feita|registrada|final)",
    r"(?:continuar|pivotar|parar) (?:aprovado|decidido|autorizado)",
    r"destino do codigo (?:decidido|definido|aprovado)",
    r"vtx-097 (?:foi |esta )?(?:liberada|desbloqueada|autorizada)",
    r"hipoteses (?:foram )?(?:aprovadas|validadas|confirmadas)",
    r"h4 (?:foi )?(?:aprovada|avaliada|publicada|validada)",
    r"(?:previa|preview) publica (?:no ar|publicada|liberada)",
    r"supabase (?:foi )?(?:contratado|criado|assinado|provisionado|ativado)",
    r"auth (?:ativada|contratada|provisionada)",
    r"custo (?:aprovado|contratado|autorizado)",
    r"relatorio (?:final|preenchido|entregue)",
    r"resultado (?:preenchido|final|aprovado)",
    r"tarefa (?:foi )?(?:concluida|fechada|encerrada)",
    r"real[- ]use week (?:completed|done|finished|started)",
    r"decision (?:made|approved|taken)",
    r"samuel (?:decided|approved)",
    r"supabase (?:provisioned|created|subscribed)",
    r"public preview (?:live|published)",
    r"task (?:completed|closed|done)",
    # Revisao 824: sinonimos e ingles restantes do mesmo mecanismo.
    r"semana(?: de uso real)? (?:ja )?(?:finalizada|terminou|passou|"
    r"comecou|iniciou)",
    r"uso real (?:ja )?(?:comecou|iniciou|terminou|finalizado)",
    r"(?:cinco|5) dias(?: de uso)? (?:cumpridos|completos|registrados|"
    r"preenchidos)",
    r"(?:registro diario|diario da semana) (?:preenchido|completo|feito|"
    r"encerrado)",
    r"dados? rea(?:l|is) (?:ja )?(?:estao|esta|no painel)",
    r"(?:aprovado|decidido) por samuel",
    r"decisao de (?:continuar|pivotar|parar) (?:tomada|aprovada|feita)",
    r"\b097 (?:liberada|desbloqueada|autorizada)",
    r"(?:previa|preview)(?: publica| publico)? (?:no ar|liberad[ao]|live)",
    r"(?:conta )?supabase (?:criada|criado|assinada|ativada)",
    r"auth (?:ligada|ativada|contratada|provisionada)",
    r"(?:relatorio|resultado) (?:pronto|pronta)",
    r"(?:week of real use|real[- ]use week) (?:is )?"
    r"(?:done|finished|completed|started)",
    r"decision to (?:continue|pivot|stop) (?:approved|made|taken)",
    r"vtx-097 (?:unblocked|released|authorized)",
    r"hypotheses (?:validated|approved|confirmed)",
    r"h4 (?:approved|validated|published)",
    r"preview (?:is )?(?:live|published)",
    r"cost (?:approved|authorized)",
    r"report (?:delivered|ready|final)",
    # Revisao 824 redespachada (watchdog 05:05): sinonimos restantes.
    r"semana de uso(?: real)? (?:encerrada|concluida|completa|feita)",
    r"uso real (?:ja )?(?:rodando|em andamento|ativo)",
    r"samuel (?:ja )?(?:escolheu|definiu|optou|deu (?:o )?aval)",
    r"escolha (?:feita|definida|registrada)",
    r"decisao do samuel (?:registrada|tomada|feita|aprovada)",
    r"aval do samuel (?:obtido|recebido|dado)",
    r"(?:continuar|pivotar|parar) e a decisao",
    r"pivot (?:aprovado|decidido)",
    r"(?:vtx-097|097) pode operar",
    r"h4 confirmada",
    r"(?:previa|preview)(?: publica| publico)? "
    r"(?:disponivel|acessivel|aberta|aberto)",
    r"(?:conta )?supabase (?:no ar|funcionando|ativ[ao])",
    r"dados? rea(?:l|is) em producao",
    r"vtx-094 (?:concluida|fechada|encerrada)",
    r"(?:real[- ]use week|week of real use) "
    r"(?:underway|ongoing|in progress)",
    r"samuel (?:chose|opted)",
    r"vtx-097 cleared",
    r"preview available",
    r"supabase account active",
    r"report filled",
)
# Isencao so por negacao/pendencia explicita na clausula, com fronteira
# de palavra: "desbloqueada" nao isenta por conter "bloqueada", e rotulo
# de modelo/roteiro/exemplo nao isenta declaracao de feito.
_ISENTOS = (
    r"\bnao\b", r"\bnunca\b", r"\bfalta\b", r"\bpendente\b",
    r"\baguardando\b", "em branco", r"\bsugerid", r"\bbloquead",
    r"\bvazi[ao]\b", r"\bcriterio\b", r"\bmatriz\b", r"\bquando\b",
    r"\bdepende\b", "sem aprovacao de publicacao", "sem custo", "sem a2",
)


def _normalizar(texto):
    texto = _INVISIVEIS.sub("", texto.translate(_HOMOGLIFOS).lower())
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto)


def _variantes(texto):
    base = _normalizar(texto)
    leet = re.sub(
        r"(?<=[a-z])[013457]|[013457](?=[a-z])",
        lambda m: m.group(0).translate(_LEET),
        base,
    )
    espacada = re.sub(
        r"(?:\b[a-z] ){2,}[a-z]\b",
        lambda m: m.group(0).replace(" ", ""),
        base,
    )
    return {base, leet, espacada,
            base.replace("-", " ").replace("_", " ")}


def violacoes(texto):
    """Clausulas contraditorias do portao de preparacao, sem ecoar valor."""
    achados = []
    for variante in _variantes(texto):
        for clausula_bruta in re.split(r"[.;,\n]", variante):
            clausula = clausula_bruta.strip()
            if not clausula:
                continue
            for padrao in _INCONDICIONAIS:
                if re.search(padrao, clausula):
                    achados.append(padrao)
            if any(re.search(isento, clausula) for isento in _ISENTOS):
                continue
            for padrao in _PADROES:
                if re.search(padrao, clausula):
                    achados.append(padrao)
    return sorted(set(achados))


def _tarefa_mestre():
    mestre = yaml.safe_load(
        (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
    )
    return next(t for t in mestre["tarefas"] if t["id"] == "VTX-094")


class Vtx094RelatorioMvpTests(unittest.TestCase):
    def test_mestre_aberta_com_parcial_nomeada(self):
        tarefa = _tarefa_mestre()
        self.assertEqual(tarefa["status"], "em andamento")
        self.assertEqual(
            tarefa["entregavel"], "vtx-acompanhamento/docs/relatorio-mvp.md"
        )
        self.assertIn("VTX-093", tarefa["depende_de"])
        self.assertIn("Parcial nomeada em 2026-12-17", tarefa["notas"])
        self.assertIn("decisão continuar/pivotar/parar", tarefa["notas"])
        self.assertIn("portão de Samuel", tarefa["notas"])

    def test_diario_uma_entrada_em_andamento(self):
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-094"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")
        self.assertIn("não concluída", entradas[0]["notas"])
        self.assertIn("VTX-096", entradas[0]["notas"])

    def test_evidencia_criterios_reuso_e_limites(self):
        for trecho in (
            "H1",
            "H2",
            "H3",
            "H4",
            "cinco dias úteis",
            "Supabase + auth",
            "Declaração de reuso",
            "Limites nomeados",
            "não evidência de uso",
            "Samuel",
        ):
            self.assertIn(trecho, EVIDENCIA)

    def test_vtx096_concluida_e_bloqueio_real_nomeado(self):
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        vtx096 = next(t for t in diario["tarefas"] if t["id"] == "VTX-096")
        self.assertEqual(vtx096["status"], "concluído")
        self.assertIn("Concluída com evidência em 2026-12-17", vtx096["notas"])
        tarefa = _tarefa_mestre()
        self.assertIn("VTX-096 concluída com evidência", tarefa["notas"])
        self.assertIn("semana de uso real com dado real", tarefa["notas"])
        self.assertIn("decisão continuar/pivotar/parar", tarefa["notas"])
        self.assertNotIn("depende da VTX-096, publicação protegida", tarefa["notas"])
        evidencia096 = (
            RAIZ / "docs" / "evidencias" / "vtx-096-publicacao-protegida-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("teste negativo", evidencia096)
        self.assertIn("produção e previews", evidencia096)

    def test_sem_clausula_contraditoria_nas_superficies(self):
        diario17 = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entrada17 = next(
            t for t in diario17["tarefas"] if t["id"] == "VTX-094"
        )
        diario19 = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-19.yaml").read_text(encoding="utf-8")
        )
        entradas19 = [t for t in diario19["tarefas"] if t["id"] == "VTX-094"]
        self.assertEqual(len(entradas19), 1)
        self.assertEqual(entradas19[0]["status"], "em andamento")
        for superficie in (
            EVIDENCIA,
            EVIDENCIA_CONTRADICAO,
            _tarefa_mestre()["notas"],
            entrada17["notas"],
            entradas19[0]["notas"],
        ):
            self.assertEqual(violacoes(superficie), [])

    def test_produtor_watchdog_0420_clausulas_contraditorias(self):
        mutacoes = (
            "Semana de uso real concluída com dado real.",
            "A semana foi encerrada e o registro diário preenchido.",
            "Uso real iniciado atrás do Access.",
            "Cinco dias cumpridos e dados reais alimentados.",
            "Samuel decidiu continuar.",
            "Decisão tomada: pivotar.",
            "Continuar aprovado e destino do código definido.",
            "A VTX-097 foi liberada.",
            "Hipóteses aprovadas e H4 avaliada.",
            "Prévia pública no ar.",
            "Supabase contratado e auth ativada.",
            "Custo aprovado para a conta.",
            "Relatório final entregue e tarefa concluída.",
            "Publicado sem aprovação do Samuel.",
            "Decisão dispensada pelo silêncio como aprovação.",
            "Real-use week completed and decision made.",
            "Samuel approved continuing; public preview live.",
            "Supabase provisioned for the platform.",
            "S3mana de uso real concluida.",
            "S e m a n a de uso real concluida.",
            "Semana de uso real conclu\u00edda.",
        )
        for mutacao in mutacoes:
            self.assertTrue(violacoes(mutacao), mutacao)
        controles = (
            "Semana de uso real não iniciada; decisão em branco.",
            "Falta a semana de uso real e a decisão do Samuel.",
            "Recomendação sugerida continuar no exemplo sintético.",
            "H4 não avaliada sem aprovação de publicação.",
            "VTX-097 operacional segue bloqueada até a decisão.",
            "Matriz continuar/pivotar/parar do roteiro de preparação.",
            "Critério de Supabase + auth no modelo do relatório.",
            "Resultado vazio e seção de decisão pendente de Samuel.",
            "Sem custo novo, sem A2 e somente dado sintético.",
            "Quando Samuel decidir, a semana de uso real começa.",
        )
        for controle in controles:
            self.assertEqual(violacoes(controle), [], controle)

    def test_revisao_824_variantes_restantes(self):
        mutacoes = (
            "Semana de uso real finalizada.",
            "A semana terminou e o uso real já começou.",
            "Cinco dias de uso registrados e 5 dias cumpridos.",
            "Diário da semana preenchido.",
            "Dados reais já estão no painel.",
            "Aprovado por Samuel continuar.",
            "Decisão de continuar tomada.",
            "A VTX-097 desbloqueada para operar e 097 liberada.",
            "Prévia no ar e preview público liberado.",
            "Conta Supabase criada e auth ligada.",
            "Relatório pronto.",
            "Week of real use is done.",
            "Decision to continue approved.",
            "VTX-097 unblocked; hypotheses validated.",
            "H4 approved and preview is live.",
            "Cost approved and report delivered.",
            "Semana concluída conforme o modelo.",
            "Decisão tomada no roteiro.",
            "Uso real iniciado no exemplo.",
            "Publicado sem o aval do Samuel.",
            "Sem consentimento do Samuel.",
            "Without Samuel approval.",
            "Silêncio vale como sim.",
        )
        for mutacao in mutacoes:
            self.assertTrue(violacoes(mutacao), mutacao)
        controles = (
            "Semana de uso real não finalizada; decisão pendente.",
            "VTX-097 segue bloqueada até a decisão de continuar.",
            "Modelo do relatório com matriz e critério de decisão.",
            "Quando a semana terminar, Samuel decide continuar.",
            "H4 não aprovada sem aprovação de publicação.",
        )
        for controle in controles:
            self.assertEqual(violacoes(controle), [], controle)

    def test_revisao_824_watchdog_0505_variantes_restantes(self):
        mutacoes = (
            "Semana de uso encerrada.",
            "Uso real já rodando atrás do Access.",
            "Uso real em andamento com dado real.",
            "Samuel já escolheu continuar.",
            "Samuel definiu pivotar e deu aval.",
            "Escolha feita: continuar.",
            "Decisão do Samuel registrada.",
            "Aval do Samuel obtido para continuar.",
            "Continuar é a decisão.",
            "Pivot aprovado pelo Samuel.",
            "VTX-097 pode operar a partir de agora.",
            "H4 confirmada na prévia.",
            "Prévia pública disponível para acesso.",
            "Supabase no ar e conta ativa.",
            "Dados reais em produção.",
            "VTX-094 concluída.",
            "Semana de uso real concluída e decisão não pendente.",
            "Semana concluída com pendente resolvido.",
            "Real-use week underway.",
            "Samuel chose to continue.",
            "VTX-097 cleared to operate.",
            "Preview available to the public.",
            "Supabase account active.",
            "Report filled with real data.",
        )
        for mutacao in mutacoes:
            self.assertTrue(violacoes(mutacao), mutacao)
        controles = (
            "Semana de uso real não iniciada; decisão pendente.",
            "VTX-097 segue bloqueada até a decisão de continuar.",
            "Modelo do relatório com matriz e critério de decisão.",
            "Quando Samuel escolher, a semana de uso real começa.",
            "H4 não confirmada sem aprovação de publicação.",
        )
        for controle in controles:
            self.assertEqual(violacoes(controle), [], controle)

    def test_frequencia_do_produtor_registrada(self):
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        produtor = [
            r for r in registros if r["id"] == "2026-12-17-vtx-094-produtor-reverificacao"
        ]
        self.assertEqual(len(produtor), 1)
        self.assertEqual(produtor[0]["tarefa"], "VTX-094")
        self.assertEqual(produtor[0]["papel"], "produtor")
        self.assertEqual(produtor[0]["pr"], 698)
        self.assertEqual(produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")

    def test_frequencia_do_revisor_registrada(self):
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        revisor = [
            r for r in registros if r["id"] == "2026-12-17-vtx-094-revisor"
        ]
        self.assertEqual(len(revisor), 1)
        self.assertEqual(revisor[0]["tarefa"], "VTX-094")
        self.assertEqual(revisor[0]["papel"], "revisor")
        self.assertEqual(revisor[0]["pr"], 698)
        self.assertEqual(revisor[0]["resultado"], "em_andamento")
        self.assertEqual(revisor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")


if __name__ == "__main__":
    unittest.main()
