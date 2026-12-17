"""Testes do instrumento reprodutível de medição VTX-076."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.arsenal.medir_uso import (
    agregar_frequencia_acesso,
    gerar_relatorio,
    ler_eventos,
    ler_registros_acesso,
    relatorio_frequencia_markdown,
    validar_registro_acesso,
)


class TestMedicaoArsenal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.email", "test@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.name", "Test"], check=True)
        (self.raiz / "logs").mkdir()
        (self.raiz / "logs" / "execucoes.jsonl").write_text('{"fonte":"fixture"}\n', encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "logs/execucoes.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "fixture"], check=True)
        self.eventos = self.raiz / "eventos.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def _gravar_eventos_versionados(self, itens):
        self.eventos.write_text("\n".join(json.dumps(x) for x in itens) + "\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "eventos"], check=True)

    def test_conta_invocacoes_e_calcula_economia_com_fontes_versionadas(self):
        itens = [
            {"tipo": "invocacao", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1"},
            {"tipo": "comparacao_tokens", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1", "tokens_antes": 1000, "tokens_depois": 650},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual((len(eventos), invalidos), (2, 0))
        relatorio = gerar_relatorio(self.raiz, self.eventos)
        self.assertEqual(relatorio["total_invocacoes_observadas"], 1)
        self.assertEqual(relatorio["economia_tokens_absoluta"], 350)
        self.assertEqual(relatorio["economia_tokens_percentual"], 35.0)

    def test_rejeita_fonte_nao_versionada_e_comparacao_sem_base(self):
        itens = [
            {"tipo": "invocacao", "rotina": "x", "data": "2026-12-15", "fonte": "nao-existe.log"},
            {"tipo": "comparacao_tokens", "rotina": "x", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl", "tokens_antes": 0, "tokens_depois": 0},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 2)

    def test_amostra_sem_eventos_nao_inventa_economia(self):
        relatorio = gerar_relatorio(self.raiz, self.raiz / "ausente.jsonl")
        self.assertEqual(relatorio["total_invocacoes_observadas"], 0)
        self.assertEqual(relatorio["comparacoes_de_tokens"], 0)
        self.assertIsNone(relatorio["economia_tokens_percentual"])

    def test_rejeita_json_corrompido(self):
        self._gravar_eventos_versionados([])
        with self.eventos.open("a", encoding="utf-8") as arquivo:
            arquivo.write("{json quebrado\n")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "corrompido"], check=True)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 1)


def _registro(**mudancas):
    base = {
        "versao": 1,
        "id": "2026-12-16-vtx-076-produtor",
        "data": "2026-12-16",
        "tarefa": "VTX-076",
        "projeto": "vtx-core",
        "papel": "produtor",
        "origem": "declarado",
        "pr": None,
        "resultado": "pr_aberto",
        "fonte": None,
        "arquivos": [
            {
                "caminho": "knowledge/processos/fluxo-entre-agentes.md",
                "tipo": "knowledge",
                "uso": "reaproveitado",
                "utilidade": "util",
            },
            {
                "caminho": "scripts/arsenal/medir_uso.py",
                "tipo": "script",
                "uso": "consultado",
                "utilidade": "neutro",
            },
        ],
        "sucesso_fluxo": {
            "desfecho_tarefa": "parcial",
            "ci": "desconhecido",
            "retrabalho_revisao": None,
        },
        "lacunas": [
            {
                "tipo": "nao_encontrado",
                "procurado": "registro de acesso anterior",
                "descricao": "Nenhum registro declarado existia.",
            }
        ],
    }
    base.update(mudancas)
    return base


class TestFrequenciaAcessoVTX076(unittest.TestCase):
    def test_registro_valido_e_retrospectivo_exige_fonte(self):
        self.assertEqual(validar_registro_acesso(_registro()), [])
        sem_fonte = _registro(origem="retrospectivo", fonte=None)
        self.assertIn("retrospectivo_sem_fonte", validar_registro_acesso(sem_fonte))
        com_fonte = _registro(
            origem="retrospectivo",
            fonte="docs/evidencias/vtx-076/amostra-inicial.json",
        )
        self.assertEqual(validar_registro_acesso(com_fonte), [])

    def test_rejeita_segredo_caminho_absoluto_e_duplicado(self):
        segredo = _registro(
            lacunas=[
                {
                    "tipo": "incompleto",
                    "procurado": "x",
                    "descricao": "tok" + "en=" + "x" * 12,
                }
            ]
        )
        self.assertTrue(validar_registro_acesso(segredo))
        absoluto = _registro(
            arquivos=[
                {
                    "caminho": "/etc/passwd",
                    "tipo": "outro",
                    "uso": "consultado",
                    "utilidade": "nao_util",
                }
            ]
        )
        self.assertIn("caminho_invalido", validar_registro_acesso(absoluto))
        duplicado = _registro(
            arquivos=[
                {
                    "caminho": "a.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                },
                {
                    "caminho": "a.md",
                    "tipo": "knowledge",
                    "uso": "reaproveitado",
                    "utilidade": "util",
                },
            ]
        )
        self.assertIn("arquivo_duplicado", validar_registro_acesso(duplicado))

    def test_agrega_frequencia_lacunas_e_sem_registro(self):
        revisor = _registro(
            id="2026-12-16-vtx-076-revisor",
            papel="revisor",
            resultado="aprovado",
            arquivos=[
                {
                    "caminho": "knowledge/processos/fluxo-entre-agentes.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                }
            ],
            sucesso_fluxo={
                "desfecho_tarefa": "fechada",
                "ci": "verde",
                "retrabalho_revisao": 1,
            },
        )
        agregado = agregar_frequencia_acesso(
            [_registro(), revisor],
            universo=[
                "knowledge/processos/fluxo-entre-agentes.md",
                "knowledge/INDEX.md",
            ],
        )
        self.assertEqual(agregado["cobertura"]["registros_validos"], 2)
        topo = agregado["frequencia_por_arquivo"][0]
        self.assertEqual(topo["registros"], 2)
        self.assertEqual((topo["reaproveitado"], topo["consultado"]), (1, 1))
        self.assertEqual(agregado["registros_por_papel"]["revisor"], 1)
        projeto = agregado["por_projeto"]["vtx-core"]
        self.assertEqual(projeto["registros"], 2)
        self.assertEqual(projeto["util"], 2)
        sucesso = agregado["sucesso_fluxo_por_projeto"]["vtx-core"]
        self.assertEqual(sucesso["desfecho_tarefa"]["fechada"], 1)
        self.assertEqual(sucesso["ci"]["verde"], 1)
        self.assertEqual(sucesso["retrabalho_revisao_ciclos"], 1)
        self.assertEqual(sucesso["retrabalho_registros_observados"], 1)
        self.assertEqual(
            agregado["lacunas_recorrentes"][0]["ocorrencias"], 2
        )
        self.assertEqual(
            agregado["universo_sem_acesso_registrado"]["arquivos"],
            ["knowledge/INDEX.md"],
        )
        markdown = relatorio_frequencia_markdown(agregado)
        self.assertIn("Viés de declaração", markdown)
        self.assertIn("fluxo-entre-agentes.md", markdown)

    def test_le_diretorio_e_exclui_id_repetido_e_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linha = json.dumps(_registro())
            (pasta / "2026-12.jsonl").write_text(
                linha + "\n" + linha + "\n{quebrado\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta)
        self.assertEqual((len(validos), invalidos), (1, 2))

    def test_retrospectivo_com_fonte_nao_versionada_e_excluido(self):
        self.assertIn(
            "versao_invalida", validar_registro_acesso(_registro(versao=True))
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            registro = _registro(
                origem="retrospectivo", fonte="docs/evidencia.md"
            )
            pasta = raiz / "registro"
            pasta.mkdir()
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(registro) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (0, 1))
            (raiz / "docs").mkdir()
            (raiz / "docs" / "evidencia.md").write_text("fonte\n", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(raiz), "add", "docs/evidencia.md"], check=True
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (1, 0))

    def test_sem_registros_nao_inventa_frequencia(self):
        agregado = agregar_frequencia_acesso([], universo=["knowledge/INDEX.md"])
        self.assertEqual(agregado["cobertura"]["registros_validos"], 0)
        self.assertIsNone(agregado["taxa_reaproveitamento_geral"])
        self.assertIn(
            "nenhum registro", relatorio_frequencia_markdown(agregado)
        )


if __name__ == "__main__":
    unittest.main()
