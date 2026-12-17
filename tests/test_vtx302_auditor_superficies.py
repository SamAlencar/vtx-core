"""VTX-302: auditor de superfícies fail-closed (amostras sintéticas).

Protege o contrato da cobertura contínua: atribuição não mascarada é
achado, entrada duplicada/aninhada é inspecionada, entrada acima do
teto ou ilegível vira lacuna nomeada e endpoint de alertas sem
permissão aparece em ``lacunas`` (nunca como zero alertas). Nenhum
valor sintético abaixo é credencial real.
"""

from __future__ import annotations

import gzip
import importlib.util
import io
import tarfile
import unittest
import warnings
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "auditar_superficies_publicas",
    RAIZ / "scripts" / "auditar_superficies_publicas.py",
)
auditor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(auditor)

TOKEN_SINTETICO = "ghp_" + "A" * 30


def _zip(pares: list[tuple[str, bytes | str]]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as arquivo:
        for nome, conteudo in pares:
            arquivo.writestr(nome, conteudo)
    return buffer.getvalue()


def _tar_gz(nome: str, conteudo: bytes) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as arquivo:
        info = tarfile.TarInfo(nome)
        info.size = len(conteudo)
        arquivo.addfile(info, io.BytesIO(conteudo))
    return buffer.getvalue()


class TestContagemDePadroes(unittest.TestCase):
    def test_atribuicao_nao_mascarada_e_achado(self) -> None:
        # Montado por fragmentos para o literal não parecer credencial
        # real para o Gitleaks; o valor é sintético.
        texto = (
            f"{'api' + '_key'} = {'valor-' + 'sintetico-' + 'secreto-123'}\n"
            f"{'pass' + 'word'}: {'outra-' + 'senha-' + 'sintetica'}"
        )
        contagens = auditor.contar_padroes(texto)
        self.assertEqual(contagens["atribuicao_nao_mascarada"], 2)
        achados: list[str] = []
        auditor._registrar_padroes(contagens, "local", achados)
        self.assertEqual(len(achados), 1)
        self.assertIn("atribuicao_nao_mascarada", achados[0])
        self.assertNotIn("sintetico", achados[0])

    def test_placeholder_e_referencia_nao_sao_achado(self) -> None:
        contagens = auditor.contar_padroes(
            "token: ${{ secrets.EXEMPLO }}\n"
            "secret: ***\n"
            "api_key: exemplo-sintetico\n"
            "password: $SENHA_DO_AMBIENTE"
        )
        self.assertEqual(contagens["atribuicao_nao_mascarada"], 0)
        self.assertEqual(contagens["atribuicao_mascarada"], 4)


class TestEscaneamentoDeArtefato(unittest.TestCase):
    def test_marca_embutida_nao_mascara_valor_real(self) -> None:
        # Correção do revisor: placeholder como substring escondia valor
        # real; só valor inteiro/prefixo delimitado/referência mascara.
        for valor in (
            "abc-true-xyz123",
            "minhaexamplechave123",
            "valor-null-123456",
            "$egredoReal123",
        ):
            contagens = auditor.contar_padroes(f"api_key = {valor}")
            self.assertEqual(contagens["atribuicao_nao_mascarada"], 1, valor)
            self.assertEqual(contagens["atribuicao_mascarada"], 0, valor)

    def test_zip_aninhado_e_inspecionado(self) -> None:
        # Correção do revisor: .zip dentro do artefato não era aberto nem
        # virava lacuna (fail-open).
        dados = _zip([("interno.zip", _zip([("x.txt", TOKEN_SINTETICO)]))])
        nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertIn("x.txt", nomes)
        self.assertEqual(contagens["token_github"], 1)
        self.assertEqual(lacunas, [])
        dados = _zip([("interno.zip", b"nao-e-zip")])
        _nomes, _contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(len(lacunas), 1)
        self.assertIn("ilegível", lacunas[0])

    def test_entrada_duplicada_e_lida_pelo_zipinfo(self) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            dados = _zip([("a.txt", TOKEN_SINTETICO), ("a.txt", "limpo")])
        _nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(contagens["token_github"], 1)
        self.assertEqual(lacunas, [])

    def test_tar_gz_aninhado_e_inspecionado(self) -> None:
        dados = _zip(
            [("interno.tar.gz", _tar_gz("x.txt", TOKEN_SINTETICO.encode()))]
        )
        nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertIn("x.txt", nomes)
        self.assertEqual(contagens["token_github"], 1)
        self.assertEqual(lacunas, [])

    def test_gz_aninhado_e_inspecionado(self) -> None:
        dados = _zip(
            [("a.txt.gz", gzip.compress(TOKEN_SINTETICO.encode()))]
        )
        _nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(contagens["token_github"], 1)
        self.assertEqual(lacunas, [])

    def test_gzip_tar_sem_dupla_contagem(self) -> None:
        dados = _tar_gz("x.txt", TOKEN_SINTETICO.encode())
        _nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(contagens["token_github"], 1)
        self.assertEqual(lacunas, [])

    def test_entrada_acima_do_teto_vira_lacuna(self) -> None:
        dados = _zip(
            [("grande.txt", "x" * (auditor.LIMITE_ENTRADA_BYTES + 1))]
        )
        _nomes, _contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(len(lacunas), 1)
        self.assertIn("não inspecionado", lacunas[0])

    def test_gzip_corrompido_vira_lacuna_sem_excecao(self) -> None:
        _nomes, _contagens, lacunas = auditor.escanear_zip(b"\x1f\x8blixo")
        self.assertEqual(lacunas, ["gzip ilegível ou truncado"])


class _ClienteFalso:
    """API falsa: alertas 403, como o token do job no primeiro run."""

    def get(self, caminho: str) -> tuple[int, dict]:
        if caminho == "/repos/x/y":
            return 200, {
                "visibility": "public",
                "default_branch": "main",
                "has_pages": False,
                "security_and_analysis": {
                    "secret_scanning": {"status": "enabled"},
                    "secret_scanning_push_protection": {"status": "enabled"},
                },
            }
        return 403, {}

    def paged(self, caminho: str, chave: str | None = None) -> tuple[int, list]:
        if "/branches" in caminho:
            return 200, [{"name": "main", "protected": True}]
        if "alerts" in caminho:
            return 403, []
        return 200, []

    def get_bytes(self, caminho: str) -> tuple[int, bytes]:
        return 403, b""


class TestLacunasDeAlertas(unittest.TestCase):
    def test_403_em_alertas_vira_lacuna_nomeada(self) -> None:
        relatorio = auditor.auditar_repositorio(_ClienteFalso(), "x/y", 0, 0)
        lacunas_alertas = [
            lacuna for lacuna in relatorio["lacunas"] if "alertas de" in lacuna
        ]
        self.assertEqual(len(lacunas_alertas), 3)
        for lacuna in lacunas_alertas:
            self.assertIn("HTTP 403", lacuna)
            self.assertIn("abertos=null, não zero", lacuna)
        self.assertEqual(relatorio["achados"], [])


if __name__ == "__main__":
    unittest.main()
