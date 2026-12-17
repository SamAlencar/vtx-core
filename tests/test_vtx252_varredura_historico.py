"""VTX-252: contrato do workflow de varredura do histórico completo.

Protege o escopo executável entregue pela rota CI: exatamente os quatro
repositórios que faltam, checkout com histórico completo, Gitleaks
fixado na mesma versão já varrida no ``vtx-core``, redaction ligada,
saída sanitizada (só repositório/regra/commit/contagem), permissões
mínimas somente-leitura, disparo apenas manual e nenhuma escrita.
Também protege a honestidade da parcial: a evidência não reivindica
resultado de varredura antes do disparo pós-merge.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
WORKFLOW = RAIZ / ".github" / "workflows" / "vtx-252-varredura-historico.yml"
EVIDENCIA = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-252-varredura-historico-ci-2026-12-17.md"
)

REPOSITORIOS = {
    "SamAlencar/vtx-acompanhamento",
    "SamAlencar/plataforma-projetos",
    "SamAlencar/4medco-med-hub",
    "SamAlencar/painel-central",
}

SHA256_GITLEAKS = (
    "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
)


class TestVarreduraHistoricoVtx252(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = WORKFLOW.read_text(encoding="utf-8")
        cls.workflow = yaml.safe_load(cls.texto)
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.job = cls.workflow["jobs"]["varrer"]

    def test_escopo_exato_dos_quatro_repositorios(self) -> None:
        include = self.job["strategy"]["matrix"]["include"]
        self.assertEqual(
            {item["repositorio"] for item in include}, REPOSITORIOS
        )
        self.assertIs(self.job["strategy"]["fail-fast"], False)

    def test_disparo_somente_manual_e_permissoes_minimas(self) -> None:
        # PyYAML lê a chave ``on`` como True (YAML 1.1).
        gatilhos = self.workflow.get("on", self.workflow.get(True))
        self.assertEqual(set(gatilhos), {"workflow_dispatch"})
        self.assertEqual(self.workflow["permissions"], {"contents": "read"})
        self.assertEqual(self.job["permissions"], {"contents": "read"})
        self.assertNotIn(": write", self.texto)
        self.assertNotIn("secrets.", self.texto)
        self.assertNotIn("upload-artifact", self.texto)

    def test_checkout_historico_completo_sem_credencial(self) -> None:
        checkout = self.job["steps"][0]
        self.assertRegex(
            checkout["uses"], r"^actions/checkout@[0-9a-f]{40}$"
        )
        self.assertIn("# v7.0.1", self.texto)
        self.assertEqual(checkout["with"]["fetch-depth"], 0)
        self.assertIs(checkout["with"]["persist-credentials"], False)
        self.assertEqual(
            checkout["with"]["repository"], "${{ matrix.repositorio }}"
        )

    def test_gitleaks_fixado_verificado_e_com_redaction(self) -> None:
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', self.texto)
        self.assertIn(f'GITLEAKS_SHA256: "{SHA256_GITLEAKS}"', self.texto)
        self.assertIn("sha256sum --check --strict", self.texto)
        self.assertIn("gitleaks\" detect --no-banner --redact", self.texto)
        # Checksum conferido antes de extrair e de executar o scanner.
        self.assertLess(
            self.texto.index("sha256sum --check --strict"),
            self.texto.index("tar -xzf"),
        )
        self.assertLess(
            self.texto.index("tar -xzf"),
            self.texto.index('gitleaks" detect'),
        )

    def test_saida_sanitizada_sem_valor_de_segredo(self) -> None:
        # O resumo imprime só regra/commit/contagem; os campos sensíveis
        # do relatório bruto nunca são lidos para impressão nem sobem
        # como artefato, e o relatório/log brutos são apagados no job.
        for campo in ('a.get("Secret")', 'a.get("Match")', 'a.get("File")'):
            self.assertNotIn(campo, self.texto)
        self.assertIn('a.get("RuleID"', self.texto)
        self.assertIn('a.get("Commit"', self.texto)
        self.assertIn('rm -f "$relatorio" "$log_bruto"', self.texto)
        self.assertIn("rotacao e decisao A2", self.texto)

    def test_parcial_nomeada_sem_resultado_reivindicado(self) -> None:
        for termo in (
            "parcial nomeada",
            "não concluída",
            "pós-merge",
            "repositórios de clientes",
            "rotação",
            "A2",
            "nenhuma varredura",
        ):
            self.assertIn(termo, self.evidencia)
        for repo in REPOSITORIOS:
            self.assertIn(repo, self.evidencia)
        self.assertNotIn("VTX-252 concluída", self.evidencia)
        self.assertIsNone(
            re.search(r"achados: 0 nos quatro", self.evidencia)
        )


class TestSanitizadorFailClosedVtx252(unittest.TestCase):
    """Executa o sanitizador embutido no workflow, só com sintético."""

    @classmethod
    def setUpClass(cls) -> None:
        texto = WORKFLOW.read_text(encoding="utf-8")
        bloco = re.search(
            r"python3 - <<'PY'\n(.*?)\n          PY", texto, re.DOTALL
        )
        assert bloco is not None
        cls.codigo = "\n".join(
            linha[10:] if linha.startswith(" " * 10) else linha
            for linha in bloco.group(1).splitlines()
        )

    def _rodar(self, relatorio, codigo, com_alvo=True, repo=None):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            if com_alvo:
                alvo = raiz / "alvo"
                alvo.mkdir()
                for args in (
                    ["init", "-q"],
                    ["config", "user.email", "sintetico@example.invalid"],
                    ["config", "user.name", "Sintetico"],
                    ["commit", "-q", "--allow-empty", "-m", "sintetico"],
                ):
                    subprocess.run(
                        ["git", "-C", str(alvo), *args],
                        check=True,
                        capture_output=True,
                    )
            caminho = raiz / "relatorio.json"
            if relatorio is not None:
                caminho.write_text(relatorio, encoding="utf-8")
            env = {
                **os.environ,
                "REPOSITORIO_ALVO": repo or "SamAlencar/painel-central",
                "RELATORIO": str(caminho),
                "CODIGO_GITLEAKS": str(codigo),
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            return subprocess.run(
                ["python3", "-c", self.codigo],
                cwd=raiz,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_limpo_valido_e_achado_valido(self) -> None:
        limpo = self._rodar("[]", 0)
        self.assertEqual(limpo.returncode, 0, limpo.stdout)
        self.assertIn("achados: 0", limpo.stdout)
        self.assertIn("nenhum vazamento encontrado", limpo.stdout)
        achado = json.dumps(
            [{"RuleID": "regra-sintetica", "Commit": "a" * 40}]
        )
        sujo = self._rodar(achado, 1)
        self.assertEqual(sujo.returncode, 1, sujo.stdout)
        self.assertIn("regra=regra-sintetica", sujo.stdout)
        self.assertIn("rotacao e decisao A2", sujo.stdout)

    def test_relatorio_invalido_nunca_vira_limpo(self) -> None:
        casos = [
            (None, 0),
            ("", 0),
            ("{quebrado", 0),
            ('{"x": 1}', 0),
            ('["x"]', 0),
            (
                '[{"RuleID": "r", "RuleID": "r", "Commit": "'
                + "a" * 40
                + '"}]',
                1,
            ),
            ("[NaN]", 0),
            ("[]", 1),
            (
                json.dumps(
                    [{"RuleID": "regra-sintetica", "Commit": "a" * 40}]
                ),
                0,
            ),
            ("[]", 2),
        ]
        for relatorio, codigo in casos:
            with self.subTest(relatorio=relatorio, codigo=codigo):
                resultado = self._rodar(relatorio, codigo)
                self.assertEqual(resultado.returncode, 2, resultado.stdout)
                self.assertNotIn(
                    "nenhum vazamento encontrado", resultado.stdout
                )

    def test_regra_e_commit_fora_do_formato_nao_injetam(self) -> None:
        for achado in (
            {
                "RuleID": "x\nresultado: nenhum vazamento",
                "Commit": "a" * 40,
            },
            {"RuleID": "regra-sintetica", "Commit": "nao-e-sha `x`"},
            {"RuleID": "regra sintetica", "Commit": "a" * 40},
            {"Commit": "a" * 40},
        ):
            resultado = self._rodar(json.dumps([achado]), 1)
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("nao-e-sha", resultado.stdout)

    def test_sem_historico_comprovado_e_fora_de_escopo(self) -> None:
        sem_alvo = self._rodar("[]", 0, com_alvo=False)
        self.assertEqual(sem_alvo.returncode, 2, sem_alvo.stdout)
        self.assertNotIn("nenhum vazamento", sem_alvo.stdout)
        fora = self._rodar("[]", 0, repo="SamAlencar/outro")
        self.assertEqual(fora.returncode, 2, fora.stdout)
        self.assertNotIn("SamAlencar/outro", fora.stdout)


if __name__ == "__main__":
    unittest.main()
