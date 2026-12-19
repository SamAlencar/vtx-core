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
import os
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

    def test_superficie_nova_fora_da_lista_falha_fechado(self):
        # Sondagem watchdog 23:50 de 2026-12-18, só com sintético: o
        # validador só lia as superfícies conhecidas, então um
        # .cursor/mcp.json (Cursor) ou .mcp.json na raiz com servidor
        # passava verde sem A2; ambiente de nuvem novo sem
        # disableAllMcpServers também. Superfície nova reprova mesmo
        # vazia (não registrada); ambiente novo desligado é legítimo.
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(Path(tmp), {"servers": {}}, {"disableAllMcpServers": True})
            for relativo, conteudo in (
                (".cursor/mcp.json", '{"mcpServers": {"x": {"command": "npx"}}}'),
                (".mcp.json", '{"mcpServers": {"x": {"command": "npx"}}}'),
                ("templates/projeto/.cursor/mcp.json", '{"mcpServers": {}}'),
                ("templates/novo/.vscode/MCP.JSON", '{"servers": {}}'),
                ("claude_desktop_config.json", '{"mcpServers": {}}'),
            ):
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                problemas = validar_mcp.validar(raiz)
                self.assertEqual(len(problemas), 1, relativo)
                self.assertIn("não registrada", problemas[0], relativo)
                caminho.unlink()
            ambiente = raiz / "templates/novo/.cursor/environment.json"
            ambiente.parent.mkdir(parents=True, exist_ok=True)
            ambiente.write_text('{"name": "novo"}', encoding="utf-8")
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 1)
            self.assertIn("disableAllMcpServers", problemas[0])
            # Controles legítimos: ambiente novo desligado, arquivo que
            # não é superfície MCP e environment.json fora de .cursor.
            ambiente.write_text('{"disableAllMcpServers": true}', encoding="utf-8")
            (raiz / "templates/novo/environment.json").write_text(
                '{"name": "app"}', encoding="utf-8"
            )
            (raiz / ".vscode/mcp.json.bak").write_text(
                '{"servers": {"x": {}}}', encoding="utf-8"
            )
            self.assertEqual(validar_mcp.validar(raiz), [])

    def test_json_nao_estrito_e_link_falham_fechado(self):
        # Mesma sondagem: chave duplicada escondia servidor/liberação
        # atrás do último valor, NaN passava como JSON e link simbólico
        # para fora da raiz lia conteúdo não versionado, tudo verde.
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(Path(tmp), {"servers": {}}, {"disableAllMcpServers": True})
            casos = (
                (".vscode/mcp.json", '{"servers": {"x": {}}, "servers": {}}'),
                (
                    ".cursor/environment.json",
                    '{"disableAllMcpServers": false, "disableAllMcpServers": true}',
                ),
                (".cursor/environment.json", '{"disableAllMcpServers": true, "x": NaN}'),
                (".vscode/mcp.json", '{"servers": {}, "x": Infinity}'),
                (".vscode/mcp.json", '{"servers": {}}' + " " * (64 * 1024)),
            )
            originais = {
                relativo: (raiz / relativo).read_text(encoding="utf-8")
                for relativo in {caso[0] for caso in casos}
            }
            for relativo, conteudo in casos:
                (raiz / relativo).write_text(conteudo, encoding="utf-8")
                problemas = validar_mcp.validar(raiz)
                self.assertEqual(len(problemas), 1, conteudo[:60])
                (raiz / relativo).write_text(originais[relativo], encoding="utf-8")
            fora = Path(tmp) / "fora.json"
            fora.write_text('{"servers": {}}', encoding="utf-8")
            alvo = raiz / ".vscode/mcp.json"
            alvo.unlink()
            os.symlink(fora, alvo)
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 1)
            self.assertIn("link simbólico", problemas[0])
            alvo.unlink()
            os.symlink(raiz / "templates/projeto/.vscode/mcp.json", alvo)
            problemas = validar_mcp.validar(raiz)
            self.assertEqual(len(problemas), 1)
            self.assertIn("link simbólico", problemas[0])
            alvo.unlink()
            alvo.write_text('{"servers": {}}', encoding="utf-8")
            self.assertEqual(validar_mcp.validar(raiz), [])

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
