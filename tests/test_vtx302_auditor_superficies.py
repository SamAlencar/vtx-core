"""VTX-302: auditor de superfícies fail-closed (amostras sintéticas).

Protege o contrato da cobertura contínua: atribuição não mascarada é
achado, entrada duplicada/aninhada é inspecionada, entrada acima do
teto ou ilegível vira lacuna nomeada e endpoint de alertas sem
permissão aparece em ``lacunas`` (nunca como zero alertas). Nenhum
valor sintético abaixo é credencial real.
"""

from __future__ import annotations

import bz2
import gzip
import importlib.util
import io
import lzma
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


class TestSegundoEndurecimento(unittest.TestCase):
    """Regressões de 2026-12-17 (segunda rodada), só sintético."""

    def test_atribuicao_composta_e_json_sao_achado(self) -> None:
        # Forma composta e chave JSON entre aspas passavam sem contagem.
        valor = "valor-" + "sintetico-" + "longo-123"
        texto = (
            f"{'client' + '_secret'} = {valor}\n"
            f"{'access' + '_token'}: {valor}\n"
            f'"{"tok" + "en"}": "{valor}"\n'
            f"{'credencial'} = {valor}\n"
            f"{'pass' + 'word'} = \"abc def ghi jkl\"\n"
        )
        contagens = auditor.contar_padroes(texto)
        self.assertEqual(contagens["atribuicao_nao_mascarada"], 5)
        # Chave que fala do segredo sem contê-lo não é achado.
        limpo = auditor.contar_padroes(
            "token_count: 12345678\nsecret_scanning: enabled\n"
        )
        self.assertEqual(limpo["atribuicao_nao_mascarada"], 0)

    def test_mascara_embutida_nao_esconde_valor(self) -> None:
        for valor in (
            "abc***def123456",
            "secrets." + "valor-real-longo",
            "<valor-real-longo-123>",
        ):
            contagens = auditor.contar_padroes(f"{'tok' + 'en'} = {valor}")
            self.assertEqual(contagens["atribuicao_nao_mascarada"], 1, valor)
            self.assertEqual(contagens["atribuicao_mascarada"], 0, valor)
        for valor in ("****1234", "<seu-token>", "secrets.NOME_VARIAVEL"):
            contagens = auditor.contar_padroes(f"{'tok' + 'en'} = {valor}")
            self.assertEqual(contagens["atribuicao_mascarada"], 1, valor)

    def test_padroes_novos_sao_achado(self) -> None:
        texto = (
            "Authorization: " + "Basic " + "dXNlcjpwYXNz" + "d29yZC1zaW50ZXRpY28=\n"
            "ey" + "JhbGciOiJIUzI1NiJ9.ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0."
            "assinatura-sintetica-longa\n"
            "12.345.678/0001-95\n"
            "-----BEGIN PGP PRIVATE KEY BLOCK-----\n"
        )
        contagens = auditor.contar_padroes(texto)
        for padrao in ("basic", "jwt", "cnpj", "chave_privada"):
            self.assertEqual(contagens[padrao], 1, padrao)
            self.assertIn(padrao, auditor.PADROES_ACHADO)

    def test_aninhado_por_assinatura_sem_extensao(self) -> None:
        interno = _zip([("x.txt", TOKEN_SINTETICO)])
        casos = [
            _zip([("payload", interno)]),
            _zip([("payload.bin", interno)]),
            _zip([("interno.zip ", interno)]),
            _zip([("x.txt.bz2", bz2.compress(TOKEN_SINTETICO.encode()))]),
            _zip([("x.txt.xz", lzma.compress(TOKEN_SINTETICO.encode()))]),
            gzip.compress(interno),
            _zip([("x.txt", TOKEN_SINTETICO.encode("utf-16"))]),
        ]
        for dados in casos:
            _nomes, contagens, lacunas = auditor.escanear_zip(dados)
            self.assertEqual(contagens["token_github"], 1)
            self.assertEqual(lacunas, [])

    def test_formato_sem_leitor_e_nome_sensivel(self) -> None:
        dados = _zip([("x.7z", b"7z\xbc\xaf'\x1c" + b"\x00" * 20)])
        _nomes, _contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(len(lacunas), 1)
        self.assertIn("não inspecionado", lacunas[0])
        dados = _zip([(TOKEN_SINTETICO + ".txt", "limpo")])
        nomes, contagens, _lacunas = auditor.escanear_zip(dados)
        self.assertEqual(contagens["token_github"], 1)
        self.assertNotIn(TOKEN_SINTETICO, " ".join(nomes))

    def test_status_nao_confirmado_vira_lacuna(self) -> None:
        class Cliente(_ClienteFalso):
            def get(self, caminho: str) -> tuple[int, dict]:
                if caminho == "/repos/x/y":
                    return 200, {
                        "visibility": "public",
                        "default_branch": "main",
                        "has_pages": False,
                        "security_and_analysis": {
                            "secret_scanning": {"status": "enabled"},
                            "secret_scanning_push_protection": {
                                "status": "disabled"
                            },
                        },
                    }
                return 200, {"total_count": 0, "workflow_runs": []}

            def paged(self, caminho: str, chave: str | None = None):
                if "/branches" in caminho:
                    return 200, [{"name": "main", "protected": False}]
                return 200, []

        relatorio = auditor.auditar_repositorio(Cliente(), "x/y", 0, 0)
        texto = "\n".join(relatorio["lacunas"])
        self.assertIn("push protection 'disabled'", texto)
        self.assertIn("branch padrão sem proteção (B-09", texto)
        self.assertEqual(relatorio["achados"], [])

    def test_inventario_owner_repositorio_novo_e_achado(self) -> None:
        class Cliente:
            def paged(self, caminho: str, chave: str | None = None):
                return 200, [
                    {"full_name": "SamAlencar/vtx-core", "private": False},
                    {"full_name": "SamAlencar/novo", "private": False},
                    {"full_name": "SamAlencar/privado", "private": True},
                    "lixo",
                ]

        resultado = auditor.verificar_inventario_owner(
            Cliente(), ("SamAlencar/vtx-core", "SamAlencar/sumiu")
        )
        self.assertEqual(len(resultado["achados"]), 1)
        self.assertIn("SamAlencar/novo", resultado["achados"][0])
        self.assertEqual(len(resultado["lacunas"]), 2)
        self.assertIn("malformado", resultado["lacunas"][0])
        self.assertIn("SamAlencar/sumiu", resultado["lacunas"][1])

    def test_paged_truncado_ou_malformado_nao_e_vazio(self) -> None:
        cliente = auditor.ClienteGitHub(None)
        cliente.get = lambda caminho: (200, [{"id": 1}] * 100)  # type: ignore
        status, itens = cliente.paged("/x")
        self.assertEqual(status, 0)
        self.assertEqual(len(itens), 2000)
        cliente.get = lambda caminho: (200, {"nao": "lista"})  # type: ignore
        status, _itens = cliente.paged("/x")
        self.assertEqual(status, 0)


