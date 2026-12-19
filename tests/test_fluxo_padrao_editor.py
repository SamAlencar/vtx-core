"""VTX-309: fluxo padrão no editor — roteador, aviso, sessão, encerramento e paridade.

Pedido curto do Samuel classifica a intenção na entrada do core e dos
projetos; aprovação é por aviso com pedido estruturado; encerramento
registra sozinho. A prova real (VTX-279/VTX-062) segue pendente de Samuel.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

INTENCOES = (
    "aprovar desenho",
    "executar tarefa",
    "revisar PR",
    "começar projeto",
    "corrigir algo",
    "fila de aprovações",
)

SUPERFICIES_CORE = (
    "AGENTS.md",
    ".github/copilot-instructions.md",
    ".cursor/rules/fluxo-padrao-editor.mdc",
)

SUPERFICIES_TEMPLATE = (
    "templates/projeto/AGENTS.md",
    "templates/projeto/.github/copilot-instructions.md",
    "templates/projeto/.cursor/rules/fluxo-padrao-editor.mdc",
)


def ler(rel: str) -> str:
    return " ".join((RAIZ / rel).read_text(encoding="utf-8").split())


class TestFluxoPadraoEditor(unittest.TestCase):
    def test_documento_cobre_protocolos(self):
        doc = ler("knowledge/processos/fluxo-padrao-editor.md")
        for trecho in (
            "Roteador de intenção",
            "Aviso de aprovação",
            "avisado da necessidade de aprovação",
            "Protocolo de sessão com Samuel",
            "Protocolo de encerramento",
            "A2-2026-012",
            "Silêncio nunca aprova",
            "fila inteira",
            "frequência de acesso",
            "declaração de reuso",
            "VTX-279",
            "parcial nomeada",
        ):
            self.assertIn(trecho, doc)
        for intencao in INTENCOES:
            self.assertIn(intencao, doc)

    def test_paridade_superficies_core(self):
        for rel in SUPERFICIES_CORE:
            texto = ler(rel)
            for intencao in INTENCOES:
                self.assertIn(intencao, texto, f"{rel}: {intencao}")
            self.assertIn("fluxo-padrao-editor.md", texto, rel)
            self.assertIn("avisado", texto, rel)
            self.assertIn("frequência de acesso", texto, rel)

    def test_template_nasce_com_entrada(self):
        for rel in SUPERFICIES_TEMPLATE:
            texto = ler(rel)
            for intencao in INTENCOES:
                self.assertIn(intencao, texto, f"{rel}: {intencao}")
            self.assertIn("avisado", texto, rel)
            self.assertIn("frequência de acesso", texto, rel)

    def test_regra_cursor_gerida_e_sincronizavel(self):
        # A regra do template entra na lista GERIDOS: projeto gerado recebe
        # a entrada e a sincronização a mantém; divergência falha no CI.
        from sincronizar_regras import GERIDOS

        self.assertIn(
            (
                "templates/projeto/.cursor/rules/fluxo-padrao-editor.mdc",
                ".cursor/rules/fluxo-padrao-editor.mdc",
            ),
            GERIDOS,
        )
        inventario = json.loads(ler("templates/INVENTARIO.json"))
        geridos = inventario["templates"]["python"]["arquivos_geridos"]
        self.assertIn(".cursor/rules/fluxo-padrao-editor.mdc", geridos)

    def test_index_aponta_documento(self):
        self.assertIn(
            "processos/fluxo-padrao-editor.md", ler("knowledge/INDEX.md")
        )


if __name__ == "__main__":
    unittest.main()
