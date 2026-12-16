"""VTX-300 — Parte 2: auditoria documental e reconciliação final."""

import csv
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

import yaml
from scripts.validar_catalogo import validar_documentos

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
MATRIZ = ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
RELATORIO = ROOT / "docs/evidencias/vtx-300-parte-2-reconciliacao-final-2026-12-15.md"
EXCLUSOES = {
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
}
RELATORIOS_ANTERIORES = {
    f"docs/evidencias/vtx-300-lote-{n}-auditoria-curadoria-2026-12-15.md"
    for n in range(25, 36)
}


def carregar_matriz():
    with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        if leitor.fieldnames != ["caminho", "classe", "status", "referencia", "justificativa"]:
            raise AssertionError("cabeçalho inesperado na matriz")
        return list(leitor)


class TestVtx300Parte2Reconciliacao(unittest.TestCase):
    def test_catalogo_e_matriz_cobrem_exatamente_os_104_pendentes(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = catalogo["documentos"]
        pendentes = {x["caminho"] for x in registros if x.get("curadoria") == "pendente"}
        completos = [x for x in registros if x.get("curadoria") != "pendente"]
        linhas = carregar_matriz()
        caminhos = [x["caminho"] for x in linhas]
        self.assertEqual((len(registros), len(pendentes), len(completos)), (115, 104, 11))
        self.assertEqual(len(linhas), 104)
        self.assertEqual(len(caminhos), len(set(caminhos)))
        self.assertEqual(set(caminhos), pendentes)

    def test_auditorias_novo_registro_e_exclusoes_sao_disjuntos(self):
        linhas = carregar_matriz()
        self.assertEqual(Counter(x["status"] for x in linhas), {
            "auditoria_anterior": 97, "auditado_lote_36": 1, "exclusao_escopo": 6
        })
        self.assertEqual(
            {x["caminho"] for x in linhas if x["status"] == "exclusao_escopo"},
            EXCLUSOES,
        )
        novo = [x for x in linhas if x["status"] == "auditado_lote_36"]
        self.assertEqual([x["caminho"] for x in novo], [
            "knowledge/seguranca/rotacao-de-segredos.md"
        ])
        for x in linhas:
            self.assertTrue(x["justificativa"].strip())
            if x["status"] == "auditoria_anterior":
                self.assertIn(x["referencia"], RELATORIOS_ANTERIORES)
            else:
                self.assertEqual(x["referencia"],
                    "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md")

    def test_documentos_e_relatorios_referenciados_existem(self):
        linhas = carregar_matriz()
        for x in linhas:
            with self.subTest(documento=x["caminho"]):
                self.assertTrue((ROOT / x["caminho"]).is_file())
            with self.subTest(referencia=x["referencia"]):
                self.assertTrue((ROOT / x["referencia"]).is_file())
        refs = {x["referencia"] for x in linhas}
        self.assertEqual({x["referencia"] for x in linhas if x["status"] == "auditoria_anterior"},
                         RELATORIOS_ANTERIORES)
        self.assertEqual(len(refs), 12)

    def test_descoberta_atual_nao_identifica_documento_sem_registro(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        achados = validar_documentos(catalogo, root=ROOT, hoje=date(2026, 12, 15))
        # VTX-063/VTX-156/VTX-062 (3) + VTX-268 exemplos (6) +
        # VTX-153 importacao-arquivos.md + VTX-163 evals.md +
        # VTX-157 comentarios-notificacoes.md + VTX-150 ia-privacidade.md +
        # VTX-155 assinaturas-saas-br.md aguardam registro na
        # fila de curadoria da VTX-300; nenhum outro sem registro.
        self.assertEqual(
            sorted(
                x for x in achados
                if "sem registro de metadados no catálogo" in x
            ),
            [
                "knowledge/conformidade/ia-privacidade.md: "
                "sem registro de metadados no catálogo",
                "knowledge/engenharia/assinaturas-saas-br.md: "
                "sem registro de metadados no catálogo",
                "knowledge/engenharia/bim/comentarios-notificacoes.md: "
                "sem registro de metadados no catálogo",
                "knowledge/engenharia/ia/evals.md: "
                "sem registro de metadados no catálogo",
                "knowledge/engenharia/importacao-arquivos.md: "
                "sem registro de metadados no catálogo",
                "knowledge/engenharia/saas-multitenant-auth.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/01-endpoint-autorizado-rls.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/02-formulario-acessivel.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/03-webhook-idempotente-job-retry.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/04-migracao-e-rollback.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/05-validacao-ifc.md: "
                "sem registro de metadados no catálogo",
                "knowledge/exemplos/README.md: "
                "sem registro de metadados no catálogo",
                "knowledge/processos/ambiente-agentes-nuvem.md: "
                "sem registro de metadados no catálogo",
                "knowledge/processos/orquestracao-cursor.md: "
                "sem registro de metadados no catálogo",
            ],
        )

    def test_relatorio_e_index_preservam_limites_e_parte_3(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for trecho in ("fce8619329578839e02f4f6127fb5f44c534cf0c", "104/104",
                       "97", "rotacao-de-segredos.md", "piloto Graphify",
                       "piloto Trail-Code", "F11", "VTX-010 permanece parcial",
                       "Parte 3/3", "Produtor não mescla."):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)
        self.assertIn("vtx-300-parte-2-reconciliacao-final-2026-12-15.md", index)
        self.assertIn("Parte 3/3", index)


if __name__ == "__main__":
    unittest.main()
