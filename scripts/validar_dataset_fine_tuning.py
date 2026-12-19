#!/usr/bin/env python3
"""Validador fail-closed do registro pedido -> ação no IFC (VTX-162).

Contrato em knowledge/engenharia/ia/dataset-fine-tuning.md. Um registro só
entra no dataset futuro se passar inteiro: esquema exato (sem campo extra),
consentimento explícito vigente (ou sintético sem titular), anonimização
aplicada, nenhum identificador pessoal detectável e retenção dentro do
teto. Erros devolvem só caminho e código, nunca o valor recusado.

Uso: python scripts/validar_dataset_fine_tuning.py arquivo.json
O arquivo pode conter um registro (objeto) ou vários (lista de objetos).
Saída 0 = válido; 1 = recusado; 2 = uso/arquivo inválido.
"""

import json
import math
import re
import sys
import unicodedata
from datetime import UTC, date, datetime, timedelta

VERSAO_ESQUEMA = 1
RETENCAO_MAXIMA_DIAS = 731

CAMPOS_RAIZ = {
    "versao_esquema",
    "id_registro",
    "origem",
    "pedido",
    "contexto_ifc",
    "acao",
    "resultado",
    "consentimento",
    "anonimizacao",
    "metadados",
}
ORIGENS = {"sintetico", "consentido"}
CANAIS = {"chat", "api", "sintetico"}
ESQUEMAS_IFC = {"IFC2X3", "IFC4", "IFC4X3"}
DISCIPLINAS = {
    "arquitetura",
    "estrutura",
    "hidrossanitario",
    "eletrica",
    "mecanica",
    "coordenacao",
    "outra",
}
TIPOS_ACAO = {"funcao_dominio", "correcao_humana"}
ESTADOS_RESULTADO = {"aceito", "corrigido", "rejeitado", "erro"}
VALIDACOES_IFC = {"aprovado", "reprovado", "nao_executado"}
ESTADOS_CONSENTIMENTO = {
    "concedido",
    "sintetico_sem_titular",
    "revogado",
    "ausente",
}
ROTULOS = {"ouro", "prata", "descartar"}

# Chave com nome de identificador pessoal nunca entra, em nenhum nível de
# parametros/propriedades: o dataset guarda pedido, contexto e ação, não
# quem pediu nem de quem é o projeto.
CHAVES_PROIBIDAS = {
    "nome",
    "nome_cliente",
    "cliente",
    "email",
    "e_mail",
    "cpf",
    "cnpj",
    "rg",
    "telefone",
    "celular",
    "endereco",
    "usuario",
    "usuario_id",
    "conta",
    "conta_id",
    "projeto_nome",
    "empresa",
    "responsavel",
    "autor",
    "global_id",
    "globalid",
    "nomecliente",
    "nomecompleto",
    "nomeusuario",
    "nomeempresa",
    "nomeprojeto",
    "nomeresponsavel",
    "nomeautor",
    "nometitular",
    "username",
    "user_id",
    "titular",
    "proprietario",
    "guid",
    "senha",
    "token",
    "chave",
    "segredo",
    "api_key",
    "apikey",
    "password",
    "passwd",
    "secret",
    "credencial",
    "credential",
    "credentials",
    "private_key",
    "access_key",
    "whatsapp",
    "fone",
    "mail",
    "cep",
    "latitude",
    "longitude",
    "coordenada",
    "coordenadas",
    "cookie",
    "sessao",
    "session",
    "bearer",
    "auth",
    "passaporte",
    "cnh",
    "pis",
    "pasep",
    "nascimento",
    "data_nascimento",
    "contato",
    "pix",
    "cartao",
    "cvv",
    "iban",
    "agencia",
    "banco",
    "obra",
    "empreendimento",
    "condominio",
    "edificio",
    "projeto",
    "cidade",
    "bairro",
    "rua",
    "avenida",
    "logradouro",
    "tel",
    "cel",
    "ddd",
    "ramal",
    "eleitor",
    "titulo_eleitor",
    "documento",
    "mae",
    "conjuge",
    "dependente",
}

TOKENS_CHAVE_PROIBIDA = {
    "nome", "cliente", "email", "cpf", "cnpj", "rg", "telefone",
    "celular", "endereco", "usuario", "conta", "empresa", "responsavel",
    "autor", "guid", "senha", "token", "chave", "segredo", "titular",
    "proprietario", "globalid", "username", "userid", "password",
    "secret", "credencial", "credential", "credentials", "whatsapp",
    "fone", "cep", "latitude", "longitude", "coordenada", "coordenadas",
    "cookie", "sessao", "session", "bearer", "auth", "apikey",
    "passaporte", "cnh", "pis", "pasep", "nascimento", "pix", "cartao",
    "cvv", "iban", "empreendimento", "condominio", "logradouro",
    "eleitor", "mae", "conjuge", "dependente",
}

# Chave concatenada sem separador (globalid, emailcliente) tambem recusa:
# substring forte sobre a chave sem "_", sem token curto/ambiguo como
# "nome" (renomear), "autor" (autorizado) ou "conta" (contagem).
SUBSTRINGS_CHAVE_PROIBIDA = (
    "cliente", "email", "cpf", "cnpj", "telefone", "celular",
    "endereco", "usuario", "responsavel", "globalid", "username",
    "userid", "titular", "proprietario", "password", "secret",
    "credencial", "whatsapp", "latitude", "longitude", "apikey",
    "senha", "token", "segredo", "cookie", "sessao", "session",
    "bearer", "auth", "passaporte", "nascimento", "cartao",
    "empreendimento", "condominio", "logradouro", "eleitor",
    "dependente", "conjuge", "contato",
)

# Letra solta entre grupos (follow-up do PR #769): uma unica letra
# qualquer (caixa, acento ou alfabeto) entre os grupos, com espaco
# ou pontuacao em volta, tambem esconde o agrupamento, ex.
# 123a456a789a00. Nao e ditado nem simbolo, mas e o mesmo mecanismo
# de separador entre grupos. Palavra inteira ou duas letras entre
# grupos (follow-up do PR #774) tambem e separador quando repetida
# entre os grupos do agrupamento: unidade/conector nao anonimiza.
_LETRA_SOLTA = r"[^\W\d_]"
_SEP_LETRA = (
    r"(?:\s*(?:[^\w]|_)*\s*" + _LETRA_SOLTA
    + r"\s*(?:[^\w]|_)*\s*)"
)
# Ponto/virgula colados na letra solta (01310.a100, 4111,a1111)
# tambem sao separador: a exclusao de ponto/virgula vale so para o
# separador de simbolo sem letra, que preserva medida e lista
# legitimas (01310,100 mm; 4111, 1111, ...). Com a letra presente,
# nao ha medida nem lista a preservar.
_SEP_LETRA_NUM = _SEP_LETRA
_SEP_LETRA_CEP = _SEP_LETRA
# IP/coordenada tem tamanho de dimensao: o x de dimensao entre
# grupos (100x200x300x400) continua legitimo, outra letra solta
# nao.
_SEP_LETRA_DIMENSAO = (
    r"(?:\s*(?:[^\w]|_)*\s*(?![xX])" + _LETRA_SOLTA
    + r"\s*(?:[^\w]|_)*\s*)"
)
# Letra solta colada na borda do agrupamento (a123a456a789a00,
# 12345678900a) tambem esconde a fronteira: uma unica letra colada
# antes ou depois, sem outra letra/digito em volta, nao anonimiza.
# Codigo com duas ou mais letras coladas nao entra.
_BORDA_LETRA_ANTES = r"(?<!\w)(?:" + _LETRA_SOLTA + r")?"
_BORDA_LETRA_DEPOIS = r"(?:" + _LETRA_SOLTA + r"(?!\w)|(?!\w))"
# Separador entre grupos de CPF/CNPJ: qualquer sequencia sem letra
# nem digito (pontuacao ou simbolo, repetida sem teto), ditado
# entre os grupos (ponto/traco/barra/virgula e demais nomes de
# simbolo, maiusculas inclusive, com pontuacao em volta ou o x de
# dimensao) ou uma letra solta qualquer. Classe estreita de
# pontuacao era a brecha: simbolo, ditado ou letra fora dela
# escondia o documento.
_SEP_GRUPO = (
    r"(?:(?:[^\w]|_)+"
    r"|\s*(?:[^\w]|_)*\s*(?i:ponto\s+e\s+v[ií]rgula|dois\s+pontos"
    r"|ponto|tra[cç]o|h[ií]fen|barra|v[ií]rgula|asterisco|cerquilha"
    r"|arroba|underline|espa[cç]o|igual|mais|vezes|x)"
    r"\s*(?:[^\w]|_)*\s*"
    r"|\s*(?:[^\w]|_)*\s*(?:[^\W\d_]{2,}(?:[-_][^\W\d_]+)*|[^\W\d_](?:[-_][^\W\d_]+)+)"
    r"\s*(?:[^\w]|_)*\s*"
    r"|" + _SEP_LETRA + r")"
)
# Separador alternativo dos demais agrupamentos numericos: a classe
# estreita de simbolos tambem escondia CEP/cartao/telefone/IP/
# coordenada quando o separador era outro simbolo (%, =, +, ~, ^,
# !, ?, $, euro, estrela, bullet e afins) ou uma letra solta. Vale
# qualquer sequencia sem letra nem digito, sem virgula
# (lista/medida legitima), ou a letra solta; o CEP tambem sem
# ponto (medida legitima 12345.678 mm).
_SEP_PALAVRA = (
    r"(?:\s*(?:[^\w,]|_)*\s*(?:[^\W\d_]{2,}(?:[-_][^\W\d_]+)*|[^\W\d_](?:[-_][^\W\d_]+)+)"
    r"\s*(?:[^\w,]|_)*\s*)"
)
_SEP_NUM = r"(?:(?:[^\w,]|_)+|" + _SEP_PALAVRA + r"|" + _SEP_LETRA_NUM + r")"
_SEP_CEP = r"(?:(?:[^\w.,]|_)+|" + _SEP_LETRA_CEP + r")"
_SEP_DIMENSAO = r"(?:(?:[^\w]|_)+|" + _SEP_LETRA_DIMENSAO + r")"
# Mistura colada de x com outra letra ou simbolo entre os grupos de
# IP (192x168a10a25, 192.168x10.25) tambem esconde o agrupamento: o
# x so e dimensao legitima quando todos os separadores sao x. A
# mistura vale colada e sem virgula/ponto e virgula, para lista e
# faixa de dimensoes legitimas (100x200, 300x400; 100x200 e 300x400)
# nao sobrebloquearem.
_SEP_DIM_JUNTO_NAO_X = (
    r"(?:(?:[^\w\s,;]|_)+"
    r"|(?:[^\w\s,;]|_)*(?![xX])" + _LETRA_SOLTA
    + r"(?:[^\w\s,;]|_)*)"
)
_SEP_DIM_JUNTO = (
    r"(?:(?:[^\w\s,;]|_)+"
    r"|(?:[^\w\s,;]|_)*" + _LETRA_SOLTA
    + r"(?:[^\w\s,;]|_)*)"
)
# Mistura espacada de x com outra letra ou simbolo em IP
# (192 x 168 a 10 a 25, 192.168 x 10.25) tambem esconde o
# agrupamento. Exige ao menos dois separadores que nao sao x e
# nenhum separador com virgula/ponto e virgula, para faixa e lista
# de dimensoes legitimas (100 x 200 a 300 x 400 mm, 100 x 200 e
# 300 x 400 mm, 100 x 200, 300 x 400 mm) nao sobrebloquearem: nelas
# so um separador nao e x, ou o separador de lista tem virgula.
_SEP_DIM_MISTO_NAO_X = (
    r"(?:(?:[^\w,;]|_)+"
    r"|\s*(?:[^\w,;]|_)*\s*(?![xX])" + _LETRA_SOLTA
    + r"\s*(?:[^\w,;]|_)*\s*)"
)
_SEP_DIM_MISTO = (
    r"(?:(?:[^\w,;]|_)+"
    r"|\s*(?:[^\w,;]|_)*\s*" + _LETRA_SOLTA
    + r"\s*(?:[^\w,;]|_)*\s*)"
)
# Dominio/e-mail: simbolo no lugar do ponto, sem espaco nem
# pontuacao de frase (virgula/ponto e virgula/dois-pontos em prosa
# nao viram dominio).
_SEP_DOMINIO = r"(?:[^\w\s,;:()[\]{}<>\"']|_)+"

