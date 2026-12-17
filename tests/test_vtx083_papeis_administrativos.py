"""VTX-083: papéis administrativos preparados, ativação aguardando gatilho."""

import json
import re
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


if __name__ == "__main__":
    unittest.main()
