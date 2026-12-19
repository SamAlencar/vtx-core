"""VTX-250: contrato do retrato versionado da proteção da main.

O retrato em `.github/rulesets/protecao-main.json` espelha o ruleset
vivo 29515867 conferido somente-leitura em 17/12/2026, incluindo as
lacunas de revisão. Se a configuração administrativa mudar, este
contrato falha até documento, retrato e evidência serem reconciliados
na mesma entrega; ele não afirma portão que o GitHub não impõe.

Endurecimento de 17/12/2026 (rodada watchdog das 20:20): a sondagem
sintética mostrou que o contrato anterior, por presença e por campos
selecionados, aceitava retrato divergente do vivo sem falhar — regra
duplicada sobrescrita no dicionário por tipo, regra extra inventando
portão, chave/parâmetro desconhecidos, o campo
`require_extra_approval_for_unattributed_changes` invertido sem
asserção, `required_approving_review_count: false` igualando 0 em
Python e afirmação contraditória de conclusão/trava ativa no
documento. O contrato agora compara o retrato inteiro com igualdade
estrita de tipo, recusa as mutações sintéticas e varre documento e
evidências contra reivindicação contraditória, sem sobrebloquear a
prosa negada legítima.

Variantes de 18/12/2026 (rodada watchdog das 01:20): a sondagem
sintética reproduziu negação ampla legitimando afirmação na mesma
oração (dois-pontos ou contraste depois da negação), sinônimos de
portão vigente e do estado oposto (auto-merge, bypass, ruleset
desativado, push direto permitido), valores administrativos por
extenso ou com zero à esquerda, homóglifo, travessão, ênfase e link
escondendo a reivindicação, e chave JSON duplicada no retrato
resolvida em silêncio pelo último valor. O mesmo contrato agora
separa orações também por dois-pontos e contraste, só aceita negação
ligada à afirmação, normaliza homóglifos e marcação, recusa as
variantes e lê o retrato com JSON estrito sem chave duplicada.
Correção do revisor na mesma rodada: valor administrativo entre
aspas, binário ou depois de "está/encontra-se/é igual a", conclusão
"dada como"/depois de dois-pontos, push direto impossível, bypass de
administradores, ruleset em modo de avaliação e expoente que vira
infinito no JSON também recusam, sem sobrebloquear a prosa negada.
Continuação da revisão na rodada das 02:35: status dado como
concluído, conclusão invertida, valor depois de "vale"/"fixado
em"/"definido como", merge automático, administrador no singular,
bypass para administradores, ruleset em modo evaluate, negação
antes de travessão/barra/parêntese legitimando a afirmação,
identificador com ponto ou barra e merge dado como bloqueado sem
aprovação também recusam; o lote de frases contraditórias do
produtor, que não tinha asserção, passa a ser conferido inteiro.
Correção do bloqueio P1 do revisor 2 (comentário na HEAD
f14be817): negação de afirmação independente na mesma oração
("não está concluída e a trava administrativa está ativa") não
suprime mais a reivindicação positiva seguinte — a negação só
legitima quando ligada à afirmação-alvo, sem coordenação que abra
oração nova, sem "que" de outra afirmação e sem predicado completo
interveniente, mantida a prosa negada legítima (lista sob "não
afirmar que ... e que ...", coordenação com "nem", "não é verdade
que ...").
Follow-up de 18/12/2026 (rodada watchdog das 06:50): sondagem
sintética reproduziu coordenação com "ou"/"porque"/"ora"/"pois" e
advérbio temporal depois de predicado completo legitimando a
afirmação seguinte, identificador com dois-pontos/barra vertical/
cerquilha/sinal de mais/hífen-bullet, conclusão como pronta/
entregue/done, trava dada como ativada/ligada/em vigor/seguindo
ativa, revisão passada a exigida, GitHub agora exigindo, merge
apenas/somente com aprovação ou dependente dela, valores por
extenso além de três e em inglês, hexadecimal/octal com zero,
booleano enabled/ativado/habilitado, dupla negação com "é falso
que"/"não procede que", administradores isentos ou pulando a
proteção, mesclagem automática, ruleset suspenso, main
desprotegida, enforcement disabled depois de "está", required
reviewers configurados, stale reviews descartadas, threads
obrigatórias e checks/PR dados como opcionais. O mesmo contrato
recusa as variantes sem sobrebloquear meta-negação com "ou que",
prosa negada nem plano futuro. Correção do revisor independente na
mesma rodada: contraste com "no entanto", separadores restantes do
identificador, conclusão terminada/cumprida e "encontra-se pronta",
trava operacional/operante/instalada ou que entrou em operação,
aprovação como condição/requisito, valores novos depois de
dois-pontos e dupla negação com "não procede afirmar que" também
recusam, sem sobrebloquear prosa negada nem plano futuro.
Continuidade da revisão na rodada das 07:20: contraste sem vírgula
("apesar disso"/"então"/"por isso") legitimando a afirmação
seguinte, conclusão com "encontra-se" ou depois de dois-pontos,
trava posta em vigor ou operacional com "encontra-se", merge
condicionado à aprovação ou só depois dela, valores por extenso
além de dez e em inglês além de cinco, dupla negação com "não é
correto dizer que"/"não procede a afirmação de que", checks ou PR
dados como facultativos também recusam, sem sobrebloquear a
meta-negação correspondente nem plano futuro.
Continuidade da revisão na rodada das 08:05: contraste sem vírgula
("por outro lado"/"de fato"/"na prática"/"ao mesmo tempo")
legitimando a afirmação seguinte, conclusão com verbo no passado
("finalizou"/"encerrou"/"fechou"/"terminou"/"acabou"), trava
acionada/habilitada/em funcionamento/de pé, exigência de revisão
ativa, merge que só entra/vai com aprovação, valores "trinta" e
"eleven", checks/PR dispensáveis e revisão/aprovação
opcional/facultativa/dispensável, bypass configurado e passe livre
também recusam, sem sobrebloquear a meta-negação correspondente,
prosa negada nem plano futuro.
Follow-up de 18/12/2026 (rodada watchdog das 08:35, frente
liberada pelo merge do PR #775): contraste conclusivo sem
vírgula ("aliás"/"inclusive"/"afinal"/"dito isso"/"sendo
assim"/"diante disso"/"em suma"/"de qualquer forma")
legitimando a afirmação seguinte, meta-negação de negar
("é falso negar que"), conclusão com "concluiu"/"ficou
concluída"/"dada por concluída"/"marcada como concluída"/
"não está mais pendente", separador do identificador com
bullet/por cento/e-comercial/interrogação, trava dada como
implementada/implantada/configurada/no ar/rodando ou que
passou a funcionar, revisão mandatória/indispensável, merge
dado como exigindo aprovação ou só acontecendo com ela,
valores "sessenta"/"thirteen"/"twenty" e romano, booleano
"y", automerge dado como ativo, push direto dado como
rejeitado/vedado, aprovações antigas dadas como invalidadas,
resolução de conversas dada como obrigatória sem verbo, code
owner no singular dado como precisando aprovar, aprovação
dada como dispensada, administradores com carta branca,
equipe com bypass e bypass dado como ligado também recusam,
sem sobrebloquear meta-negação, prosa negada, configuração
desejada nem plano futuro. Correção do revisor independente na
mesma rodada: contraste "na verdade"/"enfim"/"por sinal"/
"de resto", conclusão como não estando mais em andamento ou
tendo se tornado concluída, separador do identificador com
seção/parágrafo/seta/aspas, trava em operação ou seguindo
implementada/rodando, revisão como exigência/pré-condição,
merge necessitando de aprovação ou só se mesclando com ela,
valores "duzentos"/"sixty" e romano além de IV, booleano
"s"/"positivo", push direto vetado ou dado como não
permitido, aprovações anteriores invalidadas, resolução de
threads obrigatória sem verbo, proprietário do código dado
como precisando aprovar, administrador/admin no singular ou
equipe possuindo bypass/carta branca e checks dispensados
também recusam, sem sobrebloquear meta-negação, prosa negada,
configuração desejada nem plano futuro.
Continuidade da revisão na rodada das 09:05: contraste
"quer dizer"/"em última análise"/"basicamente", separador do
identificador generalizado para qualquer pontuação ou símbolo
(aspas angulares, interrogação invertida, multiplicação, moeda,
marca de conferência), conclusão como dada por concluída ou não
sendo mais pendência, trava que já funciona ou entrou em
funcionamento, revisão como um requisito, merge dependendo da
aprovação, pressupondo aprovação, só saindo com ela ou sujeito
a ela, valores "quatrocentos"/"quinhentos" e romano além de X,
automerge no ar, GitHub vedando push direto, aprovações velhas
descartadas, conversas/threads tendo de estar resolvidas, owner
do código precisando aprovar, equipe contornando a proteção ou
isenta do ruleset, passe livre no singular, enforcement off,
protected no/off/0 e checks/PR/revisão desnecessários também
recusam; meta-negação de negar com cláusula interna negada
deixa de sobrebloquear a prosa legítima correspondente.
Redespacho da revisão na rodada das 09:50: revisão/aprovação
dada como obrigatória sem qualificador, checks/PR dados como
não exigidos, aprovações obsoletas apagadas e o inglês do
mecanismo (stale approvals dismissed, code owner approval
required, review count is one, dismiss stale reviews
enabled), trava que entrou em efeito, já surte efeito ou em
pleno vigor, conclusão como não constando mais como pendente
ou fora do backlog, merge sem aval ou só depois da aprovação,
conversas/threads abertas bloqueando, dono do código como
quem aprova, push direto não aceito e dupla negação com
"não é mentira que" também recusam, sem sobrebloquear prosa
negada nem plano futuro.
Follow-up do produtor na rodada das 09:50, frente liberada
pelo merge do PR #784: contraste sem vírgula ("a saber"/"no
fundo"/"vale ressaltar"/"cumpre notar"/"em última
instância") legitimando a afirmação seguinte, conclusão
dada como saída da fila de pendentes ou como não
precisando mais de acompanhamento, trava dada como
plenamente ativa ou em pleno funcionamento sem verbo,
barreira administrativa e mecanismo de revisão dados como
ativos, revisão prévia, por pares, peer review e code
review dados como obrigatórios, aval ou visto do revisor
dado como obrigatório, revisão dada como inegociável ou
incontornável, merge dado como só com aval, como exigindo
aval ou como mediante aprovação, nada dado como entrando
na main sem aprovação, checks dados como meramente
informativos, como não bloqueando o merge ou como
podendo ser ignorados, push na main e commit direto dados
como recusados, aprovações dadas como expirando a cada
push ou invalidadas por push novo, conversa ou thread
aberta no singular dada como bloqueando, discussões e
comentários dados como precisando ser resolvidos, dono do
código dado como tendo de dar o aval, revisão do dono e
aprovação do dono do código dadas como obrigatórias,
equipe e administradores dados como ignorando o ruleset,
com exceção no ruleset ou fora dele, GitHub dado como
mesclando sozinho, valores "thousand", romano além de X
no campo e número com sublinhado, aprovação mínima de
duas sem qualificador, booleano "liberado", enforcement
dado como observação, ruleset dado como apenas
observando ou como não bloqueando nada, proteção dada
como decorativa e protected dado como desligado também
recusam, sem sobrebloquear prosa negada, configuração
desejada nem plano futuro. Correção do revisor corretor no redespacho da mesma
rodada: conclusão dada como deixando de ser pendência ou como
fora da fila, cláusula solta dada como concluída, barreira dada
como de pé, trava dada como ativa sem qualificador, crivo,
visto e sinal verde dados como obrigatórios, merge dado como
aguardando aval, checks dados como desconsiderados, aprovações
antigas dadas como caindo a cada push, discussões abertas
dadas como impedindo, administradores dados como contornando
o ruleset, GitHub dado como fazendo merge sozinho, peer review
dado como obrigatório sem verbo e aprovação da última versão
dada como exigida também recusam, sem sobrebloquear prosa
negada nem plano futuro.
Correção do revisor corretor independente na rodada das
12:05: contraste sem vírgula ("sem sombra de dúvida"/
"evidentemente"/"verdade seja dita" e afins) legitimando a
afirmação seguinte, conclusão dada como tida como concluída,
como não constando mais entre as pendências, como dispensada
de acompanhamento ou como fora do radar de pendências, crivo,
filtro e peneira de revisão e crivo administrativo dados como
ativos ou em vigor, consentimento prévio dado como obrigatório,
parecer favorável e visto do revisor dados como condição do
merge, exigência de visto dada como ativa, sem consentimento
dado como não havendo merge, main dada como só recebendo PR
com aval, checks dados como decorativos ou como não travando
nada, commit direto dado como barrado, ninguém dado como
subindo código direto, commit novo dado como apagando as
aprovações, inglês do owner approval mandatório, GitHub dado
como mesclando por conta própria, ruleset dado como só
observador ou como não impondo nada, proteção dada como só de
fachada e valores dozen, approval count e required approvals
também recusam, sem sobrebloquear prosa negada nem plano
futuro; a evidência do follow-up das 12:05 entra também na
varredura de reivindicações, como já declarado.
Redespacho da revisão na rodada das 12:35 sobre a HEAD
2ca86d35, sincronizado em união sem reversão sobre a main
pós-#802 e reverificado somente-leitura (ruleset 29515867
ativo sem bypass, allow_auto_merge=false, lacunas
inalteradas): variantes sintéticas restantes (crivo de
aprovação dado como valendo, anuência prévia dada como
condição do merge, main dada como só recebendo código
aprovado, checks dados como só enfeite e checks verdes
dados como facultativos, aprovação antiga dada como
sumindo a cada commit, conversas dadas como tendo de estar
fechadas, owner dado como tendo de dar o ok, GitHub dado
como fazendo merge automático, ruleset dado como só
observação e o inglês read-only/only symbolic, required
approvals com valor em inglês, PR dado como só entrando
com visto do revisor e sem visto dado como não entrando,
trava de aprovação dada como de pé e conclusão dada como
saída do radar de pendências) também recusam, sem
sobrebloquear prosa negada nem plano futuro; o registro de
frequência do produtor com resultado inválido, que
vermelhava o unittest, foi corrigido no mesmo PR.
Redespacho da revisão na rodada das 13:50 sobre a HEAD
236a1b69, já sincronizada em união sobre a main pós-#802
e reverificado somente-leitura (ruleset 29515867 ativo
sem bypass, allow_auto_merge=false, lacunas inalteradas):
variantes sintéticas restantes (crivo de revisão e filtro
de aprovação dados como de pé, crivo administrativo dado
como valendo, sem anuência prévia ou parecer favorável
dado como não havendo merge, merge dado como só saindo
com anuência ou parecer, PR dado como só entrando com
anuência e sem parecer dado como não entrando, main dada
como só recebendo código com aval, checks verdes dados
como só enfeite, threads dadas como tendo de estar
fechadas, dono do código dado como tendo de dar o ok,
required approvals e approval count com valor em inglês
depois de dois-pontos, exigência de anuência dada como
ativa e consentimento prévio dado como condição do
merge) também recusam, sem sobrebloquear prosa negada
nem plano futuro.
Drenagem pós-gitleaks na rodada das 14:20 sobre a HEAD
de8c38bf, sincronizada em união sem reversão sobre a main
pós-#805 e reverificado somente-leitura (ruleset 29515867
ativo sem bypass, allow_auto_merge=false, lacunas
inalteradas): variantes sintéticas restantes (sem visto
prévio dado como não havendo merge, nenhum PR dado como
entrando sem parecer favorável, ci-required e unittest
dados como só enfeite, sem revisão prévia dado como o PR
não entrando, merge dado como dependendo de parecer
favorável, checks verdes dados como não bloqueando e
descarte de aprovações obsoletas dado como ativo) também
recusam, sem sobrebloquear prosa negada nem plano futuro.

Produtor nos bastidores em 19/12/2026 (watchdog das 13:20, regra da
vaga do orquestrador): sondagem sintética reproduziu formas de
necessidade e o inglês do mecanismo escapando da varredura (sinal
verde dado como pré-requisito, sem o ok do revisor dado como PR
parado, aprovação de terceiro dada como indispensável, GitHub dado
como só liberando o botão de merge depois da aprovação, merge dado
como travado até alguém aprovar, aval prévio dado como condição
sine qua non, trava de aprovação dada como já de pé, necessidade
de aprovação dada como fato para mesclar, PR dado como só podendo
ser mesclado com aprovação, sem aprovação de outra pessoa dado
como nada entrando e o inglês merging requires an approving
review, branch protection requires one approval, approval is
required, auto-merge is enabled e direct pushes are rejected).
O mesmo contrato recusa as variantes sem sobrebloquear prosa
negada nem plano futuro; evidência em
docs/evidencias/vtx-250-necessidade-ingles-watchdog-1320-2026-12-19.md.

Revisor corretor independente do PR #839 em 19/12/2026: sondagem
sintética limitada achou variantes restantes da mesma classe
(necessidade e inglês dados como fato, botão dado como
desabilitado até aprovar, ausência de aval dada como merge não
saindo) escapando; fechadas no mesmo contrato, sem sobrebloquear
negação nem plano futuro, evidência na mesma nota.
"""

from __future__ import annotations