_SEP_DOMINIO_NU = (
    r"(?:\.+|"
    + _SEP_DOMINIO
    + r"|\s+\.+\s+"
    + r"|\s+\.+"
    + r"|(?:\s*\.\s*){2,}"
    + r"|\.+\s+(?=(?:xyz|cc|tv|uk|io|archi|mobi|biz|gov|edu|xn--"
    + r"|abc|ads|aws|bbc|ceo|cpa|cyou|dhl|diy|esq|eus|gal|gdn|gmail"
    + r"|goo|goog|gop|hsbc|ibm|ieee|imdb|inc|ing|ist|itv|jio|krd"
    + r"|lat|lds|llc|llp|ltda|med|mit|mlb|mls|mma|nba|nec|nfl|ngo"
    + r"|nhk|nico|nra|nrw|ntt|nyc|obi|ollo|ong|onl|ooo|ott|ovh|pid"
    + r"|pnc|pru|pwc|ren|ril|rmit|rsvp|ruhr|rwe|ryukyu|sap|sarl|sas"
    + r"|saxo|sbi|sbs|scb|sfr|srl|tab|thd|tiaa|tix|tvs|ubs|uol|ups"
    + r"|vig|xin|yun)\b)"
    + r"|\s*[\(\[\{<]\s*(?:\.|dot|ponto)\s*[\)\]\}>]\s*)"
)
# TLDs genericos, setoriais e de pais do dominio nu. Extensao de
# arquivo legitima do fluxo (ifc, rvt, py, md, rs, sh, pl, json)
# nao entra: arquivo/versao nao sao dominio.
_TLDS = (
    "com", "net", "org", "info", "biz", "name", "pro", "mobi", "asia",
    "tel", "travel", "jobs", "museum", "aero", "coop", "post", "geo",
    "kid", "kids", "xxx", "adult", "porn", "sex", "cam", "tube",
    "dating", "singles", "social", "network", "community", "group",
    "team", "company", "business", "agency", "studio", "design",
    "archi", "construction", "engineering", "house", "homes",
    "property", "properties", "realty", "land", "estate", "city",
    "town", "zone", "space", "world", "global", "international",
    "center", "centre", "today", "life", "live", "news", "media",
    "blog", "digital", "marketing", "consulting", "services",
    "solutions", "systems", "software", "technology", "cloud",
    "hosting", "website", "site", "online", "store", "shop",
    "shopping", "market", "markets", "sale", "deals", "discount",
    "coupons", "gifts", "flowers", "jewelry", "fashion", "clothing",
    "shoes", "beauty", "salon", "spa", "clinic", "dental", "doctor",
    "hospital", "pharmacy", "school", "education", "university",
    "college", "academy", "training", "courses", "institute",
    "science", "research", "laboratory", "lab", "computer",
    "hardware", "electronics", "mobile", "phone", "email", "mail",
    "chat", "forum", "love", "wedding", "baby", "family", "pet",
    "pets", "dog", "cat", "farm", "garden", "green", "eco", "solar",
    "energy", "power", "water", "earth", "nature", "environment",
    "climate", "weather", "sport", "sports", "soccer", "football",
    "basketball", "tennis", "golf", "fitness", "health", "yoga",
    "diet", "food", "recipes", "kitchen", "restaurant", "cafe",
    "bar", "pub", "pizza", "coffee", "beer", "wine", "tours",
    "flights", "hotels", "vacations", "holiday", "holidays",
    "cruise", "rent", "rentals", "apartments", "condos", "villas",
    "mortgage", "loans", "credit", "finance", "financial", "bank",
    "banking", "insurance", "legal", "lawyer", "attorney", "law",
    "accounting", "tax", "money", "cash", "fund", "capital",
    "investments", "trading", "forex", "crypto", "bitcoin",
    "wallet", "exchange", "casino", "poker", "bingo", "lottery",
    "games", "game", "play", "fun", "toys", "music", "band",
    "radio", "video", "videos", "stream", "streaming", "movie",
    "movies", "film", "films", "photo", "photos", "pics",
    "gallery", "art", "theater", "theatre", "cinema", "show",
    "shows", "events", "event", "party", "club", "vip", "click",
    "link", "top", "xyz", "web", "internet", "domain", "server",
    "security", "partners", "associates", "ventures", "press",
    "degree", "mba", "phd", "onion", "arpa", "int", "mil", "gov",
    "edu", "test", "example", "invalid", "localhost", "local",
    "internal", "home", "corp", "lan", "intranet", "private",
    "io", "dev", "app", "tech", "ai", "co", "br", "me", "tv", "cc",
    "us", "uk", "eu", "de", "fr", "es", "pt", "it", "nl", "be",
    "ch", "at", "se", "no", "dk", "fi", "cz", "sk", "hu", "ro",
    "bg", "gr", "tr", "ru", "ua", "jp", "cn", "kr", "in", "id",
    "th", "vn", "ph", "my", "sg", "hk", "tw", "au", "nz", "za",
    "ng", "ke", "eg", "ma", "mx", "ar", "cl", "pe", "ve", "uy",
    "bo", "ec", "gt", "cu", "pa", "cr", "sv", "hn", "ni", "jm",
    "bs", "bz", "gy", "sr", "gf", "fk", "ca", "ie", "il", "ae",
    "sa", "qa", "kw", "om", "jo", "lb", "iq", "ir", "pk", "bd",
    "lk", "np", "kh", "la", "mm", "mn", "kz", "uz", "az", "ge",
    "by", "lt", "lv", "ee", "hr", "si", "ba", "al", "mk", "is",
    "mt", "cy", "lu", "mc", "ad", "li", "sm", "va", "gg", "je",
    "im", "fm", "ly", "st", "ws", "vc", "ag", "ac", "ao", "aq",
    "as", "aw", "ax", "bb", "bf", "bh", "bi", "bj", "bm", "bn",
    "bq", "bt", "bw", "cd", "cf", "cg", "ci", "ck", "cm", "cv",
    "cw", "cx", "dj", "dm", "dz", "er", "et", "fj", "fo", "ga",
    "gb", "gd", "gh", "gi", "gl", "gm", "gn", "gp", "gq", "gs",
    "gu", "gw", "hm", "ht", "ki", "km", "kn", "kp", "ky", "lc",
    "lr", "ls", "mg", "mh", "ml", "mo", "mp", "mq", "mr", "ms",
    "mu", "mv", "mw", "mz", "na", "nc", "ne", "nf", "nr", "nu",
    "pf", "pg", "pm", "pn", "pr", "ps", "pw", "re", "rw", "sb",
    "sc", "sd", "sn", "so", "ss", "su", "sx", "sy", "sz", "tc",
    "td", "tf", "tg", "tj", "tk", "tl", "tm", "tn", "tt", "tz",
    "ug", "vg", "vi", "vu", "wf", "ye", "yt", "zm", "zw",
    # Revisao 825: genericos/setoriais restantes e pais que a lista
    # ampla ainda nao cobria (guru/expert/works/host/page/wiki e
    # afins passavam verdes). zip/mov/sh/rs/pl/py/md seguem fora:
    # extensao de arquivo do fluxo, nao dominio.
    "guru", "expert", "works", "work", "host", "page", "wiki",
    "guide", "help", "support", "care", "foo", "new", "day", "one",
    "now", "run", "win", "best", "bid", "bike", "blue", "red",
    "pink", "black", "gold", "glass", "furniture", "lighting",
    "plumbing", "repair", "supplies", "supply", "tools",
    "equipment", "contractors", "accountant", "accountants",
    "actor", "army", "auction", "audio", "author", "auto", "autos",
    "bargains", "bio", "boats", "bond", "boo", "boutique", "build",
    "builders", "buzz", "cab", "camera", "camp", "cards", "careers",
    "cars", "catering", "charity", "cheap", "church", "claims",
    "cleaning", "coach", "codes", "contact", "cooking", "cool",
    "country", "creditcard", "cricket", "cruises", "dad", "dance",
    "date", "delivery", "democrat", "dentist", "diamonds", "direct",
    "directory", "domains", "download", "engineer", "enterprises",
    "exposed", "express", "fail", "faith", "fans", "feedback",
    "fish", "fishing", "florist", "fly", "forsale", "foundation",
    "futbol", "fyi", "gives", "gmbh", "graphics", "gratis", "gripe",
    "guitars", "hair", "haus", "healthcare", "hiphop", "hockey",
    "holdings", "horse", "how", "icu", "immo", "industries", "ink",
    "insure", "irish", "kaufen", "kim", "lease", "limited", "limo",
    "living", "loan", "lol", "ltd", "luxe", "luxury", "maison",
    "management", "memorial", "men", "menu", "moda", "moe", "mom",
    "monster", "motorcycles", "nagoya", "navy", "ninja", "observer",
    "okinawa", "organic", "parts", "physio", "pictures", "plus",
    "productions", "promo", "protection", "qpon", "quebec",
    "racing", "rehab", "reise", "reisen", "report", "republican",
    "review", "reviews", "rip", "rocks", "rodeo", "rugby", "schule",
    "select", "sexy", "ski", "soy", "storage", "study", "style",
    "sucks", "surf", "surgery", "tattoo", "taxi", "tienda", "tips",
    "tires", "tokyo", "trade", "uno", "vegas", "vet", "vin",
    "vision", "vodka", "vote", "voting", "voyage", "watch",
    "webcam", "wow", "wtf", "am", "do", "to", "an", "bv", "sj",
    "bl", "mf", "um", "yu", "zr", "dd", "fx",
    # Revisao 825 (reconciliacao 05:35): TLD que nao e palavra e
    # ainda escapava com separador de prosa (barra/hifen/underline)
    # e ponto+espaco; palavra TLD nesses separadores segue ambigua
    # com prosa e fica para a revisao humana.
    "abc", "ads", "aws", "bbc", "ceo", "cpa", "cyou", "dhl", "diy",
    "esq", "eus", "gal", "gdn", "gmail", "goo", "goog", "gop",
    "hsbc", "ibm", "ieee", "imdb", "inc", "ing", "ist", "itv",
    "jio", "krd", "lat", "lds", "llc", "llp", "ltda", "med", "mit",
    "mlb", "mls", "mma", "nba", "nec", "nfl", "ngo", "nhk", "nico",
    "nra", "nrw", "ntt", "nyc", "obi", "ollo", "ong", "onl", "ooo",
    "ott", "ovh", "pid", "pnc", "pru", "pwc", "ren", "ril", "rmit",
    "rsvp", "ruhr", "rwe", "ryukyu", "sap", "sarl", "sas", "saxo",
    "sbi", "sbs", "scb", "sfr", "srl", "tab", "thd", "tiaa", "tix",
    "tvs", "ubs", "uol", "ups", "vig", "xin", "yun",
)