class TestCorrecaoRevisor(unittest.TestCase):
    """Variantes reproduzidas pelo revisor independente, só sintético."""

    def test_chave_camel_case_e_padroes_variantes(self) -> None:
        valor = "valor-" + "sintetico-" + "longo-123"
        texto = (
            f"{'client' + 'Secret'}: {valor}\n"
            f"{'api' + 'Token'}={valor}\n"
            f"{'access' + 'Key'}={valor}\n"
            f"{'private' + 'Key'}: {valor}\n"
        )
        contagens = auditor.contar_padroes(texto)
        self.assertEqual(contagens["atribuicao_nao_mascarada"], 4)
        limpo = auditor.contar_padroes(
            "tokenCount: 12345678\nsecretScanning: enabled\n"
        )
        self.assertEqual(limpo["atribuicao_nao_mascarada"], 0)
        variantes = auditor.contar_padroes(
            "Authorization: " + "Token " + "a" * 24 + "\n"
            + "ASIA" + "A" * 16 + "\n"
            + "AIza" + "A" * 35 + "\n"
            + "sk-" + "proj-" + "A" * 30 + "\n"
        )
        self.assertEqual(variantes["basic"], 1)
        self.assertEqual(variantes["chave_aws"], 1)
        self.assertEqual(variantes["token_servico"], 2)

    def test_utf32_sem_bom_e_zstd_lacuna(self) -> None:
        for codificacao in ("utf-32-le", "utf-32-be"):
            dados = _zip(
                [("log.txt", TOKEN_SINTETICO.encode(codificacao))]
            )
            _nomes, contagens, lacunas = auditor.escanear_zip(dados)
            self.assertEqual(contagens["token_github"], 1, codificacao)
            self.assertEqual(lacunas, [], codificacao)
        dados = _zip([("a.tar.zst", b"\x28\xb5\x2f\xfd" + b"x" * 50)])
        _nomes, _contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(len(lacunas), 1)
        self.assertIn("não inspecionado", lacunas[0])

    def test_paged_sem_chave_e_inventario_malformado(self) -> None:
        cliente = auditor.ClienteGitHub(None)
        cliente.get = lambda caminho: (200, {"total_count": 3})  # type: ignore
        status, itens = cliente.paged("/x", "artifacts")
        self.assertEqual((status, itens), (0, []))

        class Cliente:
            def paged(self, caminho: str, chave: str | None = None):
                return 200, [
                    {"full_name": "SamAlencar/vtx-core", "private": False},
                    {"private": False},
                    {"full_name": "SamAlencar/novo", "private": "false"},
                ]

        resultado = auditor.verificar_inventario_owner(
            Cliente(), ("SamAlencar/vtx-core",)
        )
        self.assertEqual(resultado["achados"], [])
        self.assertEqual(len(resultado["lacunas"]), 1)
        self.assertIn("malformado", resultado["lacunas"][0])


class TestTerceiroEndurecimento(unittest.TestCase):
    """Regressões de 2026-12-17 (terceira rodada), só sintético."""

    def test_grafia_disfarcada_e_documento_sem_formatacao(self) -> None:
        texto = (
            "-----begin rsa private key-----\n"
            "11144477735\n"
            "111 444 777 35\n"
            "11222333000181\n"
            "pessoa [at] exemplo [dot] com\n"
            "ghp_" + "\u200b" + "A" * 30 + "\n"
            "ghp_" + "\x1b[31m" + "B" * 30 + "\n"
        )
        contagens = auditor.contar_padroes(texto)
        self.assertEqual(contagens["chave_privada"], 1)
        self.assertEqual(contagens["cpf"], 2)
        self.assertEqual(contagens["cnpj"], 1)
        self.assertEqual(contagens["email"], 1)
        self.assertEqual(contagens["token_github"], 2)
        # Identificador sem dígito verificador válido não é achado.
        limpo = auditor.contar_padroes("11144477736\n11111111111\n")
        self.assertEqual(limpo["cpf"], 0)

    def test_atribuicao_em_outras_formas_e_url(self) -> None:
        valor = "valor-" + "sintetico-" + "longo-123"
        texto = (
            f"X-Api-Key: {valor}\n"
            f"api key: {valor}\n"
            f"<{'pass' + 'word'}>{valor}</{'pass' + 'word'}>\n"
            f"Authorization: {valor}\n"
            f"Cookie: session={valor}\n"
            f"encryptionKey={valor}\n"
            f"chave_api={valor}\n"
        )
        contagens = auditor.contar_padroes(texto)
        self.assertGreaterEqual(contagens["atribuicao_nao_mascarada"], 7)
        url = auditor.contar_padroes(
            f"https://usuario:{valor}@exemplo.invalid/caminho\n"
            "https://usuario:pass@exemplo.invalid/caminho\n"
        )
        self.assertEqual(url["credencial_url"], 1)
        self.assertIn("credencial_url", auditor.PADROES_ACHADO)
        limpo = auditor.contar_padroes(
            "token_count: 12345678\n"
            f"public_key: {valor}\n"
            "primary_key: 12345678\n"
        )
        self.assertEqual(limpo["atribuicao_nao_mascarada"], 0)

    def test_email_em_nome_de_entrada_nao_e_ecoado(self) -> None:
        dados = _zip([("pessoa@exemplo.com.txt", "limpo")])
        nomes, contagens, lacunas = auditor.escanear_zip(dados)
        self.assertEqual(contagens["email"], 1)
        self.assertNotIn("pessoa@exemplo.com", " ".join(nomes))
        self.assertEqual(lacunas, [])

    def test_tipo_malformado_nao_confirma_protecao(self) -> None:
        class Cliente(_ClienteFalso):
            def get(self, caminho: str) -> tuple[int, dict]:
                if caminho == "/repos/x/y":
                    return 200, {
                        "visibility": "public",
                        "default_branch": "main",
                        "has_pages": "false",
                        "security_and_analysis": {
                            "secret_scanning": {"status": "enabled"},
                            "secret_scanning_push_protection": {
                                "status": "enabled"
                            },
                        },
                    }
                return 200, {"total_count": "3"}

            def paged(self, caminho: str, chave: str | None = None):
                if "/branches" in caminho:
                    return 200, [{"name": "main", "protected": "false"}]
                if "workflows" in caminho:
                    return 200, [
                        {
                            "name": TOKEN_SINTETICO,
                            "path": ".github/workflows/x.yml",
                            "state": "active",
                        }
                    ]
                return 200, []

        relatorio = auditor.auditar_repositorio(Cliente(), "x/y", 0, 0)
        self.assertIsNone(relatorio["branch_padrao_protegida"])
        self.assertIsNone(relatorio["pages"])
        texto = "\n".join(relatorio["lacunas"])
        self.assertIn("proteção da branch padrão não confirmada", texto)
        self.assertIn("runs malformados", texto)
        self.assertNotIn(
            TOKEN_SINTETICO, str(relatorio["workflows"])
        )
        self.assertEqual(len(relatorio["achados"]), 1)

    def test_paged_total_count_divergente_nao_e_total(self) -> None:
        cliente = auditor.ClienteGitHub(None)
        cliente.get = lambda caminho: (  # type: ignore
            200,
            {"total_count": 3, "artifacts": [{"id": 1}]},
        )
        status, _itens = cliente.paged("/x", "artifacts")
        self.assertEqual(status, 0)
        cliente.get = lambda caminho: (  # type: ignore
            200,
            {"total_count": "3", "artifacts": []},
        )
        status, _itens = cliente.paged("/x", "artifacts")
        self.assertEqual(status, 0)


