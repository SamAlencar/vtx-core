"""VTX-081: receitas curtas em skills/ só chamam scripts existentes.

Parcial nomeada: as receitas de VTX-078/079/080 entram quando os
scripts do arsenal existirem, após a coleta da VTX-076 (até
2027-01-13). VTX-077 foi cancelada e não gera receita de scaffold.

Endurecimento de 2026-12-17: o contrato descobre o conteúdo de
``skills/`` em vez de conferir só uma lista fixa, valida cada linha
de bloco de comando (só ``python scripts/<existente>.py`` com
argumentos simples) e recusa frontmatter duplicado ou receita longa.
Skill nova fora do índice, comando fora do padrão ou arquivo extra
falham fechado, sem depender de alguém lembrar de atualizar a lista.

Segundo endurecimento de 2026-12-17: existir não basta. Cada receita
só pode mandar os comandos exatos da sua lista permitida (script e
argumentos), porque script existente fora da receita — ou o mesmo
script sem a flag somente-leitura — pode escrever, sincronizar ou
ensaiar rotação sem portão. A prosa também é superfície de instrução:
URL externa, contato, documento formatado, padrão de segredo,
caractere invisível/de controle e link que sai do repositório ou
aponta para arquivo inexistente falham fechado.

Terceiro endurecimento de 2026-12-17: ``_validar_links`` resolvia o
caminho antes de conferir os componentes, então link simbólico
interno (para dentro do próprio repositório) desaparecia na
resolução e passava. A conferência agora caminha os componentes
como escritos, sem resolver antes: qualquer segmento link
simbólico no caminho do link — diretório, arquivo final ou antes de
um ``..`` — falha fechado, assim como alvo percent-encoded, com
fragmento/consulta ou arquivo com mais de um nome (hardlink). A
revisão independente fechou as grafias que escondiam o alvo da
conferência: texto com colchete escapado ou aninhado, definição de
referência em citação/lista ou com tabulação/quebra antes do
destino e HTML além de ``a``/``img`` (``iframe``, ``srcset``,
``form`` e afins). O revisor do follow-up fechou ainda ``>``
dentro de atributo entre aspas, atributos de destino menos
comuns, meta refresh e definição indentada em continuação de
lista ou com tabulação após marcador/citação. A revisão do
follow-up fechou ainda definição após marcadores combinados
(lista dentro de citação, citação dentro de lista, lista
aninhada, checklist e nota de rodapé) e destinos HTML/CSS
menos comuns (``imagesrcset``, ``attributionsrc``,
``definitionURL``/``altimg`` do MathML, ``<style>`` com
``@import``/``url()`` e atributo ``style`` com ``url()``/
``image-set()``). A revisão do follow-up fechou destino em
script inline, manipulador de evento, plugin/applet, SMIL
mirando ``href`` e ``image()`` em CSS. O produtor da rodada
seguinte fechou destino CSS em atributo de apresentação SVG,
SMIL mirando outro atributo de destino, base XML, ``src()``
em CSS, meta de imagem/URL, ``handler`` e folha de estilo
XML. O revisor do follow-up
documental executou a matriz de sondagens sintéticas registrada
pelo produtor (comentários/escapes CSS, entidades e grafias
XML/meta/SMIL) e fechou comentário CSS entre os tokens do
destino (``url/**/(``, ``u/**/rl(``, ``@/**/import``), que
passava; os demais itens já falhavam fechado e os controles
legítimos seguem permitidos. O follow-up seguinte reavaliou
``cross-fade``/``element``/``paint`` com identificador puro:
sem destino externo alcançável (forma inválida ou referência
a elemento/worklet de script já bloqueado), seguem permitidos
sem sobrebloquear citação legítima; a sondagem de variantes
do mesmo mecanismo fechou ``attr()`` tipado como destino
(``attr(data-x url)``/``type(<url>)``, inclusive dentro de
``cross-fade``/``paint``), ``target-counter``/``target-text``/
``target-content``, ``expression()``/``AlphaImageLoader()``
legados, atributo ``resource``/``backgroundImage`` (e SMIL
mirando os dois) e DTD/entidade/notação externa
(``DOCTYPE``/``ENTITY``/``NOTATION`` com ``SYSTEM``/``PUBLIC``
ancorado), sem bloquear ``content:attr()`` comum, doctype
sem identificador externo nem citação em ``title``/``data-``.
O revisor independente fechou ainda ``attr(data-x <image>)``/
``attr(data-x image)``, ``target/**/counter`` e SMIL mirando
atributo de destino com namespace, sem sobrebloquear
``attr(data-url)``/``attr(url)`` como texto, SMIL mirando
``data-*`` nem entidade interna com a palavra ``system``.
O follow-up da rodada das 08:05 fechou variantes restantes
do mesmo mecanismo: ``attr()`` tipado com nome de atributo
com namespace/``--``/dígito e tipo ``src``, o plural
``target-counters()``, instrução ``xml-model`` com ``href``
e meta de destino fora da lista curta (``downloadUrl``,
``logo``, ``og:see_also``, ``article:author``,
``msapplication-badge``/``-notification``), sem bloquear
``attr()`` de texto, ``leader()``/``string()``, fonte local
nem meta de autor/descrição/cor. O revisor independente
fechou ainda ``attr(-nome url)``, instrução de processamento
qualquer com ``href``/``*schema=`` e meta de destino
``audio``/``video``/``link``/``sameAs``/``license``/
``canonical``/``mainEntityOfPage``/``DC.*``, sem bloquear
meta de descrição/palavras-chave/tipo nem ``<?xml?>``.
O follow-up da rodada das 09:05 fechou variantes restantes
do mesmo mecanismo: meta de destino de esquema
(``mainEntity``/``subjectOf``/``citation``/``isBasedOn``/
``archivedAt``/``exampleOfWork``/``workExample``/
``isPartOf``/``hasPart``/``mentions``/``identifier``/
``parentItem``), ``msapplication-task`` e
``apple-itunes-app``, meta com prefixo de destino
(``dc:source``/``dc:relation``/``dc:identifier``,
``music:song``/``album``, ``video:movie``/``series``),
destino RDFa/microdado fora de ``meta`` (``property``/
``itemprop`` com ``content`` em qualquer elemento e
``<data itemprop=... value=...>``), instrução de
processamento com ``url``/``uri``/``location``/``source``
e SMIL mirando ``ping``/``handler``, sem bloquear meta de
autor/descrição/título/tipo/seção, ``msapplication-window``,
RDFa de título, microdado de autor/SKU nem ``<data>`` comum.
A revisão corretora independente do PR #788 fechou variantes
restantes do mesmo mecanismo: valor de ``property``/
``itemprop``/``name`` com vários tokens ou espaço inicial
(``og:title og:image``, ``name image``), propriedade de
destino restante (``seeAlso``/``about``/``isDefinedBy``,
``foaf:homepage``/``depiction``/``page``, ``dc:coverage``,
``schema:about``), portador de valor de microdado
(``time`` com ``datetime``, ``meter``/``progress``/``input``
com ``value``, ``data`` com namespace ou prefixo com
sublinhado, elemento com sublinhado), ``http-equiv``
``Link``/``Content-Location`` e instrução de processamento
com ``target``/``file``/``path``/``link``, sem bloquear
valor multi-token legítimo, data de publicação, avaliação,
``Content-Type``, ``foaf:name`` nem SKU. A continuação da
revisão (rodada das 11:35) fechou ainda ``location``/
``distribution``/``coverage``/``monetization`` de esquema,
recurso Dublin Core (``dc:hasPart``, ``dcterms:replaces`` e
afins), ``foaf:*Homepage``, ``http-equiv``
``Content-Security-Policy``/``P3P``/``Report-To``, instrução
de processamento com ``systemId``/``publicId``/``base``/
``ref``/``include``/``import``/``document`` e SMIL mirando
``content``/``datetime``, sem bloquear nome de entidade
(``provider``/``author``), localidade, ``Cache-Control`` nem
``itemid``/``vocab``. O redespacho da revisão (rodada das
12:05) fechou ainda a forma prefixada das palavras de destino
(``schema:mainEntity``/``citation``/``media``/``thumbnail``/
``photo``/``screenshot``/``mentions``/``archivedAt``/
``encoding``, ``foaf:thumbnail``/``img``), relação de destino
sem prefixo (``partOfSeries``/``memberOf``/``inAlbum``/
``conformsTo``/``replaces``/``requires``/``references``/
``isReplacedBy``), nome de destino (``webhook``/``callback``/
``redirect``/``endpoint``/``destination``), RDFa ``rel``/``rev``
com ``content``/``value``, ``http-equiv``
``Reporting-Endpoints``, instrução de processamento com
atributo de destino restante (``destination``/``endpoint``/
``resource``/``data``/``action``/``manifest``/``srcset``/
``ping`` e afins) e SMIL com namespace ou mirando ``srcset``,
sem bloquear ``schema:name``/``description``, ``dc:title``,
``rel="author"``, SMIL de opacidade com namespace,
``participant`` nem ``department``. O redespacho da revisão
(rodada das 12:35) fechou ainda separador restante entre
tokens de ``property``/``itemprop``/``name``/``rel``/``rev``
(``og:title,og:image``, ``name;image``, ``name/image`` e
prefixo ``.og:image``/``/og:image``), dois-pontos codificado
como entidade no valor (``og&#58;image``, ``og&colon;image``),
destino restante (``target``/``potentialAction``,
``twitter:site``/``creator``, ``al:android:package``),
``http-equiv`` de relatório/cookie (``Set-Cookie``,
``Expect-CT``, ``Public-Key-Pins``, ``NEL``), instrução de
processamento com ``catalog``/``stylesheet`` e SMIL com
elemento hifenizado (``svg-animate``) ou mirando manipulador
de evento (``attributeName="onclick"``), sem bloquear
``og:title,og:description``, ``og:site_name``,
``Content-Type``, ``Cache-Control`` nem SMIL de opacidade.
O redespacho da rodada das 13:50 fechou ainda separador
restante entre tokens (``nome+image``, ``nome#image`` e
prefixo ``+og:image``), ``http-equiv`` de origem/serviço
alternativo (``Alt-Svc``, ``Access-Control-Allow-Origin``,
``Timing-Allow-Origin``, ``Permissions-Policy``), instrução
de processamento com ``host``/``origin``/``server``/``feed``/
``service``/``remote``/``proxy``/``mirror``/``upstream``/
``address``, relação de esquema restante
(``isRelatedTo``/``isSimilarTo``/``additionalType``/
``parentOrganization``/``subOrganization``/``successorOf``/
``predecessorOf``) e ``fb:app_id``/``twitter:domain``, sem
bloquear ``nome+descricao``, ``og:title+og:description``,
``X-Content-Type-Options``, ``Referrer-Policy``, marca nem
``twitter:card``. O redespacho da rodada das 14:20 fechou
ainda separador restante entre tokens (``nome^image``,
``nome&image``, ``nome$image`` e prefixo ``^og:image``),
``http-equiv`` de política/origem restante
(``Document-Policy``, ``Clear-Site-Data``,
``Cross-Origin-*-Policy``, ``Service-Worker-Allowed``,
``Origin-Agent-Cluster``), instrução de processamento com
``domain``/``site``/``portal``/``gateway``/``notify``/
``issuer``/``audience``/``subscriber``, relação
``translationOfWork``/``workTranslation`` e identificador
``fb:pages``/``fb:admins``/``al:ios:app_store_id``, sem
bloquear ``nome^descricao``, ``Content-Language``,
``X-UA-Compatible``, avaliação, patrocinador nem
``twitter:card``. A drenagem pós-gitleaks (PR #805
mesclado) fechou ainda instrução de processamento com
``return``/``reply``/``recipient`` e identificador
``fb:profile_id``/``twitter:site:id``/``creator:id``, sem
bloquear ``profile:first_name``, ``Cache-Control``,
``Referrer-Policy`` nem ``twitter:card``. O redespacho da
rodada das 17:05 (drenagem) fechou ainda separador
tipográfico restante (aspas angulares/tipográficas,
reticências, adaga, seção, parágrafo e largura total
restante), ``http-equiv`` de política restante
(``X-DNS-Prefetch-Control``/``X-XSS-Protection``/
``X-Permitted-Cross-Domain-Policies``/``X-Robots-Tag``/
``Content-Disposition``/``WWW-Authenticate``/
``Proxy-Authenticate``/``Set-Cookie2``/``Frame-Options``),
instrução de processamento com ação/destino restante
(``form``/``submit``/``upload``/``download``/``fetch``/
``connect``/``subscribe``/``publish``/``forward``/
``relay``/``bridge``/``broker``) e meta de geo/
identificador (``geo``/``address``/``openingHours``/
``latitude``/``longitude``/``postalCode``/
``streetAddress``/``hasMenu``/``isbn``/``issn``/``doi``/
``gtin``, inclusive prefixado), sem bloquear
``nome\u00abdescricao``, ``geography``, ``doing``,
``addressLocality`` nem ``X-Content-Type-Options``.
O redespacho
da rodada das 16:35 (drenagem) fechou ainda separador
tipográfico/de largura total entre tokens
(``nome·image``, ``nome•image``, ``nome—image``,
dois-pontos de largura total, crase e ``<``/``>``), ``http-equiv``
``Onion-Location``/``Feature-Policy``/
``Strict-Transport-Security``/``X-Frame-Options``/
``Access-Control-Allow-*``/``Origin-Trial``, instrução
de processamento com ``route``/``channel``/``queue``/
``topic``/``stream``/``socket``/``connection``/
``listener``/``consumer``/``checkout``/``payment``/
``login``/``account`` e meta de mapa/reserva/contato
(``hasMap``/``map``/``contactPoint``/``booking``/
``offers``/``breadcrumb``/``webPage``/
``containedInPlace``/``venue``/``telephone``/``email``),
sem bloquear ``nome·descricao``, ``default-style``,
``Content-Type``/``Content-Language``, avaliação,
patrocinador nem autor/descrição.
"""
from __future__ import annotations