# Enumerar TLD nao fecha a classe: TLD real fora da lista acima
# (abc/ads/africa/amazon/android/apple/arte/aws/azure/band/casa/
# data/docs/dot/drive/free/gift/globo/here/hot/ice/inc/ing/ltda/
# med/meet/meme/office/open/orange/
# pay/pin/prime/quest/rest/rio/room/safe/search/sky/smart/song/
# sony/spot/star/talk/target/tickets/total/viva/vivo/wales/you/
# zero e centenas de outros) passava verde com ponto colado.
# Com separador de ponto (colado, espacado ou entre colchetes),
# simbolo que nao e prosa nem atribuicao (*, #, @, bullet e
# afins) ou TLD entre colchetes colados, o rotulo final generico
# com duas ou mais letras recusa sem depender da lista: leet
# (c0m), acento/homoglifo no TLD e letra separada por
# hifen/underline (c-o-m, c_o_m) tambem. Extensao de arquivo do
# fluxo nao e dominio e segue aceita; a lista de extensoes nao
# intersecta a de TLDs bloqueados (zip/mov/java/map sao arquivo
# do fluxo, como md/py/rs/sh/pl/js/ts, e nao TLD bloqueado). Barra, hifen, underline e
# ponto+espaco sao prosa legitima (pedido/acao, parede-alta,
# codigo_parede, frase seguinte): neles so TLD conhecido ou
# nao-palavra recusa, e o restante fica para a revisao humana.
_EXTENSOES_ARQUIVO = (
    "ifc", "rvt", "py", "md", "json", "rs", "sh", "pl", "zip",
    "mov", "dwg", "dxf", "pdf", "csv", "tsv", "txt", "png", "jpg",
    "jpeg", "gif", "svg", "webp", "bmp", "tif", "tiff", "mp4",
    "mp3", "wav", "ogg", "webm", "avi", "mkv", "doc", "docx",
    "xls", "xlsx", "ppt", "pptx", "odt", "ods", "odp", "yaml",
    "yml", "toml", "xml", "html", "htm", "css", "js", "ts", "tsx",
    "jsx", "mjs", "cjs", "mdx", "json5", "jsonc", "ipynb", "skp",
    "blend", "nwd", "nwc", "rfa", "rte", "ifczip", "step", "stp",
    "iges", "igs", "sat", "sab", "dgn", "dwf", "rcp", "rcs", "e57",
    "las", "laz", "pts", "asc", "tar", "gz", "bz2", "xz", "rar",
    "iso", "img", "dmg", "apk", "deb", "rpm", "msi", "exe", "dll",
    "dylib", "bin", "dat", "log", "tmp", "bak", "lock", "cfg",
    "ini", "bat", "cmd", "java", "class", "jar", "kt", "scala",
    "php", "rb", "go", "cs", "swift", "sql", "db", "sqlite",
    "parquet", "avro", "proto", "graphql", "wasm", "map", "3dm",
    "max", "obj", "stl", "ply", "fbx", "gltf", "glb", "usd",
    "usdz",
)
_ROTULO_FINAL_GENERICO = (
    r"(?!(?:"
    + "|".join(sorted(_EXTENSOES_ARQUIVO, key=len, reverse=True))
    + r")\b)"
    + r"(?=[\w-]*[^\W\d_][\w-]*[^\W\d_])[^\W\d_][\w-]*"
)
_SEP_PONTO_NU = (
    r"(?:\.+|\s+\.+\s+|\s+\.+|(?:\s*\.\s*){2,}"
    + r"|\s*[\(\[\{<]\s*(?:\.|dot|ponto)\s*[\)\]\}>]\s*)"
)
_SEP_SIMBOLO_NU = r"(?:[^\w\s,;:()[\]{}<>\"'/\-=+~^!?$%|\\&]+)"
# Revisao 825 (watchdog 06:05): separador misto colado que nao e
# prosa nem atribuicao (ponto+hifen/underline, hifen/underline
# +ponto, _-, -_, ponto+simbolo nao-prosa, simbolo+ponto e
# ponto+colchete, inclusive .[.] e .[rotulo]) tambem esconde o
# dominio nu com rotulo final generico e passava verde. Revisao
# 06:35: misto com ponto dos dois lados ou simbolo dos dois
# lados (.-., .-_, |.|, ~.~), misto colado em colchete
# (.-[rotulo], |.[rotulo], espaco antes do ponto+colchete e
# ponto espacado+colchete) idem.
_SEP_MISTO_NU = (
    r"(?:\.+[-_][._-]|[-_]\.+[-_]|\.+[|\\~^]\.+"
    r"|[|\\~^]\.+[|\\~^]|\.+[-_]|[-_]\.+|_-|-_"
    r"|\.+[|\\~^]|[|\\~^]\.+"
    # Revisao 07:05: ponto+simbolo/simbolo+ponto colados com
    # simbolo que nao e prosa (= + ! ? $ % &) tambem escondiam o
    # rotulo final generico, apesar de o contrato documentar
    # ponto+simbolo generico. Barra, virgula, ponto e virgula e
    # dois-pontos com ponto seguem pontuacao/caminho ambiguos.
    r"|\.+[=+!?$%&]|[=+!?$%&]\.+"
    r"|\.+[\(\[\{<]\s*\.\s*[\)\]\}>]|\.+[\(\[\{<]"
    r"|\.+[-_][\(\[\{<]|[|\\~^]\.+[\(\[\{<]"
    r"|\s+\.+[\(\[\{<]|\.+\s+\.+[\(\[\{<]"
    r"|\s+\.+\s+\.+[\(\[\{<])"
)
# TLD soletrado letra a letra com separador colado ou ponto
# espacado (c.o.m, c .o .m, c. o. m, c/o/m, c|o|m, [c][o][m])
# tambem passava verde: so a letra separada por espaco, hifen ou
# underline apos o ponto recusava. Exige rotulo inicial com duas
# ou mais letras e duas ou mais letras soltas, para abreviatura
# de uma letra (e.g., i.e.), secao a.b.c, arquivo, versao e
# prosa nao sobrebloquearem; virgula, ponto e virgula, dois
# pontos e igual sao pontuacao/atribuicao e seguem fora.
_SOLETRADO_NU = r"(?:(?:\s*\.\s*|[^\w\s,;:=]+)[^\W\d_](?!\w)){2,}"

