"""VTX-158: contrato do pacote de preparação de páginas públicas com SEO.

Nenhuma página foi publicada: o teste trava o checklist, a página-modelo
sintética (JSON-LD válido, metadados obrigatórios, sem dado real), a
revisão de publicidade e a reconciliação parcial nomeada.

Endurecimento de 2026-12-19 (watchdog 01:05): variantes restantes do
mesmo mecanismo — homóglifo cirílico/grego, leet, letra espaçada ou
hifenizada partindo a promessa, sinônimo e inglês, e-mail ofuscado
``[at]``/``[dot]``, telefone com pontos, CEP/RG/CREA rotulados, IP,
domínio espaçado, handle, escape CSS e animação SMIL — também são
recusadas, sem sobrebloquear prosa legítima nem ``@media``/handle de
exemplo. Endurecimento de 2026-12-17: ``validar_modelo`` é fail-closed sobre o
modelo sintético — duplicatas (meta, canonical, título, atributo, chave
JSON-LD), URL fora de ``exemplo.invalid`` em qualquer grafia
(protocol-relative, ``mailto:``, ``tel:``, formulário, iframe, script,
meta refresh), dado pessoal ou registro profissional, promessa ou
superlativo visível e avaliação/preço/credencial no JSON-LD (inclusive
com chave escapada) são recusados, não só conferidos por presença.
"""

import html as html_mod
import json
import re
import unicodedata
import unittest
from html.parser import HTMLParser
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/paginas-publicas-seo.md"
MODELO = RAIZ / "knowledge/engenharia/paginas-publicas-seo.exemplo.html"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-158-paginas-publicas-seo-2026-12-17.md"
CANONICA = "https://exemplo.invalid/portfolio/"

_CHAVES_JSON_LD_PROIBIDAS = {
    "address",
    "aggregaterating",
    "award",
    "contactpoint",
    "email",
    "identifier",
    "offers",
    "phone",
    "price",
    "pricespecification",
    "ratingvalue",
    "review",
    "taxid",
    "telephone",
    "vatin",
}
_PROMESSAS = (
    r"\bo melhor\b",
    r"\ba melhor\b",
    r"melhor da regiao",
    r"aprovado garantido",
    r"resultado garantido",
    r"prazo garantido",
    r"\bgarantimos\b",
    r"\beconomize\b",
    r"mais rapido",
    r"unico que faz",
    r"lider de mercado",
    r"\d+\s*%\s*(de\s+)?(desconto|economia)",
    r"r\$\s*\d",
    r"\bmelhor(es)?\b",
    r"\bgarantid[oa]s?\b",
    r"\bgarantia\b",
    r"\bo mais\b",
    r"\ba mais\b",
    r"\bmais barato\b",
    r"\bpremiad[oa]s?\b",
    r"\blider\b",
    r"\bimbativel\b",
    r"\bnumero\s*1\b",
    r"\btop\s*1\b",
    r"\b100\s*%\s+(garantido|de\s+(desconto|economia))",
    r"primeiro lugar",
    r"\b100\s*%\s+aprovad",
    r"incomparavel",
    r"sem igual",
    r"\bcampea[oa]\b",
    r"\bno\s*1\b",
    r"\binsuperavel\b",
    r"\bnota maxima\b",
    r"\b(cinco|5) estrelas\b",
    r"\bsem riscos?\b",
    r"\baprovacao certa\b",
    r"\bmais (vendido|procurado)\b",
    r"\bsatisfacao total\b",
    r"\b100\s*%\s+satisfacao\b",
    r"\d+\s*%\s*off\b",
    r"\bmetade do preco\b",
    r"\bthe best\b",
    r"\bbest in\b",
    r"\bguaranteed\b",
    r"\bmarket leader\b",
    r"\btop[- ]rated\b",
    r"\bnumber one\b",
    r"#\s*1\b",
    r"\bprimeira posicao\b",
    r"\bqualidade superior\b",
    r"\bexcelencia maxima\b",
    r"\breferencia absoluta\b",
    r"\bbestseller\b",
    r"\baward[- ]winning\b",
    r"\b(five|5) stars\b",
    r"\brisk[- ]free\b",
    r"\bpadrao ouro\b",
    r"\bgold standard\b",
    r"referencia (do|no) (setor|mercado|segmento)",
    r"destaque absoluto",
    r"\bnota (10|dez)\b",
    r"sem concorrencia",
    r"top de linha",
    r"unico (no|do) (mercado|setor|segmento)",
    r"primeira escolha",
    r"numero um\b",
    r"world[- ]class",
    r"leading (firm|company|provider|brand|studio)",
    r"\bunbeatable\b",
    r"\bcheapest\b",
    r"\bfastest\b",
    r"five[- ]?stars?\b",
    r"award winner",
    r"money[- ]back",
    r"first choice",
    r"best[- ]selling",
    r"highly rated",
    r"\bno\.?\s*1\b",
    r"perfect rating",
    r"\blideres\b",
    r"\bmenor preco\b",
    r"\bpreco mais baixo\b",
    r"\b(topo|primeiro) do ranking\b",
    r"\bindustry leader\b",
    r"\btop choice\b",
    r"\bbest[- ]in[- ]class\b",
    r"\b100\s*%\s+de\s+satisfacao\b",
    r"\b(risco zero|zero risco)\b",
    r"\u2605{4,}",
    r"\ba partir de\s+(\d+|mil|dois|tres|quatro|cinco|dez)\b[^.]{0,20}\breais\b",
)
_DADOS_PESSOAIS = (
    r"[\w.+-]+@[\w-]+\.[\w.-]+",
    r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
    r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b",
    r"\b\d{5}[- ]\d{3}\b",
    r"\(?\b\d{2}\)?\s?9\d{4}[- ]\d{4}\b",
    r"\(?\b\d{2}\)?\s?[2-5]\d{3}[- ]\d{4}\b",
    r"\(?\b\d{2}\)?[- ]9[ -]?\d{4}[- ]\d{4}\b",
    r"\(?\b\d{2}\)?[- ][2-5]\d{3}[- ]\d{4}\b",
    r"\b\d{3}[ .]\d{3}[ .]\d{3}[- /]\d{2}\b",
    r"[\w.+-]+\s*(\(arroba\)|arroba)\s*[\w-]+\s*(\(ponto\)|ponto)\s*\w+",
    r"\b\d{10,}\b",
    r"\b(crea|cau)\b[-\s/]*([a-z]{2}\b)?[-\s/]*(n[ºo°.]?|numero)?[-\s:]*(?:[a-z]\s*)?\d",
    r"[\w.+-]+\s*[\[({]\s*(at|arroba)\s*[\])}]\s*[\w-]+\s*([\[({]\s*(dot|ponto)\s*[\])}]|\.)\s*\w+",
    r"\(?\b\d{2}\)?[.\- ]?9\d{4}[.\- ]\d{4}\b",
    r"\(?\b\d{2}\)?[.\- ]?[2-5]\d{3}[.\- ]\d{4}\b",
    r"\bcep\b[-\s:]*\d{5}-?\d{3}\b",
    r"\brg\b[-\s:]*\d",
    r"\b\d{2}\.\d{3}\.\d{3}-[\dx]\b",
    r"[\w.+-]+\s+at\s+[\w-]+\s+dot\s+\w+",
    r"\(?\b\d{2}\)?[/.\- ]9\d{4}[/.\- ]\d{4}\b",
    r"\(?\b\d{2}\)?[/.\- ][2-5]\d{3}[/.\- ]\d{4}\b",
    r"\b\d{1,3}\s*\.\s*\d{1,3}\s*\.\s*\d{1,3}\s*\.\s*\d{1,3}\b",
    r"(?<![\w@])@(?!media\b|import\b|context\b|type\b|graph\b|id\b"
    r"|font-face\b|keyframes\b|supports\b|charset\b|namespace\b|page\b"
    r"|exemplo(?![a-z])|ficticio(?![a-z]))[_a-z][a-z0-9._-]{1,}\b",
    r"\b\d{2}\.\d{3}-\d{3}\b",
    r"\b\d{8}-[\dx]\b",
    r"\b0800[ -]?\d{3,4}[ -]?\d{4}\b",
    r"\b(?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{1,4}\b",
    r"\b[0-9a-f]{1,4}::[0-9a-f:]*\b",
    r"\b(oab|crm|cro|crp|coren|creci|crc|crq|crf)\b[-\s/.]*([a-z]{2}\b)?[-\s/:]*(n[\u00bao\u00b0.]?|numero)?[-\s:]*(?:[a-z]\s*)?\d",
    r"\b(whatsapp|telefone|celular|fone|ligue)\b[-\s:]*\d{4,5}[-\s]\d{4}\b",
    r"\b0x[0-9a-f]{8}\b",
)
_ATRIBUTOS_URL = {
    "action",
    "background",
    "cite",
    "data",
    "formaction",
    "href",
    "archive",
    "classid",
    "code",
    "codebase",
    "dynsrc",
    "longdesc",
    "lowsrc",
    "manifest",
    "ping",
    "poster",
    "src",
    "xlink:href",
}
_TAGS_PROIBIDAS = {
    "animate",
    "animatemotion",
    "animatetransform",
    "applet",
    "audio",
    "base",
    "discard",
    "embed",
    "fencedframe",
    "form",
    "frame",
    "frameset",
    "iframe",
    "input",
    "object",
    "mpath",
    "portal",
    "set",
    "source",
    "track",
    "video",
}
_METAS_MODELO = {
    "charset",
    "description",
    "og:description",
    "og:image",
    "og:image:alt",
    "og:locale",
    "og:title",
    "og:type",
    "og:url",
    "robots",
    "theme-color",
    "twitter:card",
    "twitter:description",
    "twitter:image",
    "twitter:title",
    "viewport",
}


