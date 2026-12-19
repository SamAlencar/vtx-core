"""VTX-302: cobertura contínua somente-leitura das superfícies públicas.

O contrato protege três coisas: o valor de um segredo nunca sai do
auditor (só contagem, tipo e localização), endpoint inacessível vira
lacuna nomeada em vez de ausência alegada, e o workflow agendado é
somente-leitura, sem segredo configurado e com disparo manual
somente-leitura (workflow_dispatch) para provar a cobertura sem
esperar o agendamento.
"""

from __future__ import annotations

import gzip
import importlib.util
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "auditar_superficies_publicas.py"
WORKFLOW = RAIZ / ".github" / "workflows" / "vtx-302-auditar-superficies.yml"

_spec = importlib.util.spec_from_file_location("auditar_superficies", SCRIPT)
assert _spec and _spec.loader
auditor = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = auditor
_spec.loader.exec_module(auditor)

TOKEN_FICTICIO = "ghp_" + "A" * 36


def _zip(nome: str, conteudo: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as arquivo:
        arquivo.writestr(nome, conteudo)
    return buffer.getvalue()


class ClienteFalso:
    """Respostas canned da API; registra que só houve leitura."""

    def __init__(self, secret_status: int = 200) -> None:
        self.secret_status = secret_status
        self.chamadas: list[str] = []

    def get(self, caminho: str):
        self.chamadas.append(caminho)
        if caminho.endswith("/actions/runs?per_page=100"):
            return 200, {
                "total_count": 1,
                "workflow_runs": [{"id": 11, "status": "completed"}],
            }
        if caminho.endswith("/actions/runs/11/jobs?per_page=100"):
            return 200, {"jobs": [{"id": 21, "name": "qualidade"}]}
        return 200, {
            "visibility": "public",
            "default_branch": "main",
            "has_pages": False,
            "security_and_analysis": {
                "secret_scanning": {"status": "enabled"},
                "secret_scanning_push_protection": {"status": "enabled"},
            },
        }

    def paged(self, caminho: str, chave: str | None = None):
        self.chamadas.append(caminho)
        if caminho.endswith("/branches"):
            return 200, [{"name": "main", "protected": True}]
        if caminho.endswith("/actions/workflows"):
            return 200, [{"name": "testes", "path": ".github/workflows/testes.yml",
                          "state": "active"}]
        if caminho.endswith("/releases"):
            return 200, []
        if caminho.endswith("/actions/artifacts"):
            return 200, [{
                "id": 31, "name": "sbom", "size_in_bytes": 10, "expired": False,
                "workflow_run": {"id": 11},
            }]
        if "/secret-scanning/alerts" in caminho:
            if self.secret_status != 200:
                return self.secret_status, []
            return 200, [{
                "secret_type_display_name": "GitHub Personal Access Token",
                "secret": TOKEN_FICTICIO,
            }]
        return 404, []

    def get_bytes(self, caminho: str):
        self.chamadas.append(caminho)
        if caminho.endswith("/zip"):
            return 200, _zip("bom.json", '{"componentes": []}')
        return 200, b"token: ***\nconcluido com sucesso\n"


class TestAuditarSuperficiesPublicas(unittest.TestCase):
    def test_alerta_aberto_sem_exibir_valor(self):
        relatorio = auditor.auditar_repositorio(ClienteFalso(), "SamAlencar/vtx-core")
        texto = json.dumps(relatorio, ensure_ascii=False)
        self.assertNotIn(TOKEN_FICTICIO, texto)
        self.assertEqual(
            relatorio["alertas"]["secret_scanning"]["abertos"], 1
        )
        self.assertEqual(
            relatorio["alertas"]["secret_scanning"]["tipos"],
            ["GitHub Personal Access Token"],
        )
        self.assertTrue(relatorio["achados"])
        self.assertIn("valor não exibido", relatorio["achados"][0])

    def test_secret_scanning_desabilitado_e_lacuna_nomeada(self):
        relatorio = auditor.auditar_repositorio(
            ClienteFalso(secret_status=404), "SamAlencar/vtx-core"
        )
        self.assertIsNone(relatorio["alertas"]["secret_scanning"]["abertos"])
        self.assertEqual(relatorio["achados"], [])

    def test_amostra_artefato_e_log_so_contagens(self):
        relatorio = auditor.auditar_repositorio(ClienteFalso(), "SamAlencar/vtx-core")
        artefato = relatorio["amostra_artefatos"][0]
        self.assertEqual(artefato["entradas"], ["bom.json"])
        self.assertEqual(artefato["padroes"]["token_github"], 0)
        log = relatorio["amostra_logs"][0]
        self.assertEqual(log["padroes"]["atribuicao_mascarada"], 1)
        self.assertEqual(log["padroes"]["token_github"], 0)

    def test_padrao_em_artefato_vira_achado_sem_valor(self):
        entradas, contagens, _lacunas = auditor.escanear_zip(
            _zip("x.txt", f"valor {TOKEN_FICTICIO} fim")
        )
        self.assertEqual(entradas, ["x.txt"])
        self.assertEqual(contagens["token_github"], 1)

    def test_workflow_agendado_somente_leitura(self):
        texto = WORKFLOW.read_text(encoding="utf-8")
        fluxo = yaml.load(texto, Loader=yaml.BaseLoader)
        self.assertEqual(fluxo["on"]["schedule"], [{"cron": "23 6 * * *"}])
        self.assertEqual(set(fluxo["on"]), {"schedule", "workflow_dispatch"})
        permissoes = {
            "contents": "read",
            "actions": "read",
            "security-events": "read",
        }
        self.assertEqual(fluxo["permissions"], permissoes)
        self.assertEqual(fluxo["jobs"]["auditar"]["permissions"], permissoes)
        comandos = "\n".join(
            passo.get("run", "") for passo in fluxo["jobs"]["auditar"]["steps"]
        )
        self.assertIn("scripts/auditar_superficies_publicas.py", comandos)
        self.assertNotIn("secrets.", texto)
        self.assertNotIn("write", texto)


class TestInventarioOwnerEGzip(unittest.TestCase):
    def test_repositorios_padrao_sao_os_nove_publicos_do_owner(self):
        self.assertEqual(
            set(auditor.REPOSITORIOS_PADRAO),
            {
                "SamAlencar/vtx-core",
                "SamAlencar/painel-central",
                "SamAlencar/vtx-acompanhamento",
                "SamAlencar/plataforma-projetos",
                "SamAlencar/4medco-med-hub",
                "SamAlencar/acestep-runpod",
                "SamAlencar/percept-drive",
                "SamAlencar/pub-policy",
                "SamAlencar/tek-token",
            },
        )

    def test_artefato_gzip_escaneado_so_por_contagens(self):
        dados = gzip.compress(f"valor {TOKEN_FICTICIO} fim".encode())
        entradas, contagens, _lacunas = auditor.escanear_zip(dados)
        self.assertEqual(entradas, ["(gzip)"])
        self.assertEqual(contagens["token_github"], 1)


class TestTetosEstruturais(unittest.TestCase):
    """Watchdog 18:05: o auditor não pode travar nem ecoar o que audita."""

    def test_corrida_longa_nao_trava_e_segredo_apos_ela_conta(self):
        # Antes: 200 mil caracteres sem espaço não terminavam (custo
        # quadrático em atribuição/e-mail/getenv/fallback/esquema).
        for texto in ("x" * 200_000, "a-" * 100_000, "a." * 100_000):
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(contagens["atribuicao_nao_mascarada"], 0)
            self.assertEqual(contagens["email"], 0)
        contagens = auditor.contar_padroes(
            "x" * 50_000 + " senha=valor12345"
        )
        self.assertEqual(contagens["atribuicao_nao_mascarada"], 1)

    def test_controles_de_deteccao_preservados(self):
        positivos = [
            "client_secret = abc12345",
            "--api-key abc12345",
            "config.password=abc12345",
            "getenv('API_KEY', 'abc12345')",
            "config?.api_key ?? 'abc12345'",
            "<password>abc12345</password>",
        ]
        for texto in positivos:
            self.assertEqual(
                auditor.contar_padroes(texto)["atribuicao_nao_mascarada"],
                1,
                texto,
            )
        self.assertEqual(
            auditor.contar_padroes("contato exemplo@dominio.com fim")[
                "email"
            ],
            1,
        )
        for texto in ("token_count = 42", "public_key = abc12345"):
            self.assertEqual(
                auditor.contar_padroes(texto)["atribuicao_nao_mascarada"],
                0,
                texto,
            )

    def test_nome_com_controle_invisivel_ou_longo_nao_ecoa(self):
        for nome in (
            "x\x1b[31mvermelho.txt",
            "linha1\nachado falso",
            "a\u202eb.txt",
            "a\u200bb.txt",
            "a\ue000b.txt",
            "x" * 500 + ".txt",
        ):
            seguro = auditor._nome_seguro(nome, {})
            self.assertNotIn(nome, seguro)
            self.assertIn("não exibido", seguro)
        self.assertEqual(
            auditor._nome_seguro("relatório-final.json", {}),
            "relatório-final.json",
        )

    def test_redirect_so_https_do_armazenamento_github(self):
        recusados = [
            "file:///etc/passwd",
            "http://objects.githubusercontent.com/x",
            "https://interno.exemplo/x",
            "https://usuario:senha@objects.githubusercontent.com/x",
            "https://objects.githubusercontent.com.evil.example/x",
            "https://objects.githubusercontent.com:8443/x",
        ]
        for url in recusados:
            self.assertFalse(auditor._redirect_seguro(url), url)
        aceitos = [
            "https://objects.githubusercontent.com/x?sig=abc",
            "https://productionresultssa1.blob.core.windows.net/x",
            "https://api.github.com/repos/a/b",
        ]
        for url in aceitos:
            self.assertTrue(auditor._redirect_seguro(url), url)

    def test_zip_acima_do_teto_de_entradas_vira_lacuna(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as arquivo:
            for indice in range(5):
                arquivo.writestr(f"f{indice}.txt", "ok")
        original = auditor.LIMITE_ENTRADAS
        auditor.LIMITE_ENTRADAS = 3
        try:
            nomes, _contagens, lacunas = auditor.escanear_zip(
                buffer.getvalue()
            )
        finally:
            auditor.LIMITE_ENTRADAS = original
        self.assertEqual(len(nomes), 3)
        self.assertTrue(any("teto" in lacuna for lacuna in lacunas))

    def test_cli_recusa_repo_invalido_e_amostra_acima_do_teto(self):
        for argv in (
            ["--repo", "x/../../user"],
            ["--repo", "sem-barra"],
            ["--amostra-artefatos", "21"],
            ["--amostra-logs", "1000"],
        ):
            with self.assertRaises(SystemExit):
                auditor.main(argv)


if __name__ == "__main__":
    unittest.main()
