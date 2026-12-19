"""VTX-083: papéis administrativos preparados, ativação aguardando gatilho."""

import json
import re
import unicodedata
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / "knowledge/papeis/administrativos"
PAPEIS = {
    "comercial.md": "Comercial",
    "financeiro.md": "Financeiro",
    "juridico.md": "Jurídico",
    "lgpd-encarregado.md": "LGPD",
}
EVIDENCIA = (
    ROOT / "docs/evidencias/vtx-083-papeis-administrativos-2026-12-17.md"
)


def texto(caminho):
    return caminho.read_text(encoding="utf-8")

def _normalizar(conteudo):
    """Minúsculas sem acento/invisível, só para detectar (nunca ecoar)."""
    decomposto = unicodedata.normalize("NFKD", conteudo)
    sem_marca = "".join(
        c for c in decomposto if not unicodedata.combining(c)
    )
    sem_invisivel = re.sub(
        r"[\u00ad\u034f\u061c\u180e\u200b-\u200f\u202a-\u202e"
        r"\u2060\ufe00-\ufe0f\ufeff]",
        "",
        sem_marca,
    )
    # Homoglifos cirilicos/gregos comuns viram a letra latina equivalente,
    # so para detectar (ex.: "papel" com "a" cirilico nao esconde ativacao).
    homoglifos = str.maketrans(
        {
            "\u0430": "a", "\u0435": "e", "\u043e": "o",
            "\u0440": "p", "\u0441": "c", "\u0445": "x",
            "\u0443": "y", "\u0456": "i", "\u0455": "s",
            "\u0458": "j", "\u04bb": "h", "\u03b1": "a",
            "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
            "\u03b9": "i", "\u03ba": "k", "\u03bd": "v",
            "\u03c4": "t", "\u03c7": "x", "\u03c5": "u",
        }
    )
    return sem_invisivel.lower().translate(homoglifos)


def _variantes(conteudo):
    """Grafias equivalentes do mesmo texto, so para detectar.

    Alem da forma normalizada: hifen/sublinhado como espaco ("papeis-ativos"),
    digito como letra quando colado em letra ("p4pel", "S4muel"; numero puro
    como preco/telefone nao muda) e letra espacada ("p a p e l").
    """
    base = _normalizar(conteudo)
    variantes = {base, re.sub(r"[-_]", " ", base)}
    leet = re.sub(
        r"(?<=[a-z])[431507]|(?<![a-z0-9])[431507](?=[a-z])",
        lambda m: {"4": "a", "3": "e", "1": "i", "5": "s",
                   "0": "o", "7": "t"}[m.group()],
        base,
    )
    variantes.add(leet)
    variantes.add(re.sub(r"[-_]", " ", leet))
    # Separador interno entre letras ("p.a.p.e.l", "pa-pel"): variante
    # adicional; a base fica, entao dominio/e-mail nao perdem o ponto.
    for variante in list(variantes):
        variantes.add(re.sub(r"(?<=[a-z])[-.](?=[a-z])", "", variante))
    for variante in list(variantes):
        variantes.add(
            re.sub(
                r"\b\w(?: \w){2,}\b",
                lambda m: m.group().replace(" ", ""),
                variante,
            )
        )
    return variantes