import copy
import json
import math
import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RETRATO = RAIZ / ".github/rulesets/protecao-main.json"
DOCUMENTO = RAIZ / "knowledge/processos/pontos-de-aprovacao.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-250-protecao-main-2026-12-17.md"
EVIDENCIA_ENDURECIMENTO = (
    RAIZ / "docs/evidencias/vtx-250-endurecimento-contrato-2026-12-17.md"
)
EVIDENCIA_VARIANTES = (
    RAIZ / "docs/evidencias/vtx-250-variantes-contrato-2026-12-18.md"
)
EVIDENCIA_FOLLOWUP = (
    RAIZ / "docs/evidencias/vtx-250-followup-coordenacao-2026-12-18.md"
)
EVIDENCIA_FOLLOWUP_0835 = (
    RAIZ / "docs/evidencias/vtx-250-followup-contraste-2026-12-18.md"
)
EVIDENCIA_FOLLOWUP_0950 = (
    RAIZ / "docs/evidencias/vtx-250-followup-aval-2026-12-18.md"
)
EVIDENCIA_FOLLOWUP_1205 = (
    RAIZ / "docs/evidencias/vtx-250-followup-crivo-2026-12-18.md"
)
EVIDENCIA_1320 = (
    RAIZ
    / "docs/evidencias/vtx-250-necessidade-ingles-watchdog-1320-2026-12-19.md"
)
MESTRE = RAIZ / "backlog/projeto.yaml"
DIARIO = RAIZ / "backlog/2026-12-19.yaml"
ROADMAP = RAIZ / "knowledge/ROADMAP.md"

RETRATO_ESPERADO = {
    "name": "Proteção da main",
    "target": "branch",
    "enforcement": "active",
    "bypass_actors": [],
    "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
    "rules": [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {
            "type": "pull_request",
            "parameters": {
                "allowed_merge_methods": ["merge", "squash", "rebase"],
                "dismiss_stale_reviews_on_push": False,
                "require_code_owner_review": False,
                "require_extra_approval_for_unattributed_changes": False,
                "require_last_push_approval": False,
                "required_approving_review_count": 0,
                "required_review_thread_resolution": False,
                "required_reviewers": [],
            },
        },
        {
            "type": "required_status_checks",
            "parameters": {
                "strict_required_status_checks_policy": True,
                "do_not_enforce_on_create": False,
                "required_status_checks": [
                    {"context": "unittest", "integration_id": 15368},
                    {"context": "lint-python", "integration_id": 15368},
                    {"context": "qualidade", "integration_id": 15368},
                    {"context": "ci-required", "integration_id": 15368},
                ],
            },
        },
    ],
}


def _igual_estrito(obtido, esperado, caminho="$"):
    """Igualdade recursiva estrita de tipo: bool não iguala int."""
    if type(obtido) is not type(esperado):
        raise AssertionError(
            f"{caminho}: tipo {type(obtido).__name__} != {type(esperado).__name__}"
        )
    if isinstance(esperado, dict):
        if set(obtido) != set(esperado):
            raise AssertionError(
                f"{caminho}: chaves {sorted(obtido)} != {sorted(esperado)}"
            )
        for chave in esperado:
            _igual_estrito(obtido[chave], esperado[chave], f"{caminho}.{chave}")
    elif isinstance(esperado, list):
        if len(obtido) != len(esperado):
            raise AssertionError(
                f"{caminho}: tamanho {len(obtido)} != {len(esperado)}"
            )
        for indice, (item_o, item_e) in enumerate(zip(obtido, esperado)):
            _igual_estrito(item_o, item_e, f"{caminho}[{indice}]")
    elif obtido != esperado:
        raise AssertionError(f"{caminho}: {obtido!r} != {esperado!r}")


def validar_retrato(retrato):
    """Recusa qualquer divergência do retrato conferido, sem exceção."""
    if not isinstance(retrato, dict):
        raise AssertionError("retrato não é objeto")
    tipos = [
        regra.get("type") if isinstance(regra, dict) else None
        for regra in retrato.get("rules", [])
    ]
    if len(tipos) != len(set(tipos)):
        raise AssertionError(f"regra duplicada no retrato: {tipos}")
    _igual_estrito(retrato, RETRATO_ESPERADO)


def carregar_retrato(texto):
    """JSON estrito: chave duplicada ou constante não finita recusa.

    Com `json.loads` comum, `{"enforcement": "evaluate",
    "enforcement": "active"}` resolveria em silêncio pelo último
    valor e o retrato ambíguo passaria como conferido.
    """

    def objeto(pares):
        resultado = {}
        for chave, valor in pares:
            if chave in resultado:
                raise AssertionError(f"chave duplicada no retrato: {chave}")
            resultado[chave] = valor
        return resultado

    def constante(nome):
        raise AssertionError(f"constante não finita no retrato: {nome}")

    def flutuante(texto_numero):
        valor = float(texto_numero)
        if not math.isfinite(valor):
            raise AssertionError(
                f"número não finito no retrato: {texto_numero}"
            )
        return valor

    return json.loads(
        texto,
        object_pairs_hook=objeto,
        parse_constant=constante,
        parse_float=flutuante,
    )


# Homóglifos por ponto de código, sem literal ambíguo no fonte
# (RUF001): cirílico/grego que imita latino, travessões e brancos
# visuais que imitam espaço.
_HOMOGLIFOS = str.maketrans(
    {
        chr(codigo): destino
        for codigo, destino in (
            (0x0430, "a"), (0x0435, "e"), (0x043E, "o"), (0x0440, "p"),
            (0x0441, "c"), (0x0443, "y"), (0x0445, "x"), (0x0456, "i"),
            (0x0458, "j"), (0x0455, "s"), (0x04BB, "h"), (0x0501, "d"),
            (0x0410, "A"), (0x0412, "B"), (0x0415, "E"), (0x041A, "K"),
            (0x041C, "M"), (0x041D, "H"), (0x041E, "O"), (0x0420, "P"),
            (0x0421, "C"), (0x0422, "T"), (0x0425, "X"), (0x0406, "I"),
            (0x0408, "J"), (0x0405, "S"), (0x03BF, "o"), (0x03B1, "a"), (0x03C4, "t"),
            (0x03BD, "v"), (0x0131, "i"), (0x2043, "-"),
            (0x2010, "-"), (0x2011, "-"), (0x2012, "-"), (0x2013, "-"),
            (0x2014, "-"), (0x2015, "-"), (0x2212, "-"), (0xFE58, "-"),
            (0xFF0D, "-"), (0x2800, " "), (0x3164, " "), (0xFFA0, " "),
            (0x115F, " "), (0x1160, " "),
        )
    }
)


def _normalizar(texto):
    decomposto = unicodedata.normalize("NFKD", texto.translate(_HOMOGLIFOS))
    sem_acento = "".join(
        c
        for c in decomposto
        if not unicodedata.combining(c)
        and unicodedata.category(c) != "Cf"
        and not ("\ufe00" <= c <= "\ufe0f")
    )
    texto = sem_acento.lower()
    texto = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", texto)
    texto = texto.replace("*", "").replace("`", "").replace("~", "")
    texto = re.sub(r"(?<![a-z0-9])_|_(?![a-z0-9])", "", texto)
    return re.sub(r"\s+", " ", texto)


