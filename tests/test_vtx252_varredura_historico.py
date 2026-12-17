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

import re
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


if __name__ == "__main__":
    unittest.main()