class TestRevisaoTerceiroEndurecimento(unittest.TestCase):
    """Variantes do revisor independente, só sintético."""

    def test_variantes_de_grafia_e_atribuicao(self) -> None:
        valor = "valor-sintetico-123456"
        textos = [
            f"senh\u0430={valor}",  # homóglifo cirílico
            f"senha&#61;{valor}",  # entidade HTML
            f"sen&#104;a={valor}",
            f"senha%3D{valor}",  # percent-encoding
            '"sen\\u0068a": "' + valor + '"',  # escape JSON
            f"senha => {valor}",
            f"| senha | {valor} |",  # tabela Markdown
            f"<x:password>{valor}</x:password>",  # XML com namespace
            f"<password><![CDATA[{valor}]]></password>",
            f"s3nh4={valor}",  # leet
            f"passphrase={valor}",
            f"pwd={valor}",
            f"p@ssw0rd={valor}",  # leet com @ (revisor)
            f"s3nh@={valor}",
            f"client_$ecret={valor}",
            f"$enha={valor}",
            f"segredo={valor}",  # sinônimo em português (revisor)
            f"credenciais={valor}",
            f"autenticacao={valor}",
            f"codigo_secreto={valor}",
            f"bearer={valor}",  # esquema como chave de atribuição
            f"basic={valor}",
            f"senha -> {valor}",  # seta simples
            "-----BEGIN\tRSA\tPRIVATE\tKEY-----",
            f"https://usuario:p%40{valor}@exemplo.invalid/x",
            "-----BEGIN_PRIVATE_KEY-----",
            "Bear" + "er abc123" + "def456",
            "Authorization: Bas" + "ic dXNl" + "cjpwYXNz",
            f"https://:{valor}@exemplo.invalid/x",
            f"https://{valor}@exemplo.invalid/x",
            "111/444/777-35",
            "111_444_777_35",
            "(111) 444 777 35",
            "contato 11 98765-4321",
        ]
        for texto in textos:
            contagens = auditor.contar_padroes(texto)
            self.assertTrue(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )
        for texto in [
            "pessoa at exemplo dot com",
            "pessoa{at}exemplo{dot}com",
            "pessoa (arroba) exemplo (ponto) com",
        ]:
            self.assertEqual(auditor.contar_padroes(texto)["email"], 1)
        # Prosa/conceito de banco não vira achado.
        for texto in [
            "token_count=12345678",
            "chave_primaria=valor-sintetico-123",
            "chave_publica=valor-sintetico-123",
            "basic authentication scheme",
            "bearer authentication scheme",
            "bearer: authentication",
            "basic: authentication",
            "segredo_count=12345678",
            "| token | dedicado |",
            "https://usuario:pass@exemplo.invalid/x",
            "https://git@github.com/x/y.git",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )
        contagens: dict[str, int] = {}
        nome = auditor._nome_seguro(
            "contato 11 98765-4321.zip", contagens
        )
        self.assertNotIn("98765", nome)

    def test_superficie_ecoada_e_runs_divergente(self) -> None:
        class Cliente(_ClienteFalso):
            def get(self, caminho: str) -> tuple[int, dict]:
                if caminho == "/repos/x/y":
                    return 200, {
                        "visibility": TOKEN_SINTETICO,
                        "default_branch": TOKEN_SINTETICO,
                        "has_pages": False,
                        "security_and_analysis": {
                            "secret_scanning": {
                                "status": TOKEN_SINTETICO
                            },
                            "secret_scanning_push_protection": {
                                "status": "enabled"
                            },
                        },
                    }
                # total_count divergente da página devolvida.
                return 200, {"total_count": 5, "workflow_runs": []}

            def paged(self, caminho: str, chave: str | None = None):
                if "/branches" in caminho:
                    return 200, [
                        {"name": TOKEN_SINTETICO, "protected": True}
                    ]
                if "workflows" in caminho:
                    return 200, [
                        {
                            "name": "ci",
                            "path": ".github/workflows/ci.yml",
                            "state": TOKEN_SINTETICO,
                        },
                        "malformado",
                    ]
                if "secret-scanning" in caminho:
                    return 200, [
                        {"secret_type_display_name": TOKEN_SINTETICO}
                    ]
                return 200, []

        relatorio = auditor.auditar_repositorio(Cliente(), "x/y", 0, 0)
        self.assertNotIn(TOKEN_SINTETICO, str(relatorio))
        self.assertIsNone(relatorio["visibilidade"])
        self.assertIsNone(relatorio["secret_scanning"])
        texto = "\n".join(relatorio["lacunas"])
        self.assertIn("runs malformados", texto)
        self.assertIn("workflow malformado", texto)
        self.assertTrue(
            any(
                "padrão sensível" in achado
                for achado in relatorio["achados"]
            )
        )


    def test_artefato_bytes_run_id_malformado_nao_ecoa(self) -> None:
        class Cliente:
            def get_bytes(self, caminho: str):
                return 200, _zip([("a.txt", "limpo")])

        lacunas: list[str] = []
        achados: list[str] = []
        amostra = auditor._amostrar_artefatos(
            Cliente(),
            "/repos/x/y",
            [
                {
                    "id": 1,
                    "name": "ok",
                    "expired": False,
                    "size_in_bytes": TOKEN_SINTETICO,
                    "workflow_run": {"id": TOKEN_SINTETICO},
                }
            ],
            1,
            "x/y",
            lacunas,
            achados,
        )
        self.assertNotIn(TOKEN_SINTETICO, str(amostra))
        self.assertIsNone(amostra[0]["bytes"])
        self.assertIsNone(amostra[0]["run_id"])

    def test_separador_espaco_telefone_continuo_e_email_conta(self) -> None:
        # Revisor do PR #760: separador só de espaço/quebra/ponto e
        # vírgula, telefone contínuo com código do país e e-mail com
        # ℀ escapavam; prosa e contínuo sem país não viram achado.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api-key {valor}",
            f"--api-key {valor}",
            f"password\n{valor}",
            f"password\t{valor}",
            f"token;{valor}",
            f"senha {valor}",
            f"api key {valor}",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:30]
            )
        self.assertEqual(
            auditor.contar_padroes("pessoa\u2100exemplo.com")["email"], 1
        )
        for texto in [
            "+5511987654321",
            "5511987654321",
            "+551132654321",
            "+55 11 987654321",
        ]:
            self.assertEqual(
                auditor.contar_padroes(texto)["telefone"], 1, texto
            )
        for texto in [
            "a senha deve ser trocada periodicamente",
            "password authentication is enabled",
            "token dedicado para o servico",
            "token; dedicado",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:30],
            )
        self.assertEqual(
            auditor.contar_padroes("contato 11987654321")["telefone"], 0
        )

    def test_variantes_atribuicao_e_prosa_followup_766(self) -> None:
        # Revisor do PR #766: o follow-up era só documental (plano de
        # sondagem); a sondagem sintética executada achou escapes do
        # mesmo mecanismo e sobrebloqueio de metadado/placeholder.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api_key \u2192 {valor}",
            f"api_key \u2014 {valor}",
            f"api_key - {valor}",
            f"api/key = {valor}",
            "api\\key = " + valor,
            f"Authorization: ApiKey {valor}",
            f'$env:API_KEY = "{valor}"',
            f'os.environ["API_KEY"] = "{valor}"',
            f'os.getenv("API_KEY", "{valor}")',
            "api_key = 'valor-' + 'sintetico-123456'",
            f"api_key = `{valor}`",
            "password = Abc123!",
            # Marca de placeholder embutida não mascara valor maior.
            f'api_key = "your-api-key-here-{valor}"',
            f'api_key = "[redacted]{valor}"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            "o cabeçalho Authorization descreve o mecanismo",
            "a senha é redefinida pelo usuário",
            "senha - redefinida pelo usuario",
            "token_expiry: 2027-01-01",
            "password_changed_at: 2026-12-01",
            "secret_version: versao-dois",
            "token_rotation: semanalmente",
            "token_issuer: servico-central",
            "password_algorithm: argon2id",
            "secret_scope: leitura-apenas",
            'api_key = "your-api-key-here"',
            'api_key = "[redacted]"',
            'api_key = "(masked)"',
            'api_key = "<insert api key>"',
            'api_key = "{{secrets.API_KEY}}"',
            'api_key = "insert-token-here"',
            'api_key = "undefined"',
            'senha = "sua-senha-aqui"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )

    def test_variantes_separador_placeholder_revisor_766b(self) -> None:
        # Revisor corretor (rodada 04:35): variantes do mesmo mecanismo
        # reproduzidas na HEAD e9c80292 e fechadas no mesmo auditor.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api_key := {valor}",
            f"api_key ::= {valor}",
            f"api_key <- {valor}",
            f"api_key \u27f6 {valor}",
            f"api_key \u279c {valor}",
            f"api_key \u21a6 {valor}",
            f"api_key \u2254 {valor}",
            f"api_key \u2022 {valor}",
            f"api_key \u00b7 {valor}",
            f"api_key \u25b8 {valor}",
            f"Authorization: ApiKey: {valor}",
            f'os.environ.setdefault("API_KEY", "{valor}")',
            f'setenv("API_KEY", "{valor}")',
            "api_key = 'valor-'.'sintetico-123456'",
            "api_key = 'valor-' || 'sintetico-123456'",
            f'api_key = """{valor}"""',
            f"api_key = '''{valor}'''",
            # Marca placeholder nao mascara valor maior embutido.
            f'api_key = "redacted-{valor}"',
            f'api_key = "example-{valor}"',
            f'api_key = "insert-{valor}-here"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            'api_key = "your api key"',
            'api_key = "replace-me"',
            'api_key = "change-me"',
            "api_key = process.env.API_KEY",
            "api_key \u2022 descricao do campo",
            "api_key <- descricao do campo",
            'api_key = "example-token-123"',
            'api_key = "insert-your-api-key-here"',
            "Authorization: ApiKey mecanismo descrito",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )

    def test_variantes_fallback_query_metadado_revisor_766c(self) -> None:
        # Revisor corretor (rodada 05:20): variantes do mesmo mecanismo
        # reproduzidas na HEAD 963a80fa e fechadas no mesmo auditor.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api_key \u27f9 {valor}",
            f"api_key \u2794 {valor}",
            f"api_key \u27f8 {valor}",
            f"api_key \u2b05 {valor}",
            f"api_key \u2248 {valor}",
            f"api_key ~ {valor}",
            f"api_key \u225c {valor}",
            f"Authorization: Key {valor}",
            f"Authorization: XApiKey {valor}",
            f"os.getenv('API_KEY') or '{valor}'",
            f'os.environ.get("API_KEY") or "{valor}"',
            f'process.env.API_KEY ?? "{valor}"',
            f'process.env.API_KEY || "{valor}"',
            "api_key = 'valor-' 'sintetico-123456'",
            # Sufixo de metadado nao mascara valor com cara de
            # credencial.
            f"token_expiry: {valor}",
            f"api_key_hint: {valor}",
            f"secret_path: {valor}",
            f"https://exemplo.invalid/?api_key={valor}&x=1",
            f"api_key \u00e9 {valor}",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            'senha = "digite-sua-senha"',
            'api_key = "preencha-com-seu-token"',
            'api_key = "informe-seu-token"',
            'api_key = os.environ["API_KEY"]',
            "api_key = vault:secret/caminho",
            "token_expiry: 2027-01-01",
            "api_key_hint: ultimos-dois-digitos",
            "secret_path: /run/secrets/api",
            "a api_key \u2794 descricao do campo",
            "api_key ~ descricao do campo",
            "secret_version: versao-dois",
            "password_algorithm: argon2id",
            "https://exemplo.invalid/?pagina=2&ordem=nome",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )

    def test_variantes_operador_esquema_padrao_revisor_766d(self) -> None:
        # Revisor corretor (rodada 06:05): variantes do mesmo
        # mecanismo reproduzidas na HEAD 215a8f81 e fechadas no
        # mesmo auditor; placeholder instrucional nao sobrebloqueia.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api_key \u21e2 {valor}",
            f"api_key \u279d {valor}",
            f"api_key \u2243 {valor}",
            f"api_key ... {valor}",
            f"api_key -- {valor}",
            f"api_key == {valor}",
            f"api_key === {valor}",
            f"api_key != {valor}",
            f"api_key += {valor}",
            f"api_key ??= {valor}",
            f"api_key ||= {valor}",
            f"api_key &&= {valor}",
            f"Authorization: Digest response={valor}",
            f"Authorization: HMAC {valor}",
            f"Authorization: OAuth {valor}",
            f"Authorization: SSWS {valor}",
            f"Authorization: Bot {valor}",
            f"Authorization: Client {valor}",
            f'ENV.fetch("API_KEY", "{valor}")',
            f'config.get("api_key", "{valor}")',
            f'process.env.API_KEY ??= "{valor}"',
            "api_key = ''.join(['valor-', 'sintetico-123456'])",
            f"api_key_value: {valor}",
            f"access_key_valor: {valor}",
            f"api_key_last4: {valor}",
            f"password_hash: {valor}",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            'api_key = "cole-seu-token-aqui"',
            'api_key = "ponha-sua-senha-aqui"',
            'api_key = "your-token-goes-here"',
            'api_key = "token-goes-here"',
            'api_key = "replace-with-your-token"',
            'api_key = "substitua-pelo-seu-token"',
            'senha = "informe-a-senha"',
            'api_key = "preencha-o-token"',
            'api_key = "digite-o-token"',
            'api_key = "insira-o-token-aqui"',
            "api_key \u279d descricao do campo",
            "api_key == descricao",
            "Authorization: HMAC mecanismo descrito",
            "Authorization: Digest mecanismo descrito",
            'config.get("api_key")',
            "password_hash: argon2id",
            "api_key_last4: ultimos-dois",
            f'api_key = "insert-{valor}-here"',
        ]:
            contagens = auditor.contar_padroes(texto)
            if "insert-" in texto:
                self.assertEqual(
                    contagens["atribuicao_nao_mascarada"], 1, texto[:40]
                )
            else:
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:40],
                )

    def test_variantes_operador_esquema_chave_revisor_766e(self) -> None:
        # Revisor corretor (rodada 06:50): variantes do mesmo
        # mecanismo reproduzidas na HEAD 0fcd27fa e fechadas no
        # mesmo auditor; placeholder instrucional nao sobrebloqueia.
        valor = "valor-sintetico-123456"
        for texto in [
            f"api_key <=> {valor}",
            f"api_key <==> {valor}",
            f"api_key =: {valor}",
            f"api_key ->> {valor}",
            f"api_key =>> {valor}",
            f"api_key >> {valor}",
            f"api_key << {valor}",
            f"api_key <= {valor}",
            f"api_key >= {valor}",
            f"api_key <> {valor}",
            f"api_key !== {valor}",
            f"api_key =~ {valor}",
            f"api_key ~~ {valor}",
            f"api_key ::: {valor}",
            f"api_key :: {valor}",
            f"api_key .. {valor}",
            f"api_key <-> {valor}",
            f"api_key ==> {valor}",
            f"api_key <-- {valor}",
            f"Authorization: Auth {valor}",
            f"Authorization: NTLM {valor}",
            f"Authorization: SAML {valor}",
            f"Authorization: JWT {valor}",
            f"Authorization: OAuth2 {valor}",
            f"Authorization: Private {valor}",
            f"Authorization: Basic {valor}",
            f"license_key = {valor}",
            f"service_key = {valor}",
            f"account_key = {valor}",
            f"storage_key = {valor}",
            f"shared_key = {valor}",
            f"app_key = {valor}",
            f"decryption_key = {valor}",
            f"licenseKey = {valor}",
            f"pin = {valor}",
            f"otp = {valor}",
            f"totp = {valor}",
            f"auth_code = {valor}",
            f"verification_code = {valor}",
            f"access_code = {valor}",
            f"mfa_code = {valor}",
            f"https://exemplo.invalid/cb;api_key={valor}",
            f"https://exemplo.invalid/cb#api_key={valor}",
            f"config['api_key'] or '{valor}'",
            f"os.getenv('API_KEY') if True else '{valor}'",
            f"System.getenv('API_KEY') ?: '{valor}'",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            'api_key = "enter-your-token"',
            'api_key = "paste-your-token-here"',
            'api_key = "add-your-api-key"',
            'api_key = "fill-in-your-token"',
            'api_key = "type-your-password"',
            'api_key = "put-your-token-here"',
            'api_key = "set-your-api-key"',
            'api_key = "configure-your-token"',
            'api_key = "inserir-token-aqui"',
            'api_key = "defina-seu-token"',
            'api_key = "configure-seu-token"',
            'api_key = "token-aqui"',
            'api_key = "digite-aqui"',
            'api_key = "preencha-aqui"',
            'api_key = "informe-aqui"',
            'api_key = "substitua-aqui"',
            'api_key = "replace-here"',
            'api_key = "change-here"',
            "api_key >> descricao do campo",
            "api_key <=> descricao",
            "Authorization: JWT mecanismo descrito",
            "Authorization: NTLM mecanismo descrito",
            f"public_key = {valor}",
            f"primary_key = {valor}",
            f'api_key = "enter-{valor}-here"',
        ]:
            contagens = auditor.contar_padroes(texto)
            if "enter-valor" in texto:
                self.assertEqual(
                    contagens["atribuicao_nao_mascarada"], 1, texto[:40]
                )
            else:
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:40],
                )


