"""VTX-164: inventário Tekto com tabela ferramenta x pronta/parcial/ausente.

O contrato protege o aceite do mestre (maturidade, interface, licença e o
que falta para a v1) e a honestidade do insumo: fonte datada, licença não
presumida e nenhuma linha sem pendência nomeada.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = (
    RAIZ
    / "projects"
    / "plataforma-projetos"
    / "conhecimento"
    / "tekto-ferramentas.md"
)
LACUNAS = RAIZ / "projects" / "plataforma-projetos" / "docs" / "lacunas-vtx.md"

FERRAMENTAS = (
    "tek-calc",
    "tek-docs",
    "tek-catalog",
    "tek-model",
    "tek-studio",
)
AUSENTES = (
    "Elementos paramétricos",
    "Diff de IFC",
    "Quantitativos, preços e 4D",
)


def linhas_da_tabela(texto: str) -> dict[str, list[str]]:
    """Linhas da tabela do inventário, indexadas pela primeira coluna."""
    linhas: dict[str, list[str]] = {}
    for linha in texto.splitlines():
        if not linha.startswith("| ") or linha.startswith("|---"):
            continue
        colunas = [c.strip() for c in linha.strip().strip("|").split("|")]
        if len(colunas) == 6 and colunas[0] != "Ferramenta":
            linhas[colunas[0]] = colunas
    return linhas


@unittest.skipUnless(
    DOC.is_file(),
    "inventário migrado em 2026-12-19 (VTX-187) para o repositório "
    "privado SamAlencar/plataforma-projetos; conteúdo conferido lá e "
    "no manifesto",
)
class TestInventarioTekto(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.linhas = linhas_da_tabela(cls.texto)

    def test_tabela_cobre_ferramentas_e_lacunas_do_insumo(self) -> None:
        for nome in FERRAMENTAS:
            self.assertIn(nome, self.linhas)
        for nome in AUSENTES:
            self.assertTrue(
                any(nome in chave for chave in self.linhas), nome
            )
        self.assertEqual(len(self.linhas), 8)

    def test_cada_linha_tem_maturidade_interface_licenca_e_pendencia(
        self,
    ) -> None:
        for nome, colunas in self.linhas.items():
            maturidade, interface, licenca, classe, falta = colunas[1:]
            self.assertTrue(maturidade, nome)
            self.assertTrue(interface, nome)
            self.assertTrue(licenca, nome)
            self.assertIn(classe, ("**pronta**", "**parcial**", "**ausente**"))
            self.assertGreater(len(falta), 40, nome)

    def test_classificacao_e_resumo_batem(self) -> None:
        classes = [colunas[4] for colunas in self.linhas.values()]
        self.assertEqual(classes.count("**pronta**"), 1)
        self.assertEqual(classes.count("**parcial**"), 4)
        self.assertEqual(classes.count("**ausente**"), 3)
        self.assertEqual(self.linhas["tek-calc"][4], "**pronta**")
        for trecho in ("**1 pronta**", "**4 parciais**", "**3 ausentes**"):
            self.assertIn(trecho, self.texto)

    def test_licenca_nao_e_presumida(self) -> None:
        for nome in FERRAMENTAS:
            self.assertIn("não informada no insumo", self.linhas[nome][3])
        # Nenhuma licença concreta é atribuída a repositório tek.
        self.assertNotRegex(
            self.texto, r"tek-\w+[^|\n]*\b(MIT|Apache|GPL|MPL|BSD)\b"
        )
        self.assertIn("confirmar antes de embutir", self.texto)

    def test_fonte_datada_e_sem_estado_atual_afirmado(self) -> None:
        self.assertIn("31/10/2026", self.texto)
        self.assertIn("reverificou os repositórios tek", self.texto)
        insumo = LACUNAS.read_text(encoding="utf-8")
        self.assertIn("insumo da VTX-164", insumo)
        for nome in FERRAMENTAS:
            self.assertIn(nome, insumo)

    def test_decisoes_e_itens_tek_registrados_sem_chute(self) -> None:
        for trecho in (
            "consome",
            "não\ncopia",
            "TC-127",
            "TD-086",
            "TS-076",
            "VTX-143",
            "VTX-145",
            "VTX-146",
            "VTX-151",
            "VTX-159",
        ):
            self.assertIn(trecho, self.texto)
        self.assertIn("não chuta", self.texto)

    def test_links_internos_existem(self) -> None:
        for alvo in re.findall(r"\]\(([^)]+)\)", self.texto):
            if alvo.startswith(("http://", "https://", "#")):
                continue
            caminho = (DOC.parent / alvo.split("#")[0]).resolve()
            self.assertTrue(caminho.is_file(), alvo)


if __name__ == "__main__":
    unittest.main()
