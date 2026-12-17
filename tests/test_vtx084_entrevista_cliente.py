"""VTX-084: contrato do fluxo de entrevista com o cliente (descoberta).

Trava o aceite: entrevista aplicável com roteiro, registro com
consentimento, portões de aprovação do Samuel, contrato com a triagem
(VTX-066) e com o PRD sem duplicar, e reconciliação do status.
Só conteúdo sintético/documental; nenhum dado real de cliente.
"""

import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/processos/fluxos/entrevista-cliente.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-084-entrevista-cliente-2026-12-17.md"


class TestVTX084EntrevistaCliente(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.minusculo = cls.texto.lower()

    def test_roteiro_e_etapas_aplicaveis(self):
        for trecho in (
            "## 3. Metodologia (passo a passo)",
            "### Etapa 1 — Preparação",
            "### Etapa 11 — Fechamento e próximos passos",
            "## 4. Roteiro de perguntas (pronto para uso)",
            "## 5. Modo assíncrono por chat (um bloco por vez)",
            "## 7. Checklist",
        ):
            self.assertIn(trecho, self.texto)
        for bloco in range(1, 11):
            self.assertIn(f"**Bloco {bloco} —", self.texto)
        # Roteiro do piloto não é roteiro universal: adaptação é regra.
        self.assertIn("escritos para o piloto `plataforma-projetos`", self.texto)
        self.assertIn("manter a ordem e a intenção de cada bloco", self.texto)
        self.assertIn("nunca reperguntada do zero", self.texto)

    def test_contrato_triagem_e_prd_sem_duplicar(self):
        for trecho in (
            "### Contrato com a triagem e com o PRD (sem duplicar)",
            "a ficha do projeto (`projects/<p>/ficha.yaml`)",
            "não refaz a classificação",
            "**Reclassificação:**",
            "**Saída (para o PRD):**",
            "a entrevista não escreve requisito detalhado, tela nem arquitetura",
            "aprovação do desenho pelo cliente",
        ):
            self.assertIn(trecho, self.texto)
        for alvo in ("triagem.md", "../pesquisa-de-dominio.md",
                     "../fluxo-entre-agentes.md"):
            self.assertTrue((DOC.parent / alvo).is_file(), alvo)

    def test_portoes_samuel_e_sem_compromisso_indevido(self):
        for trecho in (
            "**P0 — entrada:**",
            "**P1 — síntese completa:**",
            "**P2 — viabilidade:**",
            "**P3 — aprovação do Samuel:**",
            "**O que a entrevista nunca promete:** preço, prazo, escopo fechado",
            "proposta comercial, custo novo e qualquer compromisso",
            "são decisão do Samuel, fora da entrevista",
            "### Critérios de conclusão da descoberta",
            "o PRD não começa sobre premissa não nomeada",
        ):
            self.assertIn(trecho, self.texto)

    def test_registro_consentimento_e_dados_pessoais(self):
        for trecho in (
            "**Consentimento e dados pessoais:**",
            "consentimento explícito",
            "ferramenta externa de transcrição/IA só com permissão específica",
            "pode ser revogado a qualquer momento",
            "sem permissão, só notas",
            "nada de documento, contato pessoal, dado de saúde",
            "nenhum dado real de cliente em repositório público",
            "somente em repositório privado ou de acesso controlado",
            "interlocutor com autoridade para validar",
            "nova validação do cliente e novo P3",
            "exceção registrada",
            "prazo operacional da síntese",
            "nunca como proposta, estimativa ou compromisso da VTX",
        ):
            self.assertIn(trecho, self.texto)
        # O próprio fluxo não carrega contato/documento de pessoa real,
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

    def test_riscos_tipicos_e_checklist(self):
        self.assertIn("### Riscos típicos", self.texto)
        for risco in ("Cliente descreve solução, não problema",
                      "Elogio tomado como demanda",
                      "Tipo errado da triagem",
                      "Compromisso indevido",
                      "Dado pessoal em excesso"):
            self.assertIn(risco, self.texto)
        self.assertIn(
            "- [ ] Briefing validado pelo cliente e aprovado pelo Samuel (P3)",
            self.texto)

    def test_backlog_reconciliado_uma_entrada(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8"))
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-084"]["status"], "concluído")
        self.assertEqual(
            tarefas["VTX-084"]["entregavel"],
            "knowledge/processos/fluxos/entrevista-cliente.md")
        self.assertEqual(tarefas["VTX-084"]["depende_de"], ["VTX-066"])
        self.assertIn("Reconciliação 2026-12-17", tarefas["VTX-084"]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8"))
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-084"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "concluído")

    def test_evidencia_com_reuso(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in ("Declaração de reuso", "Produtor não mescla",
                       "2026-10-16", "VTX-066"):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