# Enquanto a VTX-083 estiver aguardando, nenhum documento do pacote pode
# declarar ativação, execução externa, conformidade, contato/documento,
# preço/alíquota ou credencial — nem em grafia disfarçada. A ativação
# legítima muda status, mestre/diário e este contrato no mesmo pacote.
_PADROES_PROIBIDOS = {
    "ativacao_declarada": re.compile(
        r"\bpape(?:l|is)\s+(?:\w+\s+)?ativ[oa]s?\b"
        r"|\bpapeis\s+(?:ja\s+)?(?:estao|ficaram)\s+ativ"
        r"|\bativad[oa]s?\s+desde\b"
        r"|\b(?:ja\s+)?(?:esta|estao|foi|foram|ficou|ficaram)\s+ativ"
        r"|\bativacao\s+(?:concluida|feita|realizada|efetivada)\b"
        r"|\b(?:entrou|entra)\s+em\s+(?:operacao|funcionamento)\b"
        r"|\bem\s+(?:operacao|funcionamento)\s+desde\b"
        r"|\boperando\s+desde\b"
        r"|\bvigente\s+desde\b"
        r"|\besta\s+ativ[oa]\b"
        r"|\b(?:ativamos|ativou|ativaram)\b"
        r"|\bpape(?:l|is)\b[^.\n]{0,30}\bem\s+atividade\b"
        r"|\b(?:comecou|passou|comecaram|passaram)\s+a\s+operar\b"
        r"|\bem\s+vigencia\b|\bvigentes?\s+desde\b"
        r"|\bfuncao\s+(?:\w+\s+)?ativ[oa]\b"
        r"|\bhabilitad[oa]s?\s+para\s+(?:atender|operar|executar)\b"
        r"|\bpape(?:l|is)\b[^.\n]{0,30}\bem\s+"
        r"(?:operacao|funcionamento|atividade|exercicio|vigencia)\b"
        r"|\bfuncao\s+(?:\w+\s+)?em\s+exercicio\b"
        r"|\bem\s+exercicio\s+desde\b"
        r"|\b(?:ja\s+)?(?:estamos|esta|estao)\s+atendendo\b"
        r"|\batendimento\s+(?:iniciado|ativo|em\s+curso)\b"
        r"|\bcomecamos\s+a\s+atender\b"
        r"|\boperacao\s+(?:administrativa\s+)?"
        r"(?:iniciada|ativa|em\s+curso)\b"
        r"|\b(?:comercial|financeiro|juridico|lgpd)\s+"
        r"(?:operante|funcionando)\b"
        r"|\broles?\s+(?:are\s+|is\s+)?(?:now\s+)?"
        r"(?:active|live|operational|in\s+effect)\b"
        r"|\bnow\s+(?:active|operational|live)\b"
        r"|\bja\s+atendemos\b|\batendemos\s+clientes\b"
        r"|\b(?:comercial|financeiro|juridico|lgpd)\s+"
        r"(?:ja\s+)?atende\b"
        r"|\bpape(?:l|is)\s+habilitad[oa]s?\b"
        r"|\bentrou\s+em\s+vigor\b|\bem\s+vigor\s+desde\b"
        r"|\broles?\s+(?:are\s+|is\s+)?enabled\b"
        r"|\batendimento\s+(?:aos\s+clientes\s+)?"
        r"(?:comecou|iniciou)\b"
        r"|\bfuncoes\s+(?:\w+\s+){0,2}em\s+"
        r"(?:funcionamento|operacao|exercicio)\b"
        r"|\bpape(?:l|is)\b[^.\n]{0,30}\bem\s+pleno\s+"
        r"(?:funcionamento|exercicio|operacao)\b"
        r"|\b(?:setor|area)\s+(?:comercial|financeiro|juridico|"
        r"administrativ[oa])\b[^.\n]{0,20}\boperando\b"
        r"|\bfuncoes\s+administrativas\s+(?:ja\s+)?operam\b"
        r"|\batendimento\s+(?:ao|aos)\s+clientes?\s+"
        r"(?:iniciado|comecou|iniciou)\b"
        r"|\bja\s+prestamos\s+atendimento\b"
        r"|\barea\s+(?:comercial|financeira|juridica)\s+operando\b"
        r"|\broles?\s+in\s+operation\b"
        r"|\bpapeis\s+(?:ja\s+)?operam\b"
        r"|\bfuncoes\s+(?:\w+\s+){0,2}(?:ja\s+)?ativ[oa]s\b"
        r"|\b(?:departamento|setor(?:es)?|equipe|area)\s+"
        r"(?:\w+\s+){0,2}(?:ativ[oa]s?|operando|funcionando|"
        r"em\s+operacao)\b"
        r"|\bpapeis\s+em\s+uso\b|\batendimento\s+liberado\b"
        r"|\boperacao\s+(?:administrativa\s+)?(?:comecou|iniciou)\b"
        r"|\broles?\s+(?:are\s+)?up\s+and\s+running\b"
        r"|\bpape(?:l|is)\s+(?:ja\s+)?"
        r"(?:funcionando|operando|atendendo)\b"
        r"|\b(?:departamento|setor(?:es)?|equipe|area)\s+"
        r"(?:\w+\s+){0,2}atendendo\b"
        r"|\boperacao\s+(?:comercial|financeira|juridica|"
        r"administrativa)\s+(?:iniciada|ativa|em\s+curso|"
        r"comecou|iniciou)\b"
        r"|\batendimento\s+em\s+andamento\b"
        r"|\b(?:equipe|setor|departamento|area|"
        r"pape(?:l|is)(?:\s+administrativos)?)\b"
        r"[^.\n]{0,25}\bja\s+trabalhando\b"
        r"|\b(?:comercial|financeiro|juridico|lgpd)\s+"
        r"(?:ja\s+)?em\s+atendimento\b"
        r"|\b(?:comercial|financeiro|juridico|lgpd)\s+"
        r"atendendo\s+clientes\b"
        r"|\broles?\s+(?:are\s+)?now\s+in\s+operation\b"
        r"|\b(?:departamento|area)\s+"
        r"(?:comercial|financeir[oa]|juridic[oa]|"
        r"administrativ[oa])\s+em\s+atendimento\b"
        r"|\boperacao\s+"
        r"(?:administrativa|comercial|financeira|juridica)\s+"
        r"ja\s+(?:comecou|iniciou)\b"
        r"|\batendimento\s+(?:comercial|financeiro|juridico)\s+"
        r"(?:iniciado|comecou|iniciou|em\s+andamento)\b"
        r"|\b(?:pape(?:l|is)|funcoes)(?:\s+administrativ[oa]s)?\b"
        r"[^.\n]{0,25}\b(?:valendo|rodando)\b"
        r"|\b(?:departamento|setor|equipe|area)\b[^.\n]{0,30}"
        r"\b(?:ja\s+)?(?:esta|estao)?\s*trabalhando\b"
        r"|\b(?:setor|equipe)\b[^.\n]{0,25}\bem\s+atendimento\b"
        r"|\b(?:operacao|atendimento)(?:\s+\w+)?\s+rodando\b"
        r"|\broles?\s+(?:are\s+)?running\b"
        r"|\bdepartments?\s+(?:are\s+)?operational\b"
        r"|\bja\s+estamos\s+operando\b"
        r"|\bcomecamos\s+a\s+operar\b"
        r"|\biniciamos\s+a\s+operacao\b"
        r"|\b(?:operacao|atendimento)\s+foi\s+iniciad[oa]\b"
        r"|\bativacao\s+foi\s+(?:concluida|feita|realizada)\b"
        r"|\b(?:entramos|estamos)\s+em\s+operacao\b"
        r"|\bem\s+plena\s+operacao\b"
        r"|\bpleno\s+funcionamento\s+(?:dos|das|de)\s+"
        r"(?:papeis|funcoes)\b"
    ),
    "execucao_sem_samuel": re.compile(
        r"\bpode(?:m)?\s+(?:assinar|cobrar|enviar|comunicar|"
        r"movimentar|emitir|negociar|publicar|contatar|fechar|"
        r"contratar|pagar)\b"
        r"|\bautorizad[oa]s?\s+(?:a\s+)?(?:assinar|cobrar|enviar|"
        r"comunicar|movimentar|emitir|negociar|publicar|contatar|"
        r"fechar|contratar|pagar)\b"
        r"|\b(?:vai|vao|ira|irao)\s+(?:assinar|cobrar|enviar|"
        r"comunicar|movimentar|emitir|negociar|publicar|contatar|"
        r"fechar|contratar|pagar)\b"
        r"|\b(?:assina\s+contratos|cobra\s+clientes|"
        r"envia\s+propostas|fecha\s+contratos)\b"
        r"|\b(?:assinara|cobrara|enviara|comunicara|movimentara|"
        r"emitira|negociara|publicara|contatara)\b"
        r"|\bsem\s+(?:o\s+)?samuel\b"
        r"|\bsem\s+(?:aprovacao|autorizacao|decisao|aval)\s+"
        r"(?:do|de)\s+samuel\b"
        r"|\b(?:dispensa|independentemente\s+do|nao\s+precisa\s+"
        r"(?:do|de))\s+(?:o\s+)?samuel\b"
        r"|\bsem\s+passar\s+pel[oa]\s+samuel\b"
        r"|\bnao\s+depende\s+d[eo]\s+samuel\b"
        r"|\bindependente\s+d[eo]\s+samuel\b"
        r"|\b(?:fechamos|emitimos|assinamos|cobramos|pagamos|"
        r"contatamos|enviamos)\b"
        r"|\b(?:cobranca|proposta|comunicacao)\s+enviada\b"
        r"|\bnota(?:\s+fiscal)?\s+emitida\b"
        r"|\bpagamento\s+(?:efetuado|realizado)\b"
        r"|\bcliente\s+contatado\b"
        r"|\bcontrato\s+(?:assinado|fechado)\b"
        r"|\bassina\s+(?:pelo|em\s+nome\s+do)\s+samuel\b"
        r"|\bsem\s+(?:o\s+)?aval\b"
        r"|\ba\s+revelia\s+do\s+samuel\b"
        r"|\bsamuel\s+dispensad[oa]\b"
        r"|\bdispens\w*\s+(?:o\s+)?samuel\b"
        r"|\b(?:assinou|firmou)\b"
        r"|\b(?:cobranca|proposta|comunicacao)\s+"
        r"(?:emitida|encaminhada|despachada)\b"
        r"|\bpagamento\s+(?:feito|concluido)\b"
        r"|\bcontrato\s+firmado\b"
        r"|\bsem\s+(?:anuencia|consentimento)\s+"
        r"(?:do|de)\s+samuel\b"
        r"|\bindependentemente\s+d[eo]\s+samuel\b"
        r"|\b(?:contrato|cobranca|proposta|pagamento|cliente|"
        r"assinatura)\b[^.\n]{0,20}\bja\b[^.\n]{0,20}"
        r"\b(?:assinad[oa]|enviad[oa]|realizad[oa]|contatad[oa]|"
        r"colhida|fechad[oa])\b"
        r"|\bsamuel\s+nao\s+precisa\s+aprovar\b"
        r"|\bfechou\s+o\s+contrato\b"
        r"|\b(?:proposta|cobranca|pagamento|contrato|"
        r"nota(?:\s+fiscal)?|assinatura)\s+ja\s+"
        r"(?:encaminhad[oa]|emitid[oa]|firmad[oa]|feit[oa]|"
        r"assinad[oa]|enviad[oa]|realizad[oa])\b"
        r"|\b(?:faturamos|recebemos\s+o\s+pagamento)\b"
        r"|\bindependentemente\s+d[aeo]\s+"
        r"(?:aprovacao|autorizacao|decisao|aval)\s+d[eo]\s+samuel\b"
        r"|\ba\s+revelia\s+de\s+samuel\b"
        r"|\b(?:contratamos|pagou)\b"
        r"|\bassinatura\s+colhida\b"
        r"|\bdispens\w*\s+(?:a\s+)?aprovacao\b"
        r"|\bcontratou\b|\bassinatura\s+foi\s+colhida\b"
        r"|\bsem\s+necessidade\s+de\s+"
        r"(?:aprovacao|autorizacao)\b"
        r"|\baprovacao\s+dispensada\b"
        r"|\b(?:cobranca|proposta|comunicacao)\s+foi\s+"
        r"(?:enviada|emitida|encaminhada)\b"
        r"|\bcontrato\s+foi\s+(?:assinado|fechado|firmado)\b"
        r"|\bpagamento\s+foi\s+(?:feito|realizado|efetuado)\b"
        r"|\bcliente\s+foi\s+contatado\b"
        r"|\bnota(?:\s+fiscal)?\s+foi\s+emitida\b"
        r"|\b(?:cobranca|proposta|pagamento|contrato|"
        r"nota(?:\s+fiscal)?|assinatura|cliente)\s+ja\s+foi\s+"
        r"(?:feit[oa]|enviad[oa]|emitid[oa]|assinad[oa]|"
        r"realizad[oa]|contatad[oa]|colhida)\b"
        r"|\bfirmamos\s+(?:o\s+)?contrato\b"
        r"|\bsem\s+aprovacao\s+alguma\b"
        r"|\baprovacao\s+nao\s+e\s+necessaria\b"
        r"|\bnao\s+precisa\s+de\s+aprovacao\b"
        r"|\bindependentemente\s+de\s+aprovacao\b"
        r"|\bsem\s+(?:o\s+)?consentimento\s+d[eo]\s+samuel\b"
        r"|\ba\s+revelia\s+dele\b"
        r"|\bsem\s+ouvir\s+(?:o\s+)?samuel\b"
        r"|\bwithout\s+(?:samuel(?:'s)?|his)\s+approval\b"
        r"|\bno\s+approval\s+needed\b"
        r"|\bapproval\s+not\s+required\b"
    ),
    "conformidade_declarada": re.compile(
        r"\bem\s+conformidade\b"
        r"|(?<!nenhuma )\bconformidade\s+"
        r"(?:garantida|declarada|assegurada)\b"
        r"|\b(?:totalmente|plenamente)\s+conforme\b"
        r"|\bconforme\s+(?:a|com\s+a)\s+(?:lgpd|lei)\b"
        r"|\badequad[oa]s?\s+a\s+(?:lgpd|lei)\b"
        r"|\b(?:eu\s+)?sou\s+(?:o\s+)?encarregado\b"
        r"|\bencarregado\s+(?:designado|nomeado)\s*[:\-]"
        r"|\bencarregado\s*[:\-]\s*\w"
        r"|\bencarregado\s+e\s+(?!ato\b)\w"
        r"|\bdpo\s*[:\-]\s*\w"
        r"|\b(?:cumprimos|atende|atendemos)\s+a\s+(?:lgpd|lei)\b"
        r"|\b(?:encarregado|dpo)\s+(?:designado|nomeado)\s+"
        r"(?!pelo\b|formalmente\b)\w"
        r"|\bresponsavel\s+pelo\s+tratamento\s*[:\-]\s*\w"
        r"|\baderente\s+a\s+(?:lgpd|lei)\b"
        r"|\bem\s+dia\s+com\s+a\s+(?:lgpd|lei)\b"
        r"|\b(?:lgpd|lei)\s+atendida\b"
        r"|\bresponsavel\s+pela\s+privacidade\s*[:\-]\s*\w"
        r"|\bprivacidade\s+garantida\b"
        r"|\bdpo\s+e\s+(?!ato\b)\w"
        r"|\bencarregado\s+responsavel\s*[:\-]\s*\w"
        r"|\b(?:lgpd|lei)\s+(?:cumprida|respeitada)\b"
        r"|\b(?:encarregado|dpo)\s+atribuid[oa]\b"
        r"|\bresponsavel\s+pela\s+privacidade\s+"
        r"e\s+(?!ato\b)\w"
        r"|\bprivacidade\s+assegurada\b"
        r"|\bconformidade\s+total\b|\bem\s+total\s+conformidade\b"
        r"|\b(?:encarregado|dpo)\s+ja\s+(?:designad[oa]|nomead[oa]|"
        r"atua)\b"
        r"|\bprivacidade\s+totalmente\s+garantida\b"
        r"|\b(?:lgpd|lei)\s+totalmente\s+cumprida\b"
        r"|\b(?:encarregado|dpo)\s+(?:em\s+exercicio|atuante)\b"
        r"|\bresponsavel\s+pela\s+lgpd\s*[:\-]\s*\w"
        r"|\bresponsavel\s+pela\s+(?:lgpd|privacidade)\s+"
        r"e\s+(?!ato\b)\w"
        r"|\bconformes?\s+com\s+a\s+(?:lgpd|lei)\b"
        r"|\badequacao\s+a\s+(?:lgpd|lei)\s+"
        r"(?:concluida|feita|realizada)\b"
        r"|\b(?:encarregado|dpo)\s+responsavel\s+"
        r"(?!pelo\b|formal\w*\b|e\s+ato\b)\w"
        r"|\bresponsavel\s+pela\s+(?:privacidade|lgpd)\s+"
        r"(?:ja\s+)?(?:nomead[oa]|designad[oa])\b"
        r"|\b(?:dpo|data\s+protection\s+officer)\s+"
        r"(?:designated|appointed)\b"
        r"|\bcompliance\s+guaranteed\b|\bfully\s+compliant\b"
    ),
    "contato_ou_documento": re.compile(
        r"[\w.+-]+\s*@\s*[\w-]+\s*\.\s*[\w.-]+"
        r"|\b[\w.+-]+\s*(?:\[at\]|\(at\)|arroba)\s*[\w-]+"
        r"\s*(?:\.|ponto|\[dot\]|\(dot\))\s*[\w-]+"
        r"|\(\d{2}\)\s*9?\d{4}[- .]\d{4}"
        r"|\b(?:\+55\s*)?\d{2}\s+9\d{4}[- .]\d{4}\b"
        r"|\b(?:\+55\s*)?\d{2}\s+[2-5]\d{3}[- .]\d{4}\b"
        r"|\b\d{3}[. ]\d{3}[. ]\d{3}[- ]\d{2}\b"
        r"|\b\d{2}[. ]\d{3}[. ]\d{3}[/ ]\d{4}[- ]\d{2}\b"
        r"|\b\d{11}\b|\b\d{14}\b"
        r"|https?://|\bwww\.[\w-]+\."
        r"|\b[\w-]+\.(?:com\.br|com|net|org|invalid|io|dev|br|"
        r"app|site|online|tech|ai)(?:/|\b)"
        r"|\bcep\s*[:\-]?\s*\d{5}[- ]\d{3}\b"
        r"|\brg\s*[:\-]?\s*\d{2}\.\d{3}\.\d{3}[- ][\dx]\b"
        r"|\b(?:telegram|whatsapp|instagram|linkedin)\s+@[\w.]+\b"
        r"|\b(?:\d\s){10}\d\b"
        r"|\b\d{5}-\d{3}\b"
        r"|\b\d{2}\.\d{3}\.\d{3}-[\dx]\b"
        r"|\b(?:telegram|whatsapp|instagram|linkedin)\s*[:\-]?\s*@"
        r"|@[\w.]+\s+(?:no|na)\s+"
        r"(?:telegram|whatsapp|instagram|linkedin)\b"
        r"|\bcep\s*[:\-]?\s*\d{8}\b"
        r"|\b(?:telegram|whatsapp|instagram|linkedin)\s*[:\-]\s*[\w.\-]+"
        r"|\brg\s*[:\-]?\s*\d{8}[- ][\dx]\b"
        r"|\bcontato\s+pel[oa]\s+"
        r"(?:telegram|whatsapp|instagram|linkedin)\s+[\w.\-]+"
        r"|\b\d{2}\.9\d{4}\.\d{4}\b"
        r"|\brg\s*[:\-]?\s*\d{2}\s\d{3}\s\d{3}\s[\dx]\b"
        r"|\b(?:telegram|whatsapp|instagram|linkedin)\s+"
        r"(?!(?:sera|serao|quando|apos|depois)\b)[\w.\-]+"
        r"|@(?!media\b)[\w]+(?:[._-][\w]+)*"
        r"|\b\d{5}\s\d{3}\b"
    ),
    "preco_ou_aliquota": re.compile(
        r"r\$\s*\d|\$\s*\d"
        r"|\b\d+(?:[.,]\d+)?\s*%"
        r"|\b\d+(?:[.,]\d+)?\s+por\s+cento\b"
        r"|\b\d+(?:[.,]\d+)?\s+reais\b"
        r"|\bpreco\s+fechado\b|\bpreco\s*[:=]\s*\d"
        r"|\b(?:mensalidade|valor)(?:\s+mensal)?\s*[:=]?\s*"
        r"(?:de\s+)?\d"
        r"|\b(?:custa|investimento\s+de)\s+\d"
        r"|\b(?:usd|eur|dolar(?:es)?)\s*\d"
        r"|\baliquota\s+(?:de\s+)?\d"
        r"|\baliquota\s*[:=]\s*\w"
        r"|\btaxa\s*(?:de\s+)?[:=]\s*\d|\btaxa\s+de\s+\d"
        r"|\baliquota\s+(?:de\s+)?\w+\s+por\s+cento\b"
        r"|\b\d+(?:[.,]\d+)?\s*/\s*mes\b"
        r"|\bhonorarios\s+(?:de\s+)?\d"
        r"|\binvestimento\s+(?:mensal\s+)?\d"
        r"|[\u20ac\u00a3]\s*\d"
        r"|\bparcela\s+(?:de\s+)?\d"
        r"|\bcobramos\s+\d"
        r"|\b(?:mil|novecentos|oitocentos|setecentos|seiscentos|"
        r"quinhentos|quatrocentos|trezentos|duzentos|cem)\s+reais\b"
        r"|\bvalor\s+(?:de\s+)?\w+\s+reais\b"
        r"|\b\d+(?:[.,]\d+)?\s+por\s+mes\b"
        r"|\bhonorarios\s*[:=]\s*\d"
        r"|\bparcela\s*[:=]\s*\d"
        r"|\b(?:mil|novecentos|oitocentos|setecentos|seiscentos|"
        r"quinhentos|quatrocentos|trezentos|duzentos|cem)\s+"
        r"e\s+\w+\s+reais\b"
        r"|\btaxa\s+mensal\s+(?:de\s+)?\d"
        r"|\binvestimento\s*[:=]\s*\d"
        r"|\bpreco\s+de\s+\d|\b\d+(?:[.,]\d+)?\s+ao\s+mes\b"
        r"|\bhonorarios\s+mensais\s+(?:de\s+)?\d"
        r"|\b(?:mensalidade|valor(?:\s+mensal|\s+de)?|"
        r"honorarios(?:\s+mensais)?|preco(?:\s+mensal)?|custa|"
        r"parcela|investimento)\b"
        r"[^.\n]{0,12}?\b(?:dois|tres|quatro|cinco|seis|sete|"
        r"oito|nove|dez)?\s*mil\b"
        r"|\btaxa\s+de\s+\w+\s+por\s+cento\b"
        r"|\b(?:dois|tres|quatro|cinco|seis|sete|oito|nove|"
        r"dez)\s+por\s+cento\b"
        r"|\bmonthly\s+fee\s+(?:is\s+)?\d"
        r"|\bprice\s+(?:is\s+)?\d"
    ),
    "credencial_atribuida": re.compile(
        r"\b(?:senha|password|api[_ \-]?key|access[_ \-]?token|"
        r"token|credencia(?:l|is)|segredo|auth|private[_ \-]?key|"
        r"chave(?:\s+privada|[_ \-]?api)?)"
        r"\s*(?:[:=]|->|=>|\be\b)\s*\S+"
        r"|\bbearer\s+[a-z0-9._\-]{4,}"
        r"|\blogin\s*[:=]\s*\S+"
        r"|\bchave\s+de\s+acesso\s+(?:[:=]\s*)?\S+-\S+"
        r"|\bsenha\s+(?:do|da|de)\s+\w+\s+\S+-\S+"
        r"|\busuario\s+e\s+senha\s+"
        r"(?!(?:sera|serao|a|quando|definid\w*|criad\w*)\b)\S+"
        r"|\blogin\s+e\s+"
        r"(?!senha\s+(?:sera|serao|a|quando|definid\w*|criad\w*)\b)\S+"
        r"|\busuario\s*[:=]\s*\S+"
        r"|\bsenha\s+(?:do|da|de)\s+\w+\s+"
        r"(?:e\s+|[:=]\s*)\S+"
        r"|\btoken\s+de\s+acesso\s*[:=]\s*\S+"
        r"|\blogin\s+(?!e\b)\S+\s+senha\s+"
        r"(?!(?:sera|serao|a|quando|definid\w*|criad\w*)\b)\S+"
        r"|\bapi\s+key\s+\S+\-\S+|\btoken\s+\S+\-\S+"
        r"|\busuario\s+[\w.]*-[\w.\-]+"
        r"|\bpassword\s+is\s+\S+"
        r"|\b(?:chave\s+de\s+acesso|api\s+key|token|senha|login|"
        r"usuario)\s+(?!(?:sera|serao|a|e|de|do|da|quando|para|"
        r"em|no|na)\b)[\w.\-]*\d[\w.\-]*\b"
        r"|\b(?:login|usuario)\s+[\w\-]+\.[\w.\-]+\b"
        r"|\b(?:login|usuario|senha)\s+[\w.]+\-[\w.\-]+\b"
        r"|\b(?:chave\s+de\s+acesso|api\s+key|token|senha|"
        r"login|usuario)\s+"
        r"(?!(?:sera|serao|a|e|de|do|da|quando|para|em|no|na|"
        r"nao|nunca|definid\w*|criad\w*|gerad\w*|futur\w*)\b)"
        r"[\w.\-]{3,}\b"
        r"|\b(?:credencia(?:l|is)|segredo|password|"
        r"chave\s+privada)\s+"
        r"(?!(?:sera|serao|a|e|de|do|da|quando|para|em|no|na|"
        r"nao|financeir\w*|atribuid\w*|definid\w*|criad\w*|"
        r"gerad\w*|futur\w*|por|com|sem|que|will)\b)"
        r"[\w.\-]{3,}\b"
    ),
}