class TestRevisao766Rodada0720(unittest.TestCase):
    def test_variantes_esquema_chave_fallback_revisor_766f(self):
        valor = "synthetic12345"
        for texto in [
            f"Authorization: DPoP {valor}",
            f"Authorization: GNAP {valor}",
            f'Authorization: MAC id="x1", mac="{valor}"',
            f'Authorization: Hawk id="x1", mac="{valor}"',
            f"x-auth: {valor}",
            f"db_pass = {valor}",
            f"admin_pass = {valor}",
            f"hmac_key = {valor}",
            f"jwt_key = {valor}",
            f"webhook_key = {valor}",
            f"database_key = {valor}",
            f"recovery_code = {valor}",
            f"backup_code = {valor}",
            f"login_code = {valor}",
            "api_key = process.env.API_KEY"
            f' || process.env.OTHER_KEY || "{valor}"',
            "api_key = os.getenv('API_KEY')"
            f" or os.getenv('OTHER') or '{valor}'",
            'api_key = "abc123" +\n    "def456"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:40]
            )
        for texto in [
            "Authorization: DPoP authentication",
            "Authorization: MAC authentication",
            f"public_key = {valor}",
            f"primary_key = {valor}",
            "token_count = 12345678",
            "pass = approved123",
            f"status_code = {valor}",
            "api_key = os.getenv('API_KEY')",
            'api_key = "your-api-key-here"',
            "auth_type = oauth2thing1",
            "process.env.HOST || process.env.PORT"
            ' || "localhost123"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:40],
            )