_HOMOGLIFOS = str.maketrans(
    {
        # Cirilico, grego e armenio que imitam letra latina; escapes
        # \uXXXX para o lint nao confundir com a letra latina (RUF001).
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0443": "y",
        "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043c": "m",
        "\u0442": "t", "\u043a": "k", "\u0432": "b", "\u043d": "h", "\u03b1": "a", "\u03b5": "e",
        "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
        "\u03c5": "u", "\u03c7": "x", "\u03c9": "w", "\u03b2": "b", "\u03b7": "n", "\u0561": "a",
        "\u0565": "e", "\u0585": "o", "\u0570": "h", "\u057d": "s", "\u0578": "n",
        "\u00f8": "o", "\u0142": "l", "\u0111": "d",
    }
)


def _normalizar(texto):
    sem_acento = "".join(
        c
        for c in unicodedata.normalize("NFKD", html_mod.unescape(texto))
        if not unicodedata.combining(c)
        and unicodedata.category(c) not in ("Cf", "Cc")
    )
    return re.sub(r"\s+", " ", sem_acento.casefold().translate(_HOMOGLIFOS))


def _decodificar_css(texto):
    """Desfaz escape CSS (``\\75rl(`` é ``url(`` para o navegador)."""

    def _hexadecimal(match):
        codigo = int(match.group(1), 16)
        return chr(codigo) if codigo < 0x110000 else ""

    sem_hex = re.sub(r"\\([0-9a-fA-F]{1,6})\s?", _hexadecimal, texto)
    return re.sub(r"\\(.)", r"\1", sem_hex, flags=re.DOTALL)


def _variantes_promessa(bruto):
    """Grafias que partem a promessa: leet, espacada, hifen/ponto/_/*."""
    def _juntar(match):
        return match.group(0).replace(" ", "")

    def _juntar_apos_primeira(match):
        junto_run = match.group(0).replace(" ", "")
        return junto_run[:1] + " " + junto_run[1:]

    padrao_espacado = r"\b(?:[a-z] )+[a-z]\b"
    espacado = re.sub(padrao_espacado, _juntar, bruto)
    espacado_apos_primeira = re.sub(
        padrao_espacado, _juntar_apos_primeira, bruto
    )
    junto = re.sub(r"(?<=[a-z])[-._/*+~:|\\=;,\u2014\u2013\u2022\u00b7'\"()\[\]{}<>](?=[a-z])", "", bruto)
    partido = re.sub(r"\b([a-z]{2,}) ([a-z]{2,})\b", r"\1\2", bruto)
    partido_curto = re.sub(r"\b([a-z]) ([a-z]{2,})\b", r"\1\2", bruto)
    variantes = {
        bruto, espacado, espacado_apos_primeira, junto, partido,
        partido_curto,
    }
    leet = str.maketrans(
        {"4": "a", "3": "e", "1": "i", "0": "o", "5": "s", "7": "t",
         "\u20ac": "e", "@": "a", "$": "s", "!": "i", "8": "b", "9": "g"}
    )
    variantes |= {v.translate(leet) for v in list(variantes)}
    return variantes