# Reagrupamento nao canonico: total de 11/14 digitos em dois ou mais
# grupos de qualquer tamanho, com separador simbolo, palavra ou
# letra (pontuacao em volta inclusive) ou virgula/ponto e virgula
# colados. Lista com virgula espacada, data/hora e dimensao/faixa
# com x sao preservadas na varredura abaixo.
_SEP_REAGRUP = (
    r"(?:[^\w\d]+|[^\w\d]*[^\W\d_]+(?:[-_][^\W\d_]+)*[^\w\d]*)"
)
_PADRAO_GRUPOS_NUMERICOS = re.compile(
    r"(?<!\w)(?:[^\W\d_])?\d{1,13}(?:"
    + _SEP_REAGRUP
    + r"\d{1,13}){1,13}(?:[^\W\d_](?!\w)|(?!\w))"
)
# Mistura espacada com um so separador que nao e x, ou palavra
# qualquer entre os grupos, tambem e IP quando os quatro octetos
# sao validos (<= 255) e nao ha unidade depois do ultimo grupo:
# faixa/lista de dimensoes (octeto invalido, unidade ou virgula)
# continua legitima.
_SEP_IP_MISTO = (
    r"(?:[^\w\s\d]*)(x|\u00d7|[^\w\s\d]+|[^\W\d_]+(?:[-_][^\W\d_]+)*)"
    r"(?:[^\w\s\d]*)"
)
# Frase de duas ou mais palavras repetida identica entre os grupos
# (123 foo bar 456 foo bar 789 foo bar 01), palavra com virgula
# espacada repetida (1234 foo, 5678 foo, 901), frase com pontuacao
# interna entre as palavras (foo/bar, foo, bar, foo.bar), token
# alfanumerico repetido (foo1, 1foo, foo_1), frase com acento
# divergente numa fronteira (foo bar / foo bár), frase com uma so
# fronteiras divergentes proximas da frase de referencia (ordem
# trocada, plural, palavra extra/ausente ou frase colada, inclusive
# duas divergentes de formas distintas) e frase numa fronteira
# so de reagrupamento em dois grupos (1234567 foo bar 8901) tambem
# sao separador disfarcado; prosa com substantivos distintos por
# fronteira (1234 itens e 5678 pecas e 901 caixas) nao e.
# Token com letra (foo, foo1, 1foo, foo_1) e cola maxima de
# nao-palavra entre tokens: fronteiras forcadas pelas classes de
# caractere, sem retrocesso catastrofico em prosa longa.
_TOKEN_FRASE = r"(?:_*\d*[^\W\d_]\w*)"
_SEP_FRASE = (
    r"(?:[^\w]*" + _TOKEN_FRASE
    + r"(?:[^\w]+" + _TOKEN_FRASE + r")*[^\w]*)"
)
_PADRAO_FRASE_REPETIDA = re.compile(
    r"(?<!\w)\d{1,13}(?:" + _SEP_FRASE + r"\d{1,13}){1,13}(?!\w)"
)
_PADRAO_IP_MISTO_UM_NAO_X = re.compile(
    r"(?<!\w)(\d{1,3})\s*" + _SEP_IP_MISTO + r"\s*(\d{1,3})"
    r"\s*" + _SEP_IP_MISTO + r"\s*(\d{1,3})"
    r"\s*" + _SEP_IP_MISTO + r"\s*(\d{1,3})(?!\w)",
    re.IGNORECASE,
)

