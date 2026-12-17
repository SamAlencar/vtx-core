"""VTX-302: inventário de exposição pública com cobertura nomeada.

O contrato protege o aceite do mestre (superfícies com fonte verificável,
classificação justificada, risco e encaminhamento por achado) e a
honestidade da parcial: amostragem nomeada de logs/artefatos, secret
scanning por repositório e nenhuma alegação de ausência absoluta nem de
conclusão enquanto a pendência A2 existir.
"""

from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RELATORIO = RAIZ / "docs" / "auditorias" / "exposicao-publica-classificacao.md"
EVIDENCIA = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-302-cobertura-logs-artefatos-2026-12-16.md"
)
EVIDENCIA_PRIMEIRO_RUN = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-302-primeiro-run-cobertura-2026-12-17.md"
)

REPOSITORIOS = (
    "SamAlencar/vtx-core",
    "SamAlencar/painel-central",
    "SamAlencar/vtx-acompanhamento",
    "SamAlencar/plataforma-projetos",
)


class TestExposicaoPublicaVtx302(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.relatorio = RELATORIO.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.primeiro_run = EVIDENCIA_PRIMEIRO_RUN.read_text(encoding="utf-8")

    def test_quatro_repositorios_inventariados(self) -> None:
        for repo in REPOSITORIOS:
            self.assertIn(repo, self.evidencia)
        self.assertIn("plataforma-projetos", self.relatorio)

    def test_secret_scanning_por_repositorio(self) -> None:
        for termo in (
            "Secret scanning",
            "Push protection",
            "desabilitado",
            "0 alertas abertos",
            "A2 de Samuel",
        ):
            self.assertIn(termo, self.evidencia)

    def test_amostragem_nomeada_sem_ausencia_absoluta(self) -> None:
        self.assertIn("2 de 546 artefatos", self.evidencia)
        self.assertIn("4 logs de 3.941 runs", self.evidencia)
        self.assertIn("ausência absoluta não é afirmada", self.evidencia)
        self.assertNotIn("ausência absoluta confirmada", self.evidencia)

    def test_achados_com_risco_e_encaminhamento(self) -> None:
        for achado in ("B-07", "B-08", "B-09"):
            self.assertIn(achado, self.evidencia)
            self.assertIn(achado, self.relatorio)
        self.assertIn("agente-qualidade-seguranca", self.evidencia)

    def test_parcial_nomeada_sem_conclusao(self) -> None:
        self.assertIn("parcial nomeada", self.evidencia)
        self.assertIn("parcial nomeada", self.relatorio)
        self.assertIn(
            "vtx-302-cobertura-logs-artefatos-2026-12-16.md", self.relatorio
        )


    def test_primeiro_run_comprovado_sem_alerta_visivel(self) -> None:
        for termo in (
            "49964271472",
            "zero runs",
            "achados do auditor",
            "403",
            "abertos: null",
            "token de leitura",
            "ausência absoluta não é afirmada",
        ):
            self.assertIn(termo, self.primeiro_run)
        self.assertIn(
            "vtx-302-primeiro-run-cobertura-2026-12-17.md", self.relatorio
        )

    def test_pendencias_a2_nomeadas_com_dono(self) -> None:
        for termo in (
            "B-09",
            "oito branches",
            "acestep-runpod",
            "percept-drive",
            "pub-policy",
            "tek-token",
            "dono: Samuel, A2",
            "parcial nomeada",
        ):
            self.assertIn(termo, self.primeiro_run)
        self.assertNotIn("VTX-302 concluída", self.primeiro_run)


if __name__ == "__main__":
    unittest.main()