def _url_modelo_valida(valor):
    if (
        valor != valor.strip()
        or any(c.isspace() for c in valor)
        or "\\" in valor
        or any(ord(c) < 32 for c in valor)
    ):
        return False
    if valor.startswith("#"):
        return len(valor) > 1
    return valor.startswith("https://exemplo.invalid/") or valor in (
        "https://schema.org",
        "https://schema.org/",
    )


class Coletor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metas = {}
        self.links = {}
        self.imagens = []
        self.json_ld = []
        self._em_json_ld = False
        self.titulos_h1 = 0
        self.lang = None
        self.elementos = []
        self.metas_lista = []
        self.links_lista = []
        self.titulos = []
        self._em_titulo = False
        self.h1_textos = []
        self._em_h1 = False
        self.estilos = []
        self._em_estilo = False

    def handle_starttag(self, tag, attrs):
        self.elementos.append((tag, attrs))
        atributos = dict(attrs)
        if tag == "html":
            self.lang = atributos.get("lang")
        elif tag == "meta":
            self.metas_lista.append(atributos)
            chave = atributos.get("name") or atributos.get("property")
            if chave:
                self.metas[chave.casefold()] = atributos.get("content", "")
        elif tag == "link":
            self.links_lista.append(atributos)
            if atributos.get("rel"):
                self.links[atributos["rel"].casefold()] = atributos.get(
                    "href", ""
                )
        elif tag == "img":
            self.imagens.append(atributos)
        elif tag == "script" and atributos.get("type") == "application/ld+json":
            self._em_json_ld = True
            self.json_ld.append("")
        elif tag == "title":
            self._em_titulo = True
            self.titulos.append("")
        elif tag == "h1":
            self.titulos_h1 += 1
            self._em_h1 = True
            self.h1_textos.append("")
        elif tag == "style":
            self._em_estilo = True
            self.estilos.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self._em_json_ld = False
        elif tag == "title":
            self._em_titulo = False
        elif tag == "h1":
            self._em_h1 = False
        elif tag == "style":
            self._em_estilo = False

    def handle_data(self, data):
        if self._em_json_ld:
            self.json_ld[-1] += data
        if self._em_titulo:
            self.titulos[-1] += data
        if self._em_h1:
            self.h1_textos[-1] += data
        if self._em_estilo:
            self.estilos[-1] += data