import html
import re
import tempfile
import unicodedata
import unittest
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / "skills"
RECEITAS = (
    "partida-e-contexto",
    "verificacao-rapida",
    "validacao-documental",
    "medicao-de-uso",
)
SCRIPTS_FUTUROS = (
    "scripts/arsenal/revisao.py",
    "scripts/arsenal/seguranca.py",
    "scripts/arsenal/prontidao_deploy.py",
    "scripts/arsenal/scaffold.py",
)
PROIBIDOS = (
    "curl ",
    "wget ",
    "sudo",
    "rm -rf",
    "rm -fr",
    "bash -c",
    "sh -c",
    "python -c",
    "python -m",
    "eval ",
    "chmod ",
    "git push",
    "--no-verify",
    "--force",
    "pip install",
    "pip3 install",
    "npm install",
    "npm i ",
    "yarn add",
    "pnpm add",
)
_CITACAO_SCRIPT = re.compile(r"scripts/[\w./-]+")
_COMANDO = re.compile(
    r"^python (scripts/[\w./-]+\.py)((?: [A-Za-z0-9_./:=@-]+)*)$"
)
_ARGUMENTO = re.compile(r"^(--[a-z][a-z0-9-]*|[A-Za-z0-9][\w./-]*)$")
_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Lista permitida por receita: script existente fora daqui não entra,
# e argumento livre não entra. Só o id da tarefa e as datas da coleta
# variam, nos formatos exatos abaixo.
COMANDOS_PERMITIDOS: dict[str, tuple[re.Pattern[str], ...]] = {
    "partida-e-contexto": (
        re.compile(r"^python scripts/doctor\.py$"),
        re.compile(r"^python scripts/partida\.py --check-only$"),
        re.compile(r"^python scripts/proxima_tarefa\.py$"),
        re.compile(r"^python scripts/pacote_contexto\.py VTX-[0-9]+$"),
    ),
    "verificacao-rapida": (
        re.compile(r"^python scripts/verificar\.py --base main$"),
    ),
    "validacao-documental": (
        re.compile(r"^python scripts/validar_backlog\.py$"),
        re.compile(r"^python scripts/verificar_links\.py$"),
        re.compile(r"^python scripts/validar_index\.py$"),
        re.compile(r"^python scripts/validar_catalogo\.py$"),
        re.compile(r"^python scripts/gerar_roadmap\.py$"),
    ),
    "medicao-de-uso": (
        re.compile(
            r"^python scripts/arsenal/medir_uso\.py --formato markdown$"
        ),
        re.compile(
            r"^python scripts/arsenal/medir_uso\.py "
            r"--inicio [0-9]{4}-[0-9]{2}-[0-9]{2} "
            r"--fim [0-9]{4}-[0-9]{2}-[0-9]{2}$"
        ),
    ),
}
COMANDOS_ESPERADOS: dict[str, list[str]] = {
    "partida-e-contexto": [
        "python scripts/doctor.py",
        "python scripts/partida.py --check-only",
        "python scripts/proxima_tarefa.py",
        "python scripts/pacote_contexto.py VTX-081",
    ],
    "verificacao-rapida": ["python scripts/verificar.py --base main"],
    "validacao-documental": [
        "python scripts/validar_backlog.py",
        "python scripts/verificar_links.py",
        "python scripts/validar_index.py",
        "python scripts/validar_catalogo.py",
        "python scripts/gerar_roadmap.py",
    ],
    "medicao-de-uso": [
        "python scripts/arsenal/medir_uso.py --formato markdown",
        "python scripts/arsenal/medir_uso.py "
        "--inicio 2026-12-15 --fim 2027-01-13",
    ],
}
_SENSIVEIS = tuple(
    re.compile(padrao, re.IGNORECASE)
    for padrao in (
        r"(?:https?|ftp)://|//[a-z0-9.-]+\.[a-z]{2,}|\bwww\.",
        r"(?<![\w./-])(?:[a-z0-9-]+\.)+"
        r"(?:com|net|org|io|dev|app|site|online|invalid|example|test)\b",
        r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
        r"[\w.+-]+\s*(?:\[at\]|\(at\)|\barroba\b)\s*[\w-]+"
        r"(?:\s*(?:\.|\bponto\b)\s*[\w-]+)+",
        r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b"
        r"|\b\d{3} \d{3} \d{3} \d{2}\b",
        r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b|\b\d{14}\b"
        r"|\b\d{2} \d{3} \d{3} \d{4} \d{2}\b",
        r"\(\d{2}\)\s?9?\d{4}-\d{4}\b|\b\d{2} 9\d{4}-\d{4}\b"
        r"|\+55[\s-]?\(?\d{2}\)?[\s-]?9?\d{4}-?\d{4}\b",
        r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",
        r"\bsk-(?:proj-)?[A-Za-z0-9_-]{16,}",
        r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{20,}",
        r"\bxox[baprs]-[A-Za-z0-9-]{10,}",
        r"\bglpat-[\w-]{20,}|\bnpm_[A-Za-z0-9]{36}"
        r"|\bhf_[A-Za-z0-9]{20,}|\bpypi-[\w-]{20,}",
        r"-----begin [a-z ]*private key-----",
        r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b",
        r"authorization\s*:\s*(?:bearer|basic|token)\s+\S+"
        r"|\b(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}",
        r"[\x22\x27]?\b(?:[\w-]*?(?:senha|passwd|password|token|secret)"
        r"|api[\s_-]?key|chave(?:\s+de)?[\s_-]?api"
        r"|access[\s_-]?key|private[\s_-]?key|credencial)"
        r"\b[\x22\x27]?\s*[:=]\s*\S+",
    )
)