PADROES_IDENTIFICADOR = (
    # E-mail tambem espacado ou ofuscado: (arroba), [at], {at}, [.] e
    # (dot) nao anonimizam.
    (
        "email",
        re.compile(
            r"[\w.+-]+\s*(?:@|[\(\[\{<]\s*(?:arroba|at)\s*[\)\]\}>]"
            r"|\barroba\b)\s*[\w-]+"
            r"(?:\s*(?:\.+|" + _SEP_DOMINIO + r"|\bponto\b|[\(\[\{<]\s*(?:\.|dot|ponto)"
            r"\s*[\)\]\}>])\s*[\w-]+)+",
            re.IGNORECASE,
        ),
    ),
    # CPF/CNPJ com separador misto, repetido sem teto (4+ tambem),
    # qualquer pontuacao entre os grupos ou ditado (ponto/traco):
    # teto ou classe estreita no separador era a brecha, nao protecao.
    (
        "cpf_formatado",
        re.compile(
            _BORDA_LETRA_ANTES + r"\d{3}" + _SEP_GRUPO + r"\d{3}"
            + _SEP_GRUPO + r"\d{3}" + _SEP_GRUPO + r"\d{2}"
            + _BORDA_LETRA_DEPOIS
        ),
    ),
    (
        "cnpj_formatado",
        re.compile(
            _BORDA_LETRA_ANTES + r"\d{2}" + _SEP_GRUPO + r"\d{3}"
            + _SEP_GRUPO + r"\d{3}" + _SEP_GRUPO + r"\d{4}"
            + _SEP_GRUPO + r"\d{2}" + _BORDA_LETRA_DEPOIS
        ),
    ),
    ("telefone", re.compile(
        r"\(\d{2}\)(?:" + _SEP_NUM + r")?9?\d{4}" + _SEP_NUM + r"\d{4}\b")),
    (
        "url",
        re.compile(
            r"https?://|ftp://|www(?:\.+|" + _SEP_DOMINIO + r")"
            r"|\b[\w-]+(?:\.+[\w-]+)*\.+[A-Za-z]{2,}/",
            re.IGNORECASE,
        ),
    ),
    # Dominio nu, sem caminho, tambem identifica a origem. A lista
    # estreita de TLDs era a brecha (watchdog 05:05): xyz/store/
    # cloud/blog/me/tv/cc/us/uk e demais TLDs genericos, setoriais
    # e de pais passavam verdes, inclusive subdominio e caixa alta.
    # Separador ofuscado do mesmo mecanismo tambem recusa: colchetes
    # ou parenteses com ponto/dot/ponto e ponto espacado dos dois
    # lados, espaco so antes do ponto, ponto repetido espacado,
    # ponto+espaco com TLD que nao e palavra e TLD entre colchetes
    # colados (exemplo[xyz]); ditado sem colchetes (ponto com),
    # ponto+espaco com TLD palavra e pontuacao de frase sao
    # ambiguos com prosa
    # legitima e segue para a revisao humana da secao 4.
    # Reconciliacao 05:35: enumerar TLD nao fecha a classe (TLD
    # real fora da lista passava verde); com separador de ponto,
    # simbolo que nao e prosa/atribuicao ou colchete colado, o
    # rotulo final generico recusa, exceto extensao de arquivo do
    # fluxo. Barra/hifen/underline/ponto+espaco seguem so com TLD
    # conhecido ou nao-palavra, por serem prosa legitima.
    # Revisao 06:05: separador misto colado que nao e prosa
    # (.-, ._, _-, -_, .|, |., .[rotulo], .[.]) e TLD soletrado
    # letra a letra (c.o.m, c/o/m, [c][o][m]) tambem recusam no
    # mesmo contrato, sem sobrebloquear abreviatura de uma letra,
    # secao a.b.c, arquivo, versao nem prosa. Revisao 06:35:
    # misto com ponto/simbolo dos dois lados (.-., |.|), colchete
    # envolvendo ponto+rotulo ((.rotulo), .[.rotulo]), colchete
    # duplo apos ponto e soletrado apos ponto+espaco (. c o m)
    # idem, sem sobrebloquear parenteses de prosa, valor (.5),
    # arquivo entre parenteses nem frase seguinte.
    (
        "dominio",
        re.compile(
            r"(?:\b[\w-]+"
            + r"(?:"
            + _SEP_PONTO_NU
            + _ROTULO_FINAL_GENERICO
            + r"(?:"
            + _SEP_DOMINIO_NU
            + r"[\w-]+)?\b"
            + r"|"
            + r"(?:"
            + _SEP_PONTO_NU
            + r"|\.+\s+)"
            + r"(?:[^\W\d_]\s+){1,}[^\W\d_](?!\w)"
            + r"|"
            + _SEP_SIMBOLO_NU
            + _ROTULO_FINAL_GENERICO
            + r"\b"
            + r"|"
            + _SEP_MISTO_NU
            + _ROTULO_FINAL_GENERICO
            + r"\b"
            + r"|"
            + _SEP_DOMINIO_NU
            + r"(?:"
            + "|".join(sorted(_TLDS, key=len, reverse=True))
            + r"|xn--[a-z0-9-]+)"
            + r"(?:"
            + _SEP_DOMINIO_NU
            + r"[\w-]+)?\b"
            # Revisao 07:05: colchete colado com espaco interno
            # ([ rotulo ], .[ rotulo ]) e simbolo nao-prosa colado
            # em colchete (|[rotulo], /[rotulo], ~[rotulo]) tambem
            # escondiam o rotulo final generico. Nota com espaco
            # antes do colchete e ponto+espaco+colchete simples
            # seguem prosa/nota de rodape.
            + r"|[\(\[\{<]\s*"
            + _ROTULO_FINAL_GENERICO
            + r"\s*[\)\]\}>]"
            + r"|(?:\.+|[|\\~^/])[\(\[\{<]\s*"
            + _ROTULO_FINAL_GENERICO
            + r"\s*[\)\]\}>]"
            + r"|\.?[\(\[\{<]+\s*\.+\s*"
            + _ROTULO_FINAL_GENERICO
            + r"\s*[\)\]\}>]+"
            + r"|\.+\s*[\(\[\{<]{2,}\s*"
            + _ROTULO_FINAL_GENERICO
            + r"\s*[\)\]\}>]{2,}"
            # Revisao 07:50: colchete de abertura colado sem
            # fechamento, colchete duplo, sufixo colado apos o
            # fechamento e ditado dentro do colchete ([dot rotulo])
            # tambem escondiam o rotulo final generico. Nota com
            # espaco antes do colchete, comparacao colada e lista
            # espacada seguem prosa.
            + r"|[\(\[\{]+\s*(?:\.+\s*[\(\[\{]*\s*)?"
            + _ROTULO_FINAL_GENERICO
            + r"\b"
            + r"|[\(\[\{<]\s*(?:dot|ponto)\.?\s+"
            + _ROTULO_FINAL_GENERICO
            + r"\b)"
            + r"|\b[\w-]{2,}"
            + _SOLETRADO_NU
            + r")",
            re.IGNORECASE,
        ),
    ),
    (
        "ip",
        re.compile(
            r"\b(?:\d{1,3}" + _SEP_DIMENSAO + r"){3}\d{1,3}\b"
            r"|\b\d{1,3}(?:"
            + _SEP_DIM_JUNTO_NAO_X + r"\d{1,3}" + _SEP_DIM_JUNTO
            + r"\d{1,3}" + _SEP_DIM_JUNTO
            + r"|" + _SEP_DIM_JUNTO + r"\d{1,3}"
            + _SEP_DIM_JUNTO_NAO_X + r"\d{1,3}" + _SEP_DIM_JUNTO
            + r"|" + _SEP_DIM_JUNTO + r"\d{1,3}" + _SEP_DIM_JUNTO
            + r"\d{1,3}" + _SEP_DIM_JUNTO_NAO_X
            + r")\d{1,3}\b"
            r"|\b\d{1,3}(?:"
            + _SEP_DIM_MISTO_NAO_X + r"\d{1,3}"
            + _SEP_DIM_MISTO_NAO_X + r"\d{1,3}" + _SEP_DIM_MISTO
            + r"|" + _SEP_DIM_MISTO_NAO_X + r"\d{1,3}" + _SEP_DIM_MISTO
            + r"\d{1,3}" + _SEP_DIM_MISTO_NAO_X
            + r"|" + _SEP_DIM_MISTO + r"\d{1,3}"
            + _SEP_DIM_MISTO_NAO_X + r"\d{1,3}"
            + _SEP_DIM_MISTO_NAO_X
            + r")\d{1,3}\b"
        ),
    ),
    (
        "coordenada",
        re.compile(
            r"-?\d{1,2}" + _SEP_DIMENSAO + r"\d{4,}"
            + _SEP_DIMENSAO + r"-?\d{1,3}" + _SEP_DIMENSAO
            + r"\d{4,}"
            r"|-?\d{1,2}(?:"
            + _SEP_DIMENSAO + r"\d{4,}" + _SEP_DIMENSAO
            + r"-?\d{1,3}" + _SEP_LETRA
            + r"|" + _SEP_LETRA + r"\d{4,}" + _SEP_DIMENSAO
            + r"-?\d{1,3}" + _SEP_DIMENSAO
            + r")\d{4,}"
            # x nos dois separadores internos tambem e coordenada
            # (-22x123456 -47x123456, espacado inclusive): par com
            # sinal e grupos de 4+ digitos nao e dimensao legitima.
            + r"|-?\d{1,2}" + _SEP_LETRA + r"\d{4,}"
            + _SEP_DIMENSAO + r"-?\d{1,3}" + _SEP_LETRA
            + r"\d{4,}"
        ),
    ),
    (
        "documento_sem_formato",
        re.compile(
            _BORDA_LETRA_ANTES + r"\d{11,14}" + _BORDA_LETRA_DEPOIS
        ),
    ),
    (
        "cartao",
        re.compile(
            _BORDA_LETRA_ANTES + r"\d{4}(?:" + _SEP_NUM
            + r"\d{4}){3}" + _BORDA_LETRA_DEPOIS
            + r"|" + _BORDA_LETRA_ANTES + r"\d{4}" + _SEP_NUM
            + r"\d{6}" + _SEP_NUM + r"\d{5}" + _BORDA_LETRA_DEPOIS
            + r"|" + _BORDA_LETRA_ANTES + r"\d{15,19}"
            + _BORDA_LETRA_DEPOIS
        ),
    ),
    (
        "telefone_sem_parenteses",
        re.compile(
            r"\b\d{2}" + _SEP_NUM + r"9(?:" + _SEP_NUM + r")?\d{4}"
            + _SEP_NUM + r"\d{4}\b"
            r"|\b\d{2}\s*9\d{4}" + _SEP_NUM + r"\d{4}\b"
            r"|\b\d{2}" + _SEP_NUM + r"[2-5]\d{3}" + _SEP_NUM + r"\d{4}\b"
            r"|\b\d{2}\s+[2-5]\d{3}" + _SEP_NUM + r"\d{4}\b"
        ),
    ),
    ("global_id_ifc", re.compile(r"\b[0-9A-Za-z_$]{22}\b")),
    (
        "cep",
        re.compile(
            _BORDA_LETRA_ANTES + r"\d{5}" + _SEP_CEP + r"\d{3}"
            + _BORDA_LETRA_DEPOIS
        ),
    ),
    # Segredo colado no pedido/parametro tambem nao entra no dataset.
    (
        "jwt",
        re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}\b"),
    ),
    (
        "bearer",
        re.compile(
            r"\bbearer(?:\s*:\s*|\s+)[A-Za-z0-9._-]{8,}"
            r"|\bbasic(?:\s*:\s*|\s+)[A-Za-z0-9+/=]{8,}",
            re.IGNORECASE,
        ),
    ),
    (
        "chave_acesso",
        re.compile(
            r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9_-]{16,}\b"
            r"|\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}\b"
            r"|\bwhsec_[A-Za-z0-9]{16,}\b"
            r"|\bgh[pousr]_[A-Za-z0-9]{20,}\b"
            r"|\bgithub_pat_[A-Za-z0-9_]{20,}\b"
            r"|\bglpat-[A-Za-z0-9_-]{16,}\b"
            r"|\bnpm_[A-Za-z0-9]{20,}\b|\bhf_[A-Za-z0-9]{20,}\b"
            r"|\bxox[baprs]-[A-Za-z0-9-]{10,}\b|\bAIza[A-Za-z0-9_-]{20,}\b"
            r"|-{5}BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-{5}"
        ),
    ),
    (
        "senha_atribuida",
        re.compile(
            r"\b(?:senha|password|passwd|segredo|secret|api[_-]?key)"
            r"\s*[:=]\s*\S{4,}",
            re.IGNORECASE,
        ),
    ),
)
RE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{7,63}$")
RE_CHAVE = re.compile(r"^[a-z][a-z0-9_]*$")
RE_FUNCAO = re.compile(r"^[a-z][a-z0-9_]*$")
RE_TIPO_IFC = re.compile(r"^Ifc[A-Za-z]+$")
RE_REF_ANONIMA = re.compile(r"^elem-\d{4}$")
RE_VERSAO = re.compile(r"^\d+\.\d+\.\d+$")
RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_INSTANTE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$"
)
# Versao de termo/prompt e nome de modelo sao rotulos, nao texto livre:
# sem espaco nao cabe nome de pessoa/cliente disfarcado de versao.
RE_ROTULO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
RE_MODELO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
RE_DOMINIO_CAMINHO = re.compile(
    r"^[\w-]+(\.[\w-]+)+/|^[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}$"
)
# Parametro de IFC em mm nao chega a 10^12; acima disso e documento,
# telefone ou lixo numerico, nao dimensao.
NUMERO_MAXIMO = 10**12