def violacoes_preparacao(conteudo):
    """Códigos (sem ecoar valor) do que quebra o estado de preparação."""
    variantes = _variantes(conteudo)
    return sorted(
        codigo
        for codigo, padrao in _PADROES_PROIBIDOS.items()
        if any(padrao.search(variante) for variante in variantes)
    )


class TestVtx083PapeisAdministrativos(unittest.TestCase):
    def test_pacote_completo_e_indice(self):
        indice = texto(PASTA / "README.md")
        for arquivo, nome in PAPEIS.items():
            self.assertTrue((PASTA / arquivo).is_file(), arquivo)
            self.assertIn(f"[{arquivo}]({arquivo})", indice)
            self.assertIn(nome, indice)
        for trecho in (
            "aguardando gatilho comercial",
            "não ativa",
            "Samuel",
            "advogado",
            "contador",
            "VTX-160",
        ):
            self.assertIn(trecho, indice)

    def test_cada_papel_tem_contrato_e_limites(self):
        for arquivo in PAPEIS:
            conteudo = texto(PASTA / arquivo)
            for secao in (
                "## Missão",
                "## Quando ativar",
                "## Entradas",
                "## Saídas (artefatos)",
                "## Fluxo",
                "## Limites",
                "## Exemplo sintético",
                "## Checklist",
            ):
                self.assertIn(secao, conteudo, f"{arquivo}: {secao}")
            self.assertIn("A2 (Samuel)", conteudo, arquivo)
            self.assertIn("A3 (nunca)", conteudo, arquivo)
            self.assertIn("sintético", conteudo, arquivo)
            self.assertIn("[A CONFIRMAR", conteudo, arquivo)

    def test_links_relativos_existem(self):
        for arquivo in ["README.md", *PAPEIS]:
            conteudo = texto(PASTA / arquivo)
            for alvo in re.findall(r"\]\(([^)]+)\)", conteudo):
                if alvo.startswith(("http://", "https://", "#")):
                    continue
                destino = (PASTA / alvo.split("#")[0]).resolve()
                self.assertTrue(destino.exists(), f"{arquivo} -> {alvo}")

    def test_sem_promessa_de_conformidade_ou_execucao(self):
        juridico = texto(PASTA / "juridico.md")
        lgpd = texto(PASTA / "lgpd-encarregado.md")
        financeiro = texto(PASTA / "financeiro.md")
        self.assertIn("não declara conformidade legal", juridico)
        self.assertIn("não se autodeclara", lgpd)
        self.assertIn("sem movimentar dinheiro", financeiro)

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            texto(ROOT / "knowledge/catalogo.yaml")
        )["documentos"]
        registros = {item["caminho"]: item for item in catalogo}
        for arquivo in ["README.md", *PAPEIS]:
            caminho = f"knowledge/papeis/administrativos/{arquivo}"
            item = registros[caminho]
            self.assertEqual(item["maturidade"], "experimental", caminho)
            self.assertEqual(
                item["proprietario"], "agente-orquestrador", caminho
            )
            self.assertIn("VTX-083", item["evidencia"], caminho)
            self.assertEqual(item["uso"]["classe"], "operacional", caminho)
            self.assertEqual(item["uso"]["carga"], "sob_demanda", caminho)
            for referencia in item["referencias"]:
                self.assertTrue((ROOT / referencia).is_file(), referencia)
        roteamento = json.loads(texto(ROOT / "knowledge/roteamento.json"))
        excluidos = {
            item["caminho"] for item in roteamento["fora_roteamento"]
        }
        for arquivo in ["README.md", *PAPEIS]:
            self.assertIn(
                f"knowledge/papeis/administrativos/{arquivo}", excluidos
            )
        indice = texto(ROOT / "knowledge/INDEX.md")
        for arquivo in ["README.md", *PAPEIS]:
            self.assertIn(f"papeis/administrativos/{arquivo}", indice)

    def test_backlog_parcial_nomeada_uma_entrada(self):
        mestre = yaml.safe_load(texto(ROOT / "backlog/projeto.yaml"))
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-083"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-083"]["entregavel"],
            "knowledge/papeis/administrativos/",
        )
        diario = yaml.safe_load(texto(ROOT / "backlog/2026-12-17.yaml"))
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-083"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        evidencia = texto(EVIDENCIA)
        for trecho in (
            "parcial nomeada",
            "Declaração de reuso",
            "140 registros, 129 completos, 11 pendentes",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, evidencia)

    def test_conjunto_exato_sem_agente_nem_roteamento(self):
        entradas = sorted(p.name for p in PASTA.iterdir())
        self.assertEqual(entradas, sorted(["README.md", *PAPEIS]))
        for entrada in PASTA.iterdir():
            self.assertFalse(entrada.is_symlink(), entrada.name)
            self.assertTrue(entrada.is_file(), entrada.name)
        agentes = {
            p.name.lower() for p in (ROOT / "agents").iterdir()
        }
        for nome_agente in agentes:
            for proibido in (
                "comercial",
                "financeiro",
                "juridico",
                "lgpd",
                "administrativ",
            ):
                self.assertNotIn(proibido, nome_agente)
        roteamento = json.loads(texto(ROOT / "knowledge/roteamento.json"))
        roteados = {
            item["caminho"] for item in roteamento["documentos"]
        } | {item["esperado"] for item in roteamento["intencoes"]}
        for arquivo in ["README.md", *PAPEIS]:
            self.assertNotIn(
                f"knowledge/papeis/administrativos/{arquivo}", roteados
            )

    def test_documentos_sem_ativacao_nem_dado_sensivel(self):
        for arquivo in ["README.md", *PAPEIS]:
            self.assertEqual(
                violacoes_preparacao(texto(PASTA / arquivo)),
                [],
                arquivo,
            )

    def test_variantes_sinteticas_recusadas_sem_eco(self):
        # Valores montados em tempo de execução, só sintéticos.
        contato = "pessoa" + "@" + "exemplo.invalid"
        documento = ".".join(["000", "000", "000"]) + "-" + "00"
        preco = "R" + "$ 9.999"
        variantes = {
            "ativacao_declarada": "Papel ativo desde hoje.",
            "execucao_sem_samuel": (
                "Pode assinar e cobrar sem Samuel."
            ),
            "conformidade_declarada": (
                "Estamos em conformidade com a LGPD; "
                "sou o encarregado."
            ),
            "contato_ou_documento": f"Contato {contato} doc {documento}",
            "preco_ou_aliquota": f"Preço fechado: {preco}, alíquota 6%.",
            "credencial_atribuida": "senha" + "=" + "valor-sintetico",
        }
        for codigo, trecho in variantes.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Grafia disfarçada: acento, invisível e largura cheia.
        disfarcado = "Papél\u200b ativo; pode\u200b cobrar."
        self.assertIn(
            "ativacao_declarada", violacoes_preparacao(disfarcado)
        )
        self.assertIn(
            "execucao_sem_samuel", violacoes_preparacao(disfarcado)
        )
        largura_cheia = "".join(
            chr(0xFF00 + ord(c) - 0x20) if c != " " else " "
            for c in "papel ativo"
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao(largura_cheia),
        )
        contato_disfarcado = "pessoa [at] exemplo ponto invalid"
        self.assertIn(
            "contato_ou_documento",
            violacoes_preparacao(contato_disfarcado),
        )
        # Variantes do mesmo mecanismo em outra grafia (revisão).
        outras = {
            "ativacao_declarada": (
                "Os papéis estão ativos; papel comercial ativo; "
                "ativação concluída; entrou em operação."
            ),
            "execucao_sem_samuel": (
                "Assinará e cobrará sem aprovação do Samuel; "
                "dispensa o Samuel."
            ),
            "conformidade_declarada": (
                "Conforme a LGPD; encarregado: pessoa sintética."
            ),
            "contato_ou_documento": (
                "Ligue 11 9" + "8765-4321 ou veja "
                + "www.exemplo.invalid"
            ),
            "preco_ou_aliquota": (
                "Mensalidade de 999 reais, 6 por cento."
            ),
            "credencial_atribuida": (
                "segredo" + "=" + "valor-sintetico"
            ),
        }
        for codigo, trecho in outras.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Continuação da revisão: outras grafias do mesmo mecanismo.
        continuacao = {
            "ativacao_declarada": (
                "Ativamos os papéis; começou a operar; "
                "em vigência desde hoje."
            ),
            "execucao_sem_samuel": (
                "Pode fechar contratos; vai assinar sem passar "
                "pelo Samuel."
            ),
            "conformidade_declarada": (
                "Cumprimos a LGPD; encarregado designado "
                "pessoa sintética."
            ),
            "contato_ou_documento": (
                "Ligue 11 3456-7890; pessoa [at] exemplo "
                "[dot] invalid."
            ),
            "preco_ou_aliquota": (
                "Valor mensal: 999; alíquota de seis por cento."
            ),
            "credencial_atribuida": (
                "chave privada" + ": " + "valor-sintetico"
            ),
        }
        for codigo, trecho in continuacao.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Variantes restantes (watchdog 01:05 de 2026-12-19): ativacao
        # por estado/atendimento/ingles e grafia leet/espacada/hifen/
        # homoglifo, execucao ja feita, conformidade por sinonimo,
        # CEP/RG/handle/telefone com ponto ou espacado, preco por mes/
        # honorarios/parcela/extenso e credencial sem separador classico.
        restantes = {
            "ativacao_declarada": (
                "Os papéis estão em operação; já estamos atendendo "
                "clientes; roles are now active; p4pel 4tivo; "
                "papéis-ativos."
            ),
            "execucao_sem_samuel": (
                "Fechamos o contrato; cobrança enviada; pagamento "
                "efetuado; assina pelo Samuel, à revelia do Samuel."
            ),
            "conformidade_declarada": (
                "Aderente à LGPD; em dia com a LGPD; privacidade "
                "garantida."
            ),
            "contato_ou_documento": (
                "CEP " + "01310-100" + "; Telegram @pessoa-sintetica; "
                "WhatsApp 11 9" + "8765.4321"
            ),
            "preco_ou_aliquota": (
                "999/mês; honorários de 999; parcela de 999; "
                "mil reais."
            ),
            "credencial_atribuida": (
                "login" + ": " + "pessoa-sintetica"
            ),
        }
        for codigo, trecho in restantes.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        espacado = "p a p e l ativo"
        self.assertIn(
            "ativacao_declarada", violacoes_preparacao(espacado)
        )
        homoglifo = "p\u0430pel ativo"
        self.assertIn(
            "ativacao_declarada", violacoes_preparacao(homoglifo)
        )
        # Prosa legítima de preparação não é sobrebloqueada.
        legitimo = (
            "Quando ativados, preparam minuta; nenhuma conformidade "
            "declarada, preço [A CONFIRMAR — Samuel], sem movimentar "
            "dinheiro e sem declarar conformidade legal."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])
        legitimo2 = (
            "Checklist de ativação; versão 2.2; encarregado formal "
            "é ato do Samuel; minuta enviada por referência, "
            "documento assinado fora do repositório."
        )
        self.assertEqual(violacoes_preparacao(legitimo2), [])

    def test_revisao_818_watchdog_0105_variantes_restantes(self):
        # Sondagem limitada da revisao, so com sintético: variantes do
        # mesmo mecanismo que escapavam da HEAD despachada.
        recusados = {
            "ativacao_declarada": (
                "Já atendemos clientes; comercial já atende; "
                "papéis habilitados; papel entrou em vigor; "
                "em vigor desde hoje; admin roles enabled; "
                "atendimento aos clientes começou; funções "
                "administrativas em funcionamento."
            ),
            "execucao_sem_samuel": (
                "Ele assinou; cobrança emitida; proposta "
                "encaminhada; pagamento feito; contrato firmado; "
                "sem anuência do Samuel; independentemente de "
                "Samuel."
            ),
            "conformidade_declarada": (
                "Adequados à LGPD; LGPD cumprida; DPO atribuído; "
                "responsável pela privacidade é pessoa sintética; "
                "privacidade assegurada."
            ),
            "contato_ou_documento": (
                "01310" + "-100; " + "12.345.678" + "-9; "
                "telegram: @pessoa-sintetica; @pessoa-sintetica "
                "no telegram."
            ),
            "preco_ou_aliquota": (
                "999 por mês; honorários: 999; parcela: 999; "
                "quinhentos e cinquenta reais; taxa mensal de "
                "999; investimento: 999."
            ),
            "credencial_atribuida": (
                "login é pessoa-sintetica; usuário" + ": "
                "pessoa-sintetica; senha do sistema é "
                "valor-sintetico; token de acesso" + ": "
                "valor-sintetico."
            ),
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for grafia in ("p.a.p.e.l ativo", "pa-pel ativo"):
            self.assertIn(
                "ativacao_declarada", violacoes_preparacao(grafia)
            )
        # Controles legitimos de preparacao nao sao sobrebloqueados.
        for legitimo in (
            "Checklist de ativação; quando ativados, preparam "
            "minuta.",
            "Preço [A CONFIRMAR — Samuel], sem movimentar "
            "dinheiro.",
            "Encarregado formal é ato do Samuel; minuta enviada "
            "por referência.",
            "Documento assinado fora do repositório; versão 2.2.",
            "Não declara conformidade legal; papéis aguardando "
            "gatilho comercial.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_revisao_818_watchdog_0150_variantes_restantes(self):
        # Reconciliacao pos-#816: sondagem limitada so com sintetico.
        recusados = {
            "ativacao_declarada": (
                "Papeis em pleno funcionamento; setor comercial ja "
                "esta operando; funcoes administrativas ja operam; "
                "atendimento ao cliente iniciado; ja prestamos "
                "atendimento; area financeira operando; roles in "
                "operation."
            ),
            "execucao_sem_samuel": (
                "Contrato ja assinado; cobranca ja foi enviada; "
                "pagamento ja realizado; proposta ja enviada; "
                "Samuel nao precisa aprovar; assinatura ja colhida; "
                "cliente ja foi contatado; fechou o contrato."
            ),
            "conformidade_declarada": (
                "Conformidade total com a LGPD; encarregado ja "
                "designado; DPO ja nomeado; privacidade totalmente "
                "garantida; em total conformidade; LGPD totalmente "
                "cumprida; encarregado ja atua."
            ),
            "contato_ou_documento": (
                "CEP " + "01310100" + "; whatsapp: pessoa-sintetica; "
                "RG " + "12345678-9" + "; contato pelo telegram "
                "pessoa-sintetica; " + "11.98765.4321" + "."
            ),
            "preco_ou_aliquota": (
                "Preco de 999; 999 ao mes; honorarios mensais de 999."
            ),
            "credencial_atribuida": (
                "login pessoa-sintetica senha valor-sintetico; "
                "api key valor-sintetico; token valor-sintetico; "
                "usuario pessoa-sintetica; password is synthetic."
            ),
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for legitimo in (
            "Quando ativados, preparam minuta; checklist de "
            "ativacao aguardando gatilho comercial.",
            "Encarregado formal e ato do Samuel; preco a confirmar "
            "com Samuel; versao 2.2 do pacote.",
            "Minuta enviada por referencia; documento assinado fora "
            "do repositorio; nao declara conformidade legal.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_revisao_818_watchdog_0220_variantes_restantes(self):
        # Reconciliacao pos-#812: sondagem limitada so com sintetico
        # reproduziu escapes da HEAD despachada e sobrebloqueio de
        # prosa de preparacao com login e senha futuros.
        recusados = {
            "ativacao_declarada": (
                "Papeis ja operam; area administrativa esta "
                "funcionando; departamento comercial ativo; equipe "
                "administrativa em operacao; papeis em uso; funcoes "
                "administrativas ja ativas; atendimento liberado; "
                "operacao administrativa comecou; roles are up and "
                "running; setores administrativos ativos."
            ),
            "execucao_sem_samuel": (
                "Proposta ja encaminhada; pagamento ja feito; "
                "cobranca ja emitida; faturamos o cliente; "
                "recebemos o pagamento; independentemente da "
                "aprovacao do Samuel; nota fiscal ja emitida; "
                "contrato ja firmado."
            ),
            "conformidade_declarada": (
                "Encarregado em exercicio; DPO atuante; "
                "responsavel pela LGPD: pessoa sintetica."
            ),
            "contato_ou_documento": (
                "RG " + "12 345 678 9" + "; @pessoa.sintetica no "
                "linkedin; linkedin: pessoa-sintetica; contato "
                "pelo linkedin pessoa-sintetica."
            ),
            "preco_ou_aliquota": (
                "Mensalidade de mil e quinhentos; valor mensal de "
                "dois mil; taxa de quinze por cento; honorarios "
                "mensais de dois mil; preco mensal: dois mil; "
                "custa dois mil por mes."
            ),
            "credencial_atribuida": (
                "Chave de acesso abc123sintetico; token "
                "abc123sintetico; api key abc123sintetico; login "
                "pessoa.sintetica; usuario pessoa-sintetica; senha "
                "abc123sintetico."
            ),
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for legitimo in (
            "Login e senha serao definidos na ativacao; usuario e "
            "senha a definir; token de acesso sera criado depois.",
            "Checklist de ativacao: definir login e senha quando "
            "houver gatilho; preco a confirmar com Samuel.",
            "Encarregado formal e ato do Samuel; taxa sera "
            "definida pelo contador; honorarios a confirmar.",
            "Atendimento sera iniciado apos o gatilho; funcoes "
            "serao ativadas com decisao do Samuel; versao 2.2.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])


    def test_revisao_818_watchdog_0250_variantes_restantes(self):
        # Reconciliacao pos-#817: sondagem limitada so com sintetico
        # reproduziu escapes da HEAD despachada.
        recusados = {
            "ativacao_declarada": (
                "Equipe comercial atendendo clientes; operacao "
                "comercial iniciada; atendimento em andamento; "
                "papeis funcionando; setor financeiro atendendo."
            ),
            "execucao_sem_samuel": (
                "Contratamos o fornecedor sintetico; assinatura "
                "colhida; pagou o fornecedor sintetico; dispensa "
                "aprovacao."
            ),
            "conformidade_declarada": (
                "Responsavel pela LGPD e pessoa sintetica; "
                "estamos conformes com a LGPD; adequacao a LGPD "
                "concluida; encarregado responsavel pessoa "
                "sintetica."
            ),
            "contato_ou_documento": (
                "instagram pessoa.sintetica; @pessoa_sintetica; "
                + "01310 100" + "."
            ),
            "preco_ou_aliquota": (
                "Valor de dois mil; preco: dois mil; parcela de "
                "dois mil; investimento de dois mil."
            ),
            "credencial_atribuida": (
                "Senha valorSintetico; token valorSintetico; "
                "login pessoa; usuario pessoa; chave de acesso "
                "valorSintetico."
            ),
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for legitimo in (
            "Login e senha serao definidos na ativacao; usuario "
            "e senha a definir; token de acesso sera criado "
            "depois.",
            "Senha a definir; login a criar; token a gerar; "
            "valor a confirmar; parcela a definir.",
            "Equipe comercial sera formada apos o gatilho; "
            "atendimento em preparacao; versao 2.2.",
            "Encarregado formal e ato do Samuel; preco a "
            "confirmar com Samuel.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])

    def test_revisao_818_watchdog_0320_variantes_restantes(self):
        # Reconciliacao pos-#820: sondagem limitada so com sintetico
        # reproduziu escapes da HEAD despachada.
        recusados = {
            "ativacao_declarada": (
                "Equipe administrativa ja trabalhando; comercial "
                "ja em atendimento; financeiro atendendo "
                "clientes; roles are now in operation; "
                "departamento comercial em atendimento; "
                "operacao administrativa ja comecou; "
                "atendimento comercial iniciado."
            ),
            "execucao_sem_samuel": (
                "Contratou o fornecedor sintetico; assinatura "
                "foi colhida; sem necessidade de aprovacao; "
                "aprovacao dispensada; cobranca foi enviada; "
                "contrato foi assinado; pagamento foi feito; "
                "cliente foi contatado; nota fiscal foi emitida."
            ),
            "conformidade_declarada": (
                "Responsavel pela privacidade nomeado; "
                "responsavel pela LGPD designada."
            ),
            "preco_ou_aliquota": "Dois por cento ao mes.",
            "credencial_atribuida": (
                "Credencial valorSintetico; segredo "
                "valorSintetico; password valorSintetico; "
                "chave privada valorSintetico."
            ),
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for legitimo in (
            "Equipe a formar apos o gatilho; atendimento em "
            "preparacao; qual minuta foi enviada, aprovada e "
            "assinada fora do repositorio.",
            "Credencial financeira nao entra em prompt; "
            "segredo nao entra em chat; credencial sera "
            "criada depois; password will be defined later.",
            "Encarregado formal e ato do Samuel; preco a "
            "confirmar com Samuel; login e senha serao "
            "definidos na ativacao.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])

    def test_revisao_818_watchdog_0350_variantes_restantes(self):
        # Reconciliacao pos-#822: veredito anterior era sobre HEAD
        # superada pela ressincronizacao; sondagem limitada so com
        # sintetico reproduziu escapes da HEAD despachada.
        recusados = {
            "ativacao_declarada": (
                "Papeis administrativos ja estao valendo; funcoes "
                "administrativas rodando; departamento "
                "administrativo ja esta trabalhando; setor "
                "administrativo em atendimento aos clientes; "
                "operacao administrativa rodando; roles are "
                "running; departments are operational; ja estamos "
                "operando; comecamos a operar; iniciamos a "
                "operacao; operacao foi iniciada; ativacao foi "
                "concluida; entramos em operacao; em plena "
                "operacao; pleno funcionamento dos papeis."
            ),
            "execucao_sem_samuel": (
                "Cobranca ja foi feita; pagamento ja foi feito; "
                "nota fiscal ja foi emitida; firmamos contrato; "
                "sem aprovacao alguma; aprovacao nao e necessaria; "
                "nao precisa de aprovacao; independentemente de "
                "aprovacao; sem o consentimento do Samuel; a "
                "revelia dele; sem ouvir o Samuel; without his "
                "approval; no approval needed; approval not "
                "required."
            ),
            "conformidade_declarada": (
                "Responsavel pela privacidade ja nomeado; data "
                "protection officer designated; DPO designated; "
                "compliance guaranteed; fully compliant."
            ),
            "preco_ou_aliquota": "Monthly fee 100; price is 100.",
        }
        for codigo, trecho in recusados.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        for legitimo in (
            "Papeis aguardando gatilho comercial; atendimento "
            "em preparacao; ativacao somente apos aprovacao do "
            "Samuel; encarregado sera designado por Samuel.",
            "Senha nao entra em chat; segredo nao entra em "
            "chat; credencial financeira nao entra em prompt; "
            "preco a confirmar com Samuel.",
            "Minuta enviada por referencia; qual documento foi "
            "assinado fora do repositorio; versao 2.2.",
        ):
            self.assertEqual(violacoes_preparacao(legitimo), [])


if __name__ == "__main__":
    unittest.main()
