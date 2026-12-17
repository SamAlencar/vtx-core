"""VTX-158: contrato do pacote de preparação de páginas públicas com SEO.

Nenhuma página foi publicada: o teste trava o checklist, a página-modelo
sintética (JSON-LD válido, metadados obrigatórios, sem dado real), a
revisão de publicidade e a reconciliação parcial nomeada.

Endurecimento de 2026-12-17: ``validar_modelo`` é fail-closed sobre o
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
    r"\b\d{3}[ .]\d{3}[ .]\d{3}[- ]\d{2}\b",
    r"[\w.+-]+\s*(\(arroba\)|arroba)\s*[\w-]+\s*(\(ponto\)|ponto)\s*\w+",
    r"\b\d{10,}\b",
    r"\b(crea|cau)\b[-\s/]*[a-z]{0,2}\s*\d",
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
    "applet",
    "audio",
    "base",
    "embed",
    "fencedframe",
    "form",
    "frame",
    "frameset",
    "iframe",
    "input",
    "object",
    "portal",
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


def _normalizar(texto):
    sem_acento = "".join(
        c
        for c in unicodedata.normalize("NFKD", html_mod.unescape(texto))
        if not unicodedata.combining(c)
        and unicodedata.category(c) not in ("Cf", "Cc")
    )
    return re.sub(r"\s+", " ", sem_acento.casefold())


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
            if re.search(r"url\s*\(", valor, re.IGNORECASE):
                erros.append(f"recurso url() em atributo {nome} de <{tag}>")
            if nome == "style" and re.search(
                r"@import|expression\(|javascript:", valor, re.IGNORECASE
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
        if re.search(r"url\(|@import|expression\(", estilo, re.IGNORECASE):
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
    for padrao in _PROMESSAS:
        if re.search(padrao, bruto):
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
        self.assertEqual(contagem, (144, 134, 10))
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