def _data(valor):
    # So AAAA-MM-DD canonico: formato basico (20261217) e data de semana
    # ISO (2026-W51-4) que o fromisoformat aceita recusam.
    if not isinstance(valor, str) or not RE_DATA.match(valor):
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        return None


def _instante(valor):
    if not isinstance(valor, str) or not RE_INSTANTE.match(valor):
        return None
    try:
        return datetime.fromisoformat(valor)
    except ValueError:
        return None


def _sem_surrogate(valor):
    return not any(0xD800 <= ord(c) <= 0xDFFF for c in valor)


def _texto(valor, minimo, maximo):
    return (
        isinstance(valor, str)
        and _sem_surrogate(valor)
        and minimo <= len(valor.strip()) <= maximo
        and valor == valor.strip()
    )


def _em(valor, conjunto):
    return isinstance(valor, str) and valor in conjunto


def _campos_exatos(objeto, esperados, caminho, erros):
    if not isinstance(objeto, dict):
        erros.append(f"{caminho}:tipo_invalido")
        return False
    for campo in sorted(set(objeto) - esperados, key=str):
        if isinstance(campo, str) and RE_CHAVE.match(campo):
            erros.append(f"{caminho}.{campo}:campo_fora_do_esquema")
        else:
            # Nome de campo fora do esquema pode ser o proprio identificador;
            # nunca ecoar chave que nao seja nome de campo seguro.
            erros.append(f"{caminho}:campo_fora_do_esquema")
    for campo in sorted(esperados - set(objeto)):
        erros.append(f"{caminho}.{campo}:campo_ausente")
    return set(objeto) == esperados


def _nome_identificador(valor):
    # Token separado ou concatenado: "cliente123", "registrocliente" e
    # "minhasenha" sao nome/segredo disfarcado, nao rotulo opaco.
    minusculo = valor.lower()
    tokens = set(re.split(r"[^a-z0-9]+", minusculo))
    compacto = re.sub(r"[^a-z0-9]", "", minusculo)
    return bool(TOKENS_CHAVE_PROIBIDA & tokens) or any(
        trecho in compacto for trecho in SUBSTRINGS_CHAVE_PROIBIDA
    )


def _varrer_texto(valor, caminho, erros):
    # NFKC dobra largura cheia (arroba cheia vira @) e largura zero
    # nao esconde o identificador da varredura.
    # Glifo unico que o NFKC expande para duas ou mais letras
    # (numeral romano, ligadura, unidade em um so caractere) entre
    # grupos e letra solta visual, nao palavra: vira uma letra so
    # antes da normalizacao, sem tocar palavra/duas letras digitadas.
    valor = "".join(
        "a"
        if len(unicodedata.normalize("NFKC", caractere)) > 1
        and unicodedata.normalize("NFKC", caractere).isalpha()
        else caractere
        for caractere in valor
    )
    normalizado = unicodedata.normalize("NFKC", valor)
    # Todo caractere de formato (Cf: largura zero, word joiner, soft
    # hyphen, separador invisivel) e seletor de variacao sai da
    # varredura; travessao vira hifen para o separador nao esconder.
    normalizado = "".join(
        caractere
        for caractere in normalizado
        if unicodedata.category(caractere) != "Cf"
        and not "\ufe00" <= caractere <= "\ufe0f"
        and caractere != "\u034f"
    )
    for travessao in ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014",
                      "\u2015", "\u2212"):
        normalizado = normalizado.replace(travessao, "-")
    for nome, padrao in PADROES_IDENTIFICADOR:
        if padrao.search(normalizado):
            erros.append(f"{caminho}:identificador_pessoal_{nome}")

    for candidato in _PADRAO_GRUPOS_NUMERICOS.finditer(normalizado):
        texto = candidato.group()
        grupos = re.findall(r"\d+", texto)
        tamanhos = tuple(len(grupo) for grupo in grupos)
        total = sum(tamanhos)
        if not (
            (total == 11 and tamanhos != (3, 3, 3, 2))
            or (total == 14 and tamanhos != (2, 3, 3, 4, 2))
        ):
            continue
        separadores = re.split(r"\d+", texto)[1:-1]
        limpos = [
            re.sub(r"[^\w\u00d7]", "", sep, flags=re.UNICODE).lower()
            for sep in separadores
        ]
        # Dimensao com x em todos os separadores e faixa de dimensoes
        # (x, letra solta, x) nao sao documento reagrupado; a mistura
        # de IP e decidida pela regra propria abaixo.
        if all(sep in ("x", "\u00d7") for sep in limpos):
            continue
        if (
            len(limpos) == 3
            and limpos[0] in ("x", "\u00d7")
            and limpos[2] in ("x", "\u00d7")
            and len(limpos[1]) == 1
            and limpos[1].isalpha()
        ):
            continue
        # Lista com virgula/ponto e virgula espacados, decimal com
        # uma so virgula e data/hora legitimas nao sobrebloqueiam.
        if re.search(r"[,;]\s", texto):
            continue
        if len(grupos) == 2 and sum(
            sep.count(",") + sep.count(";") for sep in separadores
        ) == 1:
            continue
        if re.search(r"\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2}", texto) or (
            re.search(r"\d{1,2}:\d{2}(:\d{2})?", texto)
            and any("/" in sep or "-" in sep for sep in separadores)
        ):
            continue
        erros.append(f"{caminho}:identificador_pessoal_documento_reagrupado")
        break

    for candidato in _PADRAO_IP_MISTO_UM_NAO_X.finditer(normalizado):
        octetos = [int(candidato.group(i)) for i in (1, 3, 5, 7)]
        separadores = [candidato.group(i) for i in (2, 4, 6)]
        if any(octeto > 255 for octeto in octetos):
            continue
        if any("," in sep or ";" in sep for sep in separadores):
            continue
        depois = normalizado[candidato.end():candidato.end() + 12]
        if re.match(r"\s*(?:mm|cm|km|m|pol|polegadas?)\b", depois, re.IGNORECASE):
            continue
        limpos = [
            re.sub(r"[^\w\u00d7]", "", sep, flags=re.UNICODE).lower()
            for sep in separadores
        ]
        nao_x = [sep for sep in limpos if sep not in ("x", "\u00d7")]
        if nao_x:
            erros.append(f"{caminho}:identificador_pessoal_ip_misto")
            break

    for candidato in _PADRAO_FRASE_REPETIDA.finditer(normalizado):
        texto = candidato.group()
        # Tokeniza: grupo e token so de digitos; separador e a
        # sequencia de tokens com letra (foo1/1foo inclusive) entre
        # grupos, pontuacao interna ignorada na comparacao.
        grupos = []
        frases = []
        atual = []
        for token in re.findall(r"\w+", texto):
            if token.isdigit():
                if grupos:
                    frases.append(tuple(atual))
                    atual = []
                grupos.append(token)
            else:
                limpo = "".join(
                    caractere
                    for caractere in unicodedata.normalize(
                        "NFKD", token.lower().strip("_")
                    )
                    if unicodedata.category(caractere) != "Mn"
                )
                # foo_bar e a mesma frase que foo bar/foo-bar.
                atual.extend(parte for parte in limpo.split("_") if parte)
        separadores = re.split(r"\d+", texto)[1:-1]
        if not frases or not any(frases):
            continue
        # Frase repetida identica, ou com fronteiras divergentes
        # proximas de uma frase de referencia (ordem trocada, plural,
        # letra dobrada, palavra extra/ausente ou frase colada
        # foobar), inclusive duas divergentes de formas distintas,
        # tambem e separador disfarcado; prosa com frases distintas
        # por fronteira, sem referencia comum, segue aceita.
        frase_ref = max(set(frases), key=frases.count)
        if len(set(frases)) != 1:

            def _radical(token):
                return re.sub(r"(.)\1+", r"\1", token.rstrip("s"))

            def _perto(divergente, referencia):
                return bool(divergente) and (
                    sorted(divergente) == sorted(referencia)
                    or "".join(divergente) == "".join(referencia)
                    or any(
                        referencia[i : i + len(divergente)] == divergente
                        for i in range(len(referencia) - len(divergente) + 1)
                    )
                    or any(
                        divergente[i : i + len(referencia)] == referencia
                        for i in range(len(divergente) - len(referencia) + 1)
                    )
                    or (
                        len(divergente) == len(referencia)
                        and sum(
                            1
                            for a, b in zip(divergente, referencia, strict=True)
                            if a != b
                        )
                        == 1
                        and all(
                            _radical(a) == _radical(b)
                            for a, b in zip(divergente, referencia, strict=True)
                        )
                    )
                )

            candidatas = [frase for frase in set(frases) if len(frase) >= 2]
            frase_ref = next(
                (
                    candidata
                    for candidata in sorted(
                        candidatas, key=lambda frase: -frases.count(frase)
                    )
                    if all(
                        frase == candidata or _perto(frase, candidata)
                        for frase in frases
                    )
                ),
                None,
            )
            if frase_ref is None:
                continue
        # So o que as regras anteriores nao cobrem: frase com duas
        # ou mais palavras, palavra com virgula/ponto e virgula
        # repetida ou token alfanumerico repetido. Fronteira unica
        # so com frase curta (prosa longa entre dois numeros nao
        # vira separador) e sem palavra unica com virgula (lista).
        alfanumerico = any(
            any(caractere.isdigit() for caractere in token)
            for token in frase_ref
        )
        if len(frases) == 1 and (
            len(frase_ref) > 3
            or (len(frase_ref) < 2 and not alfanumerico)
        ):
            continue
        if len(frase_ref) < 2 and not alfanumerico and not any(
            "," in sep or ";" in sep for sep in separadores
        ):
            continue
        if frase_ref in (("x",), ("\u00d7",)):
            continue
        total = sum(len(grupo) for grupo in grupos)
        depois = normalizado[candidato.end():candidato.end() + 12]
        unidade = re.match(
            r"\s*(?:mm|cm|km|m|pol|polegadas?)\b", depois, re.IGNORECASE
        )
        eh_ip = (
            len(grupos) == 4
            and all(len(grupo) <= 3 and int(grupo) <= 255 for grupo in grupos)
            and not unidade
        )
        if total in (11, 14, 15, 16) or eh_ip:
            erros.append(
                f"{caminho}:identificador_pessoal_documento_reagrupado"
            )
            break

