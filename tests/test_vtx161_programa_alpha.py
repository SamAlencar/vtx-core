"""VTX-161: contrato do pacote de preparação do programa alpha.

O programa não está ativado: o teste trava estado, aceite (roteiro e
planilha de métricas), portões de ativação e reconciliação parcial nomeada.
"""

import json
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/processos/programa-alpha.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-161-programa-alpha-2026-12-17.md"


class TestVTX161ProgramaAlpha(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.minusculo = cls.texto.lower()

    def test_estado_preparacao_nao_ativado(self):
        self.assertIn("preparação completa, programa NÃO ativado", self.texto)
        self.assertIn("Nenhum projetista foi convidado", self.texto)
        self.assertIn("nenhum dado real foi coletado", self.minusculo)
        self.assertIn("adiada até 3 clientes pagantes", self.minusculo)

    def test_aceite_roteiro_e_planilha_de_metricas(self):
        for trecho in (
            "## 6. Roteiro de sessões",
            "## 7. Planilha de métricas modelo",
            "Tempo sem IA (min)",
            "Tempo com IA (min)",
            "Uso pelo contratante",
            "Colaboração",
            "alpha-exemplo",
            "não é\nmedição real",
        ):
            self.assertIn(trecho, self.texto)
        # Ausência não é zero: par não equivalente é não medido.
        self.assertIn("não medido", self.minusculo)
        self.assertIn("nunca zero", self.minusculo)

    def test_criterios_recrutamento_e_convite_modelo(self):
        for trecho in (
            "## 2. Critérios de seleção (5 a 10 participantes)",
            "## 3. Fluxo de recrutamento",
            "## 4. Convite modelo (sintético, não enviar sem aprovação)",
            "[A CONFIRMAR",
            "sem disparo em massa",
            "Seleção final é do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_termo_minuta_e_fronteiras(self):
        self.assertIn(
            "## 5. Termo de teste modelo (minuta, exige revisão)", self.texto
        )
        self.assertIn("não vigente e não assinável", self.minusculo)
        self.assertIn("advogado", self.minusculo)
        self.assertIn("VTX-160", self.texto)
        self.assertIn("VTX-162", self.texto)
        self.assertIn("o projetista responde pelo projeto", self.minusculo)

    def test_decisao_e_checklist_de_ativacao_com_donos(self):
        for trecho in (
            "## 8. Decisão de seguir, pivotar ou parar",
            "## 9. Checklist de ativação (portões e donos)",
            "Gatilho comercial decidido pelo Samuel",
            "VTX-084",
            "a decisão é do Samuel",
        ):
            self.assertIn(trecho, self.texto)

    def test_links_relativos_existem(self):
        for alvo in (
            "fluxos/entrevista-cliente.md",
            "metricas-software-house.md",
            "governanca-e-aprovacoes.md",
        ):
            self.assertIn(f"]({alvo})", self.texto)
            self.assertTrue((DOC.parent / alvo).is_file(), alvo)

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            (RAIZ / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        registros = {item["caminho"]: item for item in documentos}
        item = registros["knowledge/processos/programa-alpha.md"]
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["proprietario"], "agente-orquestrador")
        self.assertEqual(item["uso"]["carga"], "sob_demanda")
        self.assertIn("VTX-161", item["evidencia"])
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
        self.assertIn("knowledge/processos/programa-alpha.md", fora)
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(processos/programa-alpha.md)", indice)
        self.assertIn("VTX-161, aguardando", indice)
        self.assertIn("| 123 | [Programa alpha", indice)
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
        self.assertEqual(tarefas["VTX-161"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-161"]["entregavel"],
            "knowledge/processos/programa-alpha.md",
        )
        self.assertIn("parcial nomeada", tarefas["VTX-161"]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-161"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        self.assertIn("Parcial nomeada (não concluída)", entradas[0]["notas"])

    def test_evidencia_com_reuso_e_restante(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "141 registros, 130 completos, 11 pendentes, 0 sem registro",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