# Destino de link inline é conferido onde quer que ``](`` apareça:
# texto com colchete escapado ou aninhado (``[a\]b](alvo)``,
# ``[a [b] c](alvo)``) é link válido para o renderizador e não pode
# esconder o alvo da conferência.
_LINK = re.compile(r"\]\(([^)]*)\)")
# Definição de referência falha fechada em qualquer grafia que o
# renderizador aceita: citação, item de lista, tabulação ou quebra
# de linha antes do destino e colchete escapado no rótulo. Os
# marcadores de bloco combinam (citação dentro de lista, lista
# dentro de citação, lista aninhada, checklist, nota de rodapé
# com definição no conteúdo): a sequência inteira é consumida
# antes do rótulo. Nota de rodapé (``[^1]:``) sem definição no
# conteúdo não é link e segue permitida.
_LINK_REFERENCIA = re.compile(
    r"(?m)^[ \t]*(?:(?:>[ \t]?|[-*+][ \t]+(?:\[[ xX]\][ \t]+)?"
    r"|[0-9]+[.)][ \t]+|\[\^[^\]]+\]:[ \t]+)[ \t]*)*"
    r"\[(?!\^)(?:\\.|[^\]])+\]:[ \t]*(?:\r?\n[ \t]*)?\S+"
)
# Atributo entre aspas pode conter ``>`` sem fechar a tag
# (``<a title=">" href=...>``); o destino depois dele não pode
# escapar. Atributos de destino menos comuns, meta refresh
# e destino em CSS (``<style>`` com ``@import``/``url()``,
# atributo ``style`` com ``url()``/``image-set()``/``image()``)
# também falham fechado; ``style`` sem destino segue permitido.
# Destino escondido em código também falha: elemento de script
# (import/fetch inline), manipulador de evento, destinos de
# plugin/applet (``pluginspage``/``pluginurl``/``object`` e
# ``value`` de ``param``) e animação SMIL mirando ``href``.
# O mesmo destino CSS fora do ``style`` também falha: atributo
# de apresentação SVG (``fill``/``stroke``/``filter``/
# ``clip-path``/``mask``/``marker-*``/``cursor``) e qualquer
# outro atributo CSS (como ``background-image``) com função de
# destino, SMIL mirando qualquer atributo de destino (não só
# ``href``) ou com função de destino nos valores, base XML que
# muda a resolução do relativo, ``src()`` em CSS, meta de
# imagem/URL com ``content`` (inclusive fora de og/twitter,
# como ``article:image``, ``downloadUrl``, ``logo`` e
# ``msapplication-badge``/``-notification``),
# elemento/atributo ``handler`` (inclusive com namespace, como
# ``ev:handler``) e instrução de processamento qualquer
# (``xml-stylesheet``/``xml-model``/``oxygen``) com
# ``href``/``src``/``*schema=``. ``cross-fade``/``element``/``paint`` com
# identificador puro não buscam destino externo e seguem
# permitidos; o destino entra por ``attr()`` tipado
# (``attr(data-x url)``/``type(<url>)``/``type(<image>)``;
# nome com namespace/``--``/dígito e tipo ``src`` inclusos,
# inclusive dentro de ``cross-fade``/``paint``), por
# ``target-counter(s)``/``target-text``/``target-content`` de
# impressão, por ``expression()``/``AlphaImageLoader()``
# legados, por atributo ``resource`` (XForms)/
# ``backgroundImage`` (SMIL) e por DTD/entidade/notação
# externa ancorada (``SYSTEM``/``PUBLIC``). Apresentação sem
# destino (cor, cursor comum), ``content:attr()`` comum, SMIL
# de opacidade/transform, ``xml:lang``, meta de descrição e
# citação em ``title``/``data-``/``aria-`` seguem permitidos.
# Destino de esquema fora de ``meta`` também falha: RDFa/
# microdado (``property``/``itemprop`` de destino com
# ``content`` em qualquer elemento, ``<data>`` com
# ``value``), meta ``mainEntity``/``citation``/afins,
# ``msapplication-task``, ``apple-itunes-app``, prefixo
# ``dc:source``/``music:song``/``video:movie``, instrução
# de processamento com ``url``/``uri``/``location``/
# ``source`` e SMIL mirando ``ping``/``handler``.
# A revisão do PR #788 também fecha valor multi-token ou com
# espaço inicial, ``seeAlso``/``about``/``isDefinedBy``/
# ``foaf:homepage``/``depiction``/``page``/``dc:coverage``,
# portador ``time``/``meter``/``progress``/``input`` e
# ``data`` com namespace/prefixo, elemento com sublinhado,
# ``http-equiv`` ``Link``/``Content-Location`` e instrução
# de processamento com ``target``/``file``/``path``/``link``.
# A continuação da revisão fecha ``location``/``distribution``/
# ``coverage``/``monetization``, recurso Dublin Core
# (``hasPart``/``replaces``/``requires``/``conformsTo``),
# ``foaf:*Homepage``, ``http-equiv`` de política com destino
# (``Content-Security-Policy``/``P3P``/``Report-To``), PI com
# ``systemId``/``base``/``include``/``import``/``document`` e
# SMIL mirando ``content``/``datetime``. O redespacho fecha a forma
# prefixada das palavras de destino (``schema:mainEntity``/
# ``media``/``thumbnail``/``encoding``, ``foaf:img``), relação
# sem prefixo (``partOfSeries``/``conformsTo``/``replaces``),
# nome de destino (``webhook``/``endpoint``/``destination``),
# RDFa ``rel``/``rev``, ``http-equiv`` ``Reporting-Endpoints``,
# PI com atributo de destino restante e SMIL com namespace
# ou mirando ``srcset``.
# O redespacho das 12:35 fecha separador , ; | / entre tokens
# e prefixo . ou / no valor, dois-pontos como entidade
# (``og&#58;image``), ``target``/``potentialAction``,
# ``twitter:site``/``creator``, ``al:android:package``,
# ``http-equiv`` ``Set-Cookie``/``Expect-CT``/
# ``Public-Key-Pins``/``NEL``, PI ``catalog``/``stylesheet``
# e SMIL hifenizado ou mirando ``on*``.
# O redespacho das 13:50 fecha separador restante entre
# tokens e prefixo, ``http-equiv`` de origem, PI com
# ``host``/``origin`` e afins, relação de esquema restante
# e ``fb:app_id``/``twitter:domain``.
# O redespacho das 14:20 fecha separador ^ & $ entre tokens
# e prefixo, ``http-equiv`` de política/origem restante, PI
# com ``domain``/``site`` e afins, relação de tradução e
# ``fb:pages``/``fb:admins``/``al:ios:app_store_id``.
# A drenagem pós-gitleaks fecha PI ``return``/``reply``/
# ``recipient`` e ``fb:profile_id``/``twitter:site:id``.
# O redespacho das 16:35 fecha separador tipográfico/
# largura total, ``http-equiv`` de localização/política
# restante, PI com rota/canal e afins e meta de mapa/
# reserva/contato, sem bloquear ``default-style``.
# O redespacho das 17:05 fecha separador tipográfico
# restante, ``http-equiv`` de política restante, PI com
# ação/destino restante e meta de geo/identificador,
# sem bloquear ``addressLocality``/``geography``.
# A drenagem das 18:20 fecha separador tipográfico/
# largura total restante, ``http-equiv`` de autenticação/
# proxy/origem restante, PI com destino/credencial
# restante e meta de vínculo/lugar restante, sem
# bloquear ``placeholder``/``Vary``/``Retry-After``.
_LINK_HTML = re.compile(
    r"<\s*[a-z](?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:href|src|srcset|action|formaction|poster|cite|data"
    r"|background|longdesc|ping|codebase|archive|classid|code"
    r"|manifest|profile|dynsrc|lowsrc|usemap|srcdoc|icon"
    r"|imagesrcset|attributionsrc|definitionurl|altimg"
    r"|pluginspage|pluginurl|object"
    r"|(?<!data-)(?<!aria-)(?:resource|backgroundimage))\s*="
    r"|<\s*meta\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\bhttp-equiv\s*=\s*[\"']?\s*(?:refresh|link|content-location|location|content-security-policy|p3p|report-to|reporting-endpoints|set-cookie|expect-ct|public-key-pins|nel|alt-svc|access-control-allow-origin|timing-allow-origin|permissions-policy|document-policy|clear-site-data|cross-origin-(?:opener|embedder|resource)-policy|service-worker-allowed|origin-agent-cluster|onion-location|feature-policy|strict-transport-security|x-frame-options|access-control-allow-[a-z-]+|origin-trial|x-dns-prefetch-control|x-xss-protection|x-permitted-cross-domain-policies|x-robots-tag|content-disposition|www-authenticate|proxy-authenticate|set-cookie2|frame-options|authentication-info|proxy-authentication-info|sec-websocket-(?:accept|protocol|extensions|key|version)|upgrade|via|forwarded|x-forwarded-[a-z-]+|x-real-ip|x-original-url|x-rewrite-url|authorization|cookie|host|origin|referer)\b"
    r"|<\s*script\b"
    r"|<\s*[a-z](?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"[\s/]on[a-z]+\s*="
    r"|<\s*param\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?\bvalue\s*="
    r"|<\s*(?:[a-z][a-z0-9.-]*[:-])?(?:animate(?:transform|color|motion)?|set)\b"
    r"(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\battributename\s*=\s*[\"']?\s*"
    r"(?:xml:base|(?:[a-z][a-z0-9.-]*:)?(?:href|src|poster|data"
    r"|action|formaction|background|cite|longdesc|codebase"
    r"|archive|classid|code|manifest|profile|dynsrc|lowsrc"
    r"|usemap|srcdoc|icon|imagesrcset|attributionsrc"
    r"|definitionurl|altimg|pluginspage|pluginurl|object|value"
    r"|resource|backgroundimage|ping|handler|content|datetime|srcset|on[a-z]+))(?=[\"'\s/>]|$)"
    r"|<\s*(?:[a-z][a-z0-9.-]*[:-])?(?:animate(?:transform|color|motion)?|set)\b"
    r"(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:values|to|from|by)\s*=\s*"
    r"(?:\"[^\"]*(?:(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\(|(?:attr\s*\(\s*(?:(?:[a-z_*][\w.-]*)?\s*\|\s*)?(?:--[\w-]+|-?[a-z0-9_][\w:.-]*)(?:\s|/\*(?:[^*]|\*(?!/))*\*/)+(?:url|image|src)\b|attr\s*\([^)\"']*?(?:type\s*\(\s*<\s*(?:url|image(?:-set)?|src)\s*>|<\s*(?:url|image(?:-set)?|src)\s*>)))[^\"]*\""
    r"|'[^']*(?:(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\(|(?:attr\s*\(\s*(?:(?:[a-z_*][\w.-]*)?\s*\|\s*)?(?:--[\w-]+|-?[a-z0-9_][\w:.-]*)(?:\s|/\*(?:[^*]|\*(?!/))*\*/)+(?:url|image|src)\b|attr\s*\([^)\"']*?(?:type\s*\(\s*<\s*(?:url|image(?:-set)?|src)\s*>|<\s*(?:url|image(?:-set)?|src)\s*>)))[^']*'"
    r"|[^\s>\"']*?(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\([^\s>]*)"
    r"|<\s*[a-z](?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"[\s/](?!data-|title\b|alt\b|aria-)"
    r"-?[a-z][a-z0-9:.-]*\s*=\s*"
    r"(?:\"[^\"]*\b(?:(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\(|(?:attr\s*\(\s*(?:(?:[a-z_*][\w.-]*)?\s*\|\s*)?(?:--[\w-]+|-?[a-z0-9_][\w:.-]*)(?:\s|/\*(?:[^*]|\*(?!/))*\*/)+(?:url|image|src)\b|attr\s*\([^)\"']*?(?:type\s*\(\s*<\s*(?:url|image(?:-set)?|src)\s*>|<\s*(?:url|image(?:-set)?|src)\s*>)))[^\"]*\""
    r"|'[^']*\b(?:(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\(|(?:attr\s*\(\s*(?:(?:[a-z_*][\w.-]*)?\s*\|\s*)?(?:--[\w-]+|-?[a-z0-9_][\w:.-]*)(?:\s|/\*(?:[^*]|\*(?!/))*\*/)+(?:url|image|src)\b|attr\s*\([^)\"']*?(?:type\s*\(\s*<\s*(?:url|image(?:-set)?|src)\s*>|<\s*(?:url|image(?:-set)?|src)\s*>)))[^']*'"
    r"|[^\s>\"']*?\b(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\([^\s>]*)"
    r"|<\s*[a-z](?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"[\s/](?:xml:base|(?:[a-z][a-z0-9.-]*:)?handler)\s*="
    r"|<\s*(?:[a-z][a-z0-9.-]*:)?handler\b"
    r"|<\?\s*[a-z][\w.-]*\b"
    r"(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:href|src|srcset|imagesrcset|url|uri|location|source|target|file|path|link|systemid|publicid|system|public|entity|notation|base|ref|include|import|document|destination|endpoint|resource|data|action|formaction|manifest|profile|icon|poster|cite|background|longdesc|codebase|archive|classid|code|usemap|dynsrc|lowsrc|ping|handler|object|pluginspage|pluginurl|attributionsrc|definitionurl|altimg|webhook|callback|redirect|catalog|stylesheet|host|origin|server|feed|service|remote|proxy|mirror|upstream|address|domain|site|portal|gateway|notify|issuer|audience|subscriber|return|reply|recipient|route|channel|queue|topic|stream|socket|connection|listener|consumer|checkout|payment|login|account|form|submit|upload|download|fetch|connect|subscribe|publish|forward|relay|bridge|broker|canonical|permalink|auth|token|credential|session|cookie|protocol|scheme|query|fragment|email|mailto|telephone|phone|contact|wallet|order|invoice|[a-z]*schema)\s*="
    r"|<\s*[a-z][a-z0-9_-]*\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:property|name|itemprop|rel|rev)\s*=\s*[\"']?[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]*(?:[a-z0-9:_.-]+[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]+)*"
    r"(?::?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+[a-z:_-]*"
    r"(?:image|url|video|audio|player|logo|see_also|author"
    r"|publisher|musician|actor|director|link|license"
    r"|canonical|sameas|ofpage|source|relation|identifier|location|distribution|haspart|ispartof|replaces|isreplacedby|requires|conformsto"
    r"|references|song|album|movie|series|media|screenshot|mainentity|subjectof|citation|isbasedon|archivedat|exampleofwork|workexample|mentions|parentitem|nextitem|previousitem|monetization|thumbnail|photo|encoding|partof|memberof|inalbum|webhook|callback|redirect|endpoint|destination|target|potentialaction|img|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z:_-]*"
    r"|:?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+(?:[a-z]*homepage|page|about|coverage|depiction"
    r"|seealso|isdefinedby|site:id|creator:id|site|creator|package|domain|app_id|pages|admins|app_store_id|profile_id)\b"
    r"|(?:dc|dcterms)\.[a-z][a-z-]*"
    r"|[a-z0-9_-]*"
    r"(?:image|url|logo|media|screenshot|audio|video|link"
    r"|sameas|license|canonical|ofpage|mainentity|subjectof"
    r"|citation|isbasedon|archivedat|exampleofwork|workexample"
    r"|ispartof|haspart|mentions|identifier|parentitem|location|distribution|coverage|monetization"
    r"|nextitem|previousitem|partof|memberof|inalbum|conformsto|replaces|isreplacedby|requires|references|webhook|callback|redirect|endpoint|destination|target|potentialaction|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z0-9_-]*"
    r"|thumbnail|photo|seealso|about|isdefinedby|[a-z]*homepage"
    r"|depiction|coverage|apple-itunes-app"
    r"|msapplication-[a-z0-9-]*"
    r"(?:badge|notification|config|task)"
    r"[a-z0-9-]*)\b[\"']?"
    r"(?:[^>\"']|\"[^\"]*\"|'[^']*')*?\bcontent\s*="
    r"|<\s*[a-z][a-z0-9_-]*\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\bcontent\s*=(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:property|name|itemprop|rel|rev)\s*=\s*[\"']?[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]*(?:[a-z0-9:_.-]+[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]+)*"
    r"(?::?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+[a-z:_-]*"
    r"(?:image|url|video|audio|player|logo|see_also|author"
    r"|publisher|musician|actor|director|link|license"
    r"|canonical|sameas|ofpage|source|relation|identifier|location|distribution|haspart|ispartof|replaces|isreplacedby|requires|conformsto"
    r"|references|song|album|movie|series|media|screenshot|mainentity|subjectof|citation|isbasedon|archivedat|exampleofwork|workexample|mentions|parentitem|nextitem|previousitem|monetization|thumbnail|photo|encoding|partof|memberof|inalbum|webhook|callback|redirect|endpoint|destination|target|potentialaction|img|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z:_-]*"
    r"|:?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+(?:[a-z]*homepage|page|about|coverage|depiction"
    r"|seealso|isdefinedby|site:id|creator:id|site|creator|package|domain|app_id|pages|admins|app_store_id|profile_id)\b"
    r"|(?:dc|dcterms)\.[a-z][a-z-]*"
    r"|[a-z0-9_-]*"
    r"(?:image|url|logo|media|screenshot|audio|video|link"
    r"|sameas|license|canonical|ofpage|mainentity|subjectof"
    r"|citation|isbasedon|archivedat|exampleofwork|workexample"
    r"|ispartof|haspart|mentions|identifier|parentitem|location|distribution|coverage|monetization"
    r"|nextitem|previousitem|partof|memberof|inalbum|conformsto|replaces|isreplacedby|requires|references|webhook|callback|redirect|endpoint|destination|target|potentialaction|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z0-9_-]*"
    r"|thumbnail|photo|seealso|about|isdefinedby|[a-z]*homepage"
    r"|depiction|coverage|apple-itunes-app"
    r"|msapplication-[a-z0-9-]*"
    r"(?:badge|notification|config|task)"
    r"[a-z0-9-]*)\b"
    r"|<\s*(?:(?:[a-z][a-z0-9.-]*:|[a-z][a-z0-9]*_)?data"
    r"|time|meter|progress|input)\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:property|itemprop|rel|rev)\s*=\s*[\"']?[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]*(?:[a-z0-9:_.-]+[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]+)*"
    r"(?::?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+[a-z:_-]*"
    r"(?:image|url|video|audio|player|logo|see_also|author"
    r"|publisher|musician|actor|director|link|license"
    r"|canonical|sameas|ofpage|source|relation|identifier|location|distribution|haspart|ispartof|replaces|isreplacedby|requires|conformsto"
    r"|references|song|album|movie|series|media|screenshot|mainentity|subjectof|citation|isbasedon|archivedat|exampleofwork|workexample|mentions|parentitem|nextitem|previousitem|monetization|thumbnail|photo|encoding|partof|memberof|inalbum|webhook|callback|redirect|endpoint|destination|target|potentialaction|img|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z:_-]*"
    r"|:?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+(?:[a-z]*homepage|page|about|coverage|depiction"
    r"|seealso|isdefinedby|site:id|creator:id|site|creator|package|domain|app_id|pages|admins|app_store_id|profile_id)\b"
    r"|(?:dc|dcterms)\.[a-z][a-z-]*"
    r"|[a-z0-9_-]*"
    r"(?:image|url|logo|media|screenshot|audio|video|link"
    r"|sameas|license|canonical|ofpage|mainentity|subjectof"
    r"|citation|isbasedon|archivedat|exampleofwork|workexample"
    r"|ispartof|haspart|mentions|identifier|parentitem|location|distribution|coverage|monetization"
    r"|nextitem|previousitem|partof|memberof|inalbum|conformsto|replaces|isreplacedby|requires|references|webhook|callback|redirect|endpoint|destination|target|potentialaction|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z0-9_-]*"
    r"|thumbnail|photo|seealso|about|isdefinedby|[a-z]*homepage"
    r"|depiction|coverage)\b[\"']?"
    r"(?:[^>\"']|\"[^\"]*\"|'[^']*')*?\b(?:value|datetime)\s*="
    r"|<\s*(?:(?:[a-z][a-z0-9.-]*:|[a-z][a-z0-9]*_)?data"
    r"|time|meter|progress|input)\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:value|datetime)\s*=(?:[^>\"']|\"[^\"]*\"|'[^']*')*?"
    r"\b(?:property|itemprop|rel|rev)\s*=\s*[\"']?[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]*(?:[a-z0-9:_.-]+[\s,;|/.+#~*=@%!?()\[\]{}\^&$`<>·•—\u2013\uff1a\uff0f\uff5c\u00ab\u00bb\u2039\u203a\u201c\u201d\u2018\u2019\u2026\u2020\u00a7\u00b6\uff3c\uff0d\uff3f\uff5e\u201a\u201e\u2030\u2032\u2033\u00a1\u00bf\u00d7\u00f7\u2192\u00b0\u00ac\u00a6\u2010\u2011\u2012\u2015\uff0b\uff1f\uff20\uff05\uff03]+)*"
    r"(?::?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+[a-z:_-]*"
    r"(?:image|url|video|audio|player|logo|see_also|author"
    r"|publisher|musician|actor|director|link|license"
    r"|canonical|sameas|ofpage|source|relation|identifier|location|distribution|haspart|ispartof|replaces|isreplacedby|requires|conformsto"
    r"|references|song|album|movie|series|media|screenshot|mainentity|subjectof|citation|isbasedon|archivedat|exampleofwork|workexample|mentions|parentitem|nextitem|previousitem|monetization|thumbnail|photo|encoding|partof|memberof|inalbum|webhook|callback|redirect|endpoint|destination|target|potentialaction|img|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z:_-]*"
    r"|:?(?:[a-z]+(?::|&#0*58;|&#x0*3a;|&colon;))+(?:[a-z]*homepage|page|about|coverage|depiction"
    r"|seealso|isdefinedby|site:id|creator:id|site|creator|package|domain|app_id|pages|admins|app_store_id|profile_id)\b"
    r"|(?:dc|dcterms)\.[a-z][a-z-]*"
    r"|[a-z0-9_-]*"
    r"(?:image|url|logo|media|screenshot|audio|video|link"
    r"|sameas|license|canonical|ofpage|mainentity|subjectof"
    r"|citation|isbasedon|archivedat|exampleofwork|workexample"
    r"|ispartof|haspart|mentions|identifier|parentitem|location|distribution|coverage|monetization"
    r"|nextitem|previousitem|partof|memberof|inalbum|conformsto|replaces|isreplacedby|requires|references|webhook|callback|redirect|endpoint|destination|target|potentialaction|isrelatedto|issimilarto|additionaltype|parentorganization|suborganization|successorof|predecessorof|translationofwork|worktranslation|hasmap|map|contactpoint|booking|offers|breadcrumb|webpage|containedinplace|containsplace|venue|telephone|email|geo(?![a-z])|address(?![a-z0-9_-])|openinghours|latitude|longitude|postalcode|streetaddress|alumniof|worksfor|affiliation|birthplace|deathplace|place(?![a-z])|hasmenu|isbn(?![a-z])|issn(?![a-z])|doi(?![a-z])|gtin(?![a-z]))[a-z0-9_-]*"
    r"|thumbnail|photo|seealso|about|isdefinedby|[a-z]*homepage"
    r"|depiction|coverage)\b"
    r"|(?s:<\s*style\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*>"
    r"(?:(?!</style).)*?(?:@import|(?:url|image-?set|image|src|expression|alphaimageloader|target-?(?:counters?|text|content))\s*\(|(?:attr\s*\(\s*(?:(?:[a-z_*][\w.-]*)?\s*\|\s*)?(?:--[\w-]+|-?[a-z0-9_][\w:.-]*)(?:\s|/\*(?:[^*]|\*(?!/))*\*/)+(?:url|image|src)\b|attr\s*\([^)\"']*?(?:type\s*\(\s*<\s*(?:url|image(?:-set)?|src)\s*>|<\s*(?:url|image(?:-set)?|src)\s*>))))"
    r"|(?m:(?:^|>|[\[;])[ \t]*<!\s*"
    r"(?:doctype\s+[\w:.-]+|entity\s+(?:%\s*)?[\w:.-]+"
    r"|notation\s+[\w:.-]+)\s+"
    r"(?:system\s*[\"']|public\s+[\"'][^\"']*[\"']"
    r"(?:\s*[\"'])?))",
    re.IGNORECASE,
)
_AUTOLINK = re.compile(r"<[a-z][a-z0-9+.-]*:[^>\s]+>", re.IGNORECASE)


