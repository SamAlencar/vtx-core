"""VTX-066: contrato do guia de classificação e triagem de projetos.

Trava o aceite: 7 tipos e 6 perguntas de decisão, híbridos com um
fluxo principal, ficha como contrato triagem -> entrevista (VTX-084)
sem duplicar, reclassificação com evidência e histórico, portões sem
promessa de preço/prazo/escopo, consentimento e minimização no
registro, e reconciliação do status. Só conteúdo sintético/documental;
Nenhum dado real de cliente.
"""

import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/processos/fluxos/triagem.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-066-fechamento-triagem-2026-12-17.md"
TIPOS = (
    "sistema-web-saas.md",
    "app-mobile.md",
    "api-integracoes.md",
    "site-landing-page.md",
    "manutencao-evolucao.md",
    "mvp-poc.md",
    "agente-ia.md",
)


class TestVTX066Triagem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_tipos_perguntas_e_hibridos(self):
        for trecho in (
            "## 2. Os 7 tipos",
            "Responder às 6 perguntas de decisão, nesta ordem",
            "Nenhuma das anteriores → **Sistema web / SaaS**",
            "## 4. Projetos híbridos",
            "**Um fluxo principal**",
            "**Máximo de 2 módulos.**",
            "**IA é módulo obrigatório:**",
            "não conta** no limite de 2 módulos",
            "**Portões somam:**",
        ):
            self.assertIn(trecho, self.texto)
        for fluxo in TIPOS:
            self.assertIn(fluxo, self.texto)
            self.assertTrue((DOC.parent / fluxo).is_file(), fluxo)

    def test_ficha_contrato_para_entrevista(self):
        bloco = re.search(r"```yaml\n(.*?)```", self.texto, re.DOTALL)
        self.assertIsNotNone(bloco)
        ficha = yaml.safe_load(bloco.group(1))
        for campo in (
            "projeto", "estado", "pedido", "objetivo_negocio",
            "usuario_principal", "tipo_principal", "modulos",
            "sinais_evidencia", "perguntas_decisao", "incerteza",
            "restricoes", "integracoes", "codigo_existente",
            "riscos_escalonar", "hipoteses_lacunas",
            "duvidas_para_samuel", "reclassificacoes", "registro_dados",
        ):
            self.assertIn(campo, ficha)
        self.assertIn("prazo_hipotese_cliente", ficha["restricoes"])
        self.assertIn("orcamento_hipotese_cliente", ficha["restricoes"])
        for trecho in (
            "## 8. Contrato com a entrevista, portões e reclassificação",
            "**Saída da triagem (entrada da entrevista):**",
            "não refaz a classificação",
            "dúvida de classificação volta ao Orquestrador",
            "Os portões seguintes (P0\u2013P3) são da entrevista",
            "não se duplicam aqui",
            "**Critérios de conclusão da triagem:**",
            "a entrevista não começa sobre premissa não nomeada",
        ):
            self.assertIn(trecho, self.texto)
        self.assertTrue((DOC.parent / "entrevista-cliente.md").is_file())

    def test_reclassificacao_com_evidencia_e_historico(self):
        for trecho in (
            "**Reclassificação:**",
            "o Orquestrador decide a reclassificação **na mesma ficha**",
            "nunca apagando a classificação anterior",
            "nem abrindo ficha paralela",
            "Portões dos fluxos envolvidos são reavaliados",
            "nova validação do cliente e novo P3 antes do PRD",
            "sem que isso vire promessa nova",
        ):
            self.assertIn(trecho, self.texto)

    def test_portoes_sem_promessa(self):
        for trecho in (
            "**Portão da triagem:**",
            "**O que a triagem nunca promete:** preço, prazo, "
            "escopo fechado, tecnologia ou data de entrega",
            "hipótese declarada pelo cliente",
            "nunca como proposta, estimativa ou compromisso da VTX",
            "proposta comercial, custo novo e qualquer compromisso "
            "são decisão do Samuel, fora da triagem",
            "registrar o pedido na ficha e escalar",
            "sem responder em nome da VTX",
            "nenhum compromisso assumido",
        ):
            self.assertIn(trecho, self.texto)

    def test_consentimento_e_minimizacao(self):
        for trecho in (
            "## 9. Consentimento e minimização no registro",
            "**consentimento explícito**",
            "só notas mínimas internas sem dado pessoal",
            "**O que nunca entra na ficha:** documento, contato "
            "pessoal, dado de saúde, dado financeiro",
            "só pela categoria",
            "Nenhum dado real de cliente em repositório público",
            "só em repositório privado ou de acesso controlado",
            "só com permissão específica e ferramenta já aprovada",
            "pode ser revogado a qualquer momento",
            "nunca o padrão silencioso de guardar tudo para sempre",
        ):
            self.assertIn(trecho, self.texto)
        # O próprio guia não carrega contato/documento de pessoa real,
        # inclusive em grafia disfarçada ou sem formatação.
        for padrao in (
            r"[\w.+-]+@[\w-]+\.[\w.]+",
            r"[\w.+-]+\s*(?:\[at\]|\(at\))\s*[\w-]+"
            r"\s*(?:\[dot\]|\(dot\))\s*\w+",
            r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
            r"\b\d{11}\b",
            r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b",
            r"\b\d{14}\b",
            r"\(\d{2}\)\s*9?\d{4}[- ]\d{4}\b",
            r"\b\d{2}\s9\d{4}[- ]\d{4}\b",
        ):
            self.assertIsNone(re.search(padrao, self.texto), padrao)

    def test_backlog_reconciliado_uma_entrada(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8"))
        tarefas = [t for t in mestre["tarefas"] if t["id"] == "VTX-066"]
        self.assertEqual(len(tarefas), 1)
        self.assertEqual(tarefas[0]["status"], "concluído")
        self.assertEqual(
            tarefas[0]["entregavel"],
            "knowledge/processos/fluxos/triagem.md")
        self.assertIn("Reconciliação 2026-12-17", tarefas[0]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8"))
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-066"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "concluído")
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(
            encoding="utf-8")
        self.assertNotIn("**VTX-066**", roadmap)

    def test_evidencia_com_reuso(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in ("Declaração de reuso", "Produtor não mescla",
                       "2026-10-11", "VTX-084"):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