def _varrer_livre(valor, caminho, erros, profundidade=0):
    """Parametros/propriedades: JSON raso, chave limpa, sem identificador."""
    if profundidade > 4:
        erros.append(f"{caminho}:profundidade_excedida")
        return
    if isinstance(valor, dict):
        for chave, item in valor.items():
            if not isinstance(chave, str) or not RE_CHAVE.match(chave):
                erros.append(f"{caminho}:chave_fora_do_esquema")
                continue
            if (
                chave in CHAVES_PROIBIDAS
                or TOKENS_CHAVE_PROIBIDA & set(chave.split("_"))
                or any(
                    trecho in chave.replace("_", "")
                    for trecho in SUBSTRINGS_CHAVE_PROIBIDA
                )
            ):
                erros.append(f"{caminho}.{chave}:chave_identificadora_proibida")
            _varrer_livre(item, f"{caminho}.{chave}", erros, profundidade + 1)
    elif isinstance(valor, list):
        if len(valor) > 100:
            erros.append(f"{caminho}:lista_excedida")
        for indice, item in enumerate(valor):
            _varrer_livre(item, f"{caminho}[{indice}]", erros, profundidade + 1)
    elif isinstance(valor, str):
        if len(valor) > 500 or not _sem_surrogate(valor):
            erros.append(f"{caminho}:texto_excedido")
        _varrer_texto(valor, caminho, erros)
    elif isinstance(valor, bool) or valor is None:
        return
    elif isinstance(valor, (int, float)):
        if isinstance(valor, float) and not math.isfinite(valor):
            erros.append(f"{caminho}:numero_nao_finito")
        elif abs(valor) >= NUMERO_MAXIMO:
            erros.append(f"{caminho}:numero_excedido")
        elif len(str(int(abs(valor)))) in (11, 14):
            # CPF/CNPJ/telefone como numero, sem formato de texto.
            erros.append(f"{caminho}:identificador_pessoal_documento_numerico")
    else:
        erros.append(f"{caminho}:tipo_invalido")


