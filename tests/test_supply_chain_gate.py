"""Contrato mínimo do gate VTX-273: scanner fixado e SBOM retido como artefato."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class TestSupplyChainGate(unittest.TestCase):
    def test_workflow_scanner_e_sbom(self):
        workflow = (RAIZ / ".github/workflows/supply-chain.yml").read_text(encoding="utf-8")
        self.assertIn("ghcr.io/google/osv-scanner-action@sha256:3fa25659351c9a5527b30d73b6f3c2ee0bcac106d6220948211d87379d08f243", workflow)
        self.assertNotIn("osv-scanner-action:v", workflow)
        self.assertIn("validar_licencas_supply_chain.py", workflow)
        self.assertIn("supply-chain-resumo.md", workflow)
        self.assertIn("--format=cyclonedx-1-6", workflow)
        self.assertIn("--all-packages", workflow)
        self.assertIn("bom.cdx.json", workflow)
        self.assertIn("actions/upload-artifact@615b319bd27bb32c3d64dca6b6ed6974d5fbe653", workflow)

    def test_workflow_tem_permissoes_minimas_e_falha_fechada(self):
        workflow = (RAIZ / ".github/workflows/supply-chain.yml").read_text(encoding="utf-8")
        self.assertRegex(workflow, r"(?m)^permissions:\s*$")
        self.assertIn("contents: read", workflow)
        self.assertIn('test "$SCANNER_OUTCOME" = success', workflow)
        self.assertIn("continue-on-error: true", workflow)
        self.assertIn("if: always()", workflow)

    def test_referencias_de_acao_estao_fixadas_por_sha_completo(self):
        workflow = (RAIZ / ".github/workflows/supply-chain.yml").read_text(encoding="utf-8")
        refs = re.findall(r"(?m)^\s*-?\s*uses: ([^\s]+)@([^\s]+)", workflow)
        self.assertGreaterEqual(len(refs), 2)
        for action, ref in refs:
            self.assertRegex(ref, r"^[0-9a-f]{40}$", action)


if __name__ == "__main__":
    unittest.main()