def _sem_duplicadas(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError(f"chave JSON-LD duplicada: {chave}")
        objeto[chave] = valor
    return objeto


def _recusar_constante(valor):
    raise ValueError(f"constante JSON-LD proibida: {valor}")


def _conferir_json_ld(valor, erros, caminho="json-ld"):
    if isinstance(valor, dict):
        for chave, item in valor.items():
            normalizada = re.sub(r"[^a-z0-9]", "", _normalizar(chave))
            if normalizada in _CHAVES_JSON_LD_PROIBIDAS:
                erros.append(f"{caminho}: chave proibida {chave}")
            if (
                chave in ("@id", "url", "image", "item")
                and isinstance(item, str)
                and not _url_modelo_valida(item)
            ):
                erros.append(f"{caminho}.{chave}: URL fora do exemplo: {item}")
            _conferir_json_ld(item, erros, f"{caminho}.{chave}")
    elif isinstance(valor, list):
        for indice, item in enumerate(valor):
            _conferir_json_ld(item, erros, f"{caminho}[{indice}]")
    elif isinstance(valor, str) and (
        "://" in valor or valor.startswith("//") or ":" in valor.split("/")[0]
    ):
        if not _url_modelo_valida(valor):
            erros.append(f"{caminho}: URL fora do exemplo: {valor}")


def validar_modelo(texto_html):
    """Erros do modelo sintético; lista vazia só para o modelo íntegro."""
    erros = []
    coletor = Coletor()
    coletor.feed(texto_html)
    coletor.close()

    if coletor.lang != "pt-BR":
        erros.append("lang diferente de pt-BR")
    if len(coletor.titulos) != 1 or not coletor.titulos[0].strip():
        erros.append("title ausente, vazio ou duplicado")
    elif "fict" not in _normalizar(coletor.titulos[0]):
        erros.append("title sem rótulo fictício")
    if coletor.titulos_h1 != 1 or not coletor.h1_textos[0].strip():
        erros.append("h1 ausente, vazio ou duplicado")

    chaves_meta = [
        (
            m.get("name")
            or m.get("property")
            or ("charset" if m.get("charset") else "http-equiv")
        ).casefold()
        for m in coletor.metas_lista
    ]
    if len(chaves_meta) != len(set(chaves_meta)):
        erros.append("meta duplicada")
    if set(chaves_meta) != _METAS_MODELO:
        erros.append(
            f"metas fora do modelo ou ausentes: {sorted(set(chaves_meta))}"
        )
    for meta in coletor.metas_lista:
        if meta.get("http-equiv"):
            erros.append("meta http-equiv proibida no modelo")
        if meta.get("charset") and meta["charset"].casefold() != "utf-8":
            erros.append("charset diferente de utf-8")
    rels = [link.get("rel", "").casefold() for link in coletor.links_lista]
    if len(rels) != len(set(rels)):
        erros.append("link rel duplicado")
    if set(rels) != {"canonical", "icon"}:
        erros.append(f"link rel fora do modelo: {sorted(set(rels))}")

    metas = coletor.metas
    if metas.get("robots") != "noindex,follow":
        erros.append("robots do modelo não é exatamente noindex,follow")
    if coletor.links.get("canonical") != CANONICA:
        erros.append("canonical diferente da URL sintética")
    if metas.get("og:url") != CANONICA:
        erros.append("og:url diverge da canonical")
    if metas.get("og:type") != "profile" or metas.get("og:locale") != "pt_BR":
        erros.append("og:type/og:locale fora do modelo")
    if metas.get("twitter:card") != "summary_large_image":
        erros.append("twitter:card fora do modelo")
    if metas.get("twitter:image") != metas.get("og:image"):
        erros.append("twitter:image diverge de og:image")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", metas.get("theme-color", "")):
        erros.append("theme-color inválido")
    for chave in (
        "description",
        "og:title",
        "og:description",
        "og:image:alt",
        "twitter:title",
        "twitter:description",
    ):
        if not metas.get(chave, "").strip():
            erros.append(f"meta {chave} ausente ou vazia")
    if "fict" not in _normalizar(metas.get("og:title", "")):
        erros.append("og:title sem rótulo fictício")
    if "fict" not in _normalizar(metas.get("twitter:title", "")):
        erros.append("twitter:title sem rótulo fictício")

    ids = []
    for tag, attrs in coletor.elementos:
        nomes = [nome for nome, _ in attrs]
        if len(nomes) != len(set(nomes)):
            erros.append(f"atributo duplicado em <{tag}>")
        if tag in _TAGS_PROIBIDAS:
            erros.append(f"tag proibida no modelo: <{tag}>")
        if tag == "script" and dict(attrs).get("type") != "application/ld+json":
            erros.append("script que não é JSON-LD no modelo")
        for nome, bruto_valor in attrs:
            valor = bruto_valor or ""
            if nome.startswith("on"):
                erros.append(f"manipulador inline {nome} em <{tag}>")
            if nome == "id":
                ids.append(valor)
            if nome in _ATRIBUTOS_URL and not _url_modelo_valida(valor):
                erros.append(f"URL fora do exemplo em <{tag} {nome}>: {valor}")
            if re.search(r"url\s*\(", _decodificar_css(valor), re.IGNORECASE):
                erros.append(f"recurso url() em atributo {nome} de <{tag}>")
            if nome == "style" and re.search(
                r"@import|expression\(|javascript:",
                _decodificar_css(valor),
                re.IGNORECASE,
            ):
                erros.append(f"CSS inline proibido em <{tag}>")
            if nome in ("srcset", "imagesrcset"):
                for candidato in valor.split(","):
                    url = candidato.strip().split(" ")[0]
                    if not _url_modelo_valida(url):
                        erros.append(f"{nome} fora do exemplo: {url}")
            if nome == "content" and tag == "meta":
                chave = (
                    dict(attrs).get("name") or dict(attrs).get("property") or ""
                ).casefold()
                if chave in ("og:image", "og:url", "twitter:image") and (
                    not _url_modelo_valida(valor)
                ):
                    erros.append(f"meta {chave} fora do exemplo: {valor}")
    if len(ids) != len(set(ids)):
        erros.append("id duplicado")
    for tag, attrs in coletor.elementos:
        href = dict(attrs).get("href", "")
        if href.startswith("#") and href[1:] not in ids:
            erros.append(f"âncora sem alvo: {href}")
    for estilo in coletor.estilos:
        if re.search(
            r"url\(|@import|expression\(",
            _decodificar_css(estilo),
            re.IGNORECASE,
        ):
            erros.append("CSS com recurso externo ou expressão")

    prioridades = 0
    for imagem in coletor.imagens:
        for dimensao in ("width", "height"):
            valor = imagem.get(dimensao, "")
            if not valor.isdigit() or int(valor) <= 0:
                erros.append(f"imagem com {dimensao} inválida: {valor!r}")
        if len(imagem.get("alt", "").strip()) < 8:
            erros.append("imagem informativa sem alt descritivo")
        if not imagem.get("src", "").endswith(".webp"):
            erros.append("imagem do modelo fora de WebP")
        if imagem.get("decoding") != "async":
            erros.append("imagem sem decoding async")
        if imagem.get("fetchpriority") == "high":
            prioridades += 1
            if imagem.get("loading") == "lazy":
                erros.append("imagem principal com lazy-load")
        elif imagem.get("loading") != "lazy":
            erros.append("imagem secundária sem lazy-load")
    if prioridades != 1:
        erros.append("modelo sem exatamente uma imagem prioritária")

    if len(coletor.json_ld) != 1:
        erros.append("JSON-LD ausente ou duplicado")
    else:
        try:
            dados = json.loads(
                coletor.json_ld[0],
                object_pairs_hook=_sem_duplicadas,
                parse_constant=_recusar_constante,
            )
        except ValueError as exc:
            erros.append(str(exc))
        else:
            _conferir_json_ld(dados, erros)
            if not isinstance(dados, dict) or set(dados) != {
                "@context",
                "@graph",
            }:
                erros.append("JSON-LD fora do modelo: chaves de topo")
                dados = {}
            if dados.get("@context") != "https://schema.org":
                erros.append("JSON-LD @context fora do modelo")
            grafo = dados.get("@graph", [])
            if not isinstance(grafo, list):
                erros.append("JSON-LD @graph não é lista")
                grafo = []
            tipos = [item.get("@type") for item in grafo if isinstance(item, dict)]
            if len(grafo) != 3 or sorted(tipos) != [
                "BreadcrumbList",
                "ItemList",
                "Person",
            ]:
                erros.append(f"tipos JSON-LD fora do modelo: {tipos}")
            chaves_por_tipo = {
                "Person": {
                    "@id",
                    "@type",
                    "description",
                    "image",
                    "jobTitle",
                    "name",
                    "url",
                },
                "ItemList": {"@type", "itemListElement", "name"},
                "BreadcrumbList": {"@type", "itemListElement"},
            }
            for item in grafo:
                if not isinstance(item, dict):
                    erros.append("item do @graph não é objeto")
                    continue
                tipo = item.get("@type")
                if set(item) != chaves_por_tipo.get(tipo, set()):
                    erros.append(f"chaves JSON-LD fora do modelo: {tipo}")
                if tipo == "Person":
                    if "fict" not in _normalizar(item.get("name", "")):
                        erros.append("Person sem nome fictício")
                    if "fict" not in _normalizar(item.get("jobTitle", "")):
                        erros.append("Person sem cargo fictício")
                    if "fict" not in _normalizar(item.get("description", "")):
                        erros.append("Person sem descrição fictícia")
                    if item.get("url") != CANONICA:
                        erros.append("Person url diverge da canonical")
                if tipo == "ItemList" and "fict" not in _normalizar(
                    item.get("name", "")
                ):
                    erros.append("ItemList sem nome fictício")
                if tipo in ("ItemList", "BreadcrumbList"):
                    elementos = item.get("itemListElement", [])
                    if not isinstance(elementos, list) or not elementos:
                        erros.append("itemListElement ausente ou vazio")
                        continue
                    for elemento in elementos:
                        if not isinstance(elemento, dict):
                            erros.append("ListItem não é objeto")
                            continue
                        esperado = {"@type", "name", "position"} | (
                            {"url"} if tipo == "ItemList" else {"item"}
                        )
                        if set(elemento) != esperado:
                            erros.append("chaves ListItem fora do modelo")
                        if elemento.get("@type") != "ListItem":
                            erros.append("elemento sem @type ListItem")
                        if type(elemento.get("position")) is not int:
                            erros.append("position não é inteiro")
                        if tipo == "ItemList" and not re.search(
                            r"fict|exemplo",
                            _normalizar(elemento.get("name", "")),
                        ):
                            erros.append("projeto exibido sem rótulo fictício")
                    posicoes = [
                        e.get("position")
                        for e in elementos
                        if isinstance(e, dict)
                    ]
                    if posicoes != list(range(1, len(elementos) + 1)):
                        erros.append("itemListElement fora de sequência")

    bruto = _normalizar(texto_html)
    extensoes = {
        "avif", "css", "gif", "htm", "html", "ico", "jpeg", "jpg", "js",
        "json", "pdf", "png", "svg", "txt", "webp", "woff", "woff2", "xml",
    }
    for dominio in re.findall(r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b", bruto):
        if dominio in ("exemplo.invalid", "schema.org"):
            continue
        if dominio.rsplit(".", 1)[1] in extensoes:
            continue
        erros.append(f"domínio fora do exemplo no modelo: {dominio}")
    if re.search(
        r"\b[a-z0-9-]+\s+\.\s+"
        r"(com|net|org|br|xyz|io|dev|app|site|online|info|tech|blog|store|pro|design|studio|digital|agency|company|solutions|consulting|me|co|ai|adv|eng|arq|imob|advocacia|arquitetura|engenharia|construcao|imobiliaria|clinica|odonto|contabil|juridico)\b",
        bruto,
    ) or re.search(
        r"\b[a-z0-9-]+\s*(?:[\[(]\s*(?:dot|ponto)\s*[\])]\s*"
        r"|\s+(?:dot|ponto)\s+)"
        r"(com|net|org|br|xyz|io|dev|app|site|online|info|tech|blog|store|pro|design|studio|digital|agency|company|solutions|consulting|me|co|ai|adv|eng|arq|imob|advocacia|arquitetura|engenharia|construcao|imobiliaria|clinica|odonto|contabil|juridico)\b",
        bruto,
    ):
        erros.append("domínio espaçado fora do exemplo no modelo")
    variantes = _variantes_promessa(bruto)
    for padrao in _PROMESSAS:
        if any(re.search(padrao, variante) for variante in variantes):
            erros.append(f"promessa ou superlativo no modelo: {padrao}")
    for padrao in _DADOS_PESSOAIS:
        if re.search(padrao, bruto):
            erros.append(f"dado pessoal ou registro no modelo: {padrao}")
    return erros


class TestVTX158PaginasPublicasSeo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.minusculo = cls.texto.lower()
        cls.html = MODELO.read_text(encoding="utf-8")
        cls.coletor = Coletor()
        cls.coletor.feed(cls.html)

    def test_estado_preparacao_nenhuma_pagina_publicada(self):
        self.assertIn("Preparação completa, nenhuma página", self.texto)
        self.assertIn("parcial nomeada", self.minusculo)
        self.assertIn("adiada até 3 clientes pagantes", self.minusculo)
        self.assertIn("nenhum dado real", self.minusculo)

    def test_checklist_seo_completo(self):
        for trecho in (
            "### 2.1 Renderização no servidor",
            "### 2.2 Metadados e OpenGraph",
            "### 2.3 Dados estruturados schema.org",
            "### 2.4 Imagens otimizadas",
            "### 2.5 Visualizador leve",
            "### 2.6 Desempenho e Core Web Vitals",
            "LCP até 2,5 s, INP até 200 ms, CLS até 0,1",
            "### 2.7 Acessibilidade",
            "WCAG 2.2 AA",
            "### 2.8 Indexação e descoberta",
            "sitemap.xml",
            "### 2.9 Privacidade",
        ):
            self.assertIn(trecho, self.texto)

    def test_modelo_metadados_obrigatorios(self):
        coletor = self.coletor
        self.assertEqual(coletor.lang, "pt-BR")
        self.assertEqual(coletor.titulos_h1, 1)
        for chave in (
            "description",
            "robots",
            "theme-color",
            "og:title",
            "og:description",
            "og:type",
            "og:url",
            "og:image",
            "og:image:alt",
            "og:locale",
            "twitter:card",
            "twitter:title",
            "twitter:description",
            "twitter:image",
        ):
            self.assertTrue(coletor.metas.get(chave), chave)
        # Modelo é prévia: nasce fora do índice até a publicação aprovada.
        self.assertIn("noindex", coletor.metas["robots"])
        self.assertTrue(coletor.links["canonical"].startswith("https://"))
        self.assertIn("<title>", self.html)
        for imagem in coletor.imagens:
            self.assertTrue(imagem.get("width"), imagem)
            self.assertTrue(imagem.get("height"), imagem)
            self.assertIn("alt", imagem)

    def test_modelo_json_ld_valido_e_coerente(self):
        self.assertEqual(len(self.coletor.json_ld), 1)
        dados = json.loads(self.coletor.json_ld[0])
        self.assertEqual(dados["@context"], "https://schema.org")
        tipos = {item["@type"] for item in dados["@graph"]}
        self.assertTrue({"Person", "ItemList", "BreadcrumbList"} <= tipos)
        pessoa = next(i for i in dados["@graph"] if i["@type"] == "Person")
        self.assertIn("Fictício", pessoa["name"])
        # Sem avaliação, preço ou credencial inventada no dado estruturado.
        bruto = self.coletor.json_ld[0]
        for proibido in ("aggregateRating", "review", "price", "award"):
            self.assertNotIn(proibido, bruto)

    def test_modelo_sem_dado_real(self):
        # Todo endereço do modelo é do domínio reservado de exemplo.
        urls = re.findall(r"https?://[^\s\"'<>]+", self.html)
        self.assertTrue(urls)
        for url in urls:
            self.assertTrue(
                url.startswith("https://exemplo.invalid")
                or url.startswith("https://schema.org"),
                url,
            )
        self.assertIn("fictício", self.html.lower())
        self.assertNotIn("@gmail", self.html)
        self.assertIsNone(re.search(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", self.html))
        self.assertIsNone(re.search(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b", self.html))

    def test_modelo_integro_passa_no_validador_fail_closed(self):
        self.assertEqual(validar_modelo(self.html), [])

    def test_validador_recusa_mutacoes_sinteticas(self):
        mutacoes = {
            "robots index duplicado": self.html.replace(
                '<meta name="robots"',
                '<meta name="robots" content="index,follow">\n'
                '  <meta name="robots"',
            ),
            "canonical real protocol-relative": self.html.replace(
                '<link rel="canonical"',
                '<link rel="canonical" href="//portfolio-real.example.com/">\n'
                '  <link rel="canonical"',
            ),
            "og:image fora do exemplo": self.html.replace(
                'content="https://exemplo.invalid/portfolio/social-1200x630.webp"',
                'content="//cdn-real.example.com/social.webp"',
                1,
            ),
            "script rastreador": self.html.replace(
                "</body>",
                '<script src="//tracker.example.com/x.js"></script></body>',
            ),
            "formulário e contato reais": self.html.replace(
                "</main>",
                '<form action="//leads.example.com/enviar"></form>'
                '<a href="mailto:contato@escritorio-real.com.br">e</a>'
                '<a href="tel:+5511999998888">t</a></main>',
            ),
            "avaliação e oferta escapadas no JSON-LD": self.html.replace(
                '"image": "https://exemplo.invalid/portfolio/retrato-800x800.webp"',
                '"image": "https://exemplo.invalid/portfolio/retrato-800x800.webp",'
                ' "\\u0061ggregateRating": {"ratingValue": 5},'
                ' "offers": {"priceSpecification": {"price": 100}}',
            ),
            "chave duplicada no JSON-LD": self.html.replace(
                '"name": "Nome Fictício",',
                '"name": "Nome Fictício", "name": "Pessoa Real Sintetica",',
            ),
            "contato no JSON-LD": self.html.replace(
                '"url": "https://exemplo.invalid/portfolio/",\n        "image"',
                '"url": "https://exemplo.invalid/portfolio/",'
                ' "email": "contato@escritorio-real.com.br",'
                ' "telephone": "+55 11 99999-8888",'
                ' "address": "Rua Exemplo, 123",\n        "image"',
            ),
            "promessa e superlativo visíveis": self.html.replace(
                "sem promessa de\n      resultado, prazo ou aprovação.",
                "o melhor da região, projeto aprovado garantido, "
                "economize 40%.",
            ),
            "imagem inválida fora do exemplo": self.html.replace(
                'src="https://exemplo.invalid/portfolio/retrato-800x800.webp"',
                'src="//cdn-real.example.com/retrato.webp"',
            )
            .replace('width="800" height="800"', 'width="0" height="abc"')
            .replace('alt="Retrato de exemplo, sem pessoa real"', 'alt=""'),
            "título duplicado": self.html.replace(
                "</title>", "</title><title>Outro título</title>"
            ),
            "meta refresh para fora": self.html.replace(
                '<meta name="viewport"',
                '<meta http-equiv="refresh" '
                'content="0;url=//site-real.example.com/">\n'
                '  <meta name="viewport"',
            ),
            "iframe externo": self.html.replace(
                "</main>",
                '<iframe src="//video.example.com/embed"></iframe></main>',
            ),
            "registro e documento sem formatação": self.html.replace(
                "Registro profissional,",
                "CREA-SP 1234567890, CPF 12345678901, "
                "telefone 11999998888. Registro profissional,",
            ),
            "atributo duplicado": self.html.replace(
                '<html lang="pt-BR">', '<html lang="pt-BR" lang="en">'
            ),
            "âncora sem alvo": self.html.replace(
                'href="#contato"', 'href="#inexistente"'
            ),
            # Regressões do revisor independente (sondagem sintética):
            "googlebot index e ROBOTS maiúsculo": self.html.replace(
                '<meta name="robots"',
                '<meta name="googlebot" content="index,follow">'
                '<meta name="ROBOTS" content="index,follow">\n'
                '  <meta name="robots"',
            ),
            "meta author e geo": self.html.replace(
                '<meta name="robots"',
                '<meta name="author" content="Pessoa Real">'
                '<meta name="geo.position" content="-23.5;-46.6">\n'
                '  <meta name="robots"',
            ),
            "ping, manifest, imagesrcset e url() inline": self.html.replace(
                '<html lang="pt-BR">',
                '<html lang="pt-BR" manifest="//cdn.example.com/a">',
            )
            .replace(
                '<link rel="icon"',
                '<link rel="icon" imagesrcset="//cdn.example.com/i.svg 1x"',
            )
            .replace(
                '<a href="#contato">',
                '<a href="#contato" ping="https://tracker.example.com/p">',
            )
            .replace(
                '<main id="conteudo">',
                '<main id="conteudo" '
                'style="background:url(//cdn.example.com/x.webp)">',
            ),
            "sameAs sem esquema e worksFor no JSON-LD": self.html.replace(
                '"image": "https://exemplo.invalid/portfolio/retrato-800x800.webp"',
                '"image": "https://exemplo.invalid/portfolio/retrato-800x800.webp",'
                ' "sameAs": ["instagram.com/perfil-real"],'
                ' "worksFor": {"@type": "Organization",'
                ' "name": "Empresa Real"}, "priceRange": "$$", "rating": 5',
            ),
            "contexto JSON-LD com vocabulário externo": self.html.replace(
                '"@context": "https://schema.org",',
                '"@context": ["https://schema.org",'
                ' {"@vocab": "vocabulario-real.example.com/"}],',
            ),
            "promessa variante": self.html.replace(
                "sem promessa de\n      resultado, prazo ou aprovação.",
                "entrega garantida, o mais premiado, numero 1, mais barato.",
            ),
            "telefone fixo, CPF e CEP espaçados": self.html.replace(
                "Registro profissional,",
                "telefone 11 3333-4444, documento 123 456 789 01, "
                "CEP 01310 100. Registro profissional,",
            ),
            "URL JSON-LD sem esquema": self.html.replace(
                '"url": "https://exemplo.invalid/portfolio/projetos/'
                'residencia-exemplo-a/"',
                '"url": "portfolio-real.xyz/projetos/a/"',
            )
            .replace(
                '"@id": "https://exemplo.invalid/portfolio/#pessoa"',
                '"@id": "portfolio-real.xyz/pessoa"',
            )
            .replace(
                '"item": "https://exemplo.invalid/"',
                '"item": "portfolio-real.xyz/"',
            ),
            "telefone com hífen e 9 espaçado": self.html.replace(
                "Registro profissional,",
                "telefone 11-98765-4321 e (11) 9 8765-4321. "
                "Registro profissional,",
            ),
            "promessa e e-mail com zero-width": self.html.replace(
                "sem promessa de\n      resultado, prazo ou aprovação.",
                "o mel\u200bhor, contato\u200b@escritorio-real.xyz.",
            ),
            "domínio .xyz e ping com segunda URL": self.html.replace(
                '<a href="#contato">',
                '<a href="#contato" ping="https://exemplo.invalid/a '
                'https://tracker-real.xyz/b">',
            ).replace(
                "Canal de contato aprovado",
                "Visite escritorio-real.xyz. Canal de contato aprovado",
            ),
            "primeiro lugar e 100% aprovado": self.html.replace(
                "sem promessa de\n      resultado, prazo ou aprovação.",
                "primeiro lugar, 100% aprovado, incomparável.",
            ),
            "frame e fill url()": self.html.replace(
                "</main>",
                '<frame src="https://exemplo.invalid/x">'
                '<svg><rect fill="url(//cdn.example.com/x)"/></svg></main>',
            ),
        }
        for nome, mutado in mutacoes.items():
            with self.subTest(mutacao=nome):
                self.assertNotEqual(mutado, self.html, nome)
                self.assertTrue(validar_modelo(mutado), nome)

    def test_regressao_watchdog_0105_variantes_restantes(self):
        ancora = "sem promessa de\n      resultado, prazo ou aprovação."
        registro = "Registro profissional,"
        mutacoes = {
            "homoglifo cirilico": self.html.replace(
                ancora, "o m\u0435lhor da cidade."
            ),
            "leet": self.html.replace(ancora, "resultado g4rantido."),
            "letra espacada": self.html.replace(ancora, "o m e l h o r."),
            "hifen partindo": self.html.replace(ancora, "o mel-hor."),
            "sinonimos": self.html.replace(
                ancora,
                "insuperável, nota máxima, cinco estrelas, sem risco, "
                "aprovação certa, mais vendido, 50% off.",
            ),
            "ingles": self.html.replace(
                ancora,
                "the best, guaranteed results, market leader, "
                "top rated, number one.",
            ),
            "email ofuscado": self.html.replace(
                registro,
                "contato [at] escritorio-real [dot] com. " + registro,
            ),
            "telefone com pontos": self.html.replace(
                registro, "telefone 11.98765.4321. " + registro
            ),
            "cep rg crea rotulados": self.html.replace(
                registro,
                "CEP 01310100, RG 12.345.678-9, CREA-SP nº 123456. "
                + registro,
            ),
            "ip dominio espacado e handle": self.html.replace(
                "Canal de contato aprovado",
                "Servidor 203.0.113.10, escritorio-real . com . br, "
                "@escritorioreal. Canal de contato aprovado",
            ),
            "escape css e smil": self.html.replace(
                "</main>",
                '<p style="background:\\75rl(//203.0.113.10/x.webp)">x</p>'
                '<svg><a href="#contato"><animate attributeName="href" '
                'values="#contato;https://real.example.com/"/></a></svg>'
                "</main>",
            ),
        }
        for nome, mutado in mutacoes.items():
            with self.subTest(mutacao=nome):
                self.assertNotEqual(mutado, self.html, nome)
                self.assertTrue(validar_modelo(mutado), nome)
        controles = {
            "prosa legitima": self.html.replace(
                ancora,
                "melhorar o processo, nota de exemplo, cinco projetos, "
                "risco avaliado e aprovação do cliente necessária.",
            ),
            "handle de exemplo e versao": self.html.replace(
                "Canal de contato aprovado",
                "Handle @exemplo_ficticio, versão 2.2 do modelo. "
                "Canal de contato aprovado",
            ),
            "rotulo sem numero": self.html.replace(
                registro,
                "CEP de exemplo e CREA/CAU quando exibido. " + registro,
            ),
            "letras soltas legitimas": self.html.replace(
                ancora, "a e o processo descritos sem promessa."
            ),
        }
        for nome, controle in controles.items():
            with self.subTest(controle=nome):
                self.assertNotEqual(controle, self.html, nome)
                self.assertEqual(validar_modelo(controle), [], nome)

    def test_revisao_817_watchdog_0105_variantes_restantes(self):
        ancora = "sem promessa de\n      resultado, prazo ou aprovação."
        registro = "Registro profissional,"
        mutacoes = {
            "promessa com underscore barra asterisco": self.html.replace(
                ancora, "o m_e_l_h_o_r, m/e/l/h/o/r, m*e*l*h*o*r."
            ),
            "homoglifo armenio": self.html.replace(
                ancora, "o melh\u0585r."
            ),
            "sinonimos ingles restantes": self.html.replace(
                ancora,
                "bestseller, award-winning, five stars, risk-free, "
                "padrão ouro.",
            ),
            "email at dot por extenso": self.html.replace(
                registro,
                "contato at escritorio-real dot com. " + registro,
            ),
            "dominio colchete e palavra": self.html.replace(
                "Canal de contato aprovado",
                "escritorio-real [dot] com, outro-real dot net. "
                "Canal de contato aprovado",
            ),
            "ip espacado e telefone com barras": self.html.replace(
                registro,
                "Servidor 203 . 0 . 113 . 10, telefone "
                "11/98765/4321. " + registro,
            ),
            "smil discard": self.html.replace(
                "</main>",
                '<svg><a href="#contato"><discard/></a></svg></main>',
            ),
        }
        for nome, mutado in mutacoes.items():
            with self.subTest(mutacao=nome):
                self.assertNotEqual(mutado, self.html, nome)
                self.assertTrue(validar_modelo(mutado), nome)
        controles = {
            "prosa com at e dot soltos": self.html.replace(
                ancora,
                "processo descrito at etapa inicial, dot de exemplo, "
                "risco avaliado e padrão de exemplo.",
            ),
            "versao e fracao legitimas": self.html.replace(
                "Canal de contato aprovado",
                "Versão 2.2, etapa 1/2 do processo. "
                "Canal de contato aprovado",
            ),
        }
        for nome, controle in controles.items():
            with self.subTest(controle=nome):
                self.assertNotEqual(controle, self.html, nome)
                self.assertEqual(validar_modelo(controle), [], nome)

    def test_revisao_817_watchdog_0150_variantes_restantes(self):
        ancora = "sem promessa de\n      resultado, prazo ou aprovação."
        registro = "Registro profissional,"
        mutacoes = {
            "palavra partida e separadores restantes": self.html.replace(
                ancora,
                "o mel hor, m+e+l+h+o+r, m~e~l~h~o~r, "
                "m|e|l|h|o|r, melh\u00f8r.",
            ),
            "leet com simbolo": self.html.replace(
                ancora, "o m\u20aclhor, g@r@ntido, garant!do."
            ),
            "sinonimos restantes": self.html.replace(
                ancora,
                "referência do setor, destaque absoluto, nota 10, "
                "sem concorrência, top de linha, único no mercado, "
                "primeira escolha, número um.",
            ),
            "ingles restantes": self.html.replace(
                ancora,
                "world-class, leading firm, unbeatable, cheapest, "
                "fastest, five-star, award winner, money-back, "
                "first choice, best-selling, highly rated, no. 1, "
                "perfect rating.",
            ),
            "email chaves e telefone colado": self.html.replace(
                registro,
                "contato {at} escritorio-real {dot} com, "
                "telefone (11)98765.4321 e 0800 123 4567. "
                + registro,
            ),
            "cep pontuado rg cau ipv6": self.html.replace(
                registro,
                "CEP 01.310-100, documento 12345678-9, CAU A123456, "
                "servidor 2001:db8::1. " + registro,
            ),
            "dominio tld restante e handle curto": self.html.replace(
                "Canal de contato aprovado",
                "escritorio-real dot tech, outro-real [dot] store, "
                "@_escritorioreal. Canal de contato aprovado",
            ),
        }
        for nome, mutado in mutacoes.items():
            with self.subTest(mutacao=nome):
                self.assertNotEqual(mutado, self.html, nome)
                self.assertTrue(validar_modelo(mutado), nome)
        controles = {
            "prosa legitima restante": self.html.replace(
                ancora,
                "busca por excelência no processo, referência "
                "bibliográfica de exemplo, etapa premium descrita, "
                "leading paragraph de exemplo.",
            ),
            "nota e rotulo de exemplo": self.html.replace(
                registro,
                "nota de exemplo, CEP de exemplo e CREA/CAU quando "
                "exibido. " + registro,
            ),
        }
        for nome, controle in controles.items():
            with self.subTest(controle=nome):
                self.assertNotEqual(controle, self.html, nome)
                self.assertEqual(validar_modelo(controle), [], nome)

    def test_revisao_817_watchdog_0220_variantes_restantes(self):
        ancora = "sem promessa de\n      resultado, prazo ou aprovação."
        registro = "Registro profissional,"
        mutacoes = {
            "sinonimos e ingles restantes": self.html.replace(
                ancora,
                "líderes do setor, menor preço, preço mais baixo, "
                "topo do ranking, industry leader, top choice, "
                "best-in-class, 100% de satisfação, risco zero, "
                "a partir de mil reais.",
            ),
            "separadores restantes e estrelas": self.html.replace(
                ancora,
                "m=e=l=h=o=r, m;e;l;h;o;r, m,e,l,h,o,r, "
                "\u2605\u2605\u2605\u2605\u2605 avaliacao.",
            ),
            "registro conselho e contato rotulado": self.html.replace(
                registro,
                "OAB/SP 123456, CRM-SP 123456, whatsapp 98765-4321, "
                "ligue 4003-1234, servidor 0xcb00710a. " + registro,
            ),
            "dominio tld setorial espacado": self.html.replace(
                "Canal de contato aprovado",
                "escritorio-real . advocacia, outro-real . arquitetura. "
                "Canal de contato aprovado",
            ),
        }
        for nome, mutado in mutacoes.items():
            with self.subTest(mutacao=nome):
                self.assertNotEqual(mutado, self.html, nome)
                self.assertTrue(validar_modelo(mutado), nome)
        controles = {
            "prosa legitima restante": self.html.replace(
                ancora,
                "preco descrito sem valor, ranking de exemplo citado, "
                "valores em reais descritos, estrela de exemplo.",
            ),
            "rotulo sem numero restante": self.html.replace(
                registro,
                "OAB/CRM quando exibido, telefone de exemplo, "
                "ligue para o canal aprovado. " + registro,
            ),
        }
        for nome, controle in controles.items():
            with self.subTest(controle=nome):
                self.assertNotEqual(controle, self.html, nome)
                self.assertEqual(validar_modelo(controle), [], nome)

    def test_publicidade_etica_confea_crea_cau(self):
        for trecho in (
            "## 4. Publicidade e ética profissional (CONFEA/CREA/CAU)",
            "Pode:",
            "Não pode:",
            "Prometer resultado, prazo, aprovação em órgão",
            "Superlativo ou comparação com concorrente",
            "fora das atribuições profissionais",
            "sem\n  autorização",
            "é parecer jurídico nem transcrição",
            "revisão humana",
        ):
            self.assertIn(trecho, self.texto)

    def test_ferramentas_gratis_open_source(self):
        for trecho in (
            "## 5. Ferramentas grátis ou open-source",
            "Lighthouse",
            "axe-core",
            "sharp/libvips",
            "Search Console (grátis)",
            "nenhuma ferramenta paga entra sem",
        ):
            self.assertIn(trecho, self.texto)

    def test_links_relativos_existem(self):
        for alvo in (
            "paginas-publicas-seo.exemplo.html",
            "../processos/fluxos/site-landing-page.md",
            "../tecnologia/frontend-web.md",
            "../processos/governanca-e-aprovacoes.md",
        ):
            self.assertIn(f"]({alvo})", self.texto)
            self.assertTrue((DOC.parent / alvo).is_file(), alvo)

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            (RAIZ / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        registros = {item["caminho"]: item for item in documentos}
        item = registros["knowledge/engenharia/paginas-publicas-seo.md"]
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["uso"]["carga"], "sob_demanda")
        self.assertIn("VTX-158", item["evidencia"])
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
        self.assertIn("knowledge/engenharia/paginas-publicas-seo.md", fora)
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(engenharia/paginas-publicas-seo.md)", indice)
        self.assertIn("VTX-158, aguardando", indice)
        self.assertIn("| 124 | [Páginas públicas de portfólio com SEO]", indice)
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
        self.assertEqual(tarefas["VTX-158"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-158"]["entregavel"],
            "knowledge/engenharia/paginas-publicas-seo.md",
        )
        self.assertIn("parcial nomeada", tarefas["VTX-158"]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-158"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        self.assertIn("Parcial nomeada (não concluída)", entradas[0]["notas"])

    def test_evidencia_com_reuso_e_restante(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "142 registros, 131 completos, 11 pendentes, 0 sem registro",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
