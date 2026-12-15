import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/seguranca/cofre-de-segredos.md"


class TestSegredos(unittest.TestCase):
    def test_documentos_existentes(self):
        for caminho in [
            "knowledge/seguranca/cofre-de-segredos.md",
            "knowledge/seguranca/rotacao-de-segredos.md",
            "knowledge/seguranca/lgpd-por-projeto.md",
            "knowledge/operacao/contas-de-servico.md",
            "knowledge/seguranca/auditoria-de-acessos.md",
        ]:
            self.assertTrue((RAIZ / caminho).is_file(), caminho)

    def test_decisao_aprovada_preservada(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        for termo in (
            "`.env` local",
            "GitHub Actions Secrets",
            "GitHub Environments",
            "Bitwarden",
            "1Password",
            "descartado por custo",
        ):
            self.assertIn(termo.casefold(), texto.casefold())

    def test_separacao_agente_executor_e_limite_de_isolamento(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        for termo in (
            "Agente produtor",
            "Executor confiável",
            "Não recebe o valor",
            "shell irrestrito",
            "fronteira de segurança",
            "operação allowlisted",
        ):
            self.assertIn(termo, texto)

    def test_fluxo_ci_minimo_e_sem_exposicao(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        for termo in (
            "permissions:",
            "contents: read",
            "environment: desenvolvimento",
            "secrets.API_TOKEN",
            "pull_request_target",
            "set -x",
            "printenv",
        ):
            self.assertIn(termo, texto)

    def test_arquivos_locais_ignorados_pelo_git_e_contexto(self):
        gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
        cursorignore = (RAIZ / ".cursorignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".env", gitignore)
        self.assertIn(".env.*", gitignore)
        self.assertIn("!.env.example", gitignore)
        self.assertIn(".env", cursorignore)
        self.assertIn(".env.*", cursorignore)
        self.assertIn("!.env.example", cursorignore)

    def test_documento_nao_contem_padrao_de_credencial_real(self):
        texto = DOCUMENTO.read_text(encoding="utf-8")
        padroes = (
            r"gh[pousr]_[A-Za-z0-9]{20,}",
            r"AKIA[0-9A-Z]{16}",
            r"sk_live_[A-Za-z0-9]{12,}",
            r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        )
        for padrao in padroes:
            self.assertIsNone(re.search(padrao, texto), padrao)


if __name__ == "__main__":
    unittest.main()