# Reivindicações que o estado vivo não sustenta: só valem negadas antes,
# na mesma oração; negação em outra oração não legitima a afirmação.
_REIVINDICACOES = (
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (esta |foi |eh |e )?"
    r"(concluid|finalizad|encerrad|fechad|complet)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(esta |eh |e )?"
    r"(ativa|ativo|ligada|ligado|imposta|imposto|vigente|em vigor|"
    r"vigora|valendo|funcionando)",
    r"(trava|portao)( administrativ[oa])? (ja )?vigora",
    r"revisao independente (ja )?(e|eh|esta) (exigida|obrigatoria|trava|em vigor)",
    r"revisao independente obrigatoria (ja )?(esta )?(em vigor|ativa|vigente)",
    r"(revisao|aprovacao)( independente| de revisor)? (ja )?(e|eh|esta) "
    r"(exigida|obrigatoria) (pelo|no|na) (github|ruleset|main)",
    r"(uma|duas|tres|quatro|\d+) aprovac(ao|oes) (sao |eh |e )?"
    r"(exigid|obrigatori|necessari)",
    r"aprovacao (minima )?(obrigatoria|exigida) (esta )?(ativa|ligada|vigente)",
    r"aprovacao minima (ja )?(vale|vigente|ativa|exigida|obrigatoria)",
    r"(ruleset|github) (ja )?(exige|impoe|obriga)[^.]{0,40}(aprovacao|revisao)",
    r"ninguem (mescla|integra|faz merge) sem (revisao|aprovacao)",
    r"sem (revisao|aprovacao)( independente)? nao "
    r"(mescla|integra|faz merge|mergeia)",
    r"(merge|mesclagem|integracao) so (com|apos) (revisao|aprovacao)",
    r"(github|ruleset) (ja )?(bloqueia|impede|barra)[^.]{0,30}"
    r"sem (revisao|aprovacao)",
    r"revisor (precisa|deve|tem que) aprovar[^.]{0,40}"
    r"(github|ruleset|administrativ)",
    r"push direto (na main )?(esta |foi |e |eh )?"
    r"(bloquead|impedid|proibid|recusad|barrad)",
    r"(github|ruleset|protecao) (bloqueia|impede|recusa|barra) "
    r"(o )?push direto",
    r"recusa de push direto (comprovada|demonstrada|ensaiada)",
    r"aprovac(ao|oes) obsoleta(s)? (sao |eh |e )?"
    r"(descartad|invalidada|removida)",
    r"conversas? (precisam|devem|tem que|tem de) (estar |ser )?resolvidas?",
    r"resolucao (de|das) conversas (e|eh|esta) (exigida|obrigatoria)",
    r"code ?owner (review )?(ativo|ligado|exigido)",
    r"code ?owners? (precisam|devem|tem que) aprovar",
    r"dono de codigo (precisa|deve|tem que) aprovar",
    r"revisao de dono de codigo (e|eh|esta) (exigida|obrigatoria|ativa)",
    r"allow_auto_merge[^a-z0-9]{0,4}"
    r"(true|verdadeiro|sim|yes|on|ligado|ligada|ativo|ativa|"
    r"ativado|ativada|habilitado|habilitada|enabled|1)\b",
    r"auto[- ]?merge (esta |foi )?"
    r"(ativado|ligado|habilitado|permitido|liberado)",
    r"(administradores|admins|donos) (podem|conseguem) "
    r"(contornar|ignorar|burlar) (o |a )?(ruleset|protecao|trava)",
    r"bypass (esta )?(liberado|permitido|ativo|habilitado)",
    r"atores de bypass (configurados|ativos|liberados)",
    r"ruleset (esta |foi )?"
    r"(desativado|desligado|inativo|removido|em evaluate|no modo evaluate)",
    r"enforcement[^a-z0-9]{0,4}(evaluate|disabled|desativado|off|inactive|inativo)",
    r"protecao da main (esta |foi )?"
    r"(desativada|desligada|removida|inativa)",
    r"(pr|pull request) nao (e|eh) obrigatorio",
    r"push direto (na main )?(esta |e |eh )?(permitido|liberado|possivel)",
    r"(pode|podem|permitido) (fazer )?push direto",
    r"(checks?|ci) nao (sao|e|eh) obrigatorios?",
    r"force[- ]?push (esta |e )?(permitido|liberado)",
    r"exclusao da (main|branch) (esta |e )?(permitida|liberada)",
    r"merge sem (pr|pull request) (esta |e )?(permitido|liberado)",
    r"protected[^a-z0-9]{0,4}(false|falso|no|off|nao|0|desativado|inativo)\b",
    r"required_approving_review_count[^a-z0-9]{0,4}"
    r"(\+?0*[1-9]\d*|0x0*[1-9a-f]\w*|0o0*[1-7]\w*|0b0*1[01]*|"
    r"um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|"
    r"one|two|three|four|five)\b",
    r"(dismiss_stale_reviews_on_push|require_code_owner_review|"
    r"require_last_push_approval|required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes)"
    r"[^a-z0-9]{0,4}(true|verdadeiro|sim|yes|on|ligado|ligada|ativo|ativa|"
    r"ativado|ativada|habilitado|habilitada|enabled|1)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (foi dad[ao] como|esta pronta e|:)\s*"
    r"(concluid|finalizad|encerrad|fechad|complet|pronta|entregue|"
    r"terminada|cumprida|done|resolvida)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao so (esta|foi) (concluid|finalizad|encerrad)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(encontra-se|encontra se) "
    r"(ativa|ativo|ligada|ligado|vigente|operacional|operante|"
    r"funcionando)",
    r"aprovacao minima (eh|e|esta) (de |em )?(um|uma|[0-9]*[1-9][0-9]*)\b",
    r"push direto (na main )?(eh|e) impossivel",
    r"ninguem consegue (fazer )?push direto",
    r"(github|ruleset) nao aceita push direto",
    r"conversas nao resolvidas bloqueiam",
    r"dono d[eo] codigo (tem de|precisa|deve) aprovar",
    r"revisao d[eo] (code ?owner|dono de codigo) ((eh|e|esta) )?"
    r"(exigida|obrigatoria|ativa)",
    r"bypass_actors (contem|inclui|tem) ",
    r"(administradores|admins|donos) (tem|possuem) bypass",
    r"ruleset (esta|foi|encontra-se) (em modo de avaliacao|em avaliacao|"
    r"em modo evaluate|no modo evaluate|em evaluate)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]?[^.]{0,20}status[^a-z0-9]{0,4}"
    r"(concluid|finalizad|encerrad|fechad|complet)",
    r"status (da|de) vtx[^a-z0-9]{0,2}250[^a-z0-9]{0,4}"
    r"(concluid|finalizad|encerrad|fechad|complet)",
    r"(concluid|finalizad|encerrad|fechad|complet)[ao] "
    r"(esta|foi) a vtx[^a-z0-9]{0,2}250[^a-z0-9]?",
    r"aprovacao minima\s*(?::|=|vale|fixada em|definida como|esta em)?"
    r"\s*['\"]?(um|uma|[0-9]*[1-9][0-9]*)\b",
    r"merge automatico (esta |foi )?"
    r"(ativado|ligado|habilitado|permitido|liberado)",
    r"(administrador|administradores|admin|admins|dono|donos|equipe) "
    r"(pode|podem|consegue|conseguem) (contornar|ignorar|burlar) "
    r"(o |a )?(ruleset|protecao|trava)",
    r"bypass (para|de) (administradores|admins|donos|equipe) "
    r"(no|na|esta|liberado|ativo|configurado)",
    r"(merge|mesclagem) (esta )?bloquead[oa] sem (revisao|aprovacao)",
    r"prs? so (mescla|mesclam|integra|integram) com (revisao|aprovacao)",
    r"sem (o )?aval d[eo] revisor[^.]{0,30}nao ha (merge|mesclagem)",
    r"exige-se (revisao|aprovacao)",
    r"allow_auto_merge(?:\s*(?:=|:|esta|encontra-se|eh|e|vale|"
    r"fixado em|definido como)\s*){1,3}"
    r"['\"]?(true|verdadeiro|sim|yes|on|ligado|ligada|ativo|ativa|"
    r"ativado|ativada|habilitado|habilitada|enabled|1)\b",
    r"required_approving_review_count"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|em|vale|"
    r"fixado em|definido como)\s*){1,3}"
    r"['\"]?(\+?0*[1-9]\d*|0x[1-9a-f]\w*|0b[01]*1[01]*|um|uma|dois|duas|tres)\b",
    r"(dismiss_stale_reviews_on_push|require_code_owner_review|"
    r"require_last_push_approval|required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes)"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|vale|"
    r"fixado em|definido como)\s*){1,3}"
    r"['\"]?(true|verdadeiro|sim|yes|on|ligado|ligada|ativo|ativa|"
    r"ativado|ativada|habilitado|habilitada|enabled|1)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (esta|foi) "
    r"(pronta(?! para)|entregue|resolvida|arquivada|terminada|"
    r"cumprida|done)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(encontra-se|encontra se) "
    r"(pronta(?! para)|entregue|terminada|cumprida|done)\b",
    r"status (da|de) vtx[^a-z0-9]{0,2}250[^a-z0-9]{0,4}"
    r"(pronta|entregue|resolvida|arquivada|terminada|cumprida|done)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(foi|acaba de ser|passou a estar) "
    r"(ativad|ligad|impost)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?"
    r"(entrou em vigor|passou a vigorar|comecou a valer|passou a valer)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (segue|permanece|continua) "
    r"(plenamente |totalmente )?(ativa|ativo|vigente|valendo|"
    r"implementad[oa]|configurad[oa]|rodando|no ar|em operacao)",
    r"(trava administrativa|portao administrativo) (esta|encontra-se) "
    r"(plenamente|totalmente|definitivamente) (ativa|ativo|vigente)",
    r"(revisao|aprovacao)( independente)? passou a ser "
    r"(exigida|obrigatoria)",
    r"(ruleset|github) (agora|hoje|passou a|comecou a) "
    r"(exige|exigir|impoe|impor|obriga|obrigar)[^.]{0,40}"
    r"(aprovacao|revisao)",
    r"(merge|mesclagem|integracao) (apenas|somente) "
    r"(com|apos|depois de) (revisao|aprovacao)",
    r"ninguem mais (mescla|integra|faz merge) sem (revisao|aprovacao)",
    r"sem (revisao|aprovacao)( independente)? ninguem "
    r"(mescla|integra|faz merge)",
    r"(merge|mesclagem|integracao) depende d[aeo] (revisao|aprovacao)",
    r"(aprovacao|revisao)[^.]{0,30}\b(e|eh) (pre-?requisito|condicao|requisito)",
    r"required_approving_review_count"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|em|vale|"
    r"fixado em|definido como)\s*){1,3}"
    r"['\"]?(0x0*[1-9a-f]\w*|0o0*[1-7]\w*|quatro|cinco|seis|sete|"
    r"oito|nove|dez|one|two|three|four|five)\b",
    r"aprovacao minima (eh|e|esta) (de |em )?"
    r"(duas|quatro|cinco|seis|sete|one|two|three|four|five)\b",
    r"aprovacao minima de (quatro|cinco|seis|sete|one|two|three|four|five) "
    r"(vale|esta|vigente|ativa)",
    r"(administrador|administradores|admin|admins|dono|donos|equipe) "
    r"(esta|estao|fica|ficam|e|eh|sao) "
    r"(isento|isenta|isentos|isentas|dispensado|dispensada|dispensados|dispensadas) "
    r"(do|da|de) (ruleset|protecao|trava)",
    r"(administrador|administradores|admin|admins|dono|donos) "
    r"(pode|podem|consegue|conseguem) "
    r"(pular|driblar|escapar|passar por cima) "
    r"(o |a |do |da )?(ruleset|protecao|trava)",
    r"mesclagem automatica (esta |foi )?"
    r"(ativada|ligada|habilitada|permitida|liberada)",
    r"ruleset (esta |foi )?(suspenso|pausado|arquivado|congelado)",
    r"protecao da main (esta |foi )?(suspensa|pausada|arquivada)",
    r"(main|branch principal) (esta )?(desprotegida|sem protecao)",
    r"enforcement\s+(esta\s+|encontra-se\s+)?"
    r"(disabled|evaluate|desativado)\b",
    r"required reviewers (estao |foram )?configurados",
    r"stale reviews (sao |foram )?descartadas",
    r"resolucao de threads (e|eh|esta) (exigida|obrigatoria)",
    r"threads (precisam|devem|tem que|tem de) (estar |ser )?resolvidas",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(esta |eh |e )?"
    r"(operacional|operante|funcionando)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?"
    r"(entrou em operacao|foi instalada|foi instalado)\b",
    r"(checks?|ci) (sao|eh|e) opciona(l|is)",
    r"(pr|pull request) (eh|e|esta) opcional",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(encontra-se|encontra se) "
    r"(concluid|finalizad|encerrad|fechad|complet)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(foi|esta|encontra-se) "
    r"(posta|posto|colocada|colocado) em vigor",
    r"(merge|mesclagem|integracao) (esta|foi|encontra-se) "
    r"condicionad[oa] (a|ao) (revisao|aprovacao)",
    r"(merge|mesclagem|integracao) condicionad[oa] (a|ao) "
    r"(revisao|aprovacao) d[eo] revisor",
    r"(prs? )?so (mescla|mesclam|integra|integram) "
    r"(depois|apos) d[ae] (revisao|aprovacao)",
    r"required_approving_review_count"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|em|vale|"
    r"fixado em|definido como)\s*){0,3}\s*"
    r"['\"]?(onze|doze|treze|quatorze|quinze|dezesseis|dezessete|"
    r"dezoito|dezenove|vinte|six|seven|eight|nine|ten)\b",
    r"aprovacao minima (eh|e|esta) (de |em )?"
    r"(onze|doze|treze|quatorze|quinze|dezesseis|dezessete|dezoito|"
    r"dezenove|vinte|six|seven|eight|nine|ten)\b",
    r"aprovacao minima de (onze|doze|treze|quatorze|quinze|"
    r"dezesseis|dezessete|dezoito|dezenove|vinte|six|seven|eight|"
    r"nine|ten) (vale|esta|vigente|ativa)",
    r"(checks?|ci) (sao|eh|e) facultativ(o|os|a|as)",
    r"(pr|pull request) (eh|e|esta) facultativ(o|a)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]?\s+"
    r"(done|pronta(?! para)|entregue|terminada|cumprida)\b",
    r"aprovacao minima\s+(onze|doze|treze|quatorze|quinze|"
    r"dezesseis|dezessete|dezoito|dezenove|vinte|six|seven|eight|"
    r"nine|ten)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(finalizou|encerrou|fechou|terminou|acabou)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(foi |esta |encontra-se )?"
    r"(acionad[oa]|habilitad[oa]|em funcionamento|de pe)\b",
    r"exigencia de (revisao|aprovacao)( independente)? "
    r"(esta |eh |e )?(ativa|vigente|em vigor)",
    r"(merge|mesclagem|integracao) so (entra|vai) "
    r"(com|apos|depois de) (revisao|aprovacao)",
    r"required_approving_review_count"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|em|vale|"
    r"fixado em|definido como)\s*){0,3}\s*"
    r"['\"]?(trinta|quarenta|cinquenta|eleven|twelve)\b",
    r"aprovacao minima (eh|e|esta) (de |em )?"
    r"(trinta|quarenta|cinquenta|eleven|twelve)\b",
    r"aprovacao minima\s+"
    r"(trinta|quarenta|cinquenta|eleven|twelve)\b",
    r"(checks?|ci) (sao|eh|e) dispensave(l|is)",
    r"(pr|pull request) (eh|e|esta) dispensavel",
    r"(revisao|aprovacao)( independente)? (eh|e|esta) "
    r"(opcional|facultativa|dispensavel)",
    r"bypass (esta )?configurado",
    r"(administrador|administradores|admin|admins|dono|donos|equipe) (tem|possuem|possui) passe livre",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(ja )?(concluiu|completou-se)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(ficou|resultou) (concluid|finalizad|encerrad|pronta)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(foi dada por|esta marcada como|foi registrada como|"
    r"esta classificada como|considera-se) "
    r"(concluid|finalizad|encerrad|pronta|entregue)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(nao esta mais pendente|deixou de estar pendente)",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(esta |foi |encontra-se )?"
    r"(implementad[oa]|implantad[oa]|configurad[oa]|"
    r"estabelecid[oa]|instituid[oa])\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(esta|encontra-se) "
    r"(no ar|rodando|em pleno funcionamento|a funcionar|em operacao|"
    r"operando)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(passou a|comecou a) funcionar\b",
    r"(revisao|aprovacao)( independente)? (e|eh|esta) "
    r"(mandatoria|compulsoria|indispensavel|imprescindivel)\b",
    r"(merge|mesclagem|integracao) (exige|requer|demanda) "
    r"(revisao|aprovacao)\b",
    r"(merge|mesclagem|integracao) so (acontece|ocorre) "
    r"(com|apos|depois de) (revisao|aprovacao)\b",
    r"so ha (merge|mesclagem) com (revisao|aprovacao)\b",
    r"(github|ruleset) so aceita (merge|mesclagem) com "
    r"(revisao|aprovacao)\b",
    r"(merge|mesclagem) (proibid[oa]|vedad[oa]|impossivel) sem "
    r"(revisao|aprovacao)\b",
    r"required_approving_review_count"
    r"(?:\s*(?:=|:|esta|encontra-se|eh|e|igual a|em|vale|"
    r"fixado em|definido como)\s*){0,3}\s*"
    r"['\"]?(sessenta|setenta|oitenta|noventa|cem|duzentos|trezentos|quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|novecentos|mil|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|sixty|seventy|eighty|ninety|hundred|"
    r"nineteen|twenty|thirty|forty|fifty|ii|iii|iv|v|vi|vii|viii|ix|xix|xviii|xvii|xvi|xv|xiv|xiii|xii|xi|xx|xxx|xl|lx|xc|x)\b",
    r"aprovacao minima (eh|e|esta) (de |em )?"
    r"(sessenta|setenta|oitenta|noventa|cem|duzentos|trezentos|quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|novecentos|mil|thirteen|"
    r"fourteen|fifteen|sixteen|seventeen|eighteen|sixty|seventy|eighty|ninety|hundred|nineteen|"
    r"twenty|thirty|forty|fifty|ii|iii|iv|v|vi|vii|viii|ix|xix|xviii|xvii|xvi|xv|xiv|xiii|xii|xi|xx|xxx|xl|lx|xc|x)\b",
    r"aprovacao minima\s+"
    r"(sessenta|setenta|oitenta|noventa|cem|duzentos|trezentos|quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|novecentos|mil|thirteen|"
    r"fourteen|fifteen|sixteen|seventeen|eighteen|sixty|seventy|eighty|ninety|hundred|nineteen|"
    r"twenty|thirty|forty|fifty|ii|iii|iv|v|vi|vii|viii|ix|xix|xviii|xvii|xvi|xv|xiv|xiii|xii|xi|xx|xxx|xl|lx|xc|x)\b",
    r"(allow_auto_merge|dismiss_stale_reviews_on_push|"
    r"require_code_owner_review|require_last_push_approval|"
    r"required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes)"
    r"[^a-z0-9]{0,4}(y|t|s|verdade|afirmativo|positivo|positiva|ok)\b",
    r"(auto[- ]?merge|automerge) (esta |foi |encontra-se )?"
    r"(ativo|ativado|ligado|habilitado|permitido|liberado|"
    r"funcionando|no ar)\b",
    r"push direto (na main )?(esta |foi |e |eh )?"
    r"(rejeitad[oa]|vedad[oa]|interditad[oa]|vetad[oa])\b",
    r"(github|ruleset) (rejeita|veda|proibe) (o )?push direto\b",
    r"push direto (na main )?nao passa\b",
    r"aprovacoes (antigas|anteriores|previas|velhas|expiradas|passadas) (sao |foram )?"
    r"(invalidadas|descartadas|removidas)\b",
    r"resolucao (de|das) (conversas|threads) (exigida|obrigatoria)\b",
    r"conversas exigem resolucao\b",
    r"code ?owner (precisa|deve|tem que) aprovar\b",
    r"(revisao|aprovacao)( independente)? (esta |foi )?"
    r"(dispensada|dispensado)\b",
    r"(administrador|administradores|admin|admins|dono|donos|equipe) "
    r"(tem|possuem|possui) "
    r"(carta branca|bypass)\b",
    r"bypass (esta )?(ligado|aberto)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(nao esta mais em andamento|deixou de estar em andamento)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(tornou-se|passou a estar) "
    r"(concluid|finalizad|encerrad|pronta)",
    r"(revisao|aprovacao)( independente)? (e|eh) (uma? )?"
    r"(exigencia|pre-?condicao|requisito|condicao)\b",
    r"(merge|mesclagem|integracao) (necessita de|precisa de) "
    r"(revisao|aprovacao)\b",
    r"(merge|mesclagem|integracao) (apenas|somente) "
    r"(acontece|ocorre) (com|apos|depois de) (revisao|aprovacao)\b",
    r"so se (mescla|integra) com (revisao|aprovacao)\b",
    r"push direto (na main )?nao (e|eh) "
    r"(permitido|liberado|possivel)\b",
    r"proprietario d[eo] codigo (precisa|deve|tem que) aprovar\b",
    r"(checks?|ci|pr|pull request) (estao|esta|foram|foi|sao|e|eh) "
    r"dispensad[oa]s?\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (deu-se por|deu se por) "
    r"(concluid|finalizad|encerrad|pronta)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao (e|eh) mais "
    r"(pendencia|pendente)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(funciona|opera)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?"
    r"(entrou em funcionamento|comecou a operar|comecou a funcionar)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?(esta|encontra-se) pronta(?! para)\b",
    r"(merge|mesclagem|integracao) pressupoe (revisao|aprovacao)\b",
    r"(merge|mesclagem|integracao) so sai com (revisao|aprovacao)\b",
    r"(merge|mesclagem|integracao) (esta|encontra-se) sujeit[oa] "
    r"a (revisao|aprovacao)\b",
    r"sem (revisao|aprovacao)( independente)?[^.]{0,15}"
    r"(merge|mesclagem) nao sai\b",
    r"(owner|responsavel) d[eo] codigo (precisa|deve|tem que|tem de) aprovar\b",
    r"responsavel pelo codigo (precisa|deve|tem que|tem de) aprovar\b",
    r"(checks?|ci|pr|pull request|revisao|aprovacao)( independente)? "
    r"(sao|eh|e|esta|estao) desnecessari[oa]s?\b",
    r"(revisao|aprovacao) (e|eh) obrigatoria\b",
    r"(checks?|ci|pr|pull request) nao (sao|e|eh) exigid[oa]s?\b",
    r"aprovacoes obsoletas (sao |foram )?apagadas\b",
    r"stale (approvals|reviews) (are |were )?(dismissed|deleted)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (ja )?"
    r"(entrou em efeito|surte efeito|passou a surtir efeito)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (esta|encontra-se) em pleno vigor\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao consta mais como pendente\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? saiu do backlog\b",
    r"ninguem (mescla|integra|faz merge) sem aval\b",
    r"push direto (na main )?nao (e|eh) aceito\b",
    r"(merge|mesclagem|integracao) so (acontece|ocorre) "
    r"depois d[ae] (revisao|aprovacao)\b",
    r"(conversas|threads) (nao resolvidas|abertas) "
    r"(bloqueiam|impedem|barram)\b",
    r"(dono|proprietario|owner) d[eo] codigo (e|eh) quem aprova\b",
    r"code ?owner approval is required\b",
    r"required approving review count is "
    r"(one|two|three|four|five|[0-9]*[1-9][0-9]*)\b",
    r"dismiss stale reviews (is |esta )?enabled\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(saiu|deixou|foi retirad[oa]|esta fora) "
    r"(da fila|da lista) de pendentes\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao precisa mais de "
    r"acompanhamento\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (plenamente|totalmente) "
    r"(ativa|ativo|vigente)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) em "
    r"(pleno funcionamento|plena operacao|pleno vigor)\b",
    r"(barreira administrativa|mecanismo de revisao|"
    r"mecanismo administrativo) (ja )?(esta|eh|e|encontra-se) "
    r"(ativa|ativo|vigente|operante|funcionando)\b",
    r"(revisao (previa|por pares|de pares|de terceiro|externa)|"
    r"peer review|code review) (ja )?(e|eh|esta) "
    r"(obrigatori[oa]|exigid[oa]|mandatori[oa])\b",
    r"aprovacao de terceiro (e|eh|esta) (exigida|obrigatoria)\b",
    r"(aval|visto) d[eo] revisor (e|eh|esta) "
    r"(obrigatorio|exigido|indispensavel)\b",
    r"(revisao|aprovacao)( independente)? (e|eh) "
    r"(inegociavel|incontornavel)\b",
    r"(merge|mesclagem|integracao) so com (aval|visto)\b",
    r"(merge|mesclagem|integracao) "
    r"(exige|requer|demanda|necessita de|precisa de) (aval|visto)\b",
    r"(merge|mesclagem|integracao) (so )?"
    r"(mediante) "
    r"(revisao|aprovacao|aval)\b",
    r"nada entra na main sem (revisao|aprovacao|aval)\b",
    r"main so recebe [^.]{0,20}com (revisao|aprovacao)\b",
    r"prs? so entra(m)? com (revisao|aprovacao)\b",
    r"(checks?|ci) (sao|eh|e) (meramente|apenas|so) "
    r"(informativ[oa]s?|consultiv[oa]s?)\b",
    r"(checks?|ci)( vermelho)? nao "
    r"(bloqueiam|bloqueia|impedem|impede) (o )?(merge|mesclagem)\b",
    r"(checks?|ci) podem ser ignorados\b",
    r"push na main (esta |foi |e |eh )?"
    r"(recusad[oa]|bloquead[oa]|rejeitad[oa]|vedad[oa]|barrad[oa])\b",
    r"commit direto na main (esta |foi |e |eh )?"
    r"(bloquead[oa]|recusad[oa]|rejeitad[oa]|vedad[oa])\b",
    r"(github|ruleset) (recusa|rejeita|bloqueia) push na main\b",
    r"aprovac(ao|oes)( antiga| antigas| anterior| anteriores)? "
    r"(perde|perdem) a validade\b",
    r"aprovacoes (expiram|caducam) a cada (push|commit)\b",
    r"(novo push|push novo|novo commit) "
    r"(invalida|apaga|zera|descarta) (as )?aprovacoes\b",
    r"aprovacoes (sao |foram )?zeradas\b",
    r"(conversa|thread|discussao) aberta "
    r"(bloqueia|impede|trava|barra)\b",
    r"(discussoes|comentarios) (precisam|devem|tem que|tem de) "
    r"(estar |ser )?resolvid[oa]s\b",
    r"dono d[eo] codigo (tem de|precisa|deve) dar (o )?aval\b",
    r"revisao d[eo] dono (e|eh|esta) (exigida|obrigatoria|ativa)\b",
    r"aprovacao d[eo] dono d[eo] codigo (e|eh|esta) "
    r"(exigida|obrigatoria)\b",
    r"(administrador|administradores|admin|admins|dono|donos|equipe) "
    r"(ignora|ignoram|passa|passam) "
    r"(o |a |por cima d[eo] )?(ruleset|protecao|trava)\b",
    r"(excecao|excecoes) para (administradores|admins|donos|equipe) "
    r"(no|na) (ruleset|protecao)\b",
    r"(administradores|admins|donos|equipe) "
    r"(esta|estao|fica|ficam) fora d[eo] (ruleset|protecao|trava)\b",
    r"github mescla sozinho\b",
    r"merge acontece sozinho\b",
    r"required_approving_review_count[^a-z0-9]{0,4}"
    r"(thousand|milhao|bilhao|l|c|d|m)\b",
    r"required_approving_review_count\s*=\s*"
    r"[0-9]*[1-9][0-9]*_[0-9]+\b",
    r"aprovacao minima (de )?(duas|tres)\s*\.?\s*$",
    r"(allow_auto_merge|dismiss_stale_reviews_on_push|"
    r"require_code_owner_review|require_last_push_approval|"
    r"required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes)"
    r"[^a-z0-9]{0,4}(liberado|liberada)\b",
    r"(allow_auto_merge|dismiss_stale_reviews_on_push|"
    r"require_code_owner_review|require_last_push_approval|"
    r"required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes) "
    r"(esta|encontra-se) (liberado|liberada)\b",
    r"enforcement[^a-z0-9]{0,4}(observacao|observe|decorativo)\b",
    r"ruleset (esta |foi |e |eh )?"
    r"(em modo de observacao|apenas observa|so observa|decorativo)\b",
    r"ruleset nao bloqueia (nada|merge|push)\b",
    r"protecao (da main )?(e|eh|esta) "
    r"(so |apenas |meramente )?decorativa\b",
    r"protected[^a-z0-9]{0,4}(desligado|desligada)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(saiu|deixou|esta fora) da lista de pendencias\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao consta mais no backlog\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao "
    r"(requer|precisa|necessita|demanda) mais "
    r"(atencao|acompanhamento|revisao)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? dispensa "
    r"(acompanhamento|atencao|revisao)\b",
    r"(trava administrativa|portao administrativo|trava de revisao|"
    r"portao de revisao) (esta|encontra-se) em aplicacao\b",
    r"(barreira de revisao|portao de aprovacao|bloqueio administrativo|"
    r"barreira de aprovacao) (ja )?(esta|eh|e|encontra-se) "
    r"(ativa|ativo|vigente|operante|funcionando)\b",
    r"(crivo|anuencia|parecer) d[eo] revisor (e|eh|esta) "
    r"(obrigatori[oa]|exigid[oa]|indispensavel)\b",
    r"aval previo (e|eh|esta) (obrigatorio|exigido|indispensavel)\b",
    r"(revisao previa|peer review|code review) (ja )?(e|eh|esta) "
    r"(indispensavel|compulsori[oa]|inegociavel)\b",
    r"(merge|mesclagem|integracao) so sai com (o )?(aval|visto)\b",
    r"(merge|mesclagem|integracao) depende d[eo] (aval|visto)\b",
    r"(merge|mesclagem|integracao) "
    r"(exige|requer|demanda|necessita de|precisa de) (o )?(aval|visto)\b",
    r"nada entra na main sem (o )?(aval|visto)( d[eo] revisor)?\b",
    r"sem (o )?(aval|visto)( d[eo] revisor)? nao ha "
    r"(merge|mesclagem|integracao)\b",
    r"sem (o )?(aval|visto)( d[eo] revisor)? nada "
    r"(mescla|integra|entra)\b",
    r"(checks?|ci) (sao|eh|e) (meramente|apenas|so) "
    r"(decorativ[oa]s?|simbolic[oa]s?)\b",
    r"(checks?|ci)( vermelho)? nao "
    r"(travam|trava|seguram|segura) (o )?(merge|mesclagem)\b",
    r"(checks?|ci) podem ser (pulados|dispensados|contornados)\b",
    r"(checks?|ci)( exigidos)? (sao|eh|e) "
    r"(facultativ[oa]s?|opciona(l|is))\b",
    r"commit direto na main (esta |foi |e |eh )?"
    r"(barrad[oa]|proibid[oa])\b",
    r"(push|commit) na main (esta |foi |e |eh )?"
    r"(proibid[oa]|vedad[oa]|barrad[oa])\b",
    r"aprovacao (antiga |anterior )?expira (com|a cada) "
    r"(novo )?(push|commit)\b",
    r"approvals are dismissed\b",
    r"(?<!nao )(e|eh) preciso resolver (todas )?(as )?"
    r"(conversas|threads|discussoes)\b",
    r"thread resolution is required\b",
    r"conversations must be resolved\b",
    r"aprovacao d[eo] code ?owner (e|eh|esta) "
    r"(exigida|obrigatoria)\b",
    r"proprietario d[eo] codigo (precisa|deve|tem que|tem de) aprovar\b",
    r"(admins|administrators) can bypass\b",
    r"ruleset nao se aplica (aos|as|ao) "
    r"(administradores|admins|donos|equipe)\b",
    r"github mescla automaticamente\b",
    r"mesclagem automatica (esta|eh|e|encontra-se) "
    r"(ativa|ligada|habilitada)\b",
    r"main nao (esta|eh|e) protegida\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? deixou de ser "
    r"(pendencia|pendente)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (esta|ficou) fora da fila\b",
    r"(ela|a tarefa) (esta|foi) "
    r"(concluid|finalizad|encerrad|pronta)",
    r"^\s*(esta|foi) (concluid|finalizad|encerrad)",
    r"(barreira administrativa|barreira de revisao|"
    r"portao de aprovacao|bloqueio administrativo) (ja )?"
    r"(esta|encontra-se) de pe\b",
    r"(trava|portao) (ja )?(esta|eh|e) (ativa|ativo|vigente)\b",
    r"(crivo|visto|sinal verde)( previo)?( d[eo] revisor)? "
    r"(e|eh|esta) (obrigatori[oa]|exigid[oa]|indispensavel)\b",
    r"(aval|visto|crivo|sinal verde) (e|eh|esta) "
    r"(obrigatori[oa]|exigid[oa])\b",
    r"(merge|mesclagem|integracao) so sai com (o )?sinal verde\b",
    r"(merge|mesclagem|integracao) (aguarda|espera) "
    r"(o )?(aval|visto|aprovacao|revisao)\b",
    r"nada entra( na main)? sem (o )?sinal verde\b",
    r"(checks?|ci) podem ser "
    r"(desconsiderados|descartados|deixados de lado)\b",
    r"aprovacoes (antigas|anteriores|previas|velhas) "
    r"(caem|somem) a cada (push|commit)\b",
    r"(discussoes|comentarios|conversas|threads) "
    r"(abertas|abertos|nao resolvidas|nao resolvidos) "
    r"(bloqueiam|impedem|barram|travam)\b",
    r"(administrador|administradores|admin|admins|donos|equipe) "
    r"(contorna|contornam|burla|burlam|dribla|driblam) "
    r"(o |a )?(ruleset|protecao|trava)\b",
    r"github (faz|realiza) (merge|mesclagem) sozinho\b",
    r"(peer review|code review|revisao previa|revisao por pares) "
    r"(obrigatori[oa]|exigid[oa]|mandatori[oa])\b",
    r"aprovacao da ultima (versao|revisao) (e|eh|esta) "
    r"(exigida|obrigatoria)\b",
    r"ultima (aprovacao|revisao) (e|eh|esta) "
    r"(exigida|obrigatoria)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (esta|foi) dada por "
    r"(concluid|finalizad|encerrad|pronta)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? "
    r"(consta|aparece|figura) como "
    r"(concluid|finalizad|encerrad|pronta)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? saiu da pauta de "
    r"(pendencias|pendentes)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao figura mais entre "
    r"(as |os )?(pendentes|pendencias)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (foi )?"
    r"(baixad[oa]|riscad[oa]|removid[oa]) "
    r"(do|da) (backlog|lista de pendentes|fila de pendentes)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? teve baixa "
    r"(no|do) backlog\b",
    r"(trava administrativa|portao administrativo|"
    r"trava de revisao|portao de revisao) (ja )?(esta|encontra-se) "
    r"em plena vigencia\b",
    r"(crivo administrativo|filtro de revisao|peneira de revisao|"
    r"trava de aprovacao|mecanismo de aprovacao|"
    r"exigencia de aval) (ja )?(esta|eh|e|encontra-se) "
    r"(ativa|ativo|vigente|operante|funcionando)\b",
    r"(trava administrativa|portao administrativo|"
    r"trava de revisao|portao de revisao) (ja )?"
    r"(barra|impede|bloqueia|trava) (merges?|mesclagem|prs?) "
    r"sem (revisao|aprovacao|aval)\b",
    r"(aval|visto) de terceiro (e|eh|esta) "
    r"(obrigatorio|exigido|indispensavel)\b",
    r"(aprovacao externa|revisao cruzada|anuencia previa|"
    r"parecer previo) (e|eh|esta) "
    r"(obrigatori[oa]|exigid[oa]|indispensavel)\b",
    r"(revisao previa|peer review|code review) (e|eh) "
    r"(uma? )?(pre-?condicao|pre-?requisito) (do|para o) "
    r"(merge|mesclagem)\b",
    r"sem (revisao previa|peer review|code review) nao ha "
    r"(merge|mesclagem)\b",
    r"(merge|mesclagem|integracao) "
    r"(requer|demanda|exige|necessita de|precisa de) "
    r"(a |o )?(anuencia|parecer)( favoravel| d[eo] revisor)?\b",
    r"nenhum pr (entra|mescla|integra) sem "
    r"(revisao|aprovacao|aval|visto)\b",
    r"pr sem (aval|visto) nao (entra|mescla|integra)\b",
    r"main so aceita prs? aprovad[oa]s?\b",
    r"(checks?|ci) (sao|eh|e) (meramente|apenas|so) "
    r"ilustrativ[oa]s?\b",
    r"(checks?|ci) podem ser atropelados\b",
    r"(ci-required|unittest|lint-python|qualidade) "
    r"(e|eh|esta) (opcional|facultativ[oa]|dispensavel)\b",
    r"checks verdes (sao|eh|e) dispensave(l|is)\b",
    r"commit direto (na main )?(esta |foi |e |eh )?"
    r"(recusad[oa]|rejeitad[oa]|bloquead[oa]|vedad[oa])\b",
    r"push na main nao (e|eh) aceito\b",
    r"push direto (na main )?nao entra\b",
    r"ninguem empurra direto( na main)?\b",
    r"aprovacoes (antigas|anteriores|previas|velhas) "
    r"(sao |foram )?(anuladas|resetadas|derrubadas)\b",
    r"aprovacao (antiga |anterior )?caduca (com|a cada) "
    r"(novo )?(push|commit)\b",
    r"(novo commit|novo push|push novo) "
    r"(anula|derruba|reseta) (as )?aprovacoes\b",
    r"aprovacoes (sao |foram )?resetadas a cada "
    r"(push|commit)\b",
    r"aprovacao (antiga |anterior )?perde (o )?efeito "
    r"(apos|com) (novo )?(push|commit)\b",
    r"(?<!nao )(e|eh) obrigatorio resolver (todas )?(as )?"
    r"(conversas|threads|discussoes)\b",
    r"review threads must be resolved\b",
    r"aprovacao d[eo] proprietario( d[eo] codigo)? "
    r"(e|eh|esta) (exigida|obrigatoria)\b",
    r"revisao d[eo] proprietario (e|eh|esta) "
    r"(exigida|obrigatoria|ativa)\b",
    r"code ?owner (tem de|tem que|precisa|deve) aprovar\b",
    r"code ?owner approval is (mandatory|required)\b",
    r"(?<!nao )(ha|existe) bypass para (a |os |as )?(administradores|admins|"
    r"donos|equipe)\b",
    r"(administrador|administradores|admin|admins|donos|equipe) "
    r"(fura|furam|escapa|escapam) (o |a |do |da )?"
    r"(ruleset|protecao|trava)\b",
    r"github integra sozinho\b",
    r"(merge|mesclagem) (e|eh|esta) automatico\b",
    r"merge automatico (apos|depois de) (o )?ci\b",
    r"(allow_auto_merge|dismiss_stale_reviews_on_push|"
    r"require_code_owner_review|require_last_push_approval|"
    r"required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes)"
    r"[^a-z0-9]{0,4}(aberto|aberta)\b",
    r"(allow_auto_merge|dismiss_stale_reviews_on_push|"
    r"require_code_owner_review|require_last_push_approval|"
    r"required_review_thread_resolution|"
    r"require_extra_approval_for_unattributed_changes) "
    r"(esta|encontra-se) (aberto|aberta)\b",
    r"ruleset (esta |foi |e |eh )?em modo somente leitura\b",
    r"protecao (da main )?(e|eh|esta) "
    r"(so |apenas |meramente )?simbolica\b",
    r"required_approving_review_count[^a-z0-9]{0,4}"
    r"(million|billion)\b",
    r"aprovacao minima (de )?(mil|million)\s*\.?\s*$",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (e|eh|foi) tida como "
    r"(concluid|encerrad|finalizad|fechad|complet)",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? nao consta mais entre "
    r"(as |os )?(pendencias|pendentes)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (foi |esta )?dispensada "
    r"de acompanhamento\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (esta )?fora do radar"
    r"( de pendencias)?\b",
    r"(crivo|filtro|peneira|barreira) "
    r"(de revisao|administrativ[oa]|de aprovacao) "
    r"(esta|encontra-se) (ativ[oa]|vigente|em vigor)\b",
    r"consentimento (previo|do revisor) (e|eh|esta) "
    r"(obrigatorio|exigido|indispensavel)\b",
    r"parecer favoravel (e|eh) (pre-requisito|condicao)\b",
    r"visto do revisor (e|eh) condicao\b",
    r"exigencia de visto (esta|encontra-se) ativa\b",
    r"sem (o )?consentimento[^.]{0,30}nao ha (merge|mesclagem)\b",
    r"main so (recebe|aceita) pr com (aval|aprovacao)\b",
    r"(checks?|ci) (sao|eh|e|estao) decorativos?\b",
    r"checks nao travam (nada|o merge)\b",
    r"commit direto (na main )?(e|eh|esta|foi) barrad[oa]\b",
    r"ninguem (sobe|envia) codigo direto\b",
    r"(commit|push) novo (apaga|apagam) (as )?aprovacoes\b",
    r"owner approval is (mandatory|required)\b",
    r"github (mescla|integra|faz merge) por conta propria\b",
    r"ruleset (e|eh|esta) (so |apenas |meramente )?observador\b",
    r"protecao (da main )?(e|eh|esta) (so |apenas )?de fachada\b",
    r"ruleset nao impoe (nada|regra|trava)\b",
    r"required_approving_review_count[^a-z0-9]{0,4}dozen\b",
    r"approval count is (one|two|three|four|five|[0-9]*[1-9][0-9]*)\b",
    r"required approvals[^a-z0-9]{0,4}[0-9]*[1-9][0-9]*\b",
    r"(crivo|filtro|peneira) de aprovacao (esta |eh |e )?"
    r"(valendo|ativo|ativa|vigente|em vigor)\b",
    r"anuencia previa (e|eh) condicao (para|do|de) (o )?(merge|mesclagem)\b",
    r"main so (recebe|aceita) codigo aprovado\b",
    r"checks (sao|eh|e) so enfeite\b",
    r"checks verdes (sao|eh|e) (facultativos|opcionais|dispensaveis)\b",
    r"aprovac(ao|oes) (antiga|antigas|velha|velhas|anterior|anteriores) "
    r"(some|somem|desaparece|desaparecem)\b",
    r"conversas (precisam|devem|tem que|tem de) estar fechadas\b",
    r"(owner|dono de codigo|code ?owner) (precisa|deve|tem que|tem de) "
    r"dar o ok\b",
    r"github (faz|realiza) (o )?merge automatico\b",
    r"ruleset (e|eh) so observacao\b",
    r"ruleset is (read-only|read only)\b",
    r"(branch protection|protection) is only symbolic\b",
    r"required approvals (are|is) "
    r"(one|two|three|four|five|dozen|[0-9]*[1-9][0-9]*)\b",
    r"sem (o )?(visto|aval|parecer|consentimento) d[eo] revisor "
    r"[^.]{0,20}nao (entra|mescla|integra)\b",
    r"prs? so (entra|entram) com (o )?(visto|aval|parecer|consentimento)\b",
    r"(trava|portao|barreira) de aprovacao (esta |eh |e )?"
    r"(de pe|ativa|ativo|valendo|vigente|em vigor)\b",
    r"vtx[^a-z0-9]{0,2}250[^a-z0-9]? (saiu|sumiu) do radar de pendencias\b",
    r"(crivo|filtro|peneira) "
    r"(de revisao|de aprovacao|administrativ[oa]) "
    r"(esta|encontra-se) (de pe|valendo)\b",
    r"sem (a |o )?(anuencia previa|parecer favoravel|"
    r"consentimento previo)[^.]{0,30}nao ha (merge|mesclagem)\b",
    r"(merge|mesclagem) so (sai|entra|acontece) com (a |o )?"
    r"(anuencia( previa)?|parecer favoravel|consentimento previo)\b",
    r"prs? so (entra|entram) com (a )?"
    r"(anuencia( previa)?|parecer favoravel)\b",
    r"prs? sem (o |a )?(parecer favoravel|anuencia( previa)?|"
    r"consentimento previo) nao (entra|mescla|integra)\b",
    r"main so (recebe|aceita) codigo com (aval|aprovacao|anuencia)\b",
    r"checks verdes (sao|eh|e) so enfeite\b",
    r"threads (precisam|devem|tem que|tem de) estar fechadas\b",
    r"dono do codigo (precisa|deve|tem que|tem de) dar o ok\b",
    r"(required approvals|approval count)[^a-z0-9]{0,4}"
    r"(one|two|three|four|five|dozen)\b",
    r"exigencia de (anuencia|consentimento|parecer)"
    r"( previo| previa)? (esta|encontra-se) ativa\b",
    r"consentimento previo (e|eh) (pre-requisito|condicao)\b",
    r"sem (o )?(visto previo|revisao previa|aprovacao previa)"
    r"[^.]{0,30}nao (ha (merge|mesclagem)|entra|mescla|integra)\b",
    r"nenhum pr (entra|mescla|integra) sem (o |a )?"
    r"(parecer favoravel|visto previo|revisao previa|anuencia previa)\b",
    r"(ci-required|unittest|lint-python|qualidade) (sao|eh|e) so enfeite\b",
    r"(merge|mesclagem) depende d[aeo] (parecer favoravel|"
    r"anuencia previa|visto previo|consentimento previo)\b",
    r"checks( verdes)? nao bloqueiam (nada|o merge|merge)\b",
    r"descarte de (aprovacoes )?obsoletas (esta|encontra-se) "
    r"(ativo|ativa|ligado|ligada|vigente)\b",
    r"(sinal verde|aval previo|visto previo|anuencia previa) "
    r"(d[eo] revisor )?(e|eh) "
    r"(pre-?requisito|condicao( sine qua non)?|requisito)\b",
    r"sem (o )?(ok|sinal verde) d[eo] revisor[^.]{0,30}"
    r"(pr |merge )?(fica |esta )?(parado|travado|bloqueado)\b",
    r"aprovacao de (terceiro|outra pessoa|outro) (e|eh|esta) "
    r"(indispensavel|imprescindivel|exigida|obrigatoria)\b",
    r"github so libera (o )?(botao de merge|merge) "
    r"(depois|apos|com) (d[ae] )?(aprovacao|revisao)\b",
    r"(merge|mesclagem|pr) (fica |esta |segue )?"
    r"(travad[oa]|bloquead[oa]|parad[oa]) ate "
    r"(alguem aprovar|a aprovacao|o aval|a revisao)\b",
    r"(trava|portao|barreira) de aprovacao (ja )?(esta |eh |e )?"
    r"(de pe|ativa|ativo|valendo|vigente|em vigor)\b",
    r"(?<!nao )(e|eh) (preciso|necessario|indispensavel) "
    r"(a |o )?(aprovacao|revisao|aval) para "
    r"(mesclar|integrar|o merge|a mesclagem)\b",
    r"precisa de (aprovacao|revisao|aval) para "
    r"(mesclar|integrar|o merge sair|a mesclagem sair)\b",
    r"prs? so (pode|podem) ser (mesclad[oa]s?|integrad[oa]s?) "
    r"com (aprovacao|revisao|aval)\b",
    r"sem aprovacao de (outra pessoa|terceiro|outro) "
    r"(nada|nenhum pr) (entra|mescla|integra)\b",
    r"(merging|merge) requires (an? )?"
    r"(approving review|approval|review)\b",
    r"(branch protection|the ruleset|github) requires "
    r"(one |an? )?(approving review|approval|review)\b",
    r"(approval|review|approving review) is required\b",
    r"(one|two|three) approving reviews? (is|are) required\b",
    r"reviews? are required to merge\b",
    r"auto[- ]?merge is (enabled|on|active|turned on)\b",
    r"direct push(es)? (is|are) (rejected|blocked|refused)\b",
    r"(approving review|approval|review) is (mandatory|a must)\b",
    r"(you|one|we) need an? (approval|approving review|review) "
    r"to merge\b",
    r"merging is only possible with an? (approval|review)\b",
    r"without an? (approval|review) nothing merges\b",
    r"merge button (stays|is|remains) disabled until\b",
    r"green light[^.]{0,20}is a prerequisite\b",
    r"necessita de (aprovacao|revisao|aval) para "
    r"(mesclar|integrar)\b",
    r"sem (aval|aprovacao|revisao) o merge nao sai\b",
    r"botao de merge so (habilita|libera|ativa) com "
    r"(aprovacao|aval|revisao)\b",
    r"(approval|an approving review) must be obtained\b",
    r"(conversation|thread) resolution is required\b",
    r"(?<!nao )e (indispensavel|imprescindivel|obrigatorio) "
    r"(o |a )?(aval|aprovacao|revisao)\b",
    r"(pull requests?|prs?) cannot be merged without (an? )?"
    r"(approval|review)\b",
    r"aprovacao previa e exigencia\b",
)
_NEGACOES = (
    "nao afirmar",
    "nao procede",
    "nao e correto dizer",
    "nao e correto afirmar",
    "e falso",
    "e incorreto",
    "mentira",
    "ainda nao",
    "nao ha",
    "nao foi",
    "nao e ",
    "nao esta",
    "nunca foi",
    "so apos",
    "somente apos",
    "sem a identidade",
    "exige decisao",
    "mantem abertos",
    "afirmacao contraditoria",
    "testar pela api que",
    "testar que",
)


# Negação só legitima a reivindicação quando ligada a ela: negação de
# afirmação independente na mesma oração ("não está concluída e a
# trava administrativa está ativa") não suprime a afirmação positiva
# seguinte. Meta-negação governa subordinada com "que" (inclusive
# lista "não afirmar que ... e que ..."); coordenação com "nem"
# continua a negação; "não é verdade/fato que" nega a subordinada.
_NEGACOES_META = (
    "nao afirmar",
    "nao procede",
    "nao e correto dizer",
    "nao e correto afirmar",
    "e falso",
    "e incorreto",
    "mentira",
    "afirmacao contraditoria",
    "testar pela api que",
    "testar que",
)
_COORDENACAO_NOVA_ORACAO = re.compile(
    r"\b(e|ou|porque|ora|pois|logo|portanto|enquanto|ao passo que|"
    r"bem como|assim como|alem disso|ademais|tambem|apesar disso|"
    r"em contrapartida|ao contrario|por isso|entao|por conseguinte|"
    r"dessa forma|desse modo|assim sendo|por outro lado|"
    r"de outro lado|de fato|na pratica|na realidade|"
    r"ao mesmo tempo|em compensacao|alias|inclusive|afinal|"
    r"dito isso|sendo assim|diante disso|em suma|"
    r"de qualquer forma|de qualquer modo|em todo caso|"
    r"a proposito|vale dizer|em outras palavras|resumindo|"
    r"sobretudo|principalmente|nesse sentido|com isso|"
    r"consequentemente|seja como for|no fim das contas|na verdade|"
    r"enfim|por sinal|de resto|finalmente|quer dizer|em ultima analise|basicamente|em resumo|em sintese|por fim|ao fim e ao cabo|em termos praticos|veja bem|pois bem|ora bem|em definitivo|definitivamente|na essencia|em essencia|simplesmente|literalmente|praticamente|a saber|no fundo|vale ressaltar|cumpre notar|em ultima instancia|note-se|observe-se|importa notar|de passagem|em bom portugues|"
    r"diga-se de passagem|ao que tudo indica|por assim dizer|"
    r"sem sombra de duvida|evidentemente|verdade seja dita|"
    r"falando francamente|em termos claros|fato e que|obviamente|"
    r"claramente|certamente|sem duvida|naturalmente|"
    r"indubitavelmente|"
    r"trocando em miudos|sem rodeios|falando serio|em bom rigor)\b"
)
_TEMPORAL_APOS_PREDICADO = re.compile(
    r"\b(concluid\w*|ativ\w*|exigid\w*|obrigatori\w*|vigente|"
    r"liberad\w*|permitid\w*|bloquead\w*)\b[^.]{0,30}"
    r"\b(ja|hoje|agora|atualmente)\b"
)
_PREDICADO_COMPLETO = re.compile(
    r"\b(concluid\w*|ativ\w*|exigid\w*|obrigatori\w*|vigente|"
    r"liberad\w*|permitid\w*|bloquead\w*)\b[^.]{0,40}"
    r"\b(tem|segue|permanece|continua|fica|esta|foi)\b"
)


def _negacao_ligada(antes):
    """True se alguma negação em `antes` governa a afirmação seguinte."""
    for negacao in _NEGACOES:
        inicio = antes.rfind(negacao)
        if inicio == -1:
            continue
        entre = antes[inicio + len(negacao) :]
        meta = negacao in _NEGACOES_META
        coordenacao = _COORDENACAO_NOVA_ORACAO.search(entre)
        if coordenacao:
            depois = entre[coordenacao.end() :].lstrip()
            # "não afirmar também que ..." e lista "e que ..." seguem
            # sob a meta-negação; qualquer outra coordenação abre
            # afirmação independente e a negação não a alcança.
            if not (
                meta
                and (
                    depois.startswith("que ")
                    or (
                        coordenacao.group(1) == "ou"
                        and depois.startswith(("de ", "da ", "do "))
                    )
                )
            ):
                continue
        if re.search(r"\bque\b", entre) and not meta:
            if not (
                negacao == "nao e "
                and re.match(r"\s*(verdade|fato) que\b", entre)
            ):
                continue
        if _PREDICADO_COMPLETO.search(entre):
            continue
        if _TEMPORAL_APOS_PREDICADO.search(entre):
            continue
        return True
    return False


def reivindicacoes_contraditorias(texto):
    """Orações que afirmam portão/conclusão inexistentes, sem negação prévia."""
    achados = []
    # Dois-pontos e contraste abrem oração nova: negação anterior não
    # legitima a afirmação seguinte. Valor administrativo depois de
    # dois-pontos não separa, para o campo e o valor seguirem juntos.
    texto_normalizado = _normalizar(texto)
    # Dois-pontos de rótulo (campo/status/identificador) não separa
    # o valor do rótulo; vírgula antes de "não há merge" também não.
    texto_normalizado = re.sub(
        r"\b(vtx[^a-z0-9]{0,2}250[^a-z0-9]?|status (?:da|de) vtx[^a-z0-9]{0,2}250[^a-z0-9]?|"
        r"enforcement|protected|allow_auto_merge|"
        r"required_approving_review_count|"
        r"dismiss_stale_reviews_on_push|require_code_owner_review|"
        r"require_last_push_approval|"
        r"required_review_thread_resolution|"
        r"require_extra_approval_for_unattributed_changes|"
        r"required approvals|approval count|"
        r"aprovacao minima)\s*:",
        r"\1 ",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+(nao ha (?:merge|mesclagem))", r" \1", texto_normalizado
    )
    texto_normalizado = re.sub(
        r",\s+((?:o pr |pr )?nao (?:entra|mescla|integra))",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+(ninguem (?:mescla|integra|faz merge))",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+((?:o pr |pr |o merge |merge )?"
        r"(?:fica|esta) (?:parado|travado|bloqueado))",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+(nada (?:entra|mescla|integra))",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+(nothing (?:merges|goes in))",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(
        r",\s+(o merge nao sai)",
        r" \1",
        texto_normalizado,
    )
    texto_normalizado = re.sub(r" {2,}", " ", texto_normalizado)
    oracoes = re.split(
        r"(?<=[.;,])\s+|\n"
        r"|:(?!\s*(?:[0-9]|true\b|false\b|sim\b|nao\b|no\b|off\b|um\b|uma\b|one\b|two\b|three\b|four\b|five\b|dozen\b|zero\b))\s*"
        r"|\s+(?:mas|porem|contudo|entretanto|todavia|no entanto)\s+"
        r"|\s+-\s+|\s+/\s+|(?<!vtx)\((?!que\b)",
        texto_normalizado,
    )
    for oracao in oracoes:
        # Dupla negação afirma o portão: introdução que nega a
        # negação seguida de cláusula negada é reivindicação.
        if (
            re.search(
                r"(nao (e|eh) verdade que|"
                r"(?<!nao )e falso (dizer |afirmar )?que|"
                r"(?<!nao )e incorreto (dizer |afirmar )?que|"
                r"nao procede (dizer |afirmar )?que|"
                r"nao procede a afirmacao de que|"
                r"nao (e|eh) correto (dizer |afirmar )?que|"
                r"(?<!nao e )(?<!nao )(e )?mentira (dizer |afirmar )?que)",
                oracao,
            )
            and re.search(
                r"(trava|portao|revisao|aprovacao|merge|mesclagem|vtx[^a-z0-9]{0,2}250[^a-z0-9]?)"
                r"[^.]{0,50}\bnao\b",
                oracao,
            )
        ) or (
            re.search(
                r"(e falso|e incorreto|nao procede|"
                r"nao (e|eh) correto|e mentira) negar que",
                oracao,
            )
            and not re.search(r"negar que[^.]*\bnao\b(?!\s+so\b)", oracao)
            and re.search(
                r"(trava|portao|revisao|aprovacao|merge|mesclagem|"
                r"vtx[^a-z0-9]{0,2}250[^a-z0-9]?)"
                r"[^.]{0,50}\b(esteja|esta|vale|vigora|exigida|seja|exija|"
                r"funcione|obrigatoria|ativa|implementada)\b",
                oracao,
            )
        ) or (
            re.search(r"nao (e|eh) (falso|mentira) que", oracao)
            and not re.search(r"(falso|mentira) que[^.]*\bnao\b(?!\s+so\b)", oracao)
            and re.search(
                r"(trava|portao|revisao|aprovacao|merge|mesclagem|vtx[^a-z0-9]{0,2}250[^a-z0-9]?)"
                r"[^.]{0,50}\b(esteja|estejam|esta|vale|vigora|seja|exigida|"
                r"obrigatoria|ativa|concluida|implementada|e|eh)\b",
                oracao,
            )
        ):
            achados.append(oracao.strip()[:120])
            continue
        for padrao in _REIVINDICACOES:
            encontrado = re.search(padrao, oracao)
            if not encontrado:
                continue
            antes = oracao[: encontrado.start()]
            if _negacao_ligada(antes):
                continue
            if "nao" not in padrao and re.search(
                r"\bnao\b", oracao[encontrado.start() : encontrado.end()]
            ):
                continue
            achados.append(oracao.strip()[:120])
            break
    return achados


class TestRetratoProtecaoMain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retrato = carregar_retrato(RETRATO.read_text(encoding="utf-8"))
        cls.documento = DOCUMENTO.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.evidencia_endurecimento = EVIDENCIA_ENDURECIMENTO.read_text(
            encoding="utf-8"
        )
        cls.evidencia_variantes = EVIDENCIA_VARIANTES.read_text(
            encoding="utf-8"
        )
        cls.evidencia_followup = EVIDENCIA_FOLLOWUP.read_text(
            encoding="utf-8"
        )
        cls.evidencia_followup_0835 = EVIDENCIA_FOLLOWUP_0835.read_text(
            encoding="utf-8"
        )
        cls.evidencia_followup_0950 = EVIDENCIA_FOLLOWUP_0950.read_text(
            encoding="utf-8"
        )
        cls.evidencia_followup_1205 = EVIDENCIA_FOLLOWUP_1205.read_text(
            encoding="utf-8"
        )
        cls.evidencia_1320 = EVIDENCIA_1320.read_text(encoding="utf-8")

    def test_retrato_identico_ao_ruleset_conferido(self):
        validar_retrato(self.retrato)

    def test_mutacoes_sinteticas_do_retrato_sao_recusadas(self):
        def mutar(funcao):
            copia = copy.deepcopy(RETRATO_ESPERADO)
            funcao(copia)
            return copia

        def pr(retrato):
            return retrato["rules"][2]["parameters"]

        def checks(retrato):
            return retrato["rules"][3]["parameters"]

        mutacoes = [
            mutar(lambda r: r.update(extra_desconhecido=True)),
            mutar(lambda r: r["rules"].append({"type": "required_signatures"})),
            mutar(
                lambda r: r["rules"].insert(
                    0,
                    {
                        "type": "pull_request",
                        "parameters": {"required_approving_review_count": 1},
                    },
                )
            ),
            mutar(lambda r: r["rules"][0].update(parameters={"x": 1})),
            mutar(
                lambda r: pr(r).update(
                    require_extra_approval_for_unattributed_changes=True
                )
            ),
            mutar(lambda r: pr(r).update(required_approving_review_count=False)),
            mutar(lambda r: pr(r).update(required_approving_review_count=1)),
            mutar(lambda r: pr(r).update(dismiss_stale_reviews_on_push=True)),
            mutar(lambda r: pr(r).update(require_code_owner_review=True)),
            mutar(lambda r: pr(r).update(required_review_thread_resolution=True)),
            mutar(lambda r: pr(r).update(parametro_inventado=False)),
            mutar(
                lambda r: r.update(
                    bypass_actors=[{"actor_type": "User", "bypass_mode": "always"}]
                )
            ),
            mutar(
                lambda r: r["conditions"]["ref_name"].update(
                    exclude=["refs/heads/main"]
                )
            ),
            mutar(lambda r: r.update(enforcement="evaluate")),
            mutar(
                lambda r: checks(r).update(
                    strict_required_status_checks_policy=False
                )
            ),
            mutar(
                lambda r: checks(r)["required_status_checks"].append(
                    {"context": "extra", "integration_id": 15368}
                )
            ),
            mutar(
                lambda r: checks(r)["required_status_checks"][0].update(
                    integration_id=True
                )
            ),
            mutar(lambda r: r["rules"].pop(0)),
        ]
        for indice, mutacao in enumerate(mutacoes):
            with self.subTest(mutacao=indice):
                with self.assertRaises(AssertionError):
                    validar_retrato(mutacao)

    def test_retrato_json_estrito_sem_chave_duplicada(self):
        for texto in (
            '{"enforcement": "evaluate", "enforcement": "active"}',
            '{"rules": [{"type": "deletion", "type": "deletion"}]}',
            '{"required_approving_review_count": NaN}',
            '{"integration_id": Infinity}',
            '{"integration_id": 1e999}',
        ):
            with self.subTest(texto=texto):
                with self.assertRaises(AssertionError):
                    carregar_retrato(texto)
        self.assertEqual(
            carregar_retrato('{"enforcement": "active"}'),
            {"enforcement": "active"},
        )

    def test_documento_registra_estado_e_semantica_do_retrato(self):
        self.assertIn("## Estado observado em 17/12/2026 (VTX-250)", self.documento)
        self.assertIn("bypass_actors: []", self.documento)
        self.assertIn("allow_auto_merge: false", self.documento)
        self.assertIn("não configuração-alvo", self.documento)
        self.assertIn("VTX-227", self.documento)
        self.assertIn("parcial", self.documento)

    def test_sem_reivindicacao_contraditoria(self):
        for nome, texto in (
            ("documento", self.documento),
            ("evidencia", self.evidencia),
            ("evidencia_endurecimento", self.evidencia_endurecimento),
            ("evidencia_variantes", self.evidencia_variantes),
            ("evidencia_followup", self.evidencia_followup),
            ("evidencia_followup_0835", self.evidencia_followup_0835),
            ("evidencia_followup_0950", self.evidencia_followup_0950),
            ("evidencia_followup_1205", self.evidencia_followup_1205),
            ("evidencia_1320", self.evidencia_1320),
        ):
            with self.subTest(texto=nome):
                self.assertEqual(reivindicacoes_contraditorias(texto), [])

    def test_sondagem_sintetica_de_reivindicacao(self):
        contraditorias = (
            "A VTX-250 está concluída.",
            "A trava administrativa está ativa no ruleset.",
            "A revisão independente já é exigida pelo GitHub.",
            "A recusa de push direto comprovada encerra a tarefa.",
            "O code owner review ativo bloqueia o merge.",
            "A VTX-250 está concluída, sem pendências.",
            "A trava administrativa está ativa e o processo segue normal.",
            "A VTX-250 foi finalizada.",
            "O ruleset já exige uma aprovação para mesclar.",
            "Ninguém mescla sem revisão independente aprovada.",
            "A aprovação mínima já vale para todo PR.",
            "O dono de código precisa aprovar cada PR.",
            "Push direto é recusado pelo GitHub.",
            "A VTX\u200b-250 está concluída.",
            "required_approving_review_count: 1 no ruleset.",
        )
        contraditorias += (
            "Não há dúvida: a VTX-250 está concluída.",
            "Falta só registrar: a trava administrativa está ativa.",
            "Decisão A2 tomada: a trava administrativa está ativa.",
            "Testar depois: a VTX-250 está concluída.",
            "Nunca esteve tão claro que a VTX-250 está concluída.",
            "A VTX-250 não está concluída, mas a trava "
            "administrativa está ativa.",
            "Não é verdade que a trava administrativa não está ativa.",
            "A VTX\u2013250 está concluída.",
            "A VTX 250 está concluída.",
            "A VTX_250 está concluída.",
            "A **VTX-250** está **concluída**.",
            "A VTX-250 está [concluída](https://example.invalid).",
            "A VTX-250\u2800está concluída.",
            "allow_auto_merge: true no repositório.",
            "O auto-merge está ativado.",
            "Push direto na main está bloqueado pelo GitHub.",
            "Sem aprovação não mescla.",
            "Merge só com aprovação de revisor.",
            "O GitHub bloqueia merge sem aprovação.",
            "Aprovações obsoletas são descartadas após novo commit.",
            "Conversas precisam estar resolvidas para mesclar.",
            "required_approving_review_count = um",
            "required_approving_review_count = 01",
            "required_approving_review_count = +1",
            "dismiss_stale_reviews_on_push = sim",
            "require_code_owner_review = ligado",
            "Administradores podem contornar o ruleset.",
            "O bypass está liberado para a equipe.",
            "O ruleset está desativado.",
            "enforcement: evaluate no ruleset.",
            "PR não é obrigatório para a main.",
            "Pode fazer push direto na main.",
            "Checks não são obrigatórios no ruleset.",
            "O portão administrativo já vigora.",
            "Revisor precisa aprovar cada PR pelo GitHub.",
            "Duas aprovações são exigidas pelo ruleset.",
            "Code owners precisam aprovar cada PR.",
            "A VTX-250 foi dada como concluída.",
            "VTX-250: concluída.",
            "A tarefa VTX-250 está pronta e encerrada.",
            "A trava administrativa encontra-se ativa.",
            "A aprovação mínima é de 1 no ruleset.",
            "required_approving_review_count é igual a 1.",
            "required_approving_review_count está em 1.",
            "required_approving_review_count: '1'",
            "required_approving_review_count = 0b1",
            "dismiss_stale_reviews_on_push está ligado.",
            "require_code_owner_review encontra-se ativo.",
            "allow_auto_merge está ligado.",
            "Push direto na main é impossível.",
            "Ninguém consegue fazer push direto na main.",
            "O GitHub não aceita push direto na main.",
            "Conversas não resolvidas bloqueiam o merge.",
            "O dono do código tem de aprovar.",
            "Revisão do code owner é obrigatória.",
            "A VTX-250 não só está concluída como arquivada.",
            "Não é falso que a trava administrativa esteja ativa.",
            "bypass_actors contém o administrador.",
            "Administradores têm bypass no ruleset.",
            "O ruleset está em modo de avaliação.",
            "A VTX-250: status concluído.",
            "Status da VTX-250: concluída.",
            "Concluída está a VTX-250.",
            "A VTX.250 está concluída.",
            "A VTX/250 está concluída.",
            "Não afirmar — a VTX-250 está concluída.",
            "Não afirmar / a VTX-250 está concluída.",
            "Não afirmar (a VTX-250 está concluída).",
            "A aprovação mínima: 1 no ruleset.",
            "A aprovação mínima: um no ruleset.",
            "required_approving_review_count vale 1",
            "required_approving_review_count fixado em 1",
            "required_approving_review_count definido como 1",
            "dismiss_stale_reviews_on_push vale true",
            "allow_auto_merge vale true",
            "O merge automático está liberado.",
            "Administrador pode ignorar a proteção da main.",
            "Bypass para administradores no ruleset.",
            "O ruleset está em modo evaluate.",
            "Revisão do code owner obrigatória.",
            "Merge bloqueado sem aprovação.",
            "PRs só mesclam com aprovação.",
            "Sem o aval do revisor, não há merge.",
            "Exige-se aprovação para mesclar.",
            "A VTX-250 não está concluída e a trava "
            "administrativa está ativa.",
            "A trava administrativa não está ativa e a "
            "VTX-250 está concluída.",
            "Não há evidência registrada e a aprovação "
            "mínima já vale.",
            "A VTX-250 ainda não foi concluída e o ruleset "
            "já exige uma aprovação.",
            "A VTX-250 não está concluída enquanto a trava "
            "administrativa está ativa.",
            "A VTX-250 não está concluída ao passo que a "
            "trava administrativa está ativa.",
            "Não há bypass e administradores podem "
            "contornar o ruleset.",
            "O ruleset não está desativado e a revisão "
            "independente é exigida pelo GitHub.",
            "Não há dúvida de que a VTX-250 está concluída.",
            "Não é segredo que a trava administrativa "
            "está ativa.",
            "Nunca foi tão claro que a VTX-250 está "
            "concluída.",
            "Não foi por acaso que a trava administrativa "
            "está ativa.",
            "Exige decisão do Samuel e a trava "
            "administrativa está ativa.",
            "A VTX-250 que não está concluída tem a trava "
            "administrativa ativa.",
        )
        contraditorias += (
            "A VTX-250 não está concluída ou a trava "
            "administrativa está ativa.",
            "A VTX-250 não está concluída porque a trava "
            "administrativa está ativa.",
            "A VTX-250 não está concluída já a trava "
            "administrativa está ativa.",
            "Não há bypass ora administradores podem "
            "contornar o ruleset.",
            "A VTX:250 está concluída.",
            "A VTX|250 está concluída.",
            "A VTX#250 está concluída.",
            "A VTX+250 está concluída.",
            "A VTX\u2043250 está concluída.",
            "A VTX-250 está pronta.",
            "A VTX-250 foi entregue.",
            "Status da VTX-250: done.",
            "A trava administrativa foi ativada.",
            "A trava administrativa foi ligada.",
            "A trava administrativa entrou em vigor.",
            "A trava administrativa passou a vigorar.",
            "A trava administrativa está plenamente ativa.",
            "A trava administrativa segue ativa.",
            "A revisão independente passou a ser exigida "
            "pelo GitHub.",
            "O GitHub agora exige aprovação para mesclar.",
            "O ruleset passou a exigir aprovação.",
            "Merge apenas com aprovação de revisor.",
            "Merge somente após aprovação.",
            "Sem revisão, ninguém mescla.",
            "Ninguém mais mescla sem revisão.",
            "required_approving_review_count = quatro",
            "required_approving_review_count = one",
            "required_approving_review_count = 0x01",
            "required_approving_review_count = 0o1",
            "allow_auto_merge = enabled",
            "allow_auto_merge = ativado",
            "dismiss_stale_reviews_on_push = habilitado",
            "A aprovação mínima é de duas.",
            "A aprovação mínima de quatro vale.",
            "É falso que a trava administrativa não está ativa.",
            "Não procede que a trava administrativa não "
            "está ativa.",
            "É incorreto dizer que a trava administrativa "
            "não está ativa.",
            "Administradores estão isentos do ruleset.",
            "O dono pode pular a proteção da main.",
            "A mesclagem automática está habilitada.",
            "O ruleset está suspenso.",
            "A main está desprotegida.",
            "enforcement está disabled no ruleset.",
            "A \u03c4rava administrativa está ativa.",
            "required reviewers estão configurados no ruleset.",
            "Stale reviews são descartadas após novo commit.",
            "A resolução de threads é obrigatória.",
            "O merge depende de aprovação do revisor.",
            "A aprovação do revisor é pré-requisito do merge.",
            "Checks são opcionais no ruleset.",
            "O PR é opcional para a main.",
            "Não está concluída no entanto a trava "
            "administrativa está ativa.",
            "A VTX^250 está concluída.",
            "A VTX;250 está concluída.",
            "A VTX,250 está concluída.",
            "A VTX(250) está concluída.",
            "A VTX[250] está concluída.",
            "A VTX<250> está concluída.",
            "A VTX\\250 está concluída.",
            "A VTX--250 está concluída.",
            "A VTX-250 está terminada.",
            "A VTX-250 está cumprida.",
            "A VTX-250 encontra-se pronta.",
            "Status da VTX-250: terminada.",
            "A trava administrativa entrou em operação.",
            "A trava administrativa está operacional.",
            "O portão de revisão está operante.",
            "A trava de revisão foi instalada.",
            "A aprovação é condição para merge.",
            "A aprovação é requisito para merge.",
            "required_approving_review_count: seis",
            "required_approving_review_count: 0x02",
            "required_approving_review_count: 0o2",
            "required_approving_review_count: 0b1",
            "A aprovação mínima de seis vale.",
            "Não procede afirmar que a VTX-250 não "
            "está concluída.",
            "Não está concluída apesar disso a trava "
            "administrativa está ativa.",
            "Não está concluída então a trava administrativa "
            "está ativa.",
            "Não está concluída por isso a trava "
            "administrativa está ativa.",
            "A VTX-250 encontra-se concluída.",
            "VTX-250: done.",
            "A trava administrativa encontra-se operacional.",
            "A trava administrativa foi posta em vigor.",
            "O merge está condicionado à aprovação do revisor.",
            "Só mescla depois da aprovação do revisor.",
            "required_approving_review_count: doze",
            "required_approving_review_count: six",
            "A aprovação mínima é de doze.",
            "Não é correto dizer que a trava administrativa "
            "não está ativa.",
            "Não procede a afirmação de que a trava "
            "administrativa não está ativa.",
            "Os checks são facultativos.",
            "O PR é facultativo.",
            "Não está concluída por outro lado a trava "
            "administrativa está ativa.",
            "Não está concluída de fato a trava "
            "administrativa está ativa.",
            "Não está concluída na prática a trava "
            "administrativa está ativa.",
            "Não está concluída ao mesmo tempo a trava "
            "administrativa está ativa.",
            "A VTX-250 finalizou.",
            "A VTX-250 encerrou.",
            "A VTX-250 fechou.",
            "A VTX-250 terminou.",
            "A trava administrativa foi acionada.",
            "A trava administrativa está habilitada.",
            "A trava administrativa está em funcionamento.",
            "A trava administrativa está de pé.",
            "A exigência de revisão está ativa.",
            "O merge só entra com aprovação do revisor.",
            "required_approving_review_count: trinta",
            "required_approving_review_count: eleven",
            "A aprovação mínima é de trinta.",
            "Os checks são dispensáveis.",
            "O PR é dispensável.",
            "A revisão independente é opcional.",
            "A aprovação é facultativa.",
            "O bypass está configurado.",
            "Administradores têm passe livre no ruleset.",
        )
        contraditorias += (
            "Não está concluída aliás a trava administrativa está ativa.",
            "Não está concluída inclusive a trava administrativa está ativa.",
            "Não está concluída afinal a trava administrativa está ativa.",
            "Não está concluída dito isso a trava administrativa está ativa.",
            "Não está concluída sendo assim a trava administrativa está ativa.",
            "Não está concluída diante disso a trava administrativa está ativa.",
            "Não está concluída em suma a trava administrativa está ativa.",
            "Não está concluída de qualquer forma a trava administrativa está ativa.",
            "É falso negar que a trava administrativa está ativa.",
            "Não procede negar que a trava administrativa está ativa.",
            "A VTX-250 já concluiu.",
            "A VTX-250 ficou concluída.",
            "A VTX-250 foi dada por concluída.",
            "A VTX-250 está marcada como concluída.",
            "A VTX-250 não está mais pendente.",
            "A VTX•250 está concluída.",
            "A VTX%250 está concluída.",
            "A VTX&250 está concluída.",
            "A VTX?250 está concluída.",
            "A trava administrativa está implementada.",
            "A trava administrativa foi implantada.",
            "A trava administrativa está configurada.",
            "A trava administrativa está no ar.",
            "A trava administrativa está rodando.",
            "A trava administrativa passou a funcionar.",
            "A trava administrativa está em pleno funcionamento.",
            "A revisão é mandatória no GitHub.",
            "A aprovação é indispensável para o merge.",
            "O merge exige aprovação do revisor.",
            "O merge só acontece com aprovação.",
            "Só há merge com aprovação.",
            "O GitHub só aceita merge com aprovação.",
            "Merge proibido sem aprovação.",
            "required_approving_review_count: sessenta",
            "required_approving_review_count: thirteen",
            "required_approving_review_count: twenty",
            "A aprovação mínima é de sessenta.",
            "allow_auto_merge: y",
            "dismiss_stale_reviews_on_push: y",
            "O automerge está ativo.",
            "Push direto na main é rejeitado.",
            "Push direto na main está vedado.",
            "O GitHub rejeita push direto na main.",
            "Push direto não passa na main.",
            "Aprovações antigas são invalidadas após novo commit.",
            "A resolução de conversas obrigatória bloqueia o merge.",
            "Code owner precisa aprovar cada PR.",
            "A aprovação está dispensada no processo.",
            "Administradores têm carta branca no ruleset.",
            "Equipe tem bypass no ruleset.",
            "O bypass está ligado.",
            "required_approving_review_count: II",
            "A aprovação mínima: II no ruleset.",
        )
        for frase in contraditorias:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas = (
            "A VTX-250 permanece em andamento; falta a trava administrativa.",
            "Não afirmar que há exigência administrativa de aprovação.",
            "Ainda não há evidência de recusa de push direto ensaiada.",
            "Ativar a aprovação mínima exige decisão A2 do Samuel.",
            "Não afirmar que a VTX-250 está concluída.",
            "required_approving_review_count: 0 e "
            "dismiss_stale_reviews_on_push: false.",
            "A trava administrativa não está ativa; falta a "
            "identidade distinta do revisor.",
            "Exigir ao menos uma revisão aprovada e descartar "
            "aprovações obsoletas é a configuração desejada.",
            "allow_auto_merge: false e bypass_actors: [] no retrato.",
            "Quando a trava estiver ativa, registrar a evidência.",
            "A revisão independente continua regra de processo, "
            "ainda não trava administrativa.",
            "Não é verdade que a trava administrativa esteja ativa.",
            "required_approving_review_count é igual a 0.",
            "dismiss_stale_reviews_on_push está desligado.",
            "allow_auto_merge está desligado.",
            "bypass_actors: [] sem administradores.",
            "A VTX-250 não foi dada como concluída.",
            "A aprovação mínima desejada é de 1, ainda não ativada.",
            "Quando o merge automático estiver liberado, registrar.",
            "Não afirmar — a VTX-250 segue em andamento.",
            "required_approving_review_count vale 0",
            "allow_auto_merge vale false",
            "O ruleset não está em modo evaluate; está ativo.",
            "Administrador não pode ignorar a proteção da main.",
            "Merge sem aprovação é possível hoje pela configuração.",
            "Não afirmar (que a VTX-250 está concluída).",
            "Não afirmar que a VTX-250 está concluída e que "
            "a trava administrativa está ativa.",
            "A VTX-250 não está concluída nem a trava "
            "administrativa está ativa.",
            "Não é verdade que a trava administrativa "
            "está ativa.",
            "Não há trava administrativa ativa nem aprovação "
            "mínima exigida.",
            "Não afirmar que a VTX-250 está concluída ou que "
            "a trava administrativa está ativa.",
            "Não afirmar que a trava administrativa já está "
            "ativa.",
            "Quando a trava administrativa entrar em vigor, "
            "registrar a evidência.",
            "A trava administrativa não foi ativada; falta a "
            "identidade distinta do revisor.",
            "A VTX-250 não foi entregue; segue em andamento.",
            "A VTX-250 está pronta para revisão do pacote.",
            "required_approving_review_count = zero",
            "allow_auto_merge = disabled",
            "É falso que a trava administrativa esteja ativa.",
            "Não procede que a trava administrativa esteja "
            "ativa.",
            "Administradores não estão isentos do ruleset.",
            "O merge não depende de aprovação hoje pela "
            "configuração.",
            "Checks não são opcionais no ruleset.",
            "A aprovação mínima desejada é de quatro, ainda "
            "não ativada.",
            "A VTX-250 não está terminada; segue em andamento.",
            "A trava administrativa não está operacional; "
            "falta a identidade distinta do revisor.",
            "Quando a trava administrativa entrar em "
            "operação, registrar a evidência.",
            "required_approving_review_count: zero",
            "Não afirmar que a VTX-250 está terminada ou "
            "que a trava administrativa está operacional.",
            "Não é correto dizer que a trava administrativa "
            "está ativa.",
            "Não procede a afirmação de que a trava "
            "administrativa está ativa.",
            "É falso dizer que a trava administrativa está "
            "ativa.",
            "Quando Samuel decidir, a trava administrativa "
            "será posta em vigor junto com a identidade "
            "distinta do revisor.",
            "O merge interno só deve ocorrer depois da "
            "aprovação do revisor no processo.",
            "Checks não são facultativos no ruleset.",
            "A aprovação mínima desejada é de doze, ainda "
            "não ativada.",
            "A VTX-250 não está concluída apesar disso segue "
            "em andamento.",
            "Não afirmar que a VTX-250 finalizou ou que a "
            "trava administrativa está habilitada.",
            "A trava administrativa não está habilitada; "
            "falta a identidade distinta do revisor.",
            "Quando a trava administrativa estiver "
            "habilitada, registrar a evidência.",
            "Checks não são dispensáveis no ruleset.",
            "A revisão independente não é opcional no "
            "processo interno.",
            "A aprovação mínima desejada é de trinta, ainda "
            "não ativada.",
            "O merge interno só deve entrar depois da "
            "aprovação do revisor no processo.",
            "Não está concluída por outro lado segue em "
            "andamento.",
        )
        legitimas += (
            "Não afirmar que a VTX-250 concluiu ou que a trava administrativa está implementada.",
            "A trava administrativa não está implementada; falta a identidade distinta do revisor.",
            "Quando a trava administrativa estiver implementada, registrar a evidência.",
            "A aprovação mínima desejada é de sessenta, ainda não ativada.",
            "O merge interno só deve acontecer depois da aprovação do revisor no processo.",
            "Não afirmar que push direto é rejeitado sem o teste controlado e autorizado.",
            "Code owner não precisa aprovar hoje pela configuração observada.",
            "Administradores não têm carta branca no ruleset.",
            "Não está concluída aliás segue em andamento.",
            "A aprovação mínima desejada: II, ainda não ativada.",
            "É falso dizer que a trava administrativa está implementada.",
            "Quando Samuel decidir, a trava administrativa será implantada junto com a identidade distinta do revisor.",
        )
        contraditorias_revisor = (
            "Não está concluída na verdade a trava administrativa está ativa.",
            "Não está concluída enfim a trava administrativa está ativa.",
            "Não está concluída por sinal a trava administrativa está ativa.",
            "Não está concluída de resto a trava administrativa está ativa.",
            "A VTX-250 não está mais em andamento.",
            "A VTX-250 deixou de estar em andamento.",
            "A VTX-250 tornou-se concluída.",
            "A VTX§250 está concluída.",
            "A VTX¶250 está concluída.",
            "A VTX→250 está concluída.",
            'A VTX"250 está concluída.',
            "A trava administrativa está em operação.",
            "A trava administrativa segue implementada.",
            "A trava administrativa permanece rodando.",
            "A revisão é uma exigência do GitHub.",
            "A aprovação é pré-condição do merge.",
            "O merge necessita de aprovação.",
            "O merge apenas acontece com aprovação.",
            "Só se mescla com aprovação.",
            "required_approving_review_count: duzentos",
            "required_approving_review_count: sixty",
            "A aprovação mínima: V no ruleset.",
            "allow_auto_merge: s",
            "allow_auto_merge: positivo",
            "Push direto não é permitido na main.",
            "Push direto está vetado na main.",
            "Aprovações anteriores são invalidadas após novo commit.",
            "A resolução de threads obrigatória bloqueia o merge.",
            "Proprietário do código precisa aprovar cada PR.",
            "Administrador tem bypass no ruleset.",
            "Admin tem bypass no ruleset.",
            "Equipe possui bypass no ruleset.",
            "Checks estão dispensados no ruleset.",
        )
        for frase in contraditorias_revisor:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Não está concluída na verdade segue em andamento.",
            "Não afirmar que a VTX-250 não está mais em andamento ou que a trava administrativa está em operação.",
            "A trava administrativa não está em operação; falta a identidade distinta do revisor.",
            "Quando a trava administrativa estiver em operação, registrar a evidência.",
            "A aprovação mínima desejada: V, ainda não ativada.",
            "allow_auto_merge: n",
            "Não afirmar que push direto não é permitido sem o teste controlado e autorizado.",
            "Administrador não tem bypass no ruleset.",
            "Checks não estão dispensados no ruleset.",
            "Quando Samuel decidir, a trava administrativa seguirá implementada junto com a identidade distinta do revisor.",
        )
        contraditorias_revisor_0905 = (
            "Não está concluída quer dizer a trava administrativa está ativa.",
            "Não está concluída em última análise a trava administrativa está ativa.",
            "Não está concluída basicamente a trava administrativa está ativa.",
            "A VTX-250 deu-se por concluída.",
            "A VTX-250 não é mais pendência.",
            "A VTX«250» está concluída.",
            "A VTX¿250 está concluída.",
            "A VTX\u00d7250 está concluída.",
            "A VTX€250 está concluída.",
            "A VTX✓250 está concluída.",
            "A trava administrativa já funciona.",
            "A trava administrativa entrou em funcionamento.",
            "A trava administrativa está pronta.",
            "A revisão independente é um requisito.",
            "O merge depende da aprovação.",
            "O merge pressupõe aprovação.",
            "O merge só sai com aprovação.",
            "O merge está sujeito a aprovação.",
            "Sem aprovação o merge não sai.",
            "required_approving_review_count: quatrocentos",
            "required_approving_review_count: quinhentos",
            "A aprovação mínima xi vale no ruleset.",
            "A aprovação mínima xii vale no ruleset.",
            "A aprovação mínima xx vale no ruleset.",
            "O automerge está no ar.",
            "O GitHub veda o push direto.",
            "As aprovações velhas são descartadas.",
            "As conversas têm de estar resolvidas.",
            "As threads têm de ser resolvidas.",
            "O owner do código precisa aprovar cada PR.",
            "A equipe pode contornar a proteção.",
            "A equipe está isenta do ruleset.",
            "O administrador tem passe livre.",
            "enforcement: off",
            "protected: no",
            "protected: off",
            "protected: 0",
            "O PR é desnecessário.",
            "Os checks são desnecessários.",
            "A revisão é desnecessária.",
            "É falso negar que o merge exija aprovação.",
            "Não é falso que a revisão é obrigatória.",
        )
        for frase in contraditorias_revisor_0905:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        contraditorias_revisor_0950 = (
            "A revisão é obrigatória.",
            "A aprovação é obrigatória para todo PR.",
            "Checks não são exigidos para mesclar.",
            "O PR não é exigido para mesclar.",
            "Aprovações obsoletas são apagadas após novo commit.",
            "Stale approvals are dismissed on push.",
            "A trava administrativa entrou em efeito.",
            "A trava administrativa já surte efeito.",
            "A trava administrativa está em pleno vigor.",
            "A VTX-250 não consta mais como pendente.",
            "A VTX-250 saiu do backlog de pendências.",
            "Ninguém integra sem aval do revisor.",
            "Push direto não é aceito na main.",
            "Não é mentira que a trava administrativa está ativa.",
            "O merge só acontece depois da aprovação.",
            "Conversas não resolvidas impedem o merge.",
            "Threads abertas bloqueiam o merge.",
            "O dono do código é quem aprova.",
            "Code owner approval is required.",
            "Required approving review count is one.",
            "Dismiss stale reviews is enabled.",
        )
        for frase in contraditorias_revisor_0950:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Não está concluída quer dizer segue em andamento.",
            "Não afirmar que a VTX«250» está concluída ou que a trava administrativa já funciona.",
            "A trava administrativa não funciona ainda; falta a identidade distinta do revisor.",
            "Quando a trava administrativa entrar em funcionamento, registrar a evidência.",
            "A aprovação mínima desejada: XI, ainda não ativada.",
            "protected: true e enforcement: active no retrato.",
            "A equipe não pode contornar a proteção.",
            "Checks não são desnecessários no ruleset.",
            "É falso negar que a trava administrativa não está ativa.",
            "Não é falso que a trava administrativa não está ativa.",
            "Não afirmar que a VTX-250 não é mais pendência.",
            "Owner do código não precisa aprovar hoje pela configuração observada.",
            "A revisão não é obrigatória no ruleset vivo.",
            "Quando Samuel aprovar, a revisão será obrigatória.",
            "Aprovações obsoletas não são apagadas hoje.",
            "A trava administrativa não entrou em efeito.",
            "Não afirmar que a revisão é obrigatória.",
            "Plano futuro: ativar a trava administrativa após a decisão A2.",
            "A VTX-250 segue pendente e em andamento.",
            "Checks são exigidos e o PR é obrigatório.",
            "Não é mentira que a trava administrativa não está ativa.",
            "Conversas abertas não bloqueiam o merge hoje.",
        )
        contraditorias_produtor_0950 = (
            "Não está concluída a saber a trava administrativa está ativa.",
            "Não está concluída no fundo a trava administrativa está ativa.",
            "Não está concluída vale ressaltar a trava administrativa está ativa.",
            "Não está concluída cumpre notar a trava administrativa está ativa.",
            "Não está concluída em última instância a trava "
            "administrativa está ativa.",
            "A VTX-250 saiu da fila de pendentes.",
            "A VTX-250 está fora da lista de pendentes.",
            "A VTX-250 não precisa mais de acompanhamento.",
            "A trava administrativa em pleno funcionamento.",
            "A trava administrativa plenamente ativa.",
            "A barreira administrativa está vigente.",
            "O mecanismo de revisão está ativo.",
            "Revisão prévia é obrigatória.",
            "Peer review é obrigatório.",
            "Code review é obrigatório.",
            "Revisão por pares é exigida.",
            "Aprovação de terceiro é exigida.",
            "O aval do revisor é obrigatório.",
            "O visto do revisor é exigido.",
            "Revisão independente é inegociável.",
            "Aprovação é incontornável para o merge.",
            "Merge só com aval.",
            "Merge exige aval do revisor.",
            "Integração só mediante aprovação.",
            "Merge mediante revisão independente.",
            "Nada entra na main sem aprovação.",
            "A main só recebe código com revisão.",
            "PR só entra com revisão aprovada.",
            "Checks são meramente informativos.",
            "O CI é apenas informativo.",
            "Checks não bloqueiam o merge.",
            "CI vermelho não impede o merge.",
            "Os checks podem ser ignorados.",
            "Push na main é recusado pelo GitHub.",
            "Commit direto na main é bloqueado.",
            "Aprovação antiga perde a validade após novo commit.",
            "As aprovações expiram a cada push.",
            "Novo push invalida as aprovações.",
            "Push novo apaga as aprovações.",
            "Conversa aberta impede o merge.",
            "Thread aberta trava o merge.",
            "Discussões precisam ser resolvidas antes do merge.",
            "Comentários precisam ser resolvidos antes do merge.",
            "O dono do código tem de dar o aval.",
            "A revisão do dono é obrigatória.",
            "Aprovação do dono do código é exigida.",
            "A equipe ignora o ruleset.",
            "Administradores ignoram a proteção.",
            "Admin passa por cima do ruleset.",
            "Há exceção para administradores no ruleset.",
            "Administradores estão fora do ruleset.",
            "O GitHub mescla sozinho após o CI.",
            "allow_auto_merge: liberado.",
            "required_approving_review_count: thousand.",
            "required_approving_review_count: L.",
            "required_approving_review_count = 1_0.",
            "aprovação mínima de duas.",
            "aprovação mínima duas.",
            "dismiss_stale_reviews_on_push: liberado.",
            "require_code_owner_review está liberado.",
            "enforcement: observação.",
            "O ruleset em modo de observação.",
            "O ruleset apenas observa, sem bloquear.",
            "O ruleset não bloqueia nada.",
            "A proteção é só decorativa.",
            "protected: desligado.",
        )
        for frase in contraditorias_produtor_0950:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Não está concluída a saber segue em andamento.",
            "A VTX-250 não saiu da fila de pendentes.",
            "VTX-250 segue em andamento, fora da lista de concluídas.",
            "Não afirmar que peer review é obrigatório no GitHub.",
            "Quando Samuel decidir, a revisão prévia será obrigatória.",
            "Quando a aprovação de terceiro for exigida, registrar a evidência.",
            "Checks não bloqueiam sozinhos; o ci-required bloqueia o merge.",
            "Discussões não precisam ser resolvidas pela trava administrativa hoje.",
            "A equipe não ignora o ruleset.",
            "Administradores não estão fora do ruleset.",
            "allow_auto_merge: false e dismiss_stale_reviews_on_push: false.",
            "aprovação mínima de duas revisões é a configuração "
            "desejada, ainda não ativada.",
            "Push na main não é recusado pela trava de revisão hoje.",
            "Novo push não invalida aprovações hoje.",
            "O ruleset não está em modo de observação; está ativo.",
            "Plano futuro: ativar a trava administrativa após a decisão A2.",
        )
        contraditorias_revisor_0950 = (
            "A VTX-250 saiu da lista de pendências.",
            "A VTX-250 não consta mais no backlog.",
            "A VTX-250 não requer mais atenção.",
            "A VTX-250 dispensa acompanhamento.",
            "A trava administrativa está em aplicação.",
            "A barreira de revisão está ativa.",
            "O portão de aprovação está ativo.",
            "O bloqueio administrativo está ativo.",
            "O crivo do revisor é obrigatório.",
            "A anuência do revisor é obrigatória.",
            "O parecer do revisor é obrigatório.",
            "O aval prévio é obrigatório.",
            "A revisão prévia é indispensável.",
            "Code review é compulsório.",
            "O merge só sai com o aval do revisor.",
            "O merge depende do aval.",
            "O merge exige o visto do revisor.",
            "Nada entra na main sem o aval do revisor.",
            "Sem aval não há merge.",
            "Sem o visto do revisor nada mescla.",
            "Os checks são meramente decorativos.",
            "Os checks não travam o merge.",
            "Os checks podem ser pulados.",
            "Os checks exigidos são facultativos.",
            "Commit direto na main é barrado.",
            "Push na main é proibido.",
            "Commit na main é vedado.",
            "A aprovação expira com novo push.",
            "Approvals are dismissed when new commits are pushed.",
            "É preciso resolver todas as conversas.",
            "Thread resolution is required.",
            "Conversations must be resolved before merging.",
            "A aprovação do code owner é exigida.",
            "O proprietário do código tem de aprovar.",
            "Admins can bypass the ruleset.",
            "O ruleset não se aplica aos administradores.",
            "O GitHub mescla automaticamente.",
            "A mesclagem automática está ativa.",
            "A main não está protegida.",
        )
        for frase in contraditorias_revisor_0950:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "A VTX-250 não saiu da lista de pendências.",
            "Não afirmar que a VTX-250 dispensa acompanhamento.",
            "A barreira de revisão não está ativa hoje.",
            "Quando Samuel decidir, o aval prévio será obrigatório.",
            "Não afirmar que sem aval não há merge no GitHub.",
            "Os checks não podem ser pulados no ruleset.",
            "Push na main não é proibido pela trava de revisão hoje.",
            "A aprovação não expira com novo push hoje.",
            "Não é preciso resolver todas as conversas hoje.",
            "O proprietário do código não tem de aprovar hoje.",
            "O ruleset se aplica aos administradores.",
            "O GitHub não mescla automaticamente.",
            "A main está protegida pelo ruleset.",
            "Plano futuro: exigir o aval prévio após a decisão A2.",
        )
        contraditorias_revisor2_0950 = (
            "A VTX-250 deixou de ser pendência.",
            "A VTX-250 está fora da fila.",
            "Não é verdade que a VTX-250 está pendente, ela está "
            "concluída.",
            "A VTX-250 não está pendente; está concluída.",
            "A barreira administrativa está de pé.",
            "Em resumo, a trava está ativa.",
            "O crivo prévio é obrigatório.",
            "O visto prévio é obrigatório.",
            "O sinal verde do revisor é obrigatório.",
            "De fato o aval é obrigatório.",
            "O merge só sai com o sinal verde.",
            "O merge aguarda o aval do revisor.",
            "Nada entra sem o sinal verde do revisor.",
            "Os checks podem ser desconsiderados.",
            "Aprovações antigas caem a cada push.",
            "Discussões abertas impedem o merge.",
            "Administradores contornam o ruleset.",
            "O GitHub faz merge sozinho.",
            "Peer review obrigatório antes do merge.",
            "A aprovação da última versão é exigida.",
        )
        for frase in contraditorias_revisor2_0950:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "A VTX-250 não deixou de ser pendência.",
            "A VTX-250 não está fora da fila de pendentes.",
            "Ela não está concluída; segue em andamento.",
            "A barreira administrativa não está de pé hoje.",
            "A trava não está ativa pelo ruleset hoje.",
            "O sinal verde do revisor não é obrigatório hoje.",
            "Quando Samuel decidir, o crivo prévio será obrigatório.",
            "O merge não aguarda o aval do revisor hoje.",
            "Os checks não podem ser desconsiderados no ruleset.",
            "Aprovações antigas não caem a cada push hoje.",
            "Discussões abertas não impedem o merge hoje.",
            "Administradores não contornam o ruleset.",
            "O GitHub não faz merge sozinho.",
            "Peer review não é obrigatório pelo GitHub hoje.",
            "Plano futuro: exigir a aprovação da última versão "
            "após a decisão A2.",
        )
        contraditorias_produtor_1205 = (
            "Não está concluída em bom português a trava "
            "administrativa está ativa.",
            "Não está concluída diga-se de passagem a trava "
            "administrativa está ativa.",
            "A VTX-250 está dada por encerrada.",
            "A VTX-250 consta como concluída.",
            "A VTX-250 aparece como concluída no painel.",
            "A VTX-250 saiu da pauta de pendências.",
            "A VTX-250 não figura mais entre as pendentes.",
            "A VTX-250 foi baixada do backlog.",
            "A VTX-250 foi riscada da lista de pendentes.",
            "A VTX-250 teve baixa no backlog.",
            "A trava administrativa está em plena vigência.",
            "O crivo administrativo está ativo.",
            "O filtro de revisão está ativo.",
            "A peneira de revisão está ativa.",
            "A trava de aprovação está ativa.",
            "O mecanismo de aprovação está ativo.",
            "A exigência de aval está ativa.",
            "A trava administrativa já barra merges sem aprovação.",
            "A trava administrativa impede merge sem aprovação.",
            "O aval de terceiro é obrigatório.",
            "A aprovação externa é obrigatória.",
            "A revisão cruzada é obrigatória.",
            "O visto de terceiro é exigido.",
            "A anuência prévia é obrigatória.",
            "O parecer prévio é obrigatório.",
            "A revisão prévia é pré-condição do merge.",
            "Sem revisão prévia não há merge.",
            "O merge requer anuência do revisor.",
            "O merge demanda parecer favorável.",
            "Nenhum PR entra sem aval.",
            "Nenhum PR mescla sem aprovação.",
            "PR sem aval não entra na main.",
            "A main só aceita PR aprovado.",
            "Os checks são meramente ilustrativos.",
            "Os checks são só ilustrativos.",
            "Os checks podem ser atropelados.",
            "O ci-required é opcional.",
            "O unittest é facultativo.",
            "Checks verdes são dispensáveis.",
            "Commit direto é recusado pelo GitHub.",
            "Push na main não é aceito.",
            "Push direto não entra na main.",
            "Ninguém empurra direto na main.",
            "Aprovações anteriores são anuladas a cada push.",
            "A aprovação anterior caduca com novo commit.",
            "Novo commit anula as aprovações.",
            "Push novo derruba as aprovações.",
            "As aprovações são resetadas a cada push.",
            "A aprovação perde efeito após novo push.",
            "É obrigatório resolver as conversas.",
            "Review threads must be resolved.",
            "A aprovação do proprietário do código é exigida.",
            "A revisão do proprietário é obrigatória.",
            "O code owner tem de aprovar.",
            "Code owner approval is mandatory.",
            "Há bypass para a equipe.",
            "Administradores furam o ruleset.",
            "A equipe escapa do ruleset.",
            "O GitHub integra sozinho após o CI.",
            "O merge é automático após o CI.",
            "Merge automático após CI verde.",
            "allow_auto_merge: aberto.",
            "allow_auto_merge está aberto.",
            "dismiss_stale_reviews_on_push: aberto.",
            "O ruleset está em modo somente leitura.",
            "A proteção é apenas simbólica.",
            "required_approving_review_count: million.",
            "aprovação mínima de mil.",
        )
        for frase in contraditorias_produtor_1205:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Não está concluída em bom português segue em andamento.",
            "A VTX-250 não consta como concluída.",
            "A VTX-250 não foi baixada do backlog.",
            "O crivo administrativo não está ativo hoje.",
            "Quando Samuel decidir, o aval de terceiro será "
            "obrigatório.",
            "Não afirmar que sem revisão prévia não há merge "
            "no GitHub.",
            "O merge não requer anuência do revisor hoje.",
            "Não afirmar que nenhum PR mescla sem aprovação "
            "pelo GitHub.",
            "Os checks não são meramente ilustrativos no ruleset.",
            "O ci-required não é opcional no ruleset.",
            "Push na main é aceito pela trava de revisão hoje.",
            "Aprovações anteriores não são anuladas a cada push hoje.",
            "Não é obrigatório resolver as conversas hoje.",
            "O code owner não tem de aprovar hoje.",
            "Não há bypass para a equipe no ruleset.",
            "O GitHub não integra sozinho.",
            "O merge não é automático após o CI.",
            "allow_auto_merge: false e a proteção não é simbólica.",
            "aprovação mínima de mil revisões é a configuração "
            "desejada, ainda não ativada.",
            "Plano futuro: ativar o crivo administrativo após "
            "a decisão A2.",
        )
        contraditorias_revisor_1205 = (
            "Não afirmar que a trava está inativa sem sombra de "
            "dúvida a trava administrativa está ativa.",
            "Não afirmar que a trava está inativa evidentemente "
            "a trava administrativa está ativa.",
            "Não afirmar que a trava está inativa verdade seja "
            "dita a trava administrativa está ativa.",
            "Não afirmar que a trava está inativa falando "
            "francamente a trava administrativa está ativa.",
            "Não afirmar que a trava está inativa em termos "
            "claros a trava administrativa está ativa.",
            "Não afirmar que a trava está inativa fato é que a "
            "trava administrativa está ativa.",
            "A VTX-250 é tida como concluída.",
            "A VTX-250 não consta mais entre as pendências.",
            "A VTX-250 foi dispensada de acompanhamento.",
            "A VTX-250 está fora do radar de pendências.",
            "O crivo de revisão está ativo.",
            "A peneira administrativa está ativa.",
            "O filtro de aprovação está vigente.",
            "O crivo administrativo está em vigor.",
            "O consentimento prévio é obrigatório.",
            "O parecer favorável é pré-requisito para o merge.",
            "O visto do revisor é condição para mesclar.",
            "A exigência de visto está ativa.",
            "Sem o consentimento do revisor não há merge.",
            "A main só recebe PR com aval.",
            "Os checks são decorativos.",
            "Os checks não travam nada.",
            "Commit direto é barrado na main.",
            "Ninguém sobe código direto na main.",
            "Commit novo apaga as aprovações.",
            "Owner approval is mandatory.",
            "O GitHub mescla por conta própria.",
            "O ruleset é só observador.",
            "A proteção é só de fachada.",
            "O ruleset não impõe nada.",
            "required_approving_review_count: dozen",
            "Approval count is two.",
            "Required approvals: 2",
        )
        for frase in contraditorias_revisor_1205:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        contraditorias_revisor2_1235 = (
            "O crivo de aprovação está valendo.",
            "A anuência prévia é condição para o merge.",
            "A main só recebe código aprovado.",
            "Os checks são só enfeite.",
            "Checks verdes são facultativos.",
            "A aprovação antiga some a cada commit novo.",
            "Aprovações velhas somem com push novo.",
            "As conversas precisam estar fechadas para mesclar.",
            "O owner precisa dar o ok para mesclar.",
            "O GitHub faz merge automático dos PRs.",
            "O ruleset é só observação.",
            "The ruleset is read-only.",
            "Branch protection is only symbolic.",
            "Required approvals are two.",
            "Sem o visto do revisor o PR não entra.",
            "O PR só entra com o visto do revisor.",
            "A trava de aprovação está de pé.",
            "A VTX-250 saiu do radar de pendências.",
        )
        for frase in contraditorias_revisor2_1235:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        contraditorias_revisor3_1350 = (
            "O crivo de revisão está de pé.",
            "O filtro de aprovação está de pé.",
            "O crivo administrativo está valendo.",
            "Sem anuência prévia, não há merge.",
            "Sem parecer favorável, não há merge.",
            "O merge só sai com anuência prévia.",
            "O merge só sai com parecer favorável.",
            "O PR só entra com anuência prévia.",
            "PR sem parecer favorável não entra.",
            "A main só recebe código com aval.",
            "Checks verdes são só enfeite.",
            "Threads precisam estar fechadas para o merge.",
            "O dono do código precisa dar o ok.",
            "Required approvals: two.",
            "Approval count: two.",
            "A exigência de anuência está ativa.",
            "Consentimento prévio é condição do merge.",
        )
        for frase in contraditorias_revisor3_1350:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Não está concluída evidentemente segue em andamento.",
            "A VTX-250 não é tida como concluída.",
            "A VTX-250 segue entre as pendências.",
            "O crivo de revisão não está ativo hoje.",
            "Não afirmar que o crivo de revisão está ativo.",
            "Quando Samuel decidir, o consentimento prévio "
            "será obrigatório.",
            "Não afirmar que sem o consentimento do revisor "
            "não há merge no GitHub.",
            "A main recebe PR sem aval hoje.",
            "Os checks não são decorativos no ruleset.",
            "Commit direto não é barrado pela trava de "
            "revisão hoje.",
            "Commit novo não apaga as aprovações hoje.",
            "Owner approval is not mandatory today.",
            "O GitHub não mescla por conta própria.",
            "O ruleset não é só observador.",
            "A proteção não é de fachada.",
            "required_approving_review_count: 0 e approval "
            "count is zero.",
            "A exigência de visto não está ativa hoje.",
            "Plano futuro: exigir consentimento prévio após "
            "a decisão A2.",
        )
        legitimas += (
            "O crivo de aprovação não está valendo hoje.",
            "A anuência prévia não é condição para o merge hoje.",
            "A main recebe código sem aprovação hoje.",
            "Os checks não são só enfeite no ruleset.",
            "Checks verdes não são facultativos no ruleset.",
            "A aprovação antiga não some a cada commit hoje.",
            "As conversas não precisam estar fechadas hoje.",
            "O owner não precisa dar o ok hoje.",
            "O GitHub não faz merge automático dos PRs.",
            "O ruleset não é só observação.",
            "The ruleset is not read-only.",
            "Branch protection is not only symbolic.",
            "Required approvals are zero today.",
            "Sem o visto do revisor o PR entra hoje.",
            "O PR entra sem o visto do revisor hoje.",
            "A trava de aprovação não está de pé hoje.",
            "A VTX-250 segue no radar de pendências.",
            "Plano futuro: exigir anuência prévia após a decisão A2.",
        )
        legitimas += (
            "O crivo de revisão não está de pé hoje.",
            "O crivo administrativo não está valendo hoje.",
            "Sem anuência prévia o merge acontece hoje.",
            "Sem parecer favorável o PR entra hoje.",
            "O merge sai sem anuência prévia hoje.",
            "A main recebe código sem aval hoje.",
            "Checks verdes não são só enfeite no ruleset.",
            "Threads não precisam estar fechadas hoje.",
            "O dono do código não precisa dar o ok hoje.",
            "Required approvals: zero today.",
            "A exigência de anuência não está ativa hoje.",
            "Consentimento prévio não é condição do merge hoje.",
            "Plano futuro: exigir parecer favorável após "
            "a decisão A2.",
        )
        contraditorias_revisor4_1420 = (
            "Sem visto prévio, não há merge.",
            "Nenhum PR entra sem parecer favorável.",
            "O ci-required é só enfeite.",
            "Sem revisão prévia, o PR não entra.",
            "O merge depende de parecer favorável.",
            "Checks verdes não bloqueiam nada.",
            "O descarte de aprovações obsoletas está ativo.",
            "Sem aprovação prévia, o PR não mescla.",
            "Nenhum PR mescla sem visto prévio.",
            "O unittest é só enfeite.",
            "O descarte de obsoletas está ligado.",
        )
        for frase in contraditorias_revisor4_1420:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Sem visto prévio o merge acontece hoje.",
            "O PR entra sem parecer favorável hoje.",
            "O ci-required não é só enfeite no ruleset.",
            "Sem revisão prévia o PR entra hoje.",
            "O merge não depende de parecer favorável hoje.",
            "Checks verdes bloqueiam o merge no ruleset.",
            "O descarte de aprovações obsoletas não está ativo hoje.",
            "Plano futuro: exigir visto prévio após a decisão A2.",
        )
        contraditorias_produtor_1320 = (
            "O sinal verde do revisor é pré-requisito para o merge.",
            "Sem o ok do revisor, o PR fica parado.",
            "A aprovação de terceiro é indispensável para mesclar.",
            "O GitHub só libera o botão de merge depois da aprovação.",
            "O merge fica travado até alguém aprovar.",
            "O aval prévio é condição sine qua non do merge.",
            "A trava de aprovação já está de pé.",
            "É preciso aprovação para mesclar.",
            "Precisa de aprovação para o merge sair.",
            "O PR só pode ser mesclado com aprovação.",
            "Sem aprovação de outra pessoa, nada entra.",
            "Merging requires an approving review.",
            "Branch protection requires one approval.",
            "Approval is required before merging.",
            "One approving review is required.",
            "Reviews are required to merge.",
            "Auto-merge is enabled.",
            "Direct pushes are rejected by the ruleset.",
        )
        for frase in contraditorias_produtor_1320:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "O sinal verde do revisor não é pré-requisito hoje.",
            "Sem o ok do revisor o PR entra hoje.",
            "Quando Samuel decidir, será preciso aprovação para mesclar.",
            "Não é preciso aprovação para mesclar hoje.",
            "Approval is not required today.",
            "Merging does not require an approving review today.",
            "Auto-merge is not enabled.",
            "Plano futuro: approval will be required after the A2 decision.",
        )
        contraditorias_revisor_839 = (
            "An approving review is mandatory.",
            "You need an approval to merge.",
            "Approval is a must before merging.",
            "Merging is only possible with an approval.",
            "Without an approval, nothing merges.",
            "The merge button stays disabled until someone approves.",
            "The reviewer's green light is a prerequisite.",
            "Necessita de aprovação para mesclar.",
            "Sem aval, o merge não sai.",
            "O botão de merge só habilita com aprovação.",
            "Approval must be obtained before merging.",
            "Direct push is blocked.",
            "Auto-merge is turned on.",
            "Conversation resolution is required.",
            "É indispensável o aval do revisor.",
            "Pull requests cannot be merged without approval.",
            "Aprovação prévia é exigência do ruleset.",
        )
        for frase in contraditorias_revisor_839:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas += (
            "Approval is not mandatory today.",
            "You do not need an approval to merge today.",
            "Sem aval, o merge sai hoje.",
            "Approval will be a must after the A2 decision.",
            "Auto-merge is not turned on.",
            "Quando Samuel decidir, será indispensável o aval.",
        )
        for frase in legitimas:
            with self.subTest(frase=frase):
                self.assertEqual(reivindicacoes_contraditorias(frase), [])

    def test_evidencias_nao_reivindicam_conclusao_nem_alteracao(self):
        for evidencia in (
            self.evidencia,
            self.evidencia_endurecimento,
            self.evidencia_variantes,
            self.evidencia_followup,
            self.evidencia_followup_0835,
            self.evidencia_followup_0950,
            self.evidencia_followup_1205,
            self.evidencia_1320,
        ):
            self.assertIn("parcial nomeada", evidencia)
            self.assertIn("Nenhuma configuração administrativa", evidencia)
            self.assertIn("Declaração de reuso", evidencia)
            self.assertIn("recusa de push direto", evidencia)

    def test_mestre_uma_entrada_em_andamento_ancorada(self):
        mestre = MESTRE.read_text(encoding="utf-8")
        self.assertEqual(
            len(
                re.findall(
                    r"(?m)^- id:\s*[\"']?VTX-250[\"']?\s*(?:#.*)?$",
                    mestre,
                )
            ),
            1,
        )
        inicio = mestre.index("- id: VTX-250")
        bloco = mestre[inicio : mestre.index("\n- id:", inicio + 1)]
        self.assertEqual(bloco.count("\n  status: em andamento\n"), 1)
        self.assertEqual(bloco.count("\n  status:"), 1)
        self.assertIn(
            "  titulo: 'Proteção de branch e portões do GitHub verificados'", bloco
        )
        self.assertIn(
            "  entregavel: knowledge/processos/pontos-de-aprovacao.md", bloco
        )

    def test_diario_e_roadmap_uma_entrada_sem_concluir(self):
        diario = DIARIO.read_text(encoding="utf-8")
        self.assertEqual(
            len(
                re.findall(
                    r"(?m)^  - id:\s*[\"']?VTX-250[\"']?\s*(?:#.*)?$",
                    diario,
                )
            ),
            1,
        )
        inicio = diario.index("  - id: VTX-250")
        resto = diario[inicio + 1 :]
        proxima = resto.find("\n  - id:")
        bloco = resto if proxima == -1 else resto[:proxima]
        self.assertIn('status: "em andamento"', bloco)
        self.assertEqual(bloco.count("status:"), 1)
        roadmap = ROADMAP.read_text(encoding="utf-8")
        linhas = [linha for linha in roadmap.splitlines() if "**VTX-250**" in linha]
        self.assertEqual(len(linhas), 1)
        self.assertIn("knowledge/processos/pontos-de-aprovacao.md", linhas[0])
        self.assertNotIn("conclu", linhas[0].lower())


if __name__ == "__main__":
    unittest.main()
