"""VTX-158: contrato do pacote de preparação de páginas públicas com SEO.

Nenhuma página foi publicada: o teste trava o checklist, a página-modelo
sintética (JSON-LD válido, metadados obrigatórios, sem dado real), a
revisão de publicidade e a reconciliação parcial nomeada.
"""

import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/paginas-publicas-seo.md"
MODELO = RAIZ / "knowledge/engenharia/paginas-publicas-seo.exemplo.html"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-158-paginas-publicas-seo-2026-12-17.md"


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

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        if tag == "html":
            self.lang = atributos.get("lang")
        elif tag == "meta":
            chave = atributos.get("name") or atributos.get("property")
            if chave:
                self.metas[chave] = atributos.get("content", "")
        elif tag == "link" and atributos.get("rel"):
            self.links[atributos["rel"]] = atributos.get("href", "")
        elif tag == "img":
            self.imagens.append(atributos)
        elif tag == "script" and atributos.get("type") == "application/ld+json":
            self._em_json_ld = True
            self.json_ld.append("")
        elif tag == "h1":
            self.titulos_h1 += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self._em_json_ld = False

    def handle_data(self, data):
        if self._em_json_ld:
            self.json_ld[-1] += data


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
        self.assertEqual(contagem, (142, 131, 11))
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