def _frontmatter(texto: str) -> dict[str, str]:
    if not texto.startswith("---\n"):
        raise ValueError("SKILL.md sem frontmatter")
    partes = texto.split("---\n", 2)
    if len(partes) < 3:
        raise ValueError("frontmatter sem fechamento")
    campos: dict[str, str] = {}
    for linha in partes[1].splitlines():
        if ": " not in linha:
            raise ValueError(f"linha de frontmatter inválida: {linha!r}")
        chave, valor = linha.split(": ", 1)
        chave = chave.strip()
        valor = valor.strip()
        if chave in campos:
            raise ValueError(f"chave de frontmatter duplicada: {chave}")
        if not valor or valor[0] in "\"'[{|>":
            raise ValueError(f"valor de frontmatter inválido: {chave}")
        campos[chave] = valor
    if set(campos) != {"name", "description"}:
        raise ValueError(f"frontmatter fora do contrato: {sorted(campos)}")
    if not _NOME.match(campos["name"]):
        raise ValueError(f"name fora do padrão: {campos['name']!r}")
    return campos


def _comandos(texto: str) -> list[str]:
    """Linhas de blocos cercados; cerca aberta ou linguagem estranha falha."""
    comandos: list[str] = []
    dentro = False
    for linha in texto.splitlines():
        despida = linha.strip()
        if re.match(r"^(?:[-*+]|\d+[.)]|>)\s*(?:```|~~~)", despida):
            raise ValueError(f"cerca em lista ou citação: {linha!r}")
        if despida.startswith(">") and "python scripts/" in despida:
            raise ValueError(f"comando em citação: {linha!r}")
        if despida.startswith(("```", "~~~")):
            # Só a cerca canônica na coluna zero é bloco de comando;
            # cerca com til, indentada ou com outra linguagem falha
            # fechado em vez de esconder o comando da conferência.
            if dentro:
                if linha != "```":
                    raise ValueError(f"fechamento de bloco inválido: {linha!r}")
                dentro = False
            else:
                if linha != "```bash":
                    raise ValueError(f"bloco de comando fora do padrão: {linha!r}")
                dentro = True
            continue
        if "<pre" in linha.casefold() or "<code" in linha.casefold():
            raise ValueError(f"bloco HTML fora do contrato: {linha!r}")
        if not dentro and re.match(r"^(?: {4}|\t)\S", linha):
            raise ValueError(f"bloco indentado fora do contrato: {linha!r}")
        if dentro and despida:
            comandos.append(despida)
    if dentro:
        raise ValueError("bloco de comando sem fechamento")
    return comandos


def _validar_comando(
    linha: str, raiz: Path, receita: str | None = None
) -> str:
    casamento = _COMANDO.match(linha)
    if not casamento:
        raise ValueError(f"comando fora do padrão da receita: {linha!r}")
    script = casamento.group(1)
    segmentos = script.split("/")
    if any(seg in ("", ".", "..") for seg in segmentos):
        raise ValueError(f"caminho de script não canônico: {script}")
    if script in SCRIPTS_FUTUROS:
        raise ValueError(f"comando de script futuro: {script}")
    caminho = raiz / script
    atual = raiz
    for segmento in segmentos:
        atual = atual / segmento
        if atual.is_symlink():
            raise ValueError(f"script sob link simbólico: {script}")
    if not caminho.is_file():
        raise ValueError(f"script citado não existe como arquivo: {script}")
    for argumento in casamento.group(2).split():
        if not _ARGUMENTO.match(argumento):
            raise ValueError(f"argumento fora do padrão: {argumento!r}")
        if argumento in SCRIPTS_FUTUROS or any(
            seg in (".", "..") for seg in argumento.split("/")
        ):
            raise ValueError(f"argumento fora do padrão: {argumento!r}")
    if receita is None:
        permitidos = tuple(
            padrao
            for padroes in COMANDOS_PERMITIDOS.values()
            for padrao in padroes
        )
    elif receita in COMANDOS_PERMITIDOS:
        permitidos = COMANDOS_PERMITIDOS[receita]
    else:
        raise ValueError(f"receita fora do contrato: {receita}")
    if not any(padrao.match(linha) for padrao in permitidos):
        raise ValueError(f"comando fora da lista permitida: {linha!r}")
    for data in re.findall(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", linha):
        try:
            date.fromisoformat(data)
        except ValueError:
            raise ValueError(f"data fora do padrão: {data}") from None
    return script


def _descobrir(skills: Path) -> set[str]:
    """Nomes das receitas presentes; qualquer extra falha fechado."""
    if skills.is_symlink() or not skills.is_dir():
        raise ValueError("skills/ ausente ou link simbólico")
    receitas: set[str] = set()
    for entrada in sorted(skills.iterdir()):
        if entrada.name == "README.md":
            if entrada.is_symlink() or not entrada.is_file():
                raise ValueError("skills/README.md inválido")
            continue
        if entrada.is_symlink() or not entrada.is_dir():
            raise ValueError(f"entrada inesperada em skills/: {entrada.name}")
        conteudo = sorted(p.name for p in entrada.iterdir())
        if conteudo != ["SKILL.md"]:
            raise ValueError(f"receita {entrada.name} com conteúdo {conteudo}")
        if (entrada / "SKILL.md").is_symlink():
            raise ValueError(f"SKILL.md é link simbólico: {entrada.name}")
        receitas.add(entrada.name)
    return receitas


def _sem_invisiveis(texto: str) -> str:
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFKC", texto)
        if unicodedata.category(caractere) != "Cf"
        and caractere not in "\u034f\ufe0e\ufe0f"
        and not "\U000e0100" <= caractere <= "\U000e01ef"
    )


def _sem_acentos(texto: str) -> str:
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caractere) != "Mn"
    )


def _normalizado(texto: str) -> str:
    return re.sub(
        r"\s+", " ", _sem_acentos(_sem_invisiveis(texto)).casefold()
    )


def _validar_texto(texto: str, rotulo: str) -> None:
    """Prosa da receita: sem invisível, controle, segredo ou contato."""
    for caractere in texto:
        if caractere == "\n":
            continue
        if (
            unicodedata.category(caractere) in ("Cf", "Cc")
            or caractere in "\u034f\ufe0e\ufe0f"
            or "\U000e0100" <= caractere <= "\U000e01ef"
        ):
            raise ValueError(f"caractere invisível ou de controle: {rotulo}")
    limpo = _sem_acentos(_sem_invisiveis(texto))
    for padrao in _SENSIVEIS:
        if padrao.search(limpo):
            raise ValueError(f"padrão sensível ou externo em {rotulo}")


def _decodificado(texto: str) -> str:
    """Entidade HTML, escape e comentário CSS não escondem destino.

    O navegador decodifica entidade no atributo antes do CSS
    (``url&#40;`` vira ``url(``) e o CSS decodifica escape no
    identificador (``u\\72l(`` e ``@\\69mport``); comentário
    CSS entre os tokens (``url/**/(``, ``u/**/rl(``,
    ``@/**/import``) também não esconde: a conferência procura
    o destino também na forma decodificada e sem comentários.
    A forma original segue conferida, então remover comentário
    só acrescenta detecção, nunca apaga um destino já visível.
    """
    texto = html.unescape(texto)
    texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.DOTALL)
    texto = texto.replace("/*", "")

    def _escape(casamento: re.Match[str]) -> str:
        hexadecimal = casamento.group(1)
        if hexadecimal:
            codigo = int(hexadecimal, 16)
            if 0 < codigo <= 0x10FFFF:
                return chr(codigo)
            return "\ufffd"
        return casamento.group(2)

    return re.sub(
        r"\\(?:([0-9a-fA-F]{1,6})[ \t\r\n\f]?|(.))",
        _escape,
        texto,
        flags=re.DOTALL,
    )


def _validar_links(texto: str, base: Path, raiz: Path) -> None:
    """Link só relativo, dentro do repositório e para arquivo real.

    Os componentes são conferidos como escritos, sem ``resolve()``
    antes: resolver primeiro apaga o link simbólico interno (que
    aponta para dentro do repositório) e a checagem de componentes
    sobre o caminho já resolvido nunca o vê.
    """
    decodificado = _decodificado(texto)
    if (
        _LINK_HTML.search(texto)
        or _LINK_HTML.search(decodificado)
        or _AUTOLINK.search(texto)
        or _AUTOLINK.search(decodificado)
    ):
        raise ValueError("link HTML ou autolink fora do contrato")
    if _LINK_REFERENCIA.search(texto) or _LINK_REFERENCIA.search(
        decodificado
    ):
        raise ValueError("link por referência fora do contrato")
    alvos: list[str] = []
    for conteudo in _LINK.findall(texto):
        partes = conteudo.split()
        if len(partes) != 1:
            raise ValueError(
                f"link com título ou vazio fora do contrato: {conteudo}"
            )
        alvos.append(partes[0].strip("<>"))
    try:
        pilha_base = list(base.relative_to(raiz).parts)
    except ValueError:
        raise ValueError("base do link fora do repositório") from None
    for alvo in alvos:
        if (
            alvo.startswith(("#", "/", "~"))
            or ":" in alvo
            or "\\" in alvo
            or "%" in alvo
            or "#" in alvo
            or "?" in alvo
        ):
            raise ValueError(f"link fora do contrato: {alvo}")
        pilha = list(pilha_base)
        atual = raiz
        for segmento in pilha:
            atual = atual / segmento
            if atual.is_symlink():
                raise ValueError(f"link sob link simbólico: {alvo}")
        for segmento in alvo.split("/"):
            if segmento == "":
                raise ValueError(f"link fora do contrato: {alvo}")
            if segmento == ".":
                continue
            if segmento == "..":
                if not pilha:
                    raise ValueError(f"link sai do repositório: {alvo}")
                pilha.pop()
                continue
            pilha.append(segmento)
            atual = raiz.joinpath(*pilha)
            if atual.is_symlink():
                raise ValueError(f"link sob link simbólico: {alvo}")
        if not pilha:
            raise ValueError(f"link para arquivo inexistente: {alvo}")
        caminho = raiz.joinpath(*pilha)
        if caminho.is_symlink() or not caminho.is_file():
            raise ValueError(f"link para arquivo inexistente: {alvo}")
        if caminho.stat().st_nlink > 1:
            raise ValueError(f"link para arquivo com outro nome: {alvo}")


