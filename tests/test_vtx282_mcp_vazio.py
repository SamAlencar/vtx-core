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

    def test_revisao_814_nomes_restantes_e_declaracao_inline(self):
        # Revisão independente do PR #814, só com sintético: nomes de
        # configuração MCP de outros clientes, servidor declarado dentro
        # de arquivo de ajustes, link de diretório genérico escondendo
        # superfície, diretório com nome de superfície e nome com
        # ponto/espaço final (o Windows apaga no checkout) passavam
        # verdes. Ajuste legítimo sem servidor não pode sobrebloquear.
        srv = '{"mcpServers": {"x": {"command": "npx"}}}'
        recusados = (
            ("mcp_config.json", srv),
            ("mcp-config.json", srv),
            ("mcp_settings.json", srv),
            ("cline_mcp_settings.json", srv),
            ("mcp-servers.json", srv),
            ("mcp.json.", srv),
            ("mcp.json ", srv),
            (".continue/mcpServers/x.yaml", "name: x\ncommand: npx\n"),
            (".vscode/settings.json", '{"mcp": {"servers": {"x": {}}}}'),
            (".vscode/settings.json", '{"mcp.servers": {"x": {}}}'),
            (
                ".vscode/settings.json",
                '{"mcp": {"servers": {"x": {}}}, "mcp": {"servers": {}}}',
            ),
            (".gemini/settings.json", srv),
            (".zed/settings.json", '{"context_servers": {"x": {}}}'),
            ("opencode.json", '{"mcp": {"x": {"type": "local"}}}'),
            ("opencode.jsonc", '// comentario\n{"mcp": {"x": {}}}'),
            (".codex/config.toml", '[mcp_servers.x]\ncommand = "npx"\n'),
            (".continue/config.yaml", "mcpServers:\n  - name: x\n"),
        )
        legitimos = (
            (".vscode/settings.json", '{"editor.tabSize": 2}'),
            (".vscode/settings.json", '// comentario\n{"editor.tabSize": 2,}'),
            (".vscode/settings.json", '{"mcp": {"servers": {}}}'),
            (".gemini/settings.json", '{"theme": "x"}'),
            (".zed/settings.json", '{"context_servers": {}}'),
            ("opencode.json", '{"theme": "x"}'),
            (".codex/config.toml", 'model = "x"\n'),
            (".codex/config.toml", "mcp_servers = {}\n"),
            (".continue/config.yaml", "mcpServers: []\n"),
            ("docs/exemplo-mcp.json", srv),
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(
                Path(tmp) / "raiz", {"servers": {}}, {"disableAllMcpServers": True}
            )
            for relativo, conteudo in recusados:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                problemas = validar_mcp.validar(raiz)
                self.assertEqual(len(problemas), 1, relativo)
                caminho.unlink()
            for relativo, conteudo in legitimos:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(validar_mcp.validar(raiz), [], relativo)
                caminho.unlink()
            (raiz / ".cursor/mcp.json").mkdir(parents=True)
            self.assertEqual(len(validar_mcp.validar(raiz)), 1)
            (raiz / ".cursor/mcp.json").rmdir()
            fora = Path(tmp) / "fora"
            (fora / ".cursor").mkdir(parents=True)
            (fora / ".cursor/mcp.json").write_text(srv, encoding="utf-8")
            os.symlink(fora, raiz / "atalho")
            self.assertEqual(len(validar_mcp.validar(raiz)), 1)
            (raiz / "atalho").unlink()
            docs = Path(tmp) / "docs"
            docs.mkdir()
            (docs / "a.md").write_text("x", encoding="utf-8")
            os.symlink(docs, raiz / "atalho-docs")
            self.assertEqual(validar_mcp.validar(raiz), [])

    def test_revisao_814_0035_grafias_e_links_restantes(self):
        # Reconciliação watchdog 00:35 de 2026-12-19, só com sintético:
        # chave TOML/YAML entre aspas ou com espaços, chave JSONC com
        # escape unicode, crush.json/.amp/.claude e link de diretório de
        # configuração de outro cliente passavam verdes na HEAD anterior.
        recusados = (
            (".codex/config.toml", '[ "mcp_servers" . x ]\ncommand = "npx"\n'),
            (".codex/config.toml", "[ mcp_servers . x ]\ncommand = 'npx'\n"),
            (".codex/config.toml", "'mcp_servers'.x.command = 'npx'\n"),
            (".continue/config.yaml", '"mcpServers":\n  - name: x\n'),
            (".gemini/settings.json", '// c\n{"mcp\\u0053ervers": {"x": {}}}'),
            (".vscode/settings.json", '// c\n{"mcp\\u002eservers": {"x": {}}}'),
            ("crush.json", '{"mcp": {"x": {"command": "npx"}}}'),
            (".amp/settings.json", '{"amp.mcpServers": {"x": {}}}'),
            (".claude/settings.json", '{"mcpServers": {"x": {}}}'),
            (".claude/settings.local.json", '{"mcpServers": {"x": {}}}'),
        )
        legitimos = (
            (".codex/config.toml", "# [mcp_servers.x] exemplo comentado\n"),
            (".continue/config.yaml", '"mcpServers": []\n'),
            (".gemini/settings.json", '// c\n{"theme": "x"}'),
            ("crush.json", '{"options": {}}'),
            (".amp/settings.json", '{"amp.theme": "x"}'),
            (".claude/settings.json", '{"permissions": {}}'),
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(
                Path(tmp) / "raiz", {"servers": {}}, {"disableAllMcpServers": True}
            )
            for relativo, conteudo in recusados:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(len(validar_mcp.validar(raiz)), 1, relativo)
                caminho.unlink()
            for relativo, conteudo in legitimos:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(validar_mcp.validar(raiz), [], relativo)
                caminho.unlink()
            for nome, alvo, conteudo in (
                (".codex", "config.toml", "[mcp_servers.x]\n"),
                (".gemini", "settings.json", '{"mcpServers": {"x": {}}}'),
                (".continue", "config.yaml", "mcpServers:\n  - name: x\n"),
            ):
                fora = Path(tmp) / ("fora" + nome)
                fora.mkdir()
                (fora / alvo).write_text(conteudo, encoding="utf-8")
                try:
                    (raiz / nome).rmdir()
                except OSError:
                    pass
                os.symlink(fora, raiz / nome)
                self.assertEqual(len(validar_mcp.validar(raiz)), 1, nome)
                (raiz / nome).unlink()
            fora = Path(tmp) / "fora-mcpservers"
            fora.mkdir()
            (fora / "x.yaml").write_text("name: x\ncommand: npx\n", encoding="utf-8")
            (raiz / ".continue").mkdir(exist_ok=True)
            os.symlink(fora, raiz / ".continue/mcpServers")
            self.assertEqual(len(validar_mcp.validar(raiz)), 1)
            (raiz / ".continue/mcpServers").unlink()
            self.assertEqual(validar_mcp.validar(raiz), [])

    def test_revisao_814_0105_comentarios_e_ajustes_restantes(self):
        # Reconciliação watchdog 01:05 de 2026-12-19, só com sintético:
        # comentário JSONC entre chave e objeto, .continue/config.json,
        # .crush.json, comentário YAML entre a chave e a lista e link
        # genérico escondendo ajuste ou subpasta com superfície passavam
        # verdes na HEAD anterior. Ajuste legítimo não sobrebloqueia.
        recusados = (
            (".vscode/settings.json", '// c\n{"mcp.servers": /* c */ {"x": {}},}'),
            (".vscode/settings.json", '// c\n{"mcp": /* c */ {"servers": {"x": {}}},}'),
            (".gemini/settings.json", '// c\n{"mcpServers":\n// c\n{"x": {}},}'),
            ("opencode.jsonc", '{"mcp": /* c */ {"x": {}},}'),
            (".continue/config.json", '{"mcpServers": {"x": {"command": "npx"}}}'),
            (".continue/config.json", '{"mcpServers": [{"name": "x"}]}'),
            (".crush.json", '{"mcp": {"x": {"command": "npx"}}}'),
            (".continue/config.yaml", "mcpServers:\n# comentario\n  - name: x\n"),
        )
        legitimos = (
            (".vscode/settings.json", '// c\n{"mcp.servers": /* c */ {},}'),
            (".continue/config.json", '{"mcpServers": []}'),
            (".continue/config.json", '{"models": []}'),
            (".crush.json", '{"options": {}}'),
            (".continue/config.yaml", "mcpServers:\n# comentario\noutra: 1\n"),
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _montar_raiz(
                Path(tmp) / "raiz", {"servers": {}}, {"disableAllMcpServers": True}
            )
            for relativo, conteudo in recusados:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(len(validar_mcp.validar(raiz)), 1, relativo)
                caminho.unlink()
            for relativo, conteudo in legitimos:
                caminho = raiz / relativo
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(validar_mcp.validar(raiz), [], relativo)
                caminho.unlink()
            for nome, relativo, conteudo in (
                ("opencode", "opencode.json", '{"mcp": {"x": {}}}'),
                ("crush", ".crush.json", '{"mcp": {"x": {}}}'),
                ("continue", ".continue/config.json", '{"mcpServers": {"x": {}}}'),
                ("subpasta", "sub/.cursor/mcp.json", '{"mcpServers": {"x": {}}}'),
            ):
                fora = Path(tmp) / ("fora-" + nome)
                alvo = fora / relativo
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text(conteudo, encoding="utf-8")
                os.symlink(fora, raiz / "atalho")
                self.assertEqual(len(validar_mcp.validar(raiz)), 1, nome)
                (raiz / "atalho").unlink()
            docs = Path(tmp) / "docs"
            (docs / "sub").mkdir(parents=True)
            (docs / "sub" / "a.md").write_text("x", encoding="utf-8")
            os.symlink(docs, raiz / "atalho-docs")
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