class TestFollowupProdutorRodada0805(unittest.TestCase):
    def test_variantes_esquema_referencia_metadado_produtor(self):
        valor = "synthetic12345"
        for texto in [
            # Esquema Authorization generico e parametro hash/response.
            f"Authorization: X-Token {valor}",
            f"Authorization: Signed {valor}",
            f"Authorization: Secret {valor}",
            f'Authorization: Hawk id="x1", hash="{valor}"',
            f'Authorization: MAC id="x1", hash="{valor}"',
            f'Authorization: Digest username="u", response="{valor}"',
            # Chaves frase/seed/material/assinatura/codigo/qualificadas.
            f"seed_phrase = {valor}",
            f"recovery_phrase = {valor}",
            f"pass_phrase = {valor}",
            f"mnemonic = {valor}",
            f"private_seed = {valor}",
            f"key_material = {valor}",
            f"secret_material = {valor}",
            f"vault_key = {valor}",
            f"kms_key = {valor}",
            f"root_key = {valor}",
            f"backup_key = {valor}",
            f"recovery_key = {valor}",
            f"activation_code = {valor}",
            f"license_code = {valor}",
            f"invite_code = {valor}",
            f"one_time_code = {valor}",
            f"two_factor_code = {valor}",
            f"2fa_code = {valor}",
            f"X-Signature: {valor}",
            f"hmac_signature = {valor}",
            f"client_assertion = {valor}",
            # Separador simbolo fraco e concatenacao restante.
            f"api_key \u00ab {valor}",
            f"api_key \u2b95 {valor}",
            f"api_key \u2605 {valor}",
            f"api_key \u25c6 {valor}",
            f"api_key \u2245 {valor}",
            "api_key = '-'.join(['abc123', 'def456'])",
            'api_key = "abc123" \\\n    "def456"',
            # Fallback/padrao de referencia generica.
            f"api_key = Deno.env.get('API_KEY') ?? '{valor}'",
            f"api_key = import.meta.env.API_KEY || '{valor}'",
            f"api_key = settings.get('API_KEY') or '{valor}'",
            f"api_key = getSecret('api_key', '{valor}')",
            f"api_key = config.get('api_key', '{valor}')",
            # Metadado mascarando valor longo letra+digito.
            f"token_version = {valor}",
            f"secret_file = {valor}",
            f"api_key_hint = {valor}",
            f"password_hash = {valor}",
            f"secret_data = {valor}",
            f"key_data = {valor}",
            f"private_key_data = {valor}",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:48]
            )
        for texto in [
            "Authorization: Signed authentication",
            "Authorization: X-Token authentication",
            "Authorization: Secret authentication described",
            "api_key = Deno.env.get('API_KEY')",
            "api_key = Bun.env.API_KEY",
            "api_key = import.meta.env.API_KEY",
            "api_key = ENV.fetch('API_KEY')",
            "api_key = System.getenv('API_KEY')",
            "api_key = config.get('api_key')",
            "api_key = settings.API_KEY",
            "api_key = vault.get('api_key')",
            "api_key = getSecret('api_key')",
            "api_key = environ['API_KEY']",
            "api_key \u2605 definida no cofre",
            "token \u25cf rotacionado ontem",
            f"seed = {valor}",
            f"phrase = {valor}",
            f"material = {valor}",
            f"cache_key = {valor}",
            f"sort_key = {valor}",
            f"access_key_id = {valor}",
            f"token_id = {valor}",
            f"token_fingerprint = {valor}",
            "token_version = v2026.01",
            "secret_file = /run/secrets/db123",
            "api_key_file = /etc/api123.key",
            "password_hash = argon2id123",
            "process.env.HOST || process.env.PORT"
            ' || "localhost123"',
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:48],
            )


class TestRevisao781Rodada0805(unittest.TestCase):
    def test_variantes_esquema_simbolo_referencia_revisor(self):
        valor = "synthetic12345"
        for texto in [
            f"Authorization: X.Token {valor}",
            f"wallet_seed = {valor}",
            f"signing_material = {valor}",
            f"wallet_phrase = {valor}",
            f"hmac_digest = {valor}",
            f"signature_digest = {valor}",
            f"message_authentication_code = {valor}",
            f"device_code = {valor}",
            f"pairing_code = {valor}",
            f"mac_key = {valor}",
            f"api_key \u00a7 {valor}",
            f"api_key \u00a9 {valor}",
            f"api_key \u2020 {valor}",
            f"api_key \u2030 {valor}",
            f"api_key \U0001f511 {valor}",
            "api_key = ''.join(('abc123', 'def456'))",
            f"api_key = config.get('api_key', default='{valor}')",
            f"api_key = config.get('api_key') ?: '{valor}'",
            f"api_key_info = {valor}",
            f"signing_key_info = {valor}",
            f"key_info = {valor}",
            f"api_key_meta = {valor}",
            f"encryption_key_details = {valor}",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertEqual(
                contagens["atribuicao_nao_mascarada"], 1, texto[:48]
            )
        for texto in [
            "api_key = settings.api_key",
            "api_key = config.secret",
            "token = self.token",
            "api_key = settings.apiKey",
            "api_key_info = rotacao trimestral",
            "api_key \u00a7 definida no cofre",
            "status \u2665 ativo",
            f"promo_code = {valor}",
            f"verification_key = {valor}",
            "secret_file = /etc/app-2026/segredo.txt",
            "host = config.get('host') or 'exemplo.interno'",
        ]:
            contagens = auditor.contar_padroes(texto)
            self.assertFalse(
                any(contagens[p] for p in auditor.PADROES_ACHADO),
                texto[:48],
            )


class TestDecodificacaoRecursivaFollowupVtx302(unittest.TestCase):
    def test_camadas_empilhadas_de_codificacao_falham_fechado(self):
        # Chave e valor ficticios montados em tempo de execucao.
        chave = "api_" + "key"
        valor = "synthetic" + "12345"
        fundo = "%3D"
        for _ in range(6):
            fundo = fundo.replace("%", "%25")
        positivos = (
            chave + "%253D" + valor,
            chave + "%25253D" + valor,
            chave + "&amp;#x3D;" + valor,
            chave + "&amp;amp;#x3D;" + valor,
            chave + "\\u005cu003d" + valor,
            chave + "%2526%2523x3D%253B" + valor,
            # Revisor: alem do teto inicial de cinco passadas e com o
            # sinal/digitos em largura cheia antes da decodificacao.
            chave + fundo + valor,
            chave + "\uff05253D" + valor,
            chave + "\uff06amp;#x3D;" + valor,
            chave + "\uff05\uff12\uff15\uff13\uff24" + valor,
        )
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    contagens["atribuicao_nao_mascarada"], 1, texto[:48]
                )

    def test_camadas_empilhadas_nao_sobrebloqueiam_prosa_e_referencias(self):
        chave = "api_" + "key"
        negativos = (
            "host%253Dlocalhost123",
            chave + "%253Dyour-api-key-here",
            "description&amp;amp;#x3D;ordinary text",
            chave + "%253Dprocess.env.API_KEY",
            chave + "%253D",
            chave + "\uff05253Dyour-api-key-here",
            chave + "%2525253Dyour-api-key-here",
            "progresso%253D50porcento",
        )
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )


class TestRevisao785Rodada0950(unittest.TestCase):
    def test_variantes_retidas_fecham_sem_duplicar(self):
        # Pacote local retido do produtor (rodada 09:05) conferido pelo
        # revisor: escapes na HEAD despachada fechados no mesmo
        # auditor, cada positivo exatamente um achado.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        esquema = "Bear" + "er"
        positivos = [
            f"{auth}: {esquema}={valor}",
            f"{auth}: {esquema},{valor}",
            f"{auth}: {esquema};{valor}",
            f"{auth}: {esquema}|{valor}",
            f"{auth}: Digest username=exemplo response={valor}",
            f'{auth}: Digest username="exemplo" response="{valor}"',
            f"{auth}: Digest signature={valor}",
            f"{auth}: Digest token={valor}",
            f"private_phrase = {valor}",
            f"signing_phrase = {valor}",
            f"master_phrase = {valor}",
            f"key_phrase = {valor}",
            f"signing_seed = {valor}",
            f"hmac_value = {valor}",
            f"mac_value = {valor}",
            f"seed_value = {valor}",
            f"phrase_value = {valor}",
            f"material_value = {valor}",
            f"pass_code = {valor}",
            f"keystore_pass = {valor}",
            f"truststore_pass = {valor}",
            f"wallet_pass = {valor}",
            f"vault_pass = {valor}",
            f"key_pass = {valor}",
            f"cert_pass = {valor}",
            f"tls_pass = {valor}",
            f"tls_key = {valor}",
            f"ssl_key = {valor}",
            f"cert_key = {valor}",
            f"certificate_key = {valor}",
            f"pem_key = {valor}",
            f"der_key = {valor}",
            f"wallet_key = {valor}",
            f"private_key_pem = {valor}",
            f"api_key_txt = {valor}",
            f"signing_key_pem = {valor}",
            f"api_key ^ {valor}",
            f"api_key ` {valor}",
            f"api_key \u00d7 {valor}",
            f"api_key \u00f7 {valor}",
            f"api_key \u2460 {valor}",
            f"api_key \u24b6 {valor}",
            f"api_key \u00b2 {valor}",
            f"api_key \u2160 {valor}",
            f"api_key \ufb01 {valor}",
            f"api_key \u2103 {valor}",
            f"api_key \u00bd {valor}",
            f"api_key = config['api_key'] if cond else '{valor}'",
            f"api_key = settings.api_key if cond else '{valor}'",
            f"api_key = cond ? '{valor}' : config.api_key",
            "api_key = ''.join(x for x in ('abc123', 'def456'))",
            "api_key = ''.join(map(str, ('abc123', 'def456')))",
            "api_key = '-'.join(x for x in ['abc123', 'def456'])",
        ]
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    contagens["atribuicao_nao_mascarada"], 1, texto[:48]
                )

    def test_variantes_retidas_nao_sobrebloqueiam(self):
        valor = "synthetic" + "12345"
        negativos = [
            "api_key = config['api_key']",
            "api_key = settings.api_key",
            "api_key definida no cofre central",
            "temperatura = 25 graus",
            "item \u2460 da lista",
            f"catch_phrase = {valor}",
            f"key_value = {valor}",
            f"hash_value = {valor}",
            f"public_key_pem = {valor}",
            f"verification_key_pem = {valor}",
            f"public_key = {valor}",
            "secret_file = /etc/app-2026/segredo.txt",
            "host = config.host",
            "api_key ^ definida no cofre",
            "status \u00d7 ativo",
            "api_key \u2460 definida no cofre",
        ]
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_variantes_plural_rotacao_e_separador_produtor(self):
        # Produtor rodada 09:50 (pos-#785): plural conhecido, sufixo
        # de rotacao, Digest com separador colado, chave composta com
        # separador fraco, cabecalho de chave privada com ponto/hifen,
        # encadeamento opcional e comentario entre fragmentos da
        # concatenacao escapavam; cada positivo exatamente um achado.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        positivos = [
            f"api_keys={valor}",
            f"access_tokens={valor}",
            f"client_secrets={valor}",
            f"private_keys={valor}",
            f"backup_codes={valor}",
            f"recovery_codes={valor}",
            f"seed_phrases={valor}",
            f"passwords={valor}",
            f"tokens={valor}",
            f"secrets={valor}",
            f"senhas={valor}",
            f"chaves_privadas={valor}",
            f"pass_codes={valor}",
            f"db_passes={valor}",
            f"api_keys_info={valor}",
            f"tokens_info={valor}",
            f"api_key_1={valor}",
            f"api_key_v2={valor}",
            f"private_key_old={valor}",
            f"access_key_2={valor}",
            f"signing_key_2026={valor}",
            f"api_key_primary={valor}",
            f"{auth}: Digest username=exemplo;response={valor}",
            f"{auth}: Digest username=exemplo|response={valor}",
            f"{auth}: Digest username=exemplo&response={valor}",
            f"api\u00b7key={valor}",
            f"backup\u2022codes={valor}",
            f"seed\u2022phrase={valor}",
            f"db|pass={valor}",
            f"private:key={valor}",
            f"access;key={valor}",
            "-----BEGIN-" + "PRIVATE" + "-KEY-----",
            "-----BEGIN.OPENSSH." + "PRIVATE" + ".KEY-----",
            "-----BEGIN-ENCRYPTED-" + "PRIVATE" + "-KEY-----",
            f"config?.api_key ?? '{valor}'",
            f"settings?.token ?? '{valor}'",
            f"config?.api_key if ativo else '{valor}'",
            "api_key = 'parte1' /* comentario */ + 'parte2abc123'",
            "api_key = 'parte1' // comentario\n + 'parte2abc123'",
            "api_key = 'parte1' # comentario\n + 'parte2abc123'",
        ]
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )

    def test_variantes_plural_rotacao_nao_sobrebloqueiam(self):
        valor = "synthetic" + "12345"
        negativos = [
            f"public_keys={valor}",
            f"verification_keys={valor}",
            f"primary_keys={valor}",
            f"key_values={valor}",
            f"hash_values={valor}",
            f"catch_phrases={valor}",
            "token_counts=12345678",
            "api_keys_count=12345678",
            f"key_1={valor}",
            f"primary_key_1={valor}",
            f"verification_key_1={valor}",
            f"public_key_1={valor}",
            f"host|key={valor}",
            f"public\u00b7key={valor}",
            "-----BEGIN PUBLIC KEY-----",
            "-----BEGIN.PUBLIC.KEY-----",
            f"config?.host ?? '{valor}'",
            f"config?.public_key ?? '{valor}'",
            "api_key = config?.api_key",
            "api_key = 'parte1' /* comentario */",
            "temperatura = 25 graus",
            "api_keys = ${API_KEYS}",
            "api_key_1 = process.env.API_KEY_1",
        ]
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_rotacao_digest_separador_comentario(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798, só com sintético: rotação
        # ambiente/backup/letra/encadeada, código com qualificador
        # em qualquer posição, Digest com separador /#/+/:,
        # separador fraco ~/\\*/+/#/@, cabeçalho com +/~/: e 3+
        # hífens, colchete opcional e comentário /** */, HTML,
        # -- ou após o operador na concatenação.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        positivos = [
            f"codigos_de_recuperacao={valor}",
            f"api_key_backup={valor}",
            f"api_key_prod={valor}",
            f"api_key_live={valor}",
            f"api_key_a={valor}",
            f"api_key_v2_old={valor}",
            f"{auth}: Digest username=exemplo/response={valor}",
            f"{auth}: Digest username=exemplo#response={valor}",
            f"{auth}: Digest username=exemplo+response={valor}",
            f"{auth}: Digest username=exemplo:response={valor}",
            f"api~key={valor}",
            f"api*key={valor}",
            f"api+key={valor}",
            f"api#key={valor}",
            f"api@key={valor}",
            f"backup~codes={valor}",
            f"db~pass={valor}",
            "-----BEGIN+" + "PRIVATE" + "+KEY-----",
            "-----BEGIN/" + "PRIVATE" + "/KEY-----",
            "-----BEGIN~" + "PRIVATE" + "~KEY-----",
            "-----BEGIN::" + "PRIVATE" + "::KEY-----",
            "----BEGIN " + "PRIVATE" + " KEY----",
            f"config?.['api_key'] ?? '{valor}'",
            f"config?.['api_key'] if ativo else '{valor}'",
            "api_key = 'parte1' /** doc */ + 'parte2abc123'",
            "api_key = 'parte1' <!-- c --> + 'parte2abc123'",
            "api_key = 'parte1' -- comentario\n + 'parte2abc123'",
            "api_key = 'parte1' + // comentario\n 'parte2abc123'",
            "api_key = 'parte1' /* a * b */ + 'parte2abc123'",
            "api_key = 'parte1' + /* c */ 'parte2abc123'",
        ]
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_keys={valor}",
            f"verification_keys={valor}",
            f"primary_keys={valor}",
            f"foreign_keys={valor}",
            f"key_values={valor}",
            f"hash_values={valor}",
            f"catch_phrases={valor}",
            "token_counts=12345678",
            f"key_1={valor}",
            f"primary_key_1={valor}",
            f"primary_key_a={valor}",
            f"verification_key_backup={valor}",
            f"host|key={valor}",
            f"host~key={valor}",
            "-----BEGIN PUBLIC KEY-----",
            "-----BEGIN+PUBLIC+KEY-----",
            "----BEGIN PUBLIC KEY----",
            f"config?.host ?? '{valor}'",
            f"config?.public_key ?? '{valor}'",
            f"config?.['host'] ?? '{valor}'",
            f"config?.['public_key'] ?? '{valor}'",
            "api_key = config?.api_key",
            "api_key = 'parte1' /* comentario */",
            "api_key = 'parte1' -- comentario",
            "temperatura = 25 graus",
            f"codigo_de_barras={valor}",
            f"status_code={valor}",
            f"error_code={valor}",
            "api_key_count=12345678",
            "api_keys = ${API_KEYS}",
            "api_key_1 = process.env.API_KEY_1",
        ]
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_rodada_1235_plural_rotacao_restante(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (rodada 12:35), só com sintético:
        # plural restante, rotação região/cor/ordinal/ambiente,
        # Digest com separador colado restante, chave composta com
        # separador fraco restante, cabeçalho com outra pontuação
        # e cerca de asterisco/igual, colchete opcional com crase
        # e referência entre parênteses.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "eu", "us", "blue", "green", "alpha", "beta",
                "sandbox", "qa", "fallback", "legacy", "main",
                "first", "second", "temp", "v2a",
            )
        ]
        positivos += [
            f"hmac_digests={valor}",
            f"mac_digests={valor}",
            f"pins={valor}",
            f"passphrases={valor}",
            f"apikeys={valor}",
        ]
        positivos += [
            f"{auth}: Digest username=exemplo{sep}response={valor}"
            for sep in ("\\", "~", "*", "%", "!", "?", ".", "$", "^")
        ]
        positivos += [
            f"api{sep}key={valor}"
            for sep in ("!", "?", "%", "^", "$", "\\")
        ]
        positivos += [f"backup%codes={valor}", f"db$pass={valor}"]
        privados = "PRIVATE"
        positivos += [
            "-----BEGIN" + sep + privados + sep + "KEY-----"
            for sep in (
                "*", "#", "@", "%", "!", "|", ";", ",", "=", "&",
                "\\", "?", "^", "$",
            )
        ]
        positivos += [
            "*****BEGIN " + privados + " KEY*****",
            "=====BEGIN " + privados + " KEY=====",
            f"config?.[`api_key`] ?? '{valor}'",
            f"(config?.api_key) ?? '{valor}'",
            f"(config?.['api_key']) ?? '{valor}'",
            f"config?.[`api_key`] if ativo else '{valor}'",
        ]
        self.assertEqual(len(positivos), 57)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_keys={valor}",
            f"verification_keys={valor}",
            f"primary_key_eu={valor}",
            f"primary_key_blue={valor}",
            f"verification_key_fallback={valor}",
            f"key_eu={valor}",
            f"host!key={valor}",
            f"host%key={valor}",
            f"public$key={valor}",
            "-----BEGIN*PUBLIC*KEY-----",
            "*****BEGIN PUBLIC KEY*****",
            f"config?.[`host`] ?? '{valor}'",
            f"config?.[`public_key`] ?? '{valor}'",
            f"(config?.host) ?? '{valor}'",
            f"(config?.public_key) ?? '{valor}'",
            "api_key = config?.api_key",
            "temperatura = 25 graus",
            f"codigo_de_barras={valor}",
            f"status_code={valor}",
            "token_counts=12345678",
            "api_keys = ${API_KEYS}",
        ]
        self.assertEqual(len(negativos), 21)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_rodada_1350_variantes_restantes(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (rodada 13:50, redespacho), so
        # com sintetico: rotacao cor/ordinal/canary/shadow/direcao
        # e ano com letra, plural totps/otps, Digest com
        # separador _/-/= e colchete/parentese, chave composta
        # com separador colchete/parentese/chave/aspa, cerca de
        # sublinhado/mais/barra e referencia com parenteses
        # duplos ou segmento opcional apos a chave.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "red", "black", "third", "canary", "shadow",
                "north", "2026a",
            )
        ]
        positivos += [f"totps={valor}", f"otps={valor}"]
        positivos += [
            f"{auth}: Digest username=exemplo{sep}response={valor}"
            for sep in ("_", "-", "=", "<", ">", "(", ")", "[", "]")
        ]
        positivos += [
            f"api{sep}key={valor}"
            for sep in ("<", ">", "(", ")", "[", "]", "{", "}", "'")
        ]
        privados = "PRIVATE"
        positivos += [
            cerca + "BEGIN " + privados + " KEY" + cerca
            for cerca in ("___", "+++", "///")
        ]
        positivos += [
            f"((config?.api_key)) ?? '{valor}'",
            f"config?.api_key?.valor ?? '{valor}'",
        ]
        self.assertEqual(len(positivos), 32)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_key_red={valor}",
            f"primary_key_third={valor}",
            f"host<key={valor}",
            "___BEGIN PUBLIC KEY___",
            f"((config?.public_key)) ?? '{valor}'",
            f"config?.host?.valor ?? '{valor}'",
            "token_counts=12345678",
            f"codigo_de_barras={valor}",
        ]
        self.assertEqual(len(negativos), 8)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_rodada_1420_variantes_restantes(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (rodada 14:20, redespacho), so
        # com sintetico: rotacao cor/ordinal/ambiente/estado
        # restante, plural abreviado, Digest com separador
        # aroba/aspa, chave composta com separador &/virgula,
        # cerca de ponto/dois-pontos/barra vertical/aroba e
        # referencia com indice opcional apos a chave.
        valor = "synthetic" + "12345"
        auth = "Author" + "ization"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "yellow", "purple", "orange", "pink", "gray",
                "grey", "fifth", "tenth", "preview", "trial",
                "demo", "internal", "external", "standby",
                "mirror", "replica", "vault", "hot", "cold",
                "warm", "dead",
            )
        ]
        positivos += [
            f"{plural}={valor}"
            for plural in ("pwds", "creds", "auths", "bearers")
        ]
        positivos += [
            f"{auth}: Digest username=exemplo{sep}response={valor}"
            for sep in ("@", chr(34))
        ]
        positivos += [f"api{sep}key={valor}" for sep in ("&", ",")]
        privados = "PRIVATE"
        positivos += [
            cerca + "BEGIN " + privados + " KEY" + cerca
            for cerca in ("...", ":::", "|||", "@@@")
        ]
        positivos += [f"config?.api_key?.[0] ?? '{valor}'"]
        self.assertEqual(len(positivos), 34)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_key_yellow={valor}",
            f"primary_key_fifth={valor}",
            f"host&key={valor}",
            f"host,key={valor}",
            "...BEGIN PUBLIC KEY...",
            ":::BEGIN PUBLIC KEY:::",
            "|||BEGIN PUBLIC KEY|||",
            "@@@BEGIN PUBLIC KEY@@@",
            f"config?.public_key?.[0] ?? '{valor}'",
            "token_counts=12345678",
            f"codigo_de_barras={valor}",
        ]
        self.assertEqual(len(negativos), 11)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_drenagem_pos805_variantes_restantes(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (drenagem pos-805), so com
        # sintetico: rotacao cor/ordinal/direcao composta/
        # estado/escopo restante e cerca de circunflexo/
        # cifrao/porcento/exclamacao/interrogacao no
        # cabecalho privado.
        valor = "synthetic" + "12345"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "brown", "cyan", "magenta", "teal", "olive",
                "maroon", "navy", "lime", "aqua", "silver",
                "gold", "beige", "violet", "indigo",
                "turquoise", "sixth", "seventh", "eighth",
                "ninth", "eleventh", "twelfth", "northeast",
                "southeast", "southwest", "northwest",
                "active", "inactive", "retired", "deprecated",
                "archived", "expired", "failover", "recovery",
                "spare", "extra", "fresh", "stale", "central",
                "global", "regional", "remote", "online",
                "offline", "marrom", "cinza", "roxo", "laranja",
                "rosa", "preto", "branco", "vermelho", "sexta",
                "setima", "oitava", "nona", "decima", "ativo",
                "inativo", "arquivado", "expirado",
                "contingencia", "recuperacao",
            )
        ]
        privados = "PRIVATE"
        positivos += [
            cerca + "BEGIN " + privados + " KEY" + cerca
            for cerca in ("^^^", "$$$", "%%%", "!!!", "???")
        ]
        self.assertEqual(len(positivos), 67)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_key_brown={valor}",
            f"primary_key_sixth={valor}",
            f"public_key_central={valor}",
            "^^^BEGIN PUBLIC KEY^^^",
            "$$$BEGIN PUBLIC KEY$$$",
            "%%%BEGIN PUBLIC KEY%%%",
            "!!!BEGIN PUBLIC KEY!!!",
            "???BEGIN PUBLIC KEY???",
            "token_counts=12345678",
            f"codigo_de_barras={valor}",
            f"hash={valor}",
            f"cert={valor}",
        ]
        self.assertEqual(len(negativos), 12)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_drenagem_1605_variantes_restantes(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (drenagem 16:05), so com
        # sintetico: ordinal/estado/direcao em portugues
        # restantes, cerca de pontuacao restante no cabecalho
        # privado e plural autorizacoes.
        valor = "synthetic" + "12345"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "thirteenth", "fourteenth", "fifteenth",
                "sixteenth", "seventeenth", "eighteenth",
                "nineteenth", "twentieth", "primeira", "segunda",
                "terceira", "quarta", "quinta", "decima_primeira",
                "pending", "revoked", "latest", "shared", "norte",
                "sul", "leste", "oeste", "nordeste", "noroeste",
                "sudeste", "sudoeste",
            )
        ]
        privados = "PRIVATE"
        positivos += [
            cerca + "BEGIN " + privados + " KEY" + cerca
            for cerca in (
                ";;;", ",,,", "\\\\\\", "'''", '"""', "(((", ")))",
                "[[[", "]]]", "{{{", "}}}", "<<<", ">>>",
            )
        ]
        positivos += [
            f"autorizacoes={valor}",
            f"autorizacoes_de_acesso={valor}",
        ]
        self.assertEqual(len(positivos), 41)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_key_primeira={valor}",
            f"primary_key_thirteenth={valor}",
            f"public_key_norte={valor}",
            f"verification_key_pending={valor}",
            ";;;BEGIN PUBLIC KEY;;;",
            "(((BEGIN PUBLIC KEY)))",
            "token_counts=12345678",
            "autorizacoes_total=12345678",
            f"codigo_de_barras={valor}",
            f"hash={valor}",
        ]
        self.assertEqual(len(negativos), 10)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )

    def test_revisor_798_drenagem_1635_variantes_restantes(self):
        # Variantes do mesmo mecanismo sondadas pelo revisor
        # independente do PR #798 (drenagem 16:35), so com
        # sintetico: rotacao ordinal/cor/estado/escopo restante,
        # sufixo palavra+numero, plural autenticacoes e cerca
        # de e-comercial no cabecalho privado.
        valor = "synthetic" + "12345"
        positivos = [
            f"api_key_{sufixo}={valor}"
            for sufixo in (
                "twentyfirst", "twenty_first", "twentysecond",
                "vigesima", "amarela", "vermelha", "preta",
                "branca", "roxa", "dourada", "prateada",
                "expirada", "suspensa", "temporaria",
                "permanente", "secundaria", "alternativa",
                "interna", "externa", "nacional", "central2",
                "alpha2", "beta2", "gamma", "delta", "omega",
                "one", "two", "three", "uno", "dos", "primaria",
                "master2", "root2", "admin2", "system",
                "service", "app", "web", "mobile", "desktop",
                "prod2", "staging2", "dev2", "test2", "uat",
                "real", "official",
            )
        ]
        positivos += [
            f"autenticacoes={valor}",
            "&&&BEGIN " + "PRIVATE" + " KEY&&&",
        ]
        self.assertEqual(len(positivos), 50)
        for texto in positivos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertEqual(
                    sum(contagens[p] for p in auditor.PADROES_ACHADO), 1
                )
        negativos = [
            f"public_key_amarela={valor}",
            f"primary_key_twentyfirst={valor}",
            f"verification_key_system={valor}",
            "&&&BEGIN PUBLIC KEY&&&",
            "api_key_count=12345678",
            "autenticacoes_total=12345678",
            f"codigo_de_barras={valor}",
            f"hash={valor}",
        ]
        self.assertEqual(len(negativos), 8)
        for texto in negativos:
            with self.subTest(texto=texto[:48]):
                contagens = auditor.contar_padroes(texto)
                self.assertFalse(
                    any(contagens[p] for p in auditor.PADROES_ACHADO),
                    texto[:48],
                )
