"""VTX-261: template de estimativa e escopo técnico e proposta simulada."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates/proposta-tecnica.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-261-proposta-simulada-2026-12-15.md"

SECOES = (
    "## Fronteira deste documento",
    "## 1. Identificação",
    "## 2. Problema e objetivo",
    "## 3. Escopo",
    "## 4. Fora de escopo",
    "## 5. Premissas e dependências",
    "## 6. Abordagem e marcos",
    "## 7. Estimativa em horas",
    "## 8. Prazo",
    "## 9. Mudança de escopo",
    "## 10. Aceite por marco",
    "## 11. Checklist antes de enviar",
    "## 12. Registro de revisão",
)


# Palavra-número por extenso, para quantia monetária sem dígito.
_NUMERO_EXTENSO = (
    r"(?:um|uma|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|"
    r"treze|quatorze|catorze|quinze|dezesseis|dezessete|dezoito|dezenove|vinte|"
    r"trinta|quarenta|cinquenta|sessenta|setenta|oitenta|noventa|cem|cento|"
    r"duzentos|duzentas|trezentos|trezentas|quatrocentos|quatrocentas|"
    r"quinhentos|quinhentas|seiscentos|seiscentas|setecentos|setecentas|"
    r"oitocentos|oitocentas|novecentos|novecentas|mil|milhão|milhões|"
    r"bilhão|bilhões)"
)

# Valor monetário em qualquer formato: símbolo ou código de moeda com número
# ou quantia por extenso, número com moeda, quantia composta por extenso e
# preço/valor/investimento/custo (com qualificador) com número ou extenso.
# A palavra isolada (fronteira declarada) não é valor e não dispara.
_MOEDA_EXTENSO = (
    r"(?:real|reais|dólar|dólares|dolar|dolares|euros?|libras?|francos?|"
    r"pesos?|ienes?|iene|rúpias?|rupias?|yuans?|rublos?)"
)
_CODIGO_MOEDA = (
    r"(?:USD|EUR|BRL|GBP|CHF|JPY|CAD|AUD|CNY|ARS|MXN|PLN|SEK|NOK|DKK|"
    r"NZD|HKD|SGD|INR|RUB|KRW|TRY|ZAR|CLP|COP|PEN|UYU)"
)
PADROES_MONETARIOS = (
    r"(?i)(?:R\$|US\$|U\$|\$|€|£|¥|₹|₽|₩|\b" + _CODIGO_MOEDA + r")\s*(?:\d|"
    + _NUMERO_EXTENSO + r"\b)",
    r"(?i)\d[\d.,]*k?\s*(?:" + _MOEDA_EXTENSO + r"|" + _CODIGO_MOEDA + r")\b",
    # Símbolo depois da quantia ("1000€") também é valor monetário.
    r"\d[\d.,]*k?\s*(?:€|£|¥|₹|₽|₩|\$)(?!\d)",
    r"(?i)\b(?:" + _NUMERO_EXTENSO + r"|e|de)(?:\s+(?:" + _NUMERO_EXTENSO + r"|e|de))*"
    r"\s+" + _MOEDA_EXTENSO + r"\b",
    r"(?i)\b" + _MOEDA_EXTENSO + r"\s+\d",
    # Sinônimo comercial com qualificador livre e separador qualquer
    # (ou nenhum): "preço fechado: 5000", "custo 5000", "honorários de
    # dez mil" não escapam; a palavra isolada sem quantia não dispara.
    # Caixa, plural e grafia sem acento não escondem ("Valor: 5000",
    # "preços: 5000", "preco: 5000"); quantia em horas é estimativa,
    # não valor monetário, e não dispara.
    r"(?i)\b(?:preços?|precos?|valor(?:es)?|investimentos?|custos?|"
    r"honorários?|honorarios?|mensalidades?|parcelas?|orçamentos?|"
    r"orcamentos?|cobranças?|cobrancas?|pagamentos?|tarifas?|faturas?|"
    r"remuneração|remunerações|remuneracao|remuneracoes|a\s+pagar|"
    r"taxas?|descontos?|entradas?|sinais|sinal|subtotal|total|"
    r"montantes?|quantias?|somas?|salários?|salarios?|"
    r"pró-labore|pro-labore|comiss(?:ão|ões)|comiss(?:ao|oes)|"
    r"multas?|juros|despesas?|receitas?|faturamentos?|lucros?|"
    r"cobramos|cobrar|alugu(?:el|éis|eis)|assinaturas?|anuidades?|"
    r"royalties|bônus|bonus|reembolsos?|indenizaç(?:ão|ões)|"
    r"indenizac(?:ao|oes)|saldos?|orçad[oa]s?|orcado|"
    r"price|cost|fee|payment|invoice|amount|charge)"
    r"(?:/hora)?"
    r"(?:\s+(?:total|final|estimado|aproximado|fechado|mensa(?:l|is)|"
    r"anual|único|unico|bruto|líquido|liquido|acordado|contratado|"
    r"inicial|operaciona(?:l|is)|promocional|especial|adicional|"
    r"extra|fixo|variável|variavel|sugerido|à\s+vista|a\s+vista|"
    r"de\s+tabela|de\s+venda|com\s+desconto|por\s+hora|geral|cheio|"
    r"monthly|annual|em\s+bitcoin))*"
    r"(?:\s+(?:é|será|sera)(?:\s+de)?)?"
    r"\s*(?::|=|-|\u2013|\u2014|\||;|\(|\u2192|de|em|of|~|"
    r"aprox\.?|em\s+torno\s+de|cerca\s+de)?\s*"
    r"(?:R\$|US\$|\$|€|£|¥)?\s*(?:\d[\d.,]*|"
    + _NUMERO_EXTENSO + r"\b)(?![\d.,])(?!\s*(?:horas?|h)\b)",
    # Parcelamento, à vista, recorrência e cripto também são valor:
    # "3x de 500", "em 12 vezes de 500", "à vista: 5000",
    # "5000 por mês", "1 BTC"; contagem de marcos/horas não dispara.
    r"(?i)\b\d+\s*x\s*(?:de\s+)?\d[\d.,]*(?!\s*(?:horas?|h)\b)",
    r"(?i)\b(?:parcelado\s+)?em\s+\d+\s+vezes\s+de\s+\d",
    r"(?i)\bem\s+(?:" + _NUMERO_EXTENSO + r")\s+vezes\s+de\s+\d",
    r"(?i)\b(?:à|a)\s+vista\s*(?::|=|-|de|por)?\s*"
    r"(?:R\$|US\$|\$|€|£|¥)?\s*(?:\d|" + _NUMERO_EXTENSO + r"\b)",
    r"(?i)\d[\d.,]*\s*(?:/\s*(?:m[êe]s|ano|semana|dia)|"
    r"(?:por|ao)\s+(?:m[êe]s|ano|semana|dia)|mensa(?:l|is)|"
    r"mensalmente|monthly|per\s+month)\b",
    r"(?i)(?:\d[\d.,]*\s*(?:bitcoins?|BTC|ETH|USDT|USDC|sats?)\b|"
    r"\b(?:bitcoins?|BTC|ethereum|ETH|USDT|USDC)\s*(?::|=|de)?\s*\d)",
    # Fechamento coloquial com quantia: "fechamos por 5000",
    # "sai por 5000", "fica em 5000", "por apenas 5000".
    r"(?i)\b(?:fechad[oa]|fechamos|fechou|sai|saiu|fica|ficou)\s+"
    r"(?:por|em|a)\s+(?:R\$|US\$|\$|€|£|¥)?\s*(?:\d[\d.,]*|"
    + _NUMERO_EXTENSO + r"\b)(?!\s*(?:horas?|h)\b)",
    r"(?i)\b(?:custa|custará|custara|cobro|cobrarei)\s+"
    r"(?:R\$|US\$|\$|€|£|¥)?\s*(?:\d[\d.,]*|"
    + _NUMERO_EXTENSO + r"\b)(?!\s*(?:horas?|h)\b)",
    r"(?i)\bpor\s+(?:apenas|somente|só)\s+(?:R\$|US\$|\$|€|£|¥)?\s*\d",
)

# Placeholder restante em qualquer grafia comum, não só o campo do template.
PADROES_PLACEHOLDER = (
    r"\{\{",
    r"\}\}",
    r"(?i)\[a confirmar",
    r"(?i)\[pendente",
    r"\bTODO\b",
    r"\bFIXME\b",
    r"(?i)\bTBD\b",
    r"(?i)\bXXX+\b",
    r"<[^>\n]+>",
    r"\[\[",
    r"(?i)\ba confirmar\b",
    r"(?i)\ba definir\b",
    r"(?i)\[preencher",
    r"(?i)\ba preencher\b",
    r"(?i)\ba combinar\b",
    r"(?i)\ba ser definid[oa]s?\b",
    r"(?i)\bTBC\b",
    r"(?i)\bpor (?:definir|preencher|combinar)\b",
    r"(?i)\bà combinar\b",
    r"(?i)\bdefinir depois\b",
    r"(?i)\binserir aqui\b",
    r"(?i)\((?:preencher|inserir|completar)[^)\n]*\)",
    r"(?i)\[(?:nome|cliente|empresa|data|preencher|inserir|completar)[^\]\n]*\]",
    r"(?i)\ba (?:especificar|detalhar|informar)\b",
    r"(?i)\ba ser (?:preenchid|combinad)[oa]s?\b",
    r"(?i)\bpreencher depois\b",
    r"(?i)\bpendente de defini",
    r"_{3,}",
    r"\{[A-Za-zÀ-ÿ][^{}\n]*\}",
    r"\blorem\b",
    r"(?i)\ba completar\b",
    r"(?i)\bpor (?:completar|especificar|detalhar|informar)\b",
    r"(?i)\bcompletar depois\b",
    r"(?i)\ba ser (?:especificad|detalhad|informad)[oa]s?\b",
    r"(?i)\bfalta (?:preencher|definir|completar)\b",
    r"(?i)\bpendente de preenchimento\b",
    r"(?i)\baguardando defini",
    r"(?i)\bsem definiç",
    r"(?i)\b(?:indefinid|não definid|nao definid)[oa]s?\b",
    r"\[\.\.\.\]",
    r"\?\?+",
    r"(?i)\bdd/mm/aaaa\b",
    r"(?i)\b(?:nome|exemplo|seu nome) aqui\b",
    r"(?i)\btexto exemplo\b",
    r"%[A-Za-zÀ-ÿ][^%\n]*%",
    r"(?i)\bcampo vazio\b",
    r"(?i)\bdeixar em branco\b",
    r"(?i)\bpreencher\s*:",
    r"(?i)\ba ser completad[oa]s?\b",
    r"(?i)\baguardando preenchimento\b",
    r"(?i)\bfalta (?:informar|detalhar|especificar)\b",
    r"(?i)\bpendente de (?:completar|informar|detalhar|especificar)\b",
    r"(?i)\bsem preencher\b",
    r"(?i)\b(?:não|nao) preenchid[oa]s?\b",
    r"(?i)\bTBA\b",
    r"\[\u2026\]",
    r"(?i)\b(?:nome(?: do cliente| da empresa)?|digite|escreva|"
    r"coloque|insira) aqui\b",
    r"(?i)\b(?:definir|preencher|completar) posteriormente\b",
    r"(?i)\bpor ser definid[oa]s?\b",
    r"(?i)\bem definição\b",
    r"(?i)\baguardar defini",
)

SECOES_SIMULACAO = (
    "### 1. Identificação",
    "### 2. Problema e objetivo",
    "### 3. Escopo",
    "### 4. Fora de escopo",
    "### 5. Premissas e dependências",
    "### 6. Abordagem e marcos",
    "### 7. Estimativa em horas",
    "### 8. Prazo",
    "### 9. Mudança de escopo",
    "### 10. Aceite por marco",
    "### 11. Checklist antes de enviar",
    "### 12. Registro de revisão",
)


def _numero(texto: str) -> float:
    """Hora em pt-BR: dígitos com vírgula decimal opcional, nada mais.

    Recusa sinal, separador de milhar (`1.000` viraria 1,0 em silêncio),
    notação científica e constantes como `inf`/`nan`.
    """
    limpo = texto.strip().strip("*").strip()
    if not re.fullmatch(r"\d+(?:,\d+)?", limpo):
        raise ValueError(f"hora fora do formato pt-BR: {texto!r}")
    return float(limpo.replace(",", "."))


def _formatar(valor: float) -> str:
    return f"{round(valor, 10):g}".replace(".", ",")


def _celulas(linha: str) -> list[str]:
    limpa = re.sub(r"^(?:>\s*)+", "", linha.strip())
    limpa = re.sub(r"^-\s+", "", limpa).strip()
    return [celula.strip() for celula in limpa.strip("|").split("|")]


def _linhas_estimativa(texto: str) -> list[list[str]]:
    linhas = []
    for linha in texto.splitlines():
        # Espaços, indentação e citação: linha assim não esconde o entregável.
        if re.match(r"\s*(?:>\s*)*(?:-\s+)?\| *\d+ *\|", linha):
            linhas.append(_celulas(linha))
    return linhas


def _secao_simulacao(evidencia: str, titulo: str) -> str:
    proposta = evidencia.split("## Proposta simulada preenchida", 1)[1]
    resto = proposta.split(titulo, 1)[1]
    return resto.split("\n### ", 1)[0]


class TestTemplatePropostaTecnica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = TEMPLATE.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_secoes_obrigatorias_na_ordem(self):
        posicoes = [self.template.index(secao) for secao in SECOES]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_fronteira_tecnica_sem_valor_monetario(self):
        self.assertIn("escopo, fora de escopo, prazo, premissas e estimativa em horas", self.template)
        self.assertIn("Preço, condições comerciais, contrato e negociação ficam fora", self.template)
        for texto in (self.template, self.evidencia):
            for padrao in PADROES_MONETARIOS:
                self.assertNotRegex(texto, padrao)
            self.assertNotRegex(texto.lower(), r"\bpreço de\b|\bvalor total\b")

    def test_metodo_interno_referenciado_e_horas_separadas(self):
        self.assertIn("../knowledge/gestao/estimativas.md", self.template)
        self.assertTrue((RAIZ / "knowledge/gestao/estimativas.md").is_file())
        self.assertIn("Horas do Samuel (à parte)", self.template)
        self.assertIn("nunca um ponto só", self.template)
        self.assertIn("PERT total deve ser recalculado", self.template)

    def test_template_tem_campos_e_checklist(self):
        self.assertGreaterEqual(self.template.count("{{"), 10)
        checklist = self.template.split("## 11. Checklist antes de enviar", 1)[1]
        self.assertGreaterEqual(checklist.count("- [ ]"), 7)
        self.assertIn("exatamente um marco", checklist)
        self.assertIn("qualquer formato", checklist)

    def test_simulacao_preenchida_sem_campos_restantes(self):
        proposta = self.evidencia.split("## Proposta simulada preenchida", 1)[1]
        for padrao in PADROES_PLACEHOLDER:
            self.assertNotRegex(proposta, padrao)
        posicoes = [proposta.index(secao) for secao in SECOES_SIMULACAO]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_simulacao_somas_e_pert_conferem(self):
        secao = self.evidencia.split("### 7. Estimativa em horas", 1)[1].split("### 8.", 1)[0]
        linhas = _linhas_estimativa(secao)
        self.assertGreaterEqual(len(linhas), 4)
        somas = [0.0, 0.0, 0.0]
        for celulas in linhas:
            self.assertEqual(len(celulas), 7, celulas)
            otimista, provavel, pessimista, pert = (_numero(c) for c in celulas[2:6])
            self.assertGreater(otimista, 0)
            self.assertLessEqual(otimista, provavel)
            self.assertLessEqual(provavel, pessimista)
            self.assertAlmostEqual(pert, round((otimista + 4 * provavel + pessimista) / 6, 1), places=1)
            self.assertTrue(
                "Três pontos" in celulas[6] or "classe de referência" in celulas[6],
                celulas[6],
            )
            for indice, valor in enumerate((otimista, provavel, pessimista)):
                somas[indice] += valor
        total = next(linha for linha in self.evidencia.splitlines() if "Total de horas de execução" in linha)
        celulas_total = [c.strip() for c in total.strip("|").split("|")]
        for indice, soma in enumerate(somas):
            self.assertAlmostEqual(_numero(celulas_total[2 + indice]), soma, places=1)
        pert_total = round((somas[0] + 4 * somas[1] + somas[2]) / 6, 1)
        self.assertAlmostEqual(_numero(celulas_total[5]), pert_total, places=1)
        self.assertIn("65,0", celulas_total[5])
        # Faixa comunicada é provável-pessimista exata, sem truncar decimais.
        faixa = f"{_formatar(somas[1])} a {_formatar(somas[2])} horas de execução"
        self.assertIn(faixa, self.evidencia)
        samuel = re.search(r"Horas do Samuel \(à parte\):\*\* (\d+(?:,\d+)?) a (\d+(?:,\d+)?) horas", secao)
        self.assertIsNotNone(samuel)
        self.assertGreater(_numero(samuel.group(1)), 0)
        self.assertLessEqual(_numero(samuel.group(1)), _numero(samuel.group(2)))

    def test_escopo_estimativa_e_marcos_correspondem(self):
        escopo = _linhas_estimativa(_secao_simulacao(self.evidencia, "### 3. Escopo"))
        estimativa = _linhas_estimativa(_secao_simulacao(self.evidencia, "### 7. Estimativa em horas"))
        self.assertGreaterEqual(len(escopo), 1)
        # Ids sequenciais únicos, nome idêntico nas duas tabelas e critério
        # de aceite e "o que inclui" preenchidos por entregável.
        self.assertEqual([int(linha[0]) for linha in escopo], list(range(1, len(escopo) + 1)))
        self.assertEqual(
            [(linha[0], linha[1]) for linha in escopo],
            [(linha[0], linha[1]) for linha in estimativa],
        )
        for linha in escopo:
            self.assertEqual(len(linha), 4)
            self.assertTrue(all(celula for celula in linha), linha)
        # Cada entregável aparece em exatamente um marco, com demonstração.
        cobertos: list[int] = []
        for linha in _secao_simulacao(self.evidencia, "### 6. Abordagem e marcos").splitlines():
            if re.match(r"(?i)\s*(?:>\s*)*(?:-\s+)?\| *Marco +\d+", linha):
                celulas = _celulas(linha)
                self.assertEqual(len(celulas), 3)
                self.assertTrue(all(celulas), linha)
                cobertos.extend(int(item) for item in celulas[1].split(","))
        self.assertEqual(sorted(cobertos), list(range(1, len(escopo) + 1)))

    def test_numero_recusa_formato_ambiguo_ou_nao_finito(self):
        for invalido in ("-4", "1.000", "1e3", "inf", "nan", "", "4 h", "4,5,6"):
            with self.assertRaises(ValueError, msg=invalido):
                _numero(invalido)
        self.assertEqual(_numero("6,3"), 6.3)
        self.assertEqual(_numero("**65,0**"), 65.0)

    def test_padroes_recusam_variantes_monetarias_e_placeholder(self):
        # Variantes sintéticas que passavam na primeira versão dos padrões.
        monetarios = (
            "preço total: 10000",
            "custo total de 5000",
            "valor final: 3000",
            "USD 1000",
            "1000 USD",
            "cinco mil e quinhentos reais",
            "R$ mil",
            "investimento: dez mil",
            "reais 1000",
            "10k reais",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = ("[a confirmar]", "[PENDENTE]", "FIXME", "[[preencher]]", "a definir")
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        # Linha de tabela sem espaços continua conferida, não escondida.
        self.assertEqual(len(_linhas_estimativa("|5|Extra|1|2|3|2,0|Três pontos|")), 1)

    def test_watchdog_2350_variantes_restantes_recusadas(self):
        # Sondagem sintética 2026-12-18 23:50: variantes que escapavam.
        monetarios = (
            "preço = 10000",
            "valor - 5000",
            "custo 5000",
            "preço fechado: 5000",
            "valor mensal: 500",
            "valor estimado total: 5000",
            "custo/hora: 100",
            "preço por hora de 100",
            "honorários: 5000",
            "honorários de dez mil",
            "mensalidade de 500",
            "parcela de 500",
            "100 GBP",
            "GBP 100",
            "100 francos",
            "dez libras",
            "¥ 1000",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = (
            "[preencher]",
            "{preencher}",
            "a preencher",
            "a combinar",
            "a ser definido",
            "TBC",
        )
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        # Linha indentada continua conferida, não escondida da soma.
        self.assertEqual(
            len(_linhas_estimativa("  |5|Extra|1|2|3|2,0|Três pontos|")), 1
        )
        # Fronteira declarada sem quantia não dispara (sem sobrebloqueio).
        for texto in (
            "preço e negociação ficam fora deste documento",
            "sem valor monetário em qualquer formato",
            "custo de mudança de escopo é tratado na seção 9",
        ):
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )

    def test_revisao_815_variantes_restantes_recusadas(self):
        # Sondagem sintética do revisor (watchdog 23:50): caixa, plural,
        # sem acento, sinônimo restante, moeda singular/código minúsculo,
        # símbolo após a quantia e placeholder restante escapavam.
        monetarios = (
            "PREÇO: 5000",
            "Valor: 5000",
            "Custo total: 5000",
            "preços: 5000",
            "valores de 5000",
            "custos: 5000",
            "preco: 5000",
            "honorarios: 5000",
            "orçamento: 5000",
            "orçamento de dez mil",
            "cobrança de 5000",
            "pagamento de 5000",
            "preço acordado: 5000",
            "valor contratado: 5000",
            "investimento inicial: 5000",
            "preço à vista: 5000",
            "preço de tabela: 5000",
            "preço \u2014 5000",
            "preço | 5000",
            "100 usd",
            "usd 100",
            "100 euro",
            "100 dólar",
            "100 libra",
            "mil real",
            "1000€",
            "1000¥",
            "1000 $",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = (
            "tbc",
            "a ser definida",
            "por definir",
            "por preencher",
            "(preencher)",
            "[nome do cliente]",
            "___",
            "inserir aqui",
            "à combinar",
            "definir depois",
        )
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        # Linha com espaços largos ou em citação continua conferida.
        for linha in (
            "|  5  |Extra|1|2|3|2,0|Três pontos|",
            "> |5|Extra|1|2|3|2,0|Três pontos|",
        ):
            self.assertEqual(len(_linhas_estimativa(linha)), 1, linha)
            self.assertEqual(_linhas_estimativa(linha)[0][1], "Extra")
        # Fronteira declarada e estimativa em horas não disparam.
        for texto in (
            "Preço, condições comerciais, contrato e negociação ficam fora",
            "valores e premissas do projeto",
            "custos operacionais do cliente não entram",
            "orçamento de horas da estimativa",
            "orçamento de 40 horas de execução",
            "pagamento do marco depende do aceite",
        ):
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )

    def test_revisao_815_watchdog_0035_variantes_restantes(self):
        # Sondagem sintética do revisor (watchdog 00:35): sinônimo,
        # qualificador, separador, moeda e placeholder restantes e
        # linha em citação aninhada ou lista escapavam da HEAD anterior.
        monetarios = (
            "tarifa de 5000",
            "fatura de 5000",
            "remuneração de 5000",
            "remuneracao de 5000",
            "total a pagar: 5000",
            "a pagar: 5000",
            "preço promocional: 5000",
            "valor especial: 5000",
            "custo adicional: 5000",
            "preço; 5000",
            "preço (5000)",
            "preço é 5000",
            "valor será de 5000",
            "preço \u2192 5000",
            "100 PLN",
            "pln 100",
            "100 rupias",
            "dez rupias",
            "100 yuans",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = (
            "a especificar",
            "a detalhar",
            "a informar",
            "a ser preenchido",
            "a ser combinado",
            "preencher depois",
            "pendente de definição",
            "tbd",
            "xxx",
        )
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        for linha in (
            "> > |5|Extra|1|2|3|2,0|Três pontos|",
            ">> |5|Extra|1|2|3|2,0|Três pontos|",
            "- |5|Extra|1|2|3|2,0|Três pontos|",
        ):
            self.assertEqual(len(_linhas_estimativa(linha)), 1, linha)
            self.assertEqual(_linhas_estimativa(linha)[0][1], "Extra")
        for texto in (
            "tarifa de energia do cliente não entra neste documento",
            "fatura do marco depende do aceite",
            "remuneração da equipe fica fora do escopo",
            "preço promocional não se aplica a esta proposta",
            "valor é estimado em horas na seção 7",
            "custo adicional em horas segue a seção 9",
        ):
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )

    def test_produtor_watchdog_0535_variantes_restantes(self):
        # Sondagem sintética 2026-12-19 05:35: sinônimo comercial
        # restante, parcelamento, recorrência, cripto, fechamento
        # coloquial e placeholder restante escapavam do contrato.
        monetarios = (
            "taxa de 5000",
            "taxa mensal: 500",
            "desconto de 500",
            "entrada de 5000",
            "sinal de 1000",
            "subtotal: 5000",
            "total: 5000",
            "montante de 5000",
            "quantia de 5000",
            "soma de 5000",
            "honorários mensais: 5000",
            "honorarios mensais de cinco mil",
            "preço de venda: 5000",
            "valor de venda 5000",
            "preço sugerido: 5000",
            "cobramos 5000",
            "à vista: 5000",
            "a vista 5000",
            "parcelado em 3x de 500",
            "3x de 500",
            "em 12 vezes de 500",
            "12x500",
            "custo ~5000",
            "preço aprox. 5000",
            "valor em torno de 5000",
            "5000/mês",
            "5000 por mês",
            "salário de 5000",
            "pró-labore: 5000",
            "comissão de 500",
            "multa de 5000",
            "juros de 500",
            "despesa de 5000",
            "receita de 5000",
            "faturamento de 5000",
            "lucro de 5000",
            "100 bitcoins",
            "1 BTC",
            "preço em bitcoin: 1",
            "preço fechado em cinco mil",
            "fechado por 5000",
            "fechamos por 5000",
            "sai por 5000",
            "fica em 5000",
            "por apenas 5000",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = (
            "a completar",
            "por completar",
            "completar depois",
            "a ser especificado",
            "a ser detalhado",
            "por especificar",
            "falta preencher",
            "falta definir",
            "pendente de preenchimento",
            "aguardando definição",
            "sem definição",
            "indefinido",
            "não definido",
            "[...]",
            "??",
            "dd/mm/aaaa",
            "nome aqui",
            "texto exemplo",
            "%nome%",
            "campo vazio",
            "deixar em branco",
            "preencher:",
        )
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        # Fronteira, estimativa em horas e prosa sem quantia não disparam.
        for texto in (
            "PERT total (65,0 h) calculado sobre as somas",
            "Total de horas de execução: 65,0",
            "validação de entrada movem a faixa",
            "taxa de conversão do funil não entra",
            "desconto de escopo não se aplica",
            "entrada do marco depende do aceite",
            "salário da equipe fica fora do escopo",
            "multa contratual fica fora deste documento",
            "3 marcos de demonstração ao cliente",
            "fica em aberto o marco seguinte",
        ):
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )

    def test_revisao_826_watchdog_0535_variantes_restantes(self):
        # Sondagem sintética do revisor (watchdog 05:35): à vista por,
        # recorrência semana/ano, verbo de fechamento restante,
        # sinônimo restante, cripto restante, inglês e placeholder
        # restante escapavam da HEAD despachada.
        monetarios = (
            "à vista por 5000",
            "pagamento à vista por cinco mil",
            "5000 ao mês",
            "5000/ano",
            "500 por semana",
            "custa 5000",
            "custará cinco mil",
            "saiu por 5000",
            "ficou em 5000",
            "fechou em 5000",
            "cobro 5000",
            "aluguel de 5000",
            "assinatura de 500",
            "anuidade de 5000",
            "royalties de 500",
            "bônus de 5000",
            "reembolso de 5000",
            "indenização de 5000",
            "saldo de 5000",
            "orçado em 5000",
            "2 ETH",
            "500 USDT",
            "ethereum: 2",
            "price: 5000",
            "cost: 5000",
            "fee of 5000",
            "monthly fee: 500",
            "payment of 5000",
            "invoice: 5000",
            "5000 monthly",
            "em três vezes de 500",
            "total geral: 5000",
            "valor cheio: 5000",
            "por somente 5000",
        )
        for texto in monetarios:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
        placeholders = (
            "a ser completado",
            "aguardando preenchimento",
            "falta informar",
            "falta detalhar",
            "pendente de completar",
            "sem preencher",
            "não preenchido",
            "TBA",
            "[…]",
            "nome do cliente aqui",
            "digite aqui",
            "escreva aqui",
            "coloque aqui",
            "definir posteriormente",
            "preencher posteriormente",
            "completar posteriormente",
            "por ser definido",
            "em definição",
            "a aguardar definição",
        )
        for texto in placeholders:
            self.assertTrue(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )
        # Fronteira, horas e prosa sem quantia não disparam.
        for texto in (
            "assinatura do aceite registrada no marco",
            "saldo de 40 horas de execução na faixa",
            "aluguel do cliente fica fora deste documento",
            "cost of change is handled in section 9",
            "nome do cliente registrado na identificação",
            "fica em aberto o marco seguinte",
        ):
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_MONETARIOS), texto
            )
            self.assertFalse(
                any(re.search(padrao, texto) for padrao in PADROES_PLACEHOLDER), texto
            )

    def test_revisao_independente_ocorre_no_pr_sem_bloquear_abertura(self):
        self.assertIn("revisão independente no PR", self.evidencia)
        self.assertIn("não é pré-condição para sua abertura", self.evidencia)
        self.assertIn("permanece `em andamento` até a revisão independente", self.evidencia)


if __name__ == "__main__":
    unittest.main()
