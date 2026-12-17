"""VTX-252: contrato do relatório sanitizado da varredura pós-merge.

Protege o registro do disparo do workflow somente-leitura: run e
HEAD da ``main`` exatos, os quatro repositórios com HEAD varrida,
commits e contagem de achados, nenhum valor de segredo no relatório
e a parcial nomeada preservada (escopo de clientes e rotação A2
seguem de Samuel, tarefa não concluída).
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RELATORIO = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-252-relatorio-varredura-2026-12-17.md"
)
PLANO = RAIZ / "docs" / "planos" / "2026-12-13-vtx-252.md"

RESULTADOS = {
    "SamAlencar/vtx-acompanhamento": (
        "0a030542e8f0ea916e424a2177122f05f1557f36",
        "84",
        "154069234209",
    ),
    "SamAlencar/plataforma-projetos": (
        "7fa44ca01fe17df1eaf1e99fe728322e4cfbbf85",
        "61",
        "154069233905",
    ),
    "SamAlencar/4medco-med-hub": (
        "05f0ab925ff07344fd8612b91441c7783616b90c",
        "18",
        "154069234364",
    ),
    "SamAlencar/painel-central": (
        "93a2f927ca6749dd45c326b57025b0b4620b756d",
        "110",
        "154069234200",
    ),
}


class TestRelatorioVarreduraVtx252(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.relatorio = RELATORIO.read_text(encoding="utf-8")
        cls.plano = PLANO.read_text(encoding="utf-8")

    def test_execucao_identificada(self) -> None:
        for termo in (
            "49983272630",
            "b2ebf6901b901967290c79a60f40c0fc6a337f0c",
            "workflow_dispatch",
            "Gitleaks 8.30.1",
            "fetch-depth: 0",
            "success",
        ):
            self.assertIn(termo, self.relatorio)

    def test_resultado_por_repositorio(self) -> None:
        for repo, (head, commits, job) in RESULTADOS.items():
            linha = next(
                linha
                for linha in self.relatorio.splitlines()
                if repo in linha and head in linha
            )
            self.assertIn(f"| {commits} | 0 |", linha)
            self.assertIn(job, linha)

    def test_sem_valor_de_segredo(self) -> None:
        # Só repositório/HEAD/commits/contagem: nenhum padrão de
        # credencial conhecida pode aparecer no relatório.
        for padrao in (
            r"ghp_[A-Za-z0-9]{20,}",
            r"github_pat_[A-Za-z0-9_]{20,}",
            r"AKIA[0-9A-Z]{16}",
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
            r"(?i)(api[_-]?key|password|senha)\s*[:=]\s*\S+",
        ):
            self.assertIsNone(re.search(padrao, self.relatorio))

    def test_parcial_nomeada_preservada(self) -> None:
        for termo in (
            "parcial nomeada",
            "não concluída",
            "repositórios de clientes",
            "rotação",
            "A2",
            "Declaração de reuso",
        ):
            self.assertIn(termo, self.relatorio)
        self.assertNotIn("VTX-252 concluída", self.relatorio)

    def test_plano_registra_disparo_e_pendencia(self) -> None:
        self.assertIn("49983272630", self.plano)
        self.assertIn(
            "- [ ] Definir e executar a cobertura dos "
            "repositórios de clientes",
            self.plano,
        )


if __name__ == "__main__":
    unittest.main()
