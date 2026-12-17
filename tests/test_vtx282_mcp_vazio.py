"""VTX-282: MCP vazio aprovado (A2-2026-002) com validador fail-closed.

Aceite original: um servidor somente-leitura adotado pelo catálogo, com
pin, riscos e remoção registrados; credencial nova é A2. A decisão
registrada de Samuel em 2026-12-14 (A2-2026-002) foi "MCP permanece
vazio", então nenhum servidor é adotado aqui: o pacote trava o estado
vazio em todas as superfícies versionadas e registra o portão de adoção.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
VALIDADOR = RAIZ / "scripts" / "validar_mcp.py"


def _carregar_validador():
    spec = importlib.util.spec_from_file_location("validar_mcp", VALIDADOR)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


validar_mcp = _carregar_validador()


def _montar_raiz(base: Path, mcp: dict, ambiente: dict) -> Path:
    for relativo in validar_mcp.ARQUIVOS_MCP:
        caminho = base / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps(mcp), encoding="utf-8")
    for relativo in validar_mcp.AMBIENTES_NUVEM:
        caminho = base / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps(ambiente), encoding="utf-8")
    return base


class TestMcpVazioAprovado(unittest.TestCase):
    def test_superficies_versionadas_estao_vazias(self):
        self.assertEqual(validar_mcp.validar(RAIZ), [])
        for relativo in validar_mcp.ARQUIVOS_MCP:
            dados = json.loads((RAIZ / relativo).read_text(encoding="utf-8"))
            self.assertEqual(dados, {"servers": {}}, relativo)
        for relativo in validar_mcp.AMBIENTES_NUVEM:
            dados = json.loads((RAIZ / relativo).read_text(encoding="utf-8"))
            self.assertIs(dados.get("disableAllMcpServers"), True, relativo)

    def test_servidor_adotado_sem_a2_falha_fechado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(
                Path(tmp),
                {"servers": {"exemplo": {"command": "npx", "args": ["pacote@1.0.0"]}}},
                {"disableAllMcpServers": True},
            )
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 2)
            self.assertTrue(all("A2" in p for p in problemas))

    def test_chave_extra_e_ambiente_liberado_falham_fechado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(
                Path(tmp),
                {"servers": {}, "inputs": []},
                {"disableAllMcpServers": False},
            )
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 4)

    def test_ausencia_e_json_ilegivel_falham_fechado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(Path(tmp), {"servers": {}}, {"disableAllMcpServers": True})
            (raiz / ".vscode/mcp.json").write_text("{", encoding="utf-8")
            (raiz / "templates/projeto/.vscode/mcp.json").unlink()
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 2)

    def test_json_null_falha_fechado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(Path(tmp), {"servers": {}}, {"disableAllMcpServers": True})
            for relativo in validar_mcp.ARQUIVOS_MCP + validar_mcp.AMBIENTES_NUVEM:
                (raiz / relativo).write_text("null", encoding="utf-8")
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 4)

    def test_registro_de_adocao_riscos_e_remocao(self):
        mapa = (RAIZ / "knowledge/templates/vscode/README.md").read_text(encoding="utf-8")
        for trecho in (
            "MCP vazio na VTX-282",
            "A2-2026-002",
            "scripts/validar_mcp.py",
            "pin exato",
            "somente-leitura",
            "Como remover",
        ):
            self.assertIn(trecho, mapa)


if __name__ == "__main__":
    unittest.main()