def _validar_mencoes(texto: str, receita: str) -> None:
    """Comando só no bloco cercado; script citado é da própria receita."""
    permitidos = {
        Path(comando.split()[1]).name
        for comando in COMANDOS_ESPERADOS[receita]
    }
    dentro = False
    for linha in texto.splitlines():
        if linha in ("```bash", "```"):
            dentro = linha == "```bash"
            continue
        if dentro:
            continue
        if re.search(r"\b(?:python3?|bash|sh)\s+[\w./-]+\.py", linha):
            raise ValueError(f"comando fora do bloco cercado: {linha!r}")
        for citado in re.findall(r"[\w./-]+\.py\b", linha):
            if Path(citado).name not in permitidos:
                raise ValueError(
                    f"script fora da receita citado na prosa: {citado}"
                )


class TestSkillsArsenalVTX081(unittest.TestCase):
    def test_descoberta_confere_com_indice_sem_extra(self):
        self.assertEqual(_descobrir(SKILLS), set(RECEITAS))

    def test_receitas_existem_curtas_com_frontmatter(self):
        for nome in RECEITAS:
            caminho = SKILLS / nome / "SKILL.md"
            self.assertTrue(caminho.is_file(), caminho)
            texto = caminho.read_text(encoding="utf-8")
            campos = _frontmatter(texto)
            self.assertEqual(campos.get("name"), nome)
            self.assertGreater(len(campos.get("description", "")), 40)
            self.assertTrue(
                campos.get("description", "").startswith("Use "), nome
            )
            self.assertLessEqual(len(texto.splitlines()), 80, nome)
            self.assertLessEqual(len(texto), 3000, nome)
            for linha in texto.splitlines():
                self.assertLessEqual(len(linha), 220, nome)

    def test_todo_script_citado_existe_e_canonico(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            citados = set(_CITACAO_SCRIPT.findall(texto))
            self.assertTrue(citados, nome)
            for script in citados:
                self.assertTrue(script.endswith(".py"), f"{nome}: {script}")
                segmentos = script.split("/")
                self.assertNotIn("..", segmentos, script)
                self.assertNotIn(".", segmentos, script)
                self.assertNotIn("", segmentos, script)
                caminho = RAIZ / script
                atual = RAIZ
                for segmento in segmentos:
                    atual = atual / segmento
                    self.assertFalse(atual.is_symlink(), script)
                self.assertTrue(caminho.is_file(), f"{nome}: {script}")

    def test_comandos_so_python_script_existente(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            comandos = _comandos(texto)
            self.assertEqual(comandos, COMANDOS_ESPERADOS[nome], nome)
            for linha in comandos:
                _validar_comando(linha, RAIZ, nome)
        readme = (SKILLS / "README.md").read_text(encoding="utf-8")
        for linha in _comandos(readme):
            _validar_comando(linha, RAIZ)

    def test_sem_comando_de_script_futuro_nem_proibido(self):
        textos = [
            (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            for nome in RECEITAS
        ]
        textos.append((SKILLS / "README.md").read_text(encoding="utf-8"))
        for texto in textos:
            normalizado = _normalizado(texto)
            for proibido in PROIBIDOS:
                self.assertNotIn(proibido, normalizado)
        for texto in textos[:-1]:
            for futuro in SCRIPTS_FUTUROS:
                self.assertNotIn(futuro, texto)
        for nome, texto in zip(RECEITAS, textos[:-1], strict=True):
            _validar_mencoes(texto, nome)
        for nome, texto in zip((*RECEITAS, "README"), textos, strict=True):
            _validar_texto(texto, nome)
            base = SKILLS if nome == "README" else SKILLS / nome
            _validar_links(texto, base, RAIZ)

    def test_readme_lista_receitas_e_pendencias_nomeadas(self):
        texto = (SKILLS / "README.md").read_text(encoding="utf-8")
        for nome in RECEITAS:
            self.assertIn(f"{nome}/SKILL.md", texto)
        for pendencia in ("VTX-078", "VTX-079", "VTX-080", "2027-01-13"):
            self.assertIn(pendencia, texto)
        self.assertIn("VTX-077 foi cancelada", texto)
        self.assertIn("aguardando", texto)

    def test_backlog_mantem_parcial_aguardando_dependencias(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-081")
        self.assertEqual(tarefa["status"], "aguardando")
        self.assertEqual(tarefa["entregavel"], "skills/")
        self.assertIn("Parcial nomeada", tarefa["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-081"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")

    def test_regressoes_sinteticas_falham_fechado(self):
        with self.assertRaises(ValueError):
            _frontmatter(
                "---\nname: outro\nname: receita\n"
                "description: descrição sintética longa o bastante aqui.\n---\n"
            )
        with self.assertRaises(ValueError):
            _frontmatter(
                "---\nname: receita\nextra: campo\n"
                "description: descrição sintética longa o bastante aqui.\n---\n"
            )
        for linha in (
            "echo sintético",
            "python scripts/verificar.py --base main; echo sintético",
            "python scripts/../scripts/verificar.py",
            "python scripts/arsenal/revisao.py",
            "python scripts/nao-existe.py",
            "python scripts/verificar.py -x",
            "python scripts/verificar.py a/../../fora",
            "python scripts/verificar.py scripts/arsenal/revisao.py",
        ):
            with self.assertRaises(ValueError, msg=linha):
                _validar_comando(linha, RAIZ)
        with self.assertRaises(ValueError):
            _comandos("```bash\necho sintético\n")
        with self.assertRaises(ValueError):
            _comandos("```sh\necho sintético\n```\n")
        for texto_sintetico in (
            "~~~bash\necho sintético\n~~~\n",
            "  ```bash\n  echo sintético\n  ```\n",
            "<pre>echo sintético</pre>\n",
            "    echo sintético\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _comandos(texto_sintetico)
        for linha in (
            "python scripts/partida.py",
            "python scripts/backup.py --destino fora",
            "python scripts/sincronizar_regras.py",
            "python scripts/ensaiar_rotacao_segredos.py",
            "python scripts/arsenal/medir_uso.py --saida relatorio",
            "python scripts/arsenal/medir_uso.py "
            "--inicio 2026-02-30 --fim 2027-01-13",
            "python scripts/pacote_contexto.py pessoa-sintetica",
            "python scripts/verificar.py --base outra",
        ):
            with self.assertRaises(ValueError, msg=linha):
                _validar_comando(linha, RAIZ)
        with self.assertRaises(ValueError):
            _validar_comando(
                "python scripts/verificar.py --base main",
                RAIZ,
                "medicao-de-uso",
            )
        for texto_sintetico in (
            "contato pessoa@exemplo.invalid\n",
            "veja https://exemplo.invalid e execute\n",
            "documento 111.444.777-35\n",
            "senha = valor-sintetico-123\n",
            "token ghp_" + "A" * 36 + "\n",
            "c\u200burl exemplo.invalid\n",
            "Authorization: Token valor-sintetico\n",
            'acce' + 'ss_to' + 'ken = valor-sintetico-123\n',
            'senha" = valor-sintetico-123\n',
            'api ' + 'key =' + ' valor-sintetico-123\n',
            "contato pessoa [at] exemplo.invalid\n",
            "contato pessoa arroba exemplo ponto invalid\n",
            "documento 11144477735\n",
            "documento 111 444 777 35\n",
            "telefone 11 98765-4321\n",
            "Bearer valor-sintetico-123\n",
            "veja ftp://exemplo.invalid/x e execute\n",
            "veja exemplo.invalid/x e execute\n",
            "veja //exemplo.invalid/x e execute\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _validar_texto(texto_sintetico, "sintético")
        for texto_sintetico in (
            "[fora](../fora.md)\n",
            "[externo](https://exemplo.invalid/x.md)\n",
            "[ausente](nao-existe.md)\n",
            '[fora](../fora.md "titulo")\n',
            "[fora][ref]\n\n[ref]: ../fora.md\n",
            "[fora][ref]\n\n[ref]:\t../fora.md\n",
            "[fora][ref]\n\n[ref]:\n  ../fora.md\n",
            "> [fora][ref]\n>\n> [ref]: ../fora.md\n",
            "- [ref]: ../fora.md\n\n[fora][ref]\n",
            "[a\\]b](../fora.md)\n",
            "[a [b] c](../fora.md)\n",
            '<a href="../fora.md">fora</a>\n',
            '<iframe src="../fora.md"></iframe>\n',
            '<img srcset="../fora.md">\n',
            '<form action="../fora.md"></form>\n',
            '<a title=">" href="../fora.md">fora</a>\n',
            "<img alt='a>b' src='../fora.md'>\n",
            '<area ping="../fora.md">\n',
            '<object codebase="../fora/">\n',
            '<html manifest="../fora.appcache">\n',
            '<img dynsrc="../fora.md">\n',
            '<meta http-equiv="refresh" '
            'content="0;url=../fora.md">\n',
            "-\t[ref]: ../fora.md\n\n[fora][ref]\n",
            ">\t[ref]: ../fora.md\n",
            "- item\n\n    [ref]: ../fora.md\n\n[fora][ref]\n",
            "<ftp://exemplo.invalid/x>\n",
            "- > [ref]: ../fora.md\n\n[fora][ref]\n",
            "1. > [ref]: ../fora.md\n",
            "- - [ref]: ../fora.md\n",
            "> - - [ref]: ../fora.md\n",
            "- > - [ref]: ../fora.md\n",
            "[^1]: [ref]: ../fora.md\n\n[fora][ref]\n",
            "- [ ] [ref]: ../fora.md\n",
            '<link rel="preload" as="image" '
            'imagesrcset="../fora.png">\n',
            '<a attributionsrc="../fora">x</a>\n',
            '<mi definitionURL="../fora">x</mi>\n',
            '<math altimg="../fora.png"></math>\n',
            '<style>@import "../fora.css";</style>\n',
            '<svg><style>@import url(../fora.css);</style></svg>\n',
            '<div style="background:url(../fora.png)">x</div>\n',
            "<div style='background-image:"
            'image-set("../fora.png" 1x)\'>x</div>\n',
            "<div style=background:url(../fora.png)>x</div>\n",
            '<div style="background:url&#40;../fora.png)">x</div>\n',
            '<div style="background:&#117;rl(../fora.png)">x</div>\n',
            '<style>@\\69mport "../fora.css";</style>\n',
            "<style>.a{background:u\\72l(../fora.png)}</style>\n",
            '<div style="background:u\\72l(../fora.png)">x</div>\n',
            '<script>import("../fora.js")</script>\n',
            '<script>fetch("../fora")</script>\n',
            '<details ontoggle="location=\'../fora\'">x</details>\n',
            '<div onclick="location=\'../fora\'">x</div>\n',
            '<embed pluginspage="../fora">\n',
            '<embed pluginurl="../fora">\n',
            '<applet object="../fora.ser"></applet>\n',
            '<object><param name="movie" value="../fora.swf"></object>\n',
            '<svg><a><animate attributeName="href" '
            'values="../fora"/></a></svg>\n',
            '<svg><a><set attributeName="href" to="../fora"/></a></svg>\n',
            '<div style="background:image(\'../fora.png\')">x</div>\n',
            '<style>.a{background:image("../fora.png")}</style>\n',
            '<svg><rect fill="url(../fora.svg)"/></svg>\n',
            '<svg><rect stroke="url(../fora.svg)"/></svg>\n',
            '<svg><rect filter="url(../fora.svg)"/></svg>\n',
            '<svg><rect clip-path="url(../fora.svg)"/></svg>\n',
            '<svg><rect mask="url(../fora.svg)"/></svg>\n',
            '<svg><path marker-end="url(../fora.svg)"/></svg>\n',
            '<svg><rect cursor="url(../fora.cur),auto"/></svg>\n',
            '<svg><rect fill="u\\72l(../fora.svg)"/></svg>\n',
            '<svg><rect fill="url&#40;../fora.svg)"/></svg>\n',
            '<svg><image><set attributeName="src" '
            'to="../fora.png"/></image></svg>\n',
            '<svg><image><animate attributeName="src" '
            'values="../fora.png"/></image></svg>\n',
            '<svg><a><set attributeName="poster" '
            'to="../fora.png"/></a></svg>\n',
            '<svg><rect><animate attributeName="fill" '
            'values="url(../fora.svg)"/></rect></svg>\n',
            '<svg><rect><animate attributeName="style" '
            'values="background:url(../fora.png)"/></rect></svg>\n',
            '<svg xml:base="../fora/"><rect/></svg>\n',
            '<div style="background:src(../fora.png)">x</div>\n',
            '<style>@font-face{src:src(../fora.woff)}</style>\n',
            '<meta property="og:image" content="../fora.png">\n',
            '<meta content="../fora.png" property="og:image">\n',
            '<meta name="twitter:image" content="../fora.png">\n',
            '<?xml-stylesheet href="../fora.css"?>\n',
            '<handler>location="../fora"</handler>\n',
            '<listener event="click" handler="../fora"/>\n',
            '<div background-image="url(../fora.png)">x</div>\n',
            '<div border-image-source="url(../fora.png)">x</div>\n',
            '<div list-style-image="url(../fora.png)">x</div>\n',
            '<div shape-outside="url(../fora.png)">x</div>\n',
            '<div -webkit-mask-image="url(../fora.png)">x</div>\n',
            '<meta property="article:image" '
            'content="../fora.png">\n',
            '<meta property="og:image:secure_url" '
            'content="../fora.png">\n',
            '<meta name="msapplication-TileImage" '
            'content="../fora.png">\n',
            '<meta name="msapplication-config" '
            'content="../fora.xml">\n',
            '<meta name="thumbnail" content="../fora.png">\n',
            '<meta content="../fora.png" '
            'name="msapplication-square150x150logo">\n',
            '<listener ev:handler="../fora"/>\n',
            '<svg><rect fill="url/**/(../fora.svg)"/></svg>\n',
            '<style>.a{background:u/**/rl(../fora.png)}</style>\n',
            '<style>@/**/import "../fora.css";</style>\n',
            '<div style="background:image/**/set(../fora.png)">'
            'x</div>\n',
            '<div style="background:src/**/ (../fora.png)">x</div>\n',
            '<svg><rect><animate attributeName="fill" '
            'values="url/**/(../fora.svg)"/></rect></svg>\n',
            '<style>.a{background:url/*(../fora.png)}</style>\n',
            '<svg><rect fill="URL/**/(../fora.svg)"/></svg>\n',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x url)">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x type(<url>))">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x type(<image>))">x</div>',
            '<style>.a{background:attr(data-x url)}</style>'
            '<div class="a" data-x="../fora.png">x</div>',
            '<svg><rect data-x="../fora.svg">'
            '<animate attributeName="fill" '
            'values="attr(data-x url)"/></rect></svg>',
            '<svg><rect fill="attr(data-x url)" '
            'data-x="../fora.svg"/></svg>',
            '<div data-x="../fora.png" style="background:'
            'cross-fade(attr(data-x url),red,50%)">x</div>',
            '<div data-x="../fora.png" style="background:'
            'paint(exemplo,attr(data-x url))">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x/**/url)">x</div>',
            '<div data-x="../fora.png" '
            'style="background:a/**/ttr(data-x url)">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x \\75rl)">x</div>',
            '<div data-x="../fora" style="content:'
            'target-counter(attr(data-x),page)">x</div>',
            '<div data-x="../fora" style="content:'
            'target-text(attr(data-x))">x</div>',
            '<div data-x="../fora" style="content:'
            'target-content(attr(data-x))">x</div>',
            '<div style="width:expression(location=1)">x</div>',
            '<style>.a{width:expression(alert(1))}</style>',
            "<div style=\"filter:progid:DXImageTransform."
            "Microsoft.AlphaImageLoader(src='../fora.png')\">"
            "x</div>",
            '<xf:load resource="../fora"/>',
            '<root-layout backgroundImage="../fora.png"/>',
            '<svg><set attributeName="resource" '
            'to="../fora"/></svg>',
            '<root-layout><set attributeName="backgroundImage" '
            'to="../fora.png"/></root-layout>',
            '<!DOCTYPE exemplo SYSTEM "../fora.dtd">\n'
            '<div>x</div>',
            '<!DOCTYPE exemplo PUBLIC "-//EXEMPLO//DTD//PT" '
            '"../fora.dtd">',
            '<!DOCTYPE exemplo [ <!ENTITY % interno '
            'SYSTEM "../fora.dtd"> %interno; ]>',
            '<div>x</div><!ENTITY exemplo SYSTEM "../fora.txt">',
            '<!DOCTYPE exemplo [ <!NOTATION exemplo '
            'SYSTEM "../fora"> ]>',
            '<?xml version="1.0"?>'
            '<!DOCTYPE exemplo SYSTEM "../fora.dtd">',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x <image>)">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x image)">x</div>',
            '<div data-x="../fora.png" style="background:'
            'attr(data-x type(<image-set>))">x</div>',
            '<div data-x="../fora" style="content:'
            'target/**/counter(attr(data-x),page)">x</div>',
            '<svg><set attributeName="xf:resource" '
            'to="../fora"/></svg>',
            '<svg><set attributeName="smil:backgroundImage" '
            'to="../fora.png"/></svg>',
            '<svg><set attributeName="foo:href" '
            'to="../fora"/></svg>',
            '<!DOCTYPE exemplo [ <!ENTITY e SYSTEM '
            '"../fora" NDATA gif> ]>',
            '<div data-x="../fora.png" style="background:'
            'attr(xlink:href url)">x</div>',
            '<div style="background:attr(--destino url)">x</div>',
            '<div style="background:attr(1destino url)">x</div>',
            '<div data-x="../fora.png" '
            'style="background:attr(data-x src)">x</div>',
            '<style>.a{background:attr(xlink:href url)}</style>',
            '<svg><rect><animate attributeName="fill" '
            'values="attr(xlink:href url)"/></rect></svg>',
            '<div data-x="../fora" style="content:'
            'target-counters(attr(data-x),page)">x</div>',
            '<style>.a{content:'
            'target-counters(attr(data-x),page)}</style>',
            '<svg><rect><animate attributeName="fill" '
            'values="target-counters(attr(data-x),page)"/>'
            '</rect></svg>',
            '<?xml-model href="../fora.rng"?>\n',
            '<?xml-model schematypens="exemplo" '
            'href="../fora.rng"?>\n',
            '<meta itemprop="downloadUrl" '
            'content="../fora.bin">\n',
            '<meta content="../fora.bin" '
            'itemprop="downloadUrl">\n',
            '<meta itemprop="installUrl" '
            'content="../fora.bin">\n',
            '<meta itemprop="logo" content="../fora.png">\n',
            '<meta property="og:logo" content="../fora.png">\n',
            '<meta property="og:see_also" content="../fora">\n',
            '<meta property="article:author" '
            'content="../fora">\n',
            '<meta name="msapplication-badge" '
            'content="frequency=30;polling-uri=../fora.xml">\n',
            '<meta content="frequency=30;polling-uri=../fora.xml" '
            'name="msapplication-notification">\n',
            '<meta itemprop="primaryImageOfPage" '
            'content="../fora.png">\n',
            '<meta itemprop="associatedMedia" '
            'content="../fora.bin">\n',
            '<meta itemprop="screenshot" '
            'content="../fora.png">\n',
            '<div style="background:attr(-destino url)">x</div>',
            '<?qualquer href="../fora"?>\n',
            '<?oxygen RNGSchema="../fora.rng"?>\n',
            '<?oxygen SCHSchema="../fora.sch"?>\n',
            '<meta itemprop="audio" content="../fora.mp3">\n',
            '<meta content="../fora.mp4" itemprop="video">\n',
            '<meta itemprop="sameAs" content="../fora">\n',
            '<meta itemprop="mainEntityOfPage" '
            'content="../fora">\n',
            '<meta itemprop="significantLink" '
            'content="../fora">\n',
            '<meta itemprop="license" content="../fora">\n',
            '<meta name="canonical" content="../fora">\n',
            '<meta name="DC.identifier" content="../fora">\n',
            '<meta content="../fora" '
            'name="dcterms.relation">\n',
            '<meta itemprop="mainEntity" content="../fora">\n',
            '<meta content="../fora" '
            'itemprop="subjectOf">\n',
            '<meta itemprop="citation" content="../fora">\n',
            '<meta itemprop="isBasedOn" content="../fora">\n',
            '<meta itemprop="archivedAt" content="../fora">\n',
            '<meta itemprop="exampleOfWork" '
            'content="../fora">\n',
            '<meta itemprop="workExample" content="../fora">\n',
            '<meta itemprop="isPartOf" content="../fora">\n',
            '<meta itemprop="hasPart" content="../fora">\n',
            '<meta itemprop="mentions" content="../fora">\n',
            '<meta itemprop="identifier" content="../fora">\n',
            '<meta itemprop="parentItem" content="../fora">\n',
            '<meta name="msapplication-task" '
            'content="name=x;action-uri=../fora">\n',
            '<meta name="apple-itunes-app" '
            'content="app-id=1, app-argument=../fora">\n',
            '<meta name="dc:source" content="../fora">\n',
            '<meta name="dc:relation" content="../fora">\n',
            '<meta name="dc:identifier" content="../fora">\n',
            '<meta property="music:song" content="../fora">\n',
            '<meta property="music:album" content="../fora">\n',
            '<meta property="video:movie" content="../fora">\n',
            '<meta property="video:series" content="../fora">\n',
            '<div property="og:image" '
            'content="../fora.png">x</div>',
            '<div content="../fora.png" '
            'property="og:image">x</div>',
            '<span itemprop="image" '
            'content="../fora.png">x</span>',
            '<data itemprop="url" value="../fora">x</data>',
            '<data value="../fora" itemprop="url">x</data>',
            '<?qualquer url="../fora"?>\n',
            '<?qualquer uri="../fora"?>\n',
            '<?qualquer location="../fora"?>\n',
            '<?qualquer source="../fora"?>\n',
            '<svg><a><set attributeName="ping" '
            'to="../fora"/></a></svg>',
            '<svg><set attributeName="handler" '
            'to="../fora"/></svg>',
            '<div property="og:title og:image" content="../fora.png">x</div>',
            '<span itemprop="name image" content="../fora.png">x</span>',
            '<span itemprop="author url" content="../fora">x</span>',
            '<div property=" og:image" content="../fora.png">x</div>',
            '<div content="../fora.png" property="og:title og:image">x</div>',
            '<data itemprop="name url" value="../fora">x</data>',
            '<data value="../fora" itemprop="name url">x</data>',
            '<meta name="description dc:source" content="../fora">',
            '<meta itemprop="seeAlso" content="../fora">',
            '<meta itemprop="about" content="../fora">',
            '<meta itemprop="isDefinedBy" content="../fora">',
            '<div property="foaf:homepage" content="../fora">x</div>',
            '<div property="foaf:depiction" content="../fora">x</div>',
            '<div property="foaf:page" content="../fora">x</div>',
            '<meta name="dc:coverage" content="../fora">',
            '<meta property="schema:about" content="../fora">',
            '<data itemprop="about" value="../fora">x</data>',
            '<time itemprop="url" datetime="../fora">x</time>',
            '<meter itemprop="url" value="1">x</meter>',
            '<progress itemprop="image" value="1">x</progress>',
            '<input itemprop="url" value="../fora">',
            '<meta http-equiv="Link" content="../fora">',
            '<meta http-equiv="Content-Location" content="../fora">',
            '<?qualquer target="../fora"?>',
            '<?qualquer file="../fora"?>',
            '<?qualquer path="../fora"?>',
            '<?qualquer link="../fora"?>',
            '<meu_meta property="og:image" content="../fora.png">x</meu_meta>',
            '<meu_data itemprop="url" value="../fora">x</meu_data>',
            '<div itemprop="location" content="../fora">x</div>',
            '<div itemprop="distribution" content="../fora">x</div>',
            '<data itemprop="location" value="../fora">x</data>',
            '<div property="schema:location" content="../fora">x</div>',
            '<div itemprop="spatialCoverage" content="../fora">x</div>',
            '<meta name="monetization" content="$exemplo">',
            '<div property="dc:hasPart" content="../fora">x</div>',
            '<div property="dcterms:replaces" content="../fora">x</div>',
            '<div property="dcterms:requires" content="../fora">x</div>',
            '<div property="foaf:workplaceHomepage" '
            'content="../fora">x</div>',
            '<meta property=":og:image" content="../fora">',
            '<meta http-equiv="Content-Security-Policy" '
            'content="report-uri ../fora">',
            '<meta http-equiv="P3P" content="policyref=../fora">',
            '<meta http-equiv="Report-To" content="../fora">',
            '<?qualquer systemId="../fora"?>',
            '<?qualquer publicId="../fora"?>',
            '<?qualquer base="../fora"?>',
            '<?qualquer ref="../fora"?>',
            '<?qualquer include="../fora"?>',
            '<?qualquer import="../fora"?>',
            '<?qualquer document="../fora"?>',
            '<svg><set attributeName="content" to="../fora"/></svg>',
            '<svg><set attributeName="datetime" to="../fora"/></svg>',
            '<meta property="schema:mainEntity" content="../fora">',
            '<meta property="schema:citation" content="../fora">',
            '<meta property="schema:media" content="../fora">',
            '<meta property="schema:thumbnail" content="../fora">',
            '<meta property="schema:photo" content="../fora">',
            '<meta property="schema:screenshot" content="../fora">',
            '<meta property="schema:mentions" content="../fora">',
            '<meta property="schema:archivedAt" content="../fora">',
            '<meta property="schema:encoding" content="../fora">',
            '<div property="foaf:thumbnail" content="../fora">x</div>',
            '<div property="foaf:img" content="../fora">x</div>',
            '<meta name="partOfSeries" content="../fora">',
            '<meta name="memberOf" content="../fora">',
            '<meta name="inAlbum" content="../fora">',
            '<meta name="conformsTo" content="../fora">',
            '<meta name="replaces" content="../fora">',
            '<meta name="requires" content="../fora">',
            '<meta name="references" content="../fora">',
            '<meta name="isReplacedBy" content="../fora">',
            '<meta name="webhook" content="../fora">',
            '<meta name="callback" content="../fora">',
            '<meta name="redirect" content="../fora">',
            '<meta name="endpoint" content="../fora">',
            '<meta name="destination" content="../fora">',
            '<meta http-equiv="Reporting-Endpoints" content="../fora">',
            '<?qualquer destination="../fora"?>',
            '<?qualquer endpoint="../fora"?>',
            '<?qualquer resource="../fora"?>',
            '<?qualquer data="../fora"?>',
            '<?qualquer action="../fora"?>',
            '<?qualquer manifest="../fora"?>',
            '<?qualquer srcset="../fora"?>',
            '<?qualquer ping="../fora"?>',
            '<svg><animate attributeName="srcset" values="../fora"/></svg>',
            '<svg:animate attributeName="href" values="../fora"/>',
            '<x:set attributeName="href" to="../fora"/>',
            '<span rel="og:image" content="../fora">x</span>',
            '<span rev="schema:image" content="../fora">x</span>',
            '<data itemprop="schema:mainEntity" value="../fora">x</data>',
            '<div property="og:title,og:image" content="../fora.png">x</div>',
            '<div property="og:title;og:image" content="../fora.png">x</div>',
            '<span itemprop="name|image" content="../fora.png">x</span>',
            '<span itemprop="name/image" content="../fora.png">x</span>',
            '<div property=".og:image" content="../fora.png">x</div>',
            '<div property="/og:image" content="../fora.png">x</div>',
            '<div content="../fora.png" property="og:title,og:image">x</div>',
            '<data itemprop="name,url" value="../fora">x</data>',
            '<meta property="og&#58;image" content="../fora.png">',
            '<meta property="og&colon;image" content="../fora.png">',
            '<meta property="og&#x3a;image" content="../fora.png">',
            '<meta itemprop="target" content="../fora">',
            '<meta itemprop="potentialAction" content="../fora">',
            '<meta property="schema:target" content="../fora">',
            '<meta name="twitter:site" content="@exemplo">',
            '<meta name="twitter:creator" content="@exemplo">',
            '<meta property="al:android:package" content="com.exemplo">',
            '<meta http-equiv="Set-Cookie" content="x=y">',
            '<meta http-equiv="Expect-CT" content="report-uri=../fora">',
            '<meta http-equiv="Public-Key-Pins" content="report-uri=../fora">',
            '<meta http-equiv="NEL" content="../fora">',
            '<?qualquer catalog="../fora"?>',
            '<?qualquer stylesheet="../fora"?>',
            '<svg-animate attributeName="href" to="../fora"></svg-animate>',
            '<svg><rect><animate attributeName="onclick" to="x"/></rect></svg>',
            '<svg><set attributeName="onload" to="x"/></svg>',
            '<meta name="nome+image" content="../fora.png">',
            '<meta name="nome#image" content="../fora.png">',
            '<meta name="nome~image" content="../fora.png">',
            '<meta name="nome*image" content="../fora.png">',
            '<meta name="nome=image" content="../fora.png">',
            '<meta name="nome@image" content="../fora.png">',
            '<meta name="nome%image" content="../fora.png">',
            '<meta name="nome!image" content="../fora.png">',
            '<meta name="nome?image" content="../fora.png">',
            '<meta name="nome(image" content="../fora.png">',
            '<meta name="+og:image" content="../fora.png">',
            '<meta name="#og:image" content="../fora.png">',
            '<meta name="~og:image" content="../fora.png">',
            '<meta name="*og:image" content="../fora.png">',
            '<meta http-equiv="Alt-Svc" content="../fora">',
            '<meta http-equiv="Access-Control-Allow-Origin" '
            'content="../fora">',
            '<meta http-equiv="Timing-Allow-Origin" '
            'content="../fora">',
            '<meta http-equiv="Permissions-Policy" '
            'content="../fora">',
            '<?qualquer host="../fora"?>',
            '<?qualquer origin="../fora"?>',
            '<?qualquer server="../fora"?>',
            '<?qualquer feed="../fora"?>',
            '<?qualquer service="../fora"?>',
            '<?qualquer remote="../fora"?>',
            '<?qualquer proxy="../fora"?>',
            '<?qualquer mirror="../fora"?>',
            '<?qualquer upstream="../fora"?>',
            '<?qualquer address="../fora"?>',
            '<span itemprop="isRelatedTo" '
            'content="../fora">x</span>',
            '<span itemprop="isSimilarTo" '
            'content="../fora">x</span>',
            '<span itemprop="additionalType" '
            'content="../fora">x</span>',
            '<span itemprop="parentOrganization" '
            'content="../fora">x</span>',
            '<span itemprop="subOrganization" '
            'content="../fora">x</span>',
            '<span itemprop="successorOf" '
            'content="../fora">x</span>',
            '<span itemprop="predecessorOf" '
            'content="../fora">x</span>',
            '<meta name="fb:app_id" content="exemplo">',
            '<meta name="twitter:domain" content="exemplo">',
            '<meta name="nome^image" content="../fora.png">',
            '<meta name="nome&image" content="../fora.png">',
            '<meta name="nome$image" content="../fora.png">',
            '<meta name="^og:image" content="../fora.png">',
            '<meta name="$og:image" content="../fora.png">',
            '<meta http-equiv="Document-Policy" content="x">',
            '<meta http-equiv="Clear-Site-Data" content="x">',
            '<meta http-equiv="Cross-Origin-Opener-Policy" '
            'content="x">',
            '<meta http-equiv="Cross-Origin-Embedder-Policy" '
            'content="x">',
            '<meta http-equiv="Cross-Origin-Resource-Policy" '
            'content="x">',
            '<meta http-equiv="Service-Worker-Allowed" '
            'content="../fora">',
            '<meta http-equiv="Origin-Agent-Cluster" content="?1">',
            '<?qualquer domain="../fora"?>',
            '<?qualquer site="../fora"?>',
            '<?qualquer portal="../fora"?>',
            '<?qualquer gateway="../fora"?>',
            '<?qualquer notify="../fora"?>',
            '<?qualquer issuer="../fora"?>',
            '<?qualquer audience="../fora"?>',
            '<?qualquer subscriber="../fora"?>',
            '<span itemprop="translationOfWork" '
            'content="../fora">x</span>',
            '<span itemprop="workTranslation" '
            'content="../fora">x</span>',
            '<meta name="fb:pages" content="123">',
            '<meta name="fb:admins" content="123">',
            '<meta property="al:ios:app_store_id" content="123">',
            '<?qualquer return="../fora"?>',
            '<?qualquer reply="../fora"?>',
            '<?qualquer recipient="../fora"?>',
            '<meta name="fb:profile_id" content="123">',
            '<meta name="twitter:site:id" content="123">',
            '<meta name="twitter:creator:id" content="123">',
            '<meta name="nome`image" content="../fora.png">',
            '<meta name="nome<image" content="../fora.png">',
            '<meta name="nome>image" content="../fora.png">',
            '<meta name="nome\u00b7image" content="../fora.png">',
            '<meta name="nome\u2022image" content="../fora.png">',
            '<meta name="nome\u2014image" content="../fora.png">',
            '<meta name="nome\u2013image" content="../fora.png">',
            '<meta property="og\uff1aimage" content="../fora.png">',
            '<meta name="nome\uff0fimage" content="../fora.png">',
            '<meta name="nome\uff5cimage" content="../fora.png">',
            '<meta name="\u00b7og:image" content="../fora.png">',
            '<data itemprop="nome\u00b7image" value="../fora.png">'
            'x</data>',
            '<meta content="../fora.png" name="nome\u00b7image">',
            '<meta http-equiv="Onion-Location" content="../fora">',
            '<meta http-equiv="Feature-Policy" content="x">',
            '<meta http-equiv="Strict-Transport-Security" '
            'content="x">',
            '<meta http-equiv="X-Frame-Options" content="x">',
            '<meta http-equiv="Access-Control-Allow-Credentials" '
            'content="x">',
            '<meta http-equiv="Origin-Trial" content="x">',
            '<?qualquer route="../fora"?>',
            '<?qualquer channel="../fora"?>',
            '<?qualquer queue="../fora"?>',
            '<?qualquer topic="../fora"?>',
            '<?qualquer stream="../fora"?>',
            '<?qualquer socket="../fora"?>',
            '<?qualquer connection="../fora"?>',
            '<?qualquer listener="../fora"?>',
            '<?qualquer consumer="../fora"?>',
            '<?qualquer checkout="../fora"?>',
            '<?qualquer payment="../fora"?>',
            '<?qualquer login="../fora"?>',
            '<?qualquer account="../fora"?>',
            '<span itemprop="hasMap" content="../fora">x</span>',
            '<meta name="map" content="../fora">',
            '<span itemprop="contactPoint" content="../fora">x</span>',
            '<meta name="booking" content="../fora">',
            '<span itemprop="offers" content="../fora">x</span>',
            '<meta name="breadcrumb" content="../fora">',
            '<meta name="webPage" content="../fora">',
            '<span itemprop="containedInPlace" '
            'content="../fora">x</span>',
            '<meta name="venue" content="../fora">',
            '<meta name="telephone" content="exemplo">',
            '<meta name="email" content="exemplo">',
            '<meta property="schema:hasMap" content="../fora">',
            '<meta name="nome\u00abimage" content="../fora.png">',
            '<meta name="nome\u00bbimage" content="../fora.png">',
            '<meta name="nome\u2039image" content="../fora.png">',
            '<meta name="nome\u203aimage" content="../fora.png">',
            '<meta name="nome\u201cimage" content="../fora.png">',
            '<meta name="nome\u201dimage" content="../fora.png">',
            '<meta name="nome\u2018image" content="../fora.png">',
            '<meta name="nome\u2019image" content="../fora.png">',
            '<meta name="nome\u2026image" content="../fora.png">',
            '<meta name="nome\u2020image" content="../fora.png">',
            '<meta name="nome\u00a7image" content="../fora.png">',
            '<meta name="nome\u00b6image" content="../fora.png">',
            '<meta name="nome\uff3cimage" content="../fora.png">',
            '<meta name="nome\uff0dimage" content="../fora.png">',
            '<meta name="nome\uff3fimage" content="../fora.png">',
            '<meta name="nome\uff5eimage" content="../fora.png">',
            '<meta name="\u00abog:image" content="../fora.png">',
            '<data itemprop="nome\u00abimage" value="../fora.png">'
            'x</data>',
            '<meta content="../fora.png" name="nome\u00abimage">',
            '<meta http-equiv="X-DNS-Prefetch-Control" content="x">',
            '<meta http-equiv="X-XSS-Protection" content="x">',
            '<meta http-equiv="X-Permitted-Cross-Domain-Policies" content="x">',
            '<meta http-equiv="X-Robots-Tag" content="x">',
            '<meta http-equiv="Content-Disposition" content="x">',
            '<meta http-equiv="WWW-Authenticate" content="x">',
            '<meta http-equiv="Proxy-Authenticate" content="x">',
            '<meta http-equiv="Set-Cookie2" content="x">',
            '<meta http-equiv="Frame-Options" content="x">',
            '<?qualquer form="../fora"?>',
            '<?qualquer submit="../fora"?>',
            '<?qualquer upload="../fora"?>',
            '<?qualquer download="../fora"?>',
            '<?qualquer fetch="../fora"?>',
            '<?qualquer connect="../fora"?>',
            '<?qualquer subscribe="../fora"?>',
            '<?qualquer publish="../fora"?>',
            '<?qualquer forward="../fora"?>',
            '<?qualquer relay="../fora"?>',
            '<?qualquer bridge="../fora"?>',
            '<?qualquer broker="../fora"?>',
            '<meta name="geo" content="../fora">',
            '<meta name="address" content="../fora">',
            '<meta name="openingHours" content="../fora">',
            '<meta name="latitude" content="../fora">',
            '<meta name="longitude" content="../fora">',
            '<meta name="postalCode" content="../fora">',
            '<meta name="streetAddress" content="../fora">',
            '<meta name="hasMenu" content="../fora">',
            '<meta name="isbn" content="../fora">',
            '<meta name="issn" content="../fora">',
            '<meta name="doi" content="../fora">',
            '<meta name="gtin" content="../fora">',
            '<meta property="schema:geo" content="../fora">',
            '<meta property="schema:isbn" content="../fora">',
            '<meta name="nome\u201aimage" content="../fora.png">',
            '<meta name="nome\u201eimage" content="../fora.png">',
            '<meta name="nome\u2030image" content="../fora.png">',
            '<meta name="nome\u2032image" content="../fora.png">',
            '<meta name="nome\u00a1image" content="../fora.png">',
            '<meta name="nome\u00bfimage" content="../fora.png">',
            '<meta name="nome\u00d7image" content="../fora.png">',
            '<meta name="nome\u2192image" content="../fora.png">',
            '<meta name="nome\uff0bimage" content="../fora.png">',
            '<meta name="nome\uff20image" content="../fora.png">',
            '<meta name="\u201aog:image" content="../fora.png">',
            '<data itemprop="nome\u201aimage" value="../fora.png">'
            'x</data>',
            '<meta content="../fora.png" name="nome\u201eimage">',
            '<meta http-equiv="Authentication-Info" content="x">',
            '<meta http-equiv="Proxy-Authentication-Info" content="x">',
            '<meta http-equiv="Sec-WebSocket-Accept" content="x">',
            '<meta http-equiv="Sec-WebSocket-Protocol" content="x">',
            '<meta http-equiv="Upgrade" content="x">',
            '<meta http-equiv="Via" content="x">',
            '<meta http-equiv="Forwarded" content="x">',
            '<meta http-equiv="X-Forwarded-Host" content="x">',
            '<meta http-equiv="X-Real-IP" content="x">',
            '<meta http-equiv="X-Original-URL" content="x">',
            '<meta http-equiv="Authorization" content="x">',
            '<meta http-equiv="Cookie" content="x">',
            '<meta http-equiv="Host" content="x">',
            '<meta http-equiv="Origin" content="x">',
            '<meta http-equiv="Referer" content="x">',
            '<?qualquer canonical="../fora"?>',
            '<?qualquer permalink="../fora"?>',
            '<?qualquer auth="../fora"?>',
            '<?qualquer token="../fora"?>',
            '<?qualquer credential="../fora"?>',
            '<?qualquer session="../fora"?>',
            '<?qualquer cookie="../fora"?>',
            '<?qualquer protocol="../fora"?>',
            '<?qualquer scheme="../fora"?>',
            '<?qualquer query="../fora"?>',
            '<?qualquer fragment="../fora"?>',
            '<?qualquer email="../fora"?>',
            '<?qualquer telephone="../fora"?>',
            '<?qualquer contact="../fora"?>',
            '<?qualquer wallet="../fora"?>',
            '<meta name="alumniOf" content="../fora">',
            '<meta name="worksFor" content="../fora">',
            '<meta name="affiliation" content="../fora">',
            '<meta name="birthPlace" content="../fora">',
            '<meta name="deathPlace" content="../fora">',
            '<meta name="place" content="../fora">',
            '<meta property="schema:alumniOf" content="../fora">',
            '<meta property="schema:worksFor" content="../fora">',
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _validar_links(texto_sintetico, SKILLS, RAIZ)
        for texto_sintetico in (
            "<details><summary>x</summary>texto</details>\n",
            '<details title="href=exemplo">texto</details>\n',
            "[^1]: nota de rodapé\n",
            "- [ ] tarefa\n",
            "prosa com [colchetes] sem link\n",
            '<details style="color:red">texto</details>\n',
            "- item\n  - subitem\n",
            "> citação comum\n",
            "- [x] tarefa feita\n",
            "<details style=color:red>texto</details>\n",
            '<details title="a &amp; b">texto</details>\n',
            '<details title="onclick=exemplo">texto</details>\n',
            '<details data-onclick="exemplo">texto</details>\n',
            '<div style="background-image:'
            'linear-gradient(red,blue)">x</div>\n',
            '<svg><rect fill="red" stroke="blue" '
            'cursor="pointer"/></svg>\n',
            '<svg><rect filter="none" clip-path="none" '
            'mask="none"/></svg>\n',
            '<svg><rect><animate attributeName="opacity" '
            'values="0;1"/></rect></svg>\n',
            '<svg><rect><animateTransform '
            'attributeName="transform" type="rotate" '
            'values="0;1"/></rect></svg>\n',
            '<div xml:lang="pt-BR">x</div>\n',
            '<meta name="description" content="texto">\n',
            '<meta property="og:title" content="texto">\n',
            '<details title="fill=url(exemplo)">x</details>\n',
            '<details data-fill="url(exemplo)">x</details>\n',
            '<details data-handler="exemplo">x</details>\n',
            '<meta name="msapplication-TileColor" '
            'content="#ffffff">\n',
            '<details data-background-image="url(exemplo)">'
            'x</details>\n',
            '<details aria-label="url(exemplo)">x</details>\n',
            '<div background-image="none">x</div>\n',
            '<style>/* nota */ .a{color:red}</style>\n',
            '<details title="url/**/(exemplo)">x</details>\n',
            '<details data-fill="url/**/(exemplo)">x</details>\n',
            '<svg><rect fill="none"/></svg>\n',
            '<div style="background:cross-fade('
            'linear-gradient(red,blue),'
            'linear-gradient(blue,red),50%)">x</div>',
            '<div style="background:element(#exemplo)">x</div>',
            '<div style="background:-moz-element(#exemplo)">'
            'x</div>',
            '<div style="background:paint(exemplo)">x</div>',
            '<div style="background:-webkit-canvas(exemplo)">'
            'x</div>',
            '<svg><rect fill="paint(exemplo)"/></svg>',
            '<svg><rect fill="element(#exemplo)"/></svg>',
            '<svg><rect><animate attributeName="fill" '
            'values="paint(exemplo)"/></rect></svg>',
            '<div style="content:attr(title)">x</div>',
            '<div data-x="texto" style="content:attr(data-x)">'
            'x</div>',
            '<div style="content:attr(data-x, \"url\")">x</div>',
            '<details title="attr(data-x url)">x</details>',
            '<details data-x="attr(data-y url)">x</details>',
            '<details title="expression(exemplo)">x</details>',
            '<div data-resource="../fora">x</div>',
            '<details title="resource=exemplo">x</details>',
            '<!DOCTYPE html>\n<div>x</div>',
            '<!DOCTYPE exemplo [ <!ENTITY interno "texto"> ]>',
            '<details title="<!DOCTYPE exemplo SYSTEM fora>">'
            'x</details>',
            '`<!DOCTYPE exemplo SYSTEM "../fora.dtd">` citação\n',
            '<meta http-equiv="default-style" '
            'content="exemplo">',
            '<div itemid="../fora" vocab="../fora">x</div>',
            '<div style="content:attr(data-url)">x</div>',
            '<div style="content:attr(data-image)">x</div>',
            '<div style="content:attr(url)">x</div>',
            '<div style="width:attr(data-x <length>)">x</div>',
            '<svg><set attributeName="data-resource" '
            'to="exemplo"/></svg>',
            '<svg><set attributeName="data-x" '
            'to="exemplo"/></svg>',
            '<svg><set attributeName="foo:opacity" '
            'to="0.5"/></svg>',
            '<!DOCTYPE exemplo [ <!ENTITY interno '
            '"system"> ]>',
            '<!DOCTYPE exemplo [ <!-- system --> ]>',
            '<div style="content:attr(xlink:href)">x</div>',
            '<div style="content:attr(--titulo)">x</div>',
            '<div style="content:attr(1titulo)">x</div>',
            '<div style="content:attr(data-src)">x</div>',
            '<div style="content:leader(dotted)">x</div>',
            '<div style="content:string(titulo)">x</div>',
            '<style>@font-face{src:local(Exemplo)}</style>',
            '<meta name="author" content="equipe">\n',
            '<meta name="creator" content="equipe">\n',
            '<meta itemprop="author" content="equipe">\n',
            '<meta property="og:site_name" content="exemplo">\n',
            '<meta name="theme-color" content="#123456">\n',
            '<meta name="msapplication-navbutton-color" '
            'content="#123456">\n',
            '<details title="target-counters(attr(data-x),page)">'
            'x</details>',
            '<details data-x="attr(xlink:href url)">x</details>',
            '<meta name="keywords" content="exemplo, teste">\n',
            '<meta property="og:type" content="website">\n',
            '<?xml version="1.0" encoding="UTF-8"?>\n',
            '<div style="content:attr(data-x, texto)">x</div>',
            '<meta property="profile:first_name" '
            'content="exemplo">\n',
            '<meta property="article:section" '
            'content="exemplo">\n',
            '<meta name="msapplication-window" '
            'content="width=800;height=600">\n',
            '<div property="og:title" content="texto">x</div>',
            '<span itemprop="author" content="equipe">x</span>',
            '<data value="123">x</data>',
            '<data itemprop="sku" value="123">x</data>',
            '<meta itemprop="name" content="exemplo">\n',
            '<meta name="viewport" '
            'content="width=device-width">\n',
            '<div property="og:title og:description" content="texto">x</div>',
            '<span itemprop="name description" content="texto">x</span>',
            '<time itemprop="datePublished" datetime="2026-12-18">x</time>',
            '<meter itemprop="ratingValue" value="4">x</meter>',
            '<meta http-equiv="Content-Type" content="text/html">',
            '<meu_meta property="og:title" content="texto">x</meu_meta>',
            '<div property="foaf:name" content="equipe">x</div>',
            '<meu_data itemprop="sku" value="123">x</meu_data>',
            '<input itemprop="name" value="exemplo">',
            '<span itemprop="provider" content="equipe">x</span>',
            '<span itemprop="addressLocality" content="Sul">x</span>',
            '<meta http-equiv="Cache-Control" content="no-cache">',
            '<meta name="generator" content="exemplo">',
            '<meta property="schema:name" content="exemplo">',
            '<meta property="schema:description" content="texto">',
            '<meta property="dc:title" content="exemplo">',
            '<span rel="author" content="equipe">x</span>',
            '<svg:animate attributeName="opacity" values="0;1"/>',
            '<?qualquer titulo="exemplo"?>',
            '<meta name="participant" content="equipe">',
            '<meta name="department" content="Sul">',
            '<div property="og:title,og:description" content="texto">x</div>',
            '<span itemprop="name;description" content="texto">x</span>',
            '<meta property="og:site_name" content="exemplo">',
            '<meta name="keywords" content="exemplo, teste">',
            '<svg-animate attributeName="opacity" to="0.5"></svg-animate>',
            '<?qualquer versao="1"?>',
            '<meta name="nome+descricao" content="texto">',
            '<div property="og:title+og:description" '
            'content="texto">x</div>',
            '<span itemprop="name#description" '
            'content="texto">x</span>',
            '<meta name="+og:title" content="texto">',
            '<meta http-equiv="X-Content-Type-Options" '
            'content="nosniff">',
            '<meta http-equiv="Referrer-Policy" '
            'content="no-referrer">',
            '<span itemprop="brand" content="equipe">x</span>',
            '<meta name="twitter:card" content="summary">',
            '<meta name="nome^descricao" content="texto">',
            '<div property="og:title^og:description" '
            'content="texto">x</div>',
            '<meta http-equiv="Content-Language" content="pt-BR">',
            '<meta http-equiv="X-UA-Compatible" content="IE=edge">',
            '<span itemprop="aggregateRating" content="5">x</span>',
            '<span itemprop="sponsor" content="equipe">x</span>',
            '<meta name="nome\u00b7descricao" content="texto">',
            '<meta name="nome`descricao" content="texto">',
            '<div property="og:title\u00b7og:description" '
            'content="texto">x</div>',
            '<?qualquer titulo="exemplo"?>',
            '<meta name="nome\u00abdescricao" content="texto">',
            '<div property="og:title\u00abog:description" '
            'content="texto">x</div>',
            '<meta name="geography" content="texto">',
            '<meta name="doing" content="texto">',
            '<meta name="nome\u201adescricao" content="texto">',
            '<meta name="nome\u2192descricao" content="texto">',
            '<div property="og:title\u201aog:description" '
            'content="texto">x</div>',
            '<meta name="placeholder" content="texto">',
            '<meta http-equiv="Vary" content="Accept">',
            '<meta http-equiv="Retry-After" content="120">',
        ):
            _validar_links(texto_sintetico, SKILLS, RAIZ)
        for texto_sintetico in (
            "[codificado](%2e%2e/fora.md)\n",
            "[fragmento](README.md#secao)\n",
            "[consulta](README.md?x=1)\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _validar_links(texto_sintetico, SKILLS, RAIZ)
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "skills").mkdir()
            (raiz / "docs").mkdir()
            (raiz / "docs" / "alvo.md").write_text(
                "# sintético\n", encoding="utf-8"
            )
            (raiz / "skills" / "atalho").symlink_to(
                raiz / "docs", target_is_directory=True
            )
            (raiz / "skills" / "atalho.md").symlink_to(
                raiz / "docs" / "alvo.md"
            )
            for texto_sintetico in (
                "[interno](atalho/alvo.md)\n",
                "[arquivo](atalho.md)\n",
                "[volta](atalho/../docs/alvo.md)\n",
                "[sobe](../skills/atalho/alvo.md)\n",
            ):
                with self.assertRaises(ValueError, msg=texto_sintetico):
                    _validar_links(
                        texto_sintetico, raiz / "skills", raiz
                    )
            _validar_links(
                "[real](../docs/alvo.md)\n", raiz / "skills", raiz
            )
            (raiz / "docs" / "outro-nome.md").hardlink_to(
                raiz / "docs" / "alvo.md"
            )
            with self.assertRaises(ValueError):
                _validar_links(
                    "[duplo](../docs/alvo.md)\n", raiz / "skills", raiz
                )
        for texto_sintetico in (
            "Execute `python scripts/backup.py --destino fora`.\n",
            "Execute `python scripts/partida.py`.\n",
            "Veja `backup.py` antes.\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _validar_mencoes(texto_sintetico, "verificacao-rapida")
        for texto_sintetico in (
            "> ```bash\n> echo sintético\n",
            "- ```bash\n  echo sintético\n",
            "> python scripts/backup.py\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _comandos(texto_sintetico)
        self.assertIn("curl ", _normalizado("c\u0301url exemplo.invalid"))
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            fora = raiz / "fora"
            fora.mkdir()
            (fora / "sintetico.py").write_text("# sintético\n", encoding="utf-8")
            (raiz / "scripts").mkdir()
            (raiz / "scripts" / "link").symlink_to(fora, target_is_directory=True)
            with self.assertRaises(ValueError):
                _validar_comando("python scripts/link/sintetico.py", raiz)
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp)
            (skills / "README.md").write_text("# índice\n", encoding="utf-8")
            receita = skills / "receita-sintetica"
            receita.mkdir()
            (receita / "SKILL.md").write_text("# receita\n", encoding="utf-8")
            self.assertEqual(_descobrir(skills), {"receita-sintetica"})
            (receita / "extra.md").write_text("extra\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                _descobrir(skills)


if __name__ == "__main__":
    unittest.main()