def validar_registro(registro):
    """Devolve a lista de erros (caminho:código); vazia = registro válido."""
    erros = []
    if not _campos_exatos(registro, CAMPOS_RAIZ, "registro", erros):
        return erros

    if type(registro["versao_esquema"]) is not int or (
        registro["versao_esquema"] != VERSAO_ESQUEMA
    ):
        erros.append("registro.versao_esquema:versao_nao_suportada")
    if not isinstance(registro["id_registro"], str) or not RE_ID.match(
        registro["id_registro"]
    ):
        erros.append("registro.id_registro:formato_invalido")
    elif _nome_identificador(registro["id_registro"]):
        # Id e opaco: palavra de identificador nele e nome disfarcado.
        erros.append("registro.id_registro:identificador_no_id")
    origem = registro["origem"]
    if not _em(origem, ORIGENS):
        erros.append("registro.origem:valor_fora_do_esquema")

    pedido = registro["pedido"]
    if _campos_exatos(pedido, {"texto", "idioma", "canal"}, "pedido", erros):
        if not _texto(pedido["texto"], 1, 2000):
            erros.append("pedido.texto:texto_invalido")
        else:
            _varrer_texto(pedido["texto"], "pedido.texto", erros)
        if pedido["idioma"] != "pt-BR":
            erros.append("pedido.idioma:valor_fora_do_esquema")
        if not _em(pedido["canal"], CANAIS):
            erros.append("pedido.canal:valor_fora_do_esquema")

    contexto = registro["contexto_ifc"]
    campos_contexto = {"esquema_ifc", "disciplina", "unidades", "elementos"}
    if _campos_exatos(contexto, campos_contexto, "contexto_ifc", erros):
        if not _em(contexto["esquema_ifc"], ESQUEMAS_IFC):
            erros.append("contexto_ifc.esquema_ifc:valor_fora_do_esquema")
        if not _em(contexto["disciplina"], DISCIPLINAS):
            erros.append("contexto_ifc.disciplina:valor_fora_do_esquema")
        if contexto["unidades"] != "mm":
            erros.append("contexto_ifc.unidades:valor_fora_do_esquema")
        elementos = contexto["elementos"]
        if not isinstance(elementos, list) or len(elementos) > 50:
            erros.append("contexto_ifc.elementos:tipo_invalido")
        else:
            refs = set()
            for indice, elemento in enumerate(elementos):
                caminho = f"contexto_ifc.elementos[{indice}]"
                campos = {"tipo", "ref_anonima", "propriedades"}
                if not _campos_exatos(elemento, campos, caminho, erros):
                    continue
                if not isinstance(elemento["tipo"], str) or not RE_TIPO_IFC.match(
                    elemento["tipo"]
                ):
                    erros.append(f"{caminho}.tipo:formato_invalido")
                ref = elemento["ref_anonima"]
                if not isinstance(ref, str) or not RE_REF_ANONIMA.match(ref):
                    erros.append(f"{caminho}.ref_anonima:formato_invalido")
                elif ref in refs:
                    erros.append(f"{caminho}.ref_anonima:duplicada")
                if isinstance(ref, str):
                    refs.add(ref)
                if not isinstance(elemento["propriedades"], dict):
                    erros.append(f"{caminho}.propriedades:tipo_invalido")
                else:
                    _varrer_livre(
                        elemento["propriedades"], f"{caminho}.propriedades", erros
                    )

    acao = registro["acao"]
    campos_acao = {"tipo", "funcao", "versao_esquema_funcao", "parametros"}
    if _campos_exatos(acao, campos_acao, "acao", erros):
        if not _em(acao["tipo"], TIPOS_ACAO):
            erros.append("acao.tipo:valor_fora_do_esquema")
        if not isinstance(acao["funcao"], str) or not RE_FUNCAO.match(
            acao["funcao"]
        ):
            erros.append("acao.funcao:formato_invalido")
        elif _nome_identificador(acao["funcao"]):
            erros.append("acao.funcao:nome_identificador_proibido")
        if not isinstance(acao["versao_esquema_funcao"], str) or not RE_VERSAO.match(
            acao["versao_esquema_funcao"]
        ):
            erros.append("acao.versao_esquema_funcao:formato_invalido")
        if not isinstance(acao["parametros"], dict):
            erros.append("acao.parametros:tipo_invalido")
        else:
            _varrer_livre(acao["parametros"], "acao.parametros", erros)

    resultado = registro["resultado"]
    campos_resultado = {"estado", "validacao_ifc", "correcao"}
    if _campos_exatos(resultado, campos_resultado, "resultado", erros):
        if not _em(resultado["estado"], ESTADOS_RESULTADO):
            erros.append("resultado.estado:valor_fora_do_esquema")
        if not _em(resultado["validacao_ifc"], VALIDACOES_IFC):
            erros.append("resultado.validacao_ifc:valor_fora_do_esquema")
        correcao = resultado["correcao"]
        if resultado["estado"] == "corrigido":
            if not _texto(correcao, 1, 1000):
                erros.append("resultado.correcao:obrigatoria_quando_corrigido")
            else:
                _varrer_texto(correcao, "resultado.correcao", erros)
        elif correcao is not None:
            erros.append("resultado.correcao:somente_quando_corrigido")

    consentimento = registro["consentimento"]
    campos_consentimento = {
        "estado",
        "versao_termo",
        "registrado_em",
        "escopo",
        "opt_out_disponivel",
    }
    if _campos_exatos(
        consentimento, campos_consentimento, "consentimento", erros
    ):
        estado = consentimento["estado"]
        if not _em(estado, ESTADOS_CONSENTIMENTO):
            erros.append("consentimento.estado:valor_fora_do_esquema")
        if consentimento["opt_out_disponivel"] is not True:
            erros.append("consentimento.opt_out_disponivel:opt_out_obrigatorio")
        escopo = consentimento["escopo"]
        if (
            not isinstance(escopo, list)
            or not escopo
            or not all(isinstance(item, str) for item in escopo)
            or len(set(escopo)) != len(escopo)
            or not set(escopo) <= {"fine_tuning", "avaliacao"}
        ):
            erros.append("consentimento.escopo:escopo_invalido")
        elif "fine_tuning" not in escopo:
            erros.append("consentimento.escopo:sem_fine_tuning")
        if origem == "consentido":
            if estado != "concedido":
                erros.append("consentimento.estado:sem_consentimento_vigente")
            if not _texto(consentimento["versao_termo"], 1, 40) or not RE_ROTULO.match(
                consentimento["versao_termo"]
            ):
                erros.append("consentimento.versao_termo:obrigatoria")
            elif _nome_identificador(consentimento["versao_termo"]):
                erros.append("consentimento.versao_termo:identificador_no_rotulo")
            else:
                _varrer_texto(
                    consentimento["versao_termo"],
                    "consentimento.versao_termo",
                    erros,
                )
            if _data(consentimento["registrado_em"]) is None:
                erros.append("consentimento.registrado_em:data_invalida")
        elif origem == "sintetico":
            if estado != "sintetico_sem_titular":
                erros.append("consentimento.estado:sintetico_sem_titular_exigido")
            if consentimento["versao_termo"] is not None:
                erros.append("consentimento.versao_termo:sintetico_sem_termo")
            if consentimento["registrado_em"] is not None:
                erros.append("consentimento.registrado_em:sintetico_sem_data")
            if not str(registro["id_registro"]).startswith("sintetico-"):
                erros.append("registro.id_registro:sintetico_exige_prefixo")
            if isinstance(pedido, dict) and pedido.get("canal") != "sintetico":
                erros.append("pedido.canal:sintetico_exige_canal_sintetico")

    anonimizacao = registro["anonimizacao"]
    campos_anonimizacao = {"aplicada", "metodo", "verificado_em"}
    if _campos_exatos(anonimizacao, campos_anonimizacao, "anonimizacao", erros):
        if anonimizacao["aplicada"] is not True:
            erros.append("anonimizacao.aplicada:anonimizacao_obrigatoria")
        if anonimizacao["metodo"] != "remocao_e_pseudonimizacao_v1":
            erros.append("anonimizacao.metodo:valor_fora_do_esquema")
        if _data(anonimizacao["verificado_em"]) is None:
            erros.append("anonimizacao.verificado_em:data_invalida")

    metadados = registro["metadados"]
    campos_metadados = {
        "criado_em",
        "modelo",
        "versao_prompt",
        "retencao_ate",
        "qualidade",
    }
    if _campos_exatos(metadados, campos_metadados, "metadados", erros):
        criado = _instante(metadados["criado_em"])
        if criado is None or criado.tzinfo is None:
            erros.append("metadados.criado_em:instante_invalido")
            criado = None
        elif criado > datetime.now(UTC) + timedelta(days=1):
            # Registro criado no futuro nao existe; tolerancia de 1 dia
            # cobre fuso e relogio, nao ano inventado.
            erros.append("metadados.criado_em:posterior_ao_presente")
        modelo = metadados["modelo"]
        if modelo is not None and (
            not _texto(modelo, 1, 80)
            or not RE_MODELO.match(modelo)
            or RE_DOMINIO_CAMINHO.match(modelo)
        ):
            erros.append("metadados.modelo:texto_invalido")
        elif isinstance(modelo, str) and _nome_identificador(modelo):
            erros.append("metadados.modelo:identificador_no_rotulo")
        elif isinstance(modelo, str):
            _varrer_texto(modelo, "metadados.modelo", erros)
        if not _texto(metadados["versao_prompt"], 1, 40) or not RE_ROTULO.match(
            metadados["versao_prompt"]
        ):
            erros.append("metadados.versao_prompt:texto_invalido")
        elif _nome_identificador(metadados["versao_prompt"]):
            erros.append("metadados.versao_prompt:identificador_no_rotulo")
        else:
            _varrer_texto(metadados["versao_prompt"], "metadados.versao_prompt", erros)
        retencao = _data(metadados["retencao_ate"])
        if retencao is None:
            erros.append("metadados.retencao_ate:data_invalida")
        elif criado is not None:
            dias = (retencao - criado.date()).days
            if dias < 0 or dias > RETENCAO_MAXIMA_DIAS:
                erros.append("metadados.retencao_ate:fora_do_teto_de_retencao")
        qualidade = metadados["qualidade"]
        campos_qualidade = {"revisado_por_humano", "rotulo"}
        if _campos_exatos(qualidade, campos_qualidade, "metadados.qualidade", erros):
            if not isinstance(qualidade["revisado_por_humano"], bool):
                erros.append("metadados.qualidade.revisado_por_humano:tipo_invalido")
            if not _em(qualidade["rotulo"], ROTULOS):
                erros.append("metadados.qualidade.rotulo:valor_fora_do_esquema")
            if qualidade["rotulo"] == "ouro":
                if qualidade["revisado_por_humano"] is not True:
                    erros.append("metadados.qualidade.rotulo:ouro_exige_revisao_humana")
                if isinstance(resultado, dict) and (
                    not _em(resultado.get("estado"), {"aceito", "corrigido"})
                    or resultado.get("validacao_ifc") != "aprovado"
                ):
                    erros.append(
                        "metadados.qualidade.rotulo:ouro_exige_resultado_validado"
                    )
            if isinstance(resultado, dict) and _em(
                resultado.get("estado"), {"rejeitado", "erro"}
            ):
                if qualidade["rotulo"] != "descartar":
                    erros.append(
                        "metadados.qualidade.rotulo:rejeitado_ou_erro_e_descartar"
                    )

    # Cronologia: consentimento e verificacao de anonimizacao nao podem
    # ser posteriores a criacao do registro.
    criado_final = None
    if isinstance(metadados, dict):
        instante = _instante(metadados.get("criado_em"))
        if instante is not None and instante.tzinfo is not None:
            criado_final = instante.date()
    if criado_final is not None:
        if isinstance(consentimento, dict):
            registrado = _data(consentimento.get("registrado_em"))
            if registrado is not None and registrado > criado_final:
                erros.append("consentimento.registrado_em:posterior_a_criacao")
        if isinstance(anonimizacao, dict):
            verificado = _data(anonimizacao.get("verificado_em"))
            if verificado is not None and verificado > criado_final:
                erros.append("anonimizacao.verificado_em:posterior_a_criacao")

    return erros


def _objeto_sem_duplicados(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("chave_duplicada")
        objeto[chave] = valor
    return objeto


def _constante_invalida(_valor):
    raise ValueError("constante_nao_finita")


def main(argv):
    if len(argv) != 2:
        print("uso: validar_dataset_fine_tuning.py arquivo.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as arquivo:
            conteudo = json.load(
                arquivo,
                object_pairs_hook=_objeto_sem_duplicados,
                parse_constant=_constante_invalida,
            )
    except (OSError, ValueError, RecursionError):
        # JSON muito aninhado estoura a recursao do parser: arquivo
        # invalido (saida 2), nunca traceback.
        print("arquivo_invalido", file=sys.stderr)
        return 2
    registros = conteudo if isinstance(conteudo, list) else [conteudo]
    if not registros:
        print("lista_vazia")
        return 1
    recusados = 0
    ids_vistos = set()
    for indice, registro in enumerate(registros):
        erros = validar_registro(registro)
        if isinstance(registro, dict):
            id_registro = registro.get("id_registro")
            if isinstance(id_registro, str) and RE_ID.match(id_registro):
                if id_registro in ids_vistos:
                    erros = [*erros, "registro.id_registro:duplicado_no_lote"]
                ids_vistos.add(id_registro)
        if erros:
            recusados += 1
            for erro in erros:
                print(f"registro[{indice}] {erro}")
    if recusados:
        print(f"recusados: {recusados} de {len(registros)}")
        return 1
    print(f"validos: {len(registros)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
