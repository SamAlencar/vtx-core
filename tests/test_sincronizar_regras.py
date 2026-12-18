"""VTX-061/236/255: ressincronização dos arquivos geridos e alerta de cliente defasado."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "sincronizar_regras.py"
BOOTSTRAP = RAIZ / "scripts" / "bootstrap_projeto.sh"
sys.path.insert(0, str(RAIZ / "scripts"))
from sincronizar_regras import GERIDOS, main, validar_versao, verificar_inventario


def _rodar(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


class TestSincronizarRegras(unittest.TestCase):
    def test_formato_semver_e_rejeicao_antes_de_escrever(self):
        self.assertEqual(validar_versao("1.2.3"), "1.2.3")
        for versao in ("", "v1.2.3", "01.2.3", "1.2", "1.2.3-beta"):
            with self.subTest(versao=versao), self.assertRaises(ValueError):
                validar_versao(versao)

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            (destino / "README.md").write_text("cliente\n", encoding="utf-8")
            with patch("sincronizar_regras.versao_templates", side_effect=ValueError("inválida")):
                self.assertEqual(main([tmp]), 2)
            self.assertEqual(list(destino.iterdir()), [destino / "README.md"])

    def test_aplica_verifica_e_nao_toca_o_resto(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest / "README.md").write_text("cliente\n", encoding="utf-8")
            self.assertEqual(_rodar("--verificar", tmp).returncode, 1)
            r = _rodar(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            for origem, rel in GERIDOS:
                self.assertEqual(
                    (dest / rel).read_bytes(), (RAIZ / origem).read_bytes(), rel
                )
                self.assertIn(f"atualizado: {rel}", r.stdout)
            self.assertEqual(_rodar("--verificar", tmp).returncode, 0)
            sem_alteracoes = _rodar(tmp)
            self.assertEqual(sem_alteracoes.returncode, 0)
            self.assertIn("versão aplicada: 1.0.0", sem_alteracoes.stdout)
            self.assertEqual((dest / ".vtx" / "template-version").read_text(encoding="utf-8").strip(), "1.0.0")
            alvo = dest / GERIDOS[0][1]
            alvo.write_text("editado no cliente\n", encoding="utf-8")
            r = _rodar("--verificar", tmp)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(r.stdout.strip(), f"desatualizado: {GERIDOS[0][1]}")
            self.assertEqual(alvo.read_text(encoding="utf-8"), "editado no cliente\n")
            atualizado = _rodar(tmp)
            self.assertIn(f"atualizado: {GERIDOS[0][1]}", atualizado.stdout)
            self.assertIn("versão aplicada: 1.0.0", atualizado.stdout)
            self.assertEqual(
                (dest / "README.md").read_text(encoding="utf-8"), "cliente\n"
            )


    def test_dry_run_e_backup_de_divergencias_antes_de_sobrescrever(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            rel = GERIDOS[0][1]
            alvo = dest / rel
            alvo.parent.mkdir(parents=True)
            alvo.write_text("alteração local importante\\n", encoding="utf-8")
            (dest / "README.md").write_text("não tocar\\n", encoding="utf-8")

            simulacao = _rodar("--dry-run", tmp)
            self.assertEqual(simulacao.returncode, 1)
            self.assertIn(f"desatualizado: {rel}", simulacao.stdout)
            self.assertEqual(alvo.read_text(encoding="utf-8"), "alteração local importante\\n")
            self.assertFalse((dest / ".vtx" / "backups").exists())
            self.assertFalse((dest / GERIDOS[1][1]).exists())

            aplicado = _rodar(tmp)
            self.assertEqual(aplicado.returncode, 0, aplicado.stderr)
            self.assertEqual(alvo.read_bytes(), (RAIZ / GERIDOS[0][0]).read_bytes())
            backups = list((dest / ".vtx" / "backups" / "sincronizacao").glob("*/" + rel))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), "alteração local importante\\n")
            self.assertEqual((dest / "README.md").read_text(encoding="utf-8"), "não tocar\\n")
            # O arquivo ausente foi criado, mas não aparece como backup.
            self.assertFalse(list((dest / ".vtx" / "backups" / "sincronizacao").glob("*/" + GERIDOS[1][1])))

    def test_backup_bloqueia_sincronizacao_com_link_externo(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as fora:
            dest = Path(tmp)
            rel = GERIDOS[0][1]
            alvo = dest / rel
            alvo.parent.mkdir(parents=True)
            divergencia = "divergente\\n"
            alvo.write_text(divergencia, encoding="utf-8")

            # .vtx/backups é normal; somente sincronizacao aponta para fora.
            backups = dest / ".vtx" / "backups"
            backups.mkdir(parents=True)
            (backups / "sincronizacao").symlink_to(fora, target_is_directory=True)

            aplicado = _rodar(tmp)
            self.assertEqual(aplicado.returncode, 2)
            self.assertIn("caminho de backup com link simbólico", aplicado.stderr)
            self.assertEqual(alvo.read_text(encoding="utf-8"), divergencia)
            self.assertEqual(list(Path(fora).iterdir()), [])

    def test_entradas_invalidas(self):
        self.assertEqual(_rodar().returncode, 2)
        self.assertEqual(_rodar("/caminho/que/nao/existe").returncode, 2)
        self.assertEqual(_rodar(str(RAIZ)).returncode, 2)

    def test_recusa_link_para_fora_e_subpasta_do_vtx_core(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            tempfile.TemporaryDirectory() as fora,
        ):
            dest = Path(tmp)
            (dest / ".cursor").mkdir()
            (dest / ".cursor" / "rules").symlink_to(fora, target_is_directory=True)
            r = _rodar(tmp)
            self.assertEqual(r.returncode, 2)
            self.assertIn("link simbólico", r.stderr)
            self.assertEqual(list(Path(fora).iterdir()), [])
            self.assertFalse((dest / ".pre-commit-config.yaml").exists())
        self.assertEqual(_rodar(str(RAIZ / "templates" / "projeto")).returncode, 2)

    def test_recusa_link_interno_hardlink_e_tipo_errado_sem_escrever(self):
        # VTX-061 (2026-12-17), só sintético: link simbólico para dentro do
        # destino passava na validação e a cópia sobrescrevia outro arquivo
        # do cliente; hardlink escrevia no inode fora do destino; diretório
        # ou pai-arquivo derrubava a cópia no meio com escrita parcial.
        import os

        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            cliente = raiz / "link-interno"
            cliente.mkdir()
            (cliente / "README.md").write_text("importante\n", encoding="utf-8")
            (cliente / ".pre-commit-config.yaml").symlink_to("README.md")
            for args in ([str(cliente)], ["--verificar", str(cliente)]):
                r = _rodar(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("link simbólico", r.stderr)
            self.assertEqual(
                (cliente / "README.md").read_text(encoding="utf-8"), "importante\n"
            )
            self.assertFalse((cliente / GERIDOS[0][1]).exists())

            cliente = raiz / "link-pai-interno"
            (cliente / "docs").mkdir(parents=True)
            (cliente / ".cursor").mkdir()
            (cliente / ".cursor" / "rules").symlink_to(
                cliente / "docs", target_is_directory=True
            )
            r = _rodar(str(cliente))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertEqual(list((cliente / "docs").iterdir()), [])

            fora = raiz / "fora.txt"
            fora.write_text("fora\n", encoding="utf-8")
            cliente = raiz / "hardlink"
            cliente.mkdir()
            os.link(fora, cliente / ".pre-commit-config.yaml")
            r = _rodar(str(cliente))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("hardlink", r.stderr)
            self.assertEqual(fora.read_text(encoding="utf-8"), "fora\n")
            self.assertFalse((cliente / GERIDOS[0][1]).exists())

            cliente = raiz / "diretorio-no-lugar"
            (cliente / ".vtx" / "template-version").mkdir(parents=True)
            r = _rodar(str(cliente))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertFalse((cliente / GERIDOS[0][1]).exists())

            cliente = raiz / "pai-arquivo"
            cliente.mkdir()
            (cliente / ".cursor").write_text("não é diretório\n", encoding="utf-8")
            r = _rodar(str(cliente))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertFalse((cliente / ".pre-commit-config.yaml").exists())

            cliente = raiz / "backup-link-interno"
            (cliente / ".vtx" / "backups").mkdir(parents=True)
            (cliente / "docs").mkdir()
            (cliente / ".pre-commit-config.yaml").write_text(
                "velho\n", encoding="utf-8"
            )
            (cliente / ".vtx" / "backups" / "sincronizacao").symlink_to(
                cliente / "docs", target_is_directory=True
            )
            r = _rodar(str(cliente))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("backup", r.stderr)
            self.assertEqual(list((cliente / "docs").iterdir()), [])
            self.assertFalse((cliente / GERIDOS[0][1]).exists())

            cliente = raiz / "somente-leitura"
            cliente.mkdir()
            gerido = cliente / ".pre-commit-config.yaml"
            gerido.write_text("velho\n", encoding="utf-8")
            gerido.chmod(0o444)
            try:
                r = _rodar(str(cliente))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("escrita", r.stderr)
                self.assertFalse((cliente / GERIDOS[0][1]).exists())
            finally:
                gerido.chmod(0o644)

            cliente = raiz / "pai-somente-leitura"
            (cliente / ".cursor" / "rules" / "assuntos").mkdir(parents=True)
            pai = cliente / ".cursor" / "rules" / "assuntos"
            pai.chmod(0o555)
            try:
                r = _rodar(str(cliente))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("escrita", r.stderr)
                self.assertFalse((cliente / GERIDOS[0][1]).exists())
            finally:
                pai.chmod(0o755)

            cliente = raiz / "destino-sem-execucao"
            cliente.mkdir()
            cliente.chmod(0o222)
            try:
                r = _rodar(str(cliente))
            finally:
                cliente.chmod(0o755)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("escrita", r.stderr)
            self.assertFalse((cliente / GERIDOS[0][1]).exists())

            if hasattr(os, "mkfifo"):
                cliente = raiz / "fifo"
                cliente.mkdir()
                os.mkfifo(cliente / ".pre-commit-config.yaml")
                r = _rodar(str(cliente))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertFalse((cliente / GERIDOS[0][1]).exists())

    def test_verificar_lote_lista_clientes_sem_escrever(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            atualizado = raiz / "cliente-atualizado"
            desatualizado = raiz / "cliente-desatualizado"
            atualizado.mkdir()
            desatualizado.mkdir()
            self.assertEqual(_rodar(str(atualizado)).returncode, 0)

            alvo = desatualizado / GERIDOS[0][1]
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text("alteração local do cliente\n", encoding="utf-8")
            ausente = desatualizado / GERIDOS[1][1]
            manifesto = raiz / "clientes.txt"
            manifesto.write_text(
                "# caminhos relativos ao manifesto\n"
                "cliente-atualizado\n"
                f"{atualizado.resolve()}\n"
                "cliente-desatualizado\n"
                "cliente-desatualizado\n",
                encoding="utf-8",
            )

            r = _rodar("--verificar-lote", str(manifesto))
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("desatualizado: cliente-desatualizado:", r.stdout)
            self.assertIn("verificados: 2; desatualizados: 1; inválidos: 0", r.stdout)
            self.assertEqual(
                alvo.read_text(encoding="utf-8"), "alteração local do cliente\n"
            )
            self.assertFalse(ausente.exists())
            self.assertFalse(
                any(line.startswith("atualizado:") for line in r.stdout.splitlines())
            )

    def test_verificar_lote_todos_atualizados_retorna_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            cliente = raiz / "cliente"
            cliente.mkdir()
            self.assertEqual(_rodar(str(cliente)).returncode, 0)
            manifesto = raiz / "clientes.txt"
            manifesto.write_text("cliente\n", encoding="utf-8")
            r = _rodar("--verificar-lote", str(manifesto))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("verificados: 1; desatualizados: 0; inválidos: 0", r.stdout)
            self.assertIn("versão esperada: 1.0.0", r.stdout)

    def test_verificar_lote_rejeita_manifesto_e_destinos_invalidos(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            manifesto = raiz / "clientes.txt"
            manifesto.write_text("nao-existe\n", encoding="utf-8")
            r = _rodar("--verificar-lote", str(manifesto))
            self.assertEqual(r.returncode, 2)
            self.assertIn("inválido: nao-existe", r.stderr)

            manifesto.write_text("# vazio\n\n", encoding="utf-8")
            r = _rodar("--verificar-lote", str(manifesto))
            self.assertEqual(r.returncode, 2)
            self.assertIn("manifesto vazio", r.stderr)

        self.assertEqual(_rodar("--verificar-lote").returncode, 2)

    def test_verificar_inventario_vazio_e_valido(self):
        # VTX-255: sem cliente gerado registrado, o inventário completo é
        # vazio e a verificação passa sem escrever em lugar nenhum.
        with tempfile.TemporaryDirectory() as tmp:
            inventario = Path(tmp) / "inventario.json"
            inventario.write_text('{"clientes": []}', encoding="utf-8")
            r = _rodar("--verificar-inventario", str(inventario))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("inventário vazio", r.stdout)
            self.assertIn("verificados: 0; desatualizados: 0; inválidos: 0", r.stdout)
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["inventario.json"])

    def test_verificar_inventario_alerta_defasado_sem_escrever(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            atualizado = raiz / "cliente-a"
            defasado = raiz / "cliente-b"
            atualizado.mkdir()
            defasado.mkdir()
            self.assertEqual(_rodar(str(atualizado)).returncode, 0)
            alvo = defasado / GERIDOS[0][1]
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text("alteração local do cliente\n", encoding="utf-8")
            inventario = raiz / "inventario.json"
            inventario.write_text(
                json.dumps(
                    {
                        "clientes": [
                            {"nome": "cliente-a", "caminho": "cliente-a"},
                            {"nome": "cliente-b", "caminho": "cliente-b"},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            r = _rodar("--verificar-inventario", str(inventario))
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("desatualizado: cliente-b:", r.stdout)
            self.assertNotIn("desatualizado: cliente-a:", r.stdout)
            self.assertIn("verificados: 2; desatualizados: 1; inválidos: 0", r.stdout)
            self.assertEqual(
                alvo.read_text(encoding="utf-8"), "alteração local do cliente\n"
            )
            self.assertFalse((defasado / GERIDOS[1][1]).exists())

    def test_verificar_inventario_rejeita_esquema_e_duplicados(self):
        casos = [
            "não-json",
            "[]",
            '{"clientes": {}}',
            '{"clientes": [{"nome": "a"}]}',
            '{"clientes": [{"nome": "a", "caminho": "x", "extra": 1}]}',
            '{"clientes": [{"nome": " ", "caminho": "x"}]}',
            '{"clientes": [{"nome": "a", "caminho": ""}]}',
            (
                '{"clientes": [{"nome": "a", "caminho": "x"},'
                ' {"nome": "A", "caminho": "y"}]}'
            ),
            (
                '{"clientes": [{"nome": "a", "caminho": "x"},'
                ' {"nome": "b", "caminho": "x"}]}'
            ),
            '{"clientes": [{"nome": "a", "caminho": "nao-existe"}]}',
            '{"clientes": [{"nome": "a\\ndesatualizado: falso", "caminho": "x"}]}',
            '{"clientes": [{"nome": "a\\ud800", "caminho": "x"}]}',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            inventario = Path(tmp) / "inventario.json"
            for caso in casos:
                inventario.write_text(caso, encoding="utf-8")
                r = _rodar("--verificar-inventario", str(inventario))
                self.assertEqual(r.returncode, 2, caso)
        self.assertEqual(_rodar("--verificar-inventario").returncode, 2)
        self.assertEqual(
            _rodar("--verificar-inventario", "/nao/existe/inventario.json").returncode,
            2,
        )

    def test_verificar_inventario_rejeita_chaves_json_duplicadas(self):
        # VTX-255 fail-closed: chave repetida não pode esconder cliente
        # defasado atrás de um segundo "clientes" vazio (retornava 0).
        casos = [
            (
                '{"clientes": [{"nome": "a", "caminho": "nao-existe"}],'
                ' "clientes": []}'
            ),
            '{"clientes": [{"nome": "a", "nome": "b", "caminho": "x"}]}',
            '{"\\ud800": 1, "\\ud800": 2, "clientes": []}',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            inventario = Path(tmp) / "inventario.json"
            for caso in casos:
                inventario.write_text(caso, encoding="utf-8")
                r = _rodar("--verificar-inventario", str(inventario))
                self.assertEqual(r.returncode, 2, caso)
                self.assertIn("chave duplicada", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_verificar_lote_manifesto_nao_utf8_retorna_dois(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifesto = Path(tmp) / "clientes.txt"
            manifesto.write_bytes(b"\xff\xfe nao utf8")
            r = _rodar("--verificar-lote", str(manifesto))
            self.assertEqual(r.returncode, 2)
            self.assertIn("manifesto inválido", r.stderr)
            self.assertNotIn("Traceback", r.stderr)

    def test_verificar_inventario_link_em_loop_retorna_dois(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            cliente = raiz / "cliente"
            alvo = cliente / GERIDOS[0][1]
            alvo.parent.mkdir(parents=True)
            alvo.symlink_to(alvo)
            loop = raiz / "loop"
            loop.symlink_to(loop)
            inventario = raiz / "inventario.json"
            for caminho in ("cliente", "loop"):
                inventario.write_text(
                    json.dumps({"clientes": [{"nome": "a", "caminho": caminho}]}),
                    encoding="utf-8",
                )
                r = _rodar("--verificar-inventario", str(inventario))
                self.assertEqual(r.returncode, 2, caminho)
                self.assertNotIn("Traceback", r.stderr)

    def test_verificar_inventario_falha_de_leitura_e_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "cliente").mkdir()
            inventario = raiz / "inventario.json"
            inventario.write_text(
                '{"clientes": [{"nome": "a", "caminho": "cliente"}]}',
                encoding="utf-8",
            )
            with patch(
                "sincronizar_regras.diferentes", side_effect=OSError("ilegível")
            ):
                self.assertEqual(verificar_inventario(inventario, "1.0.0"), 2)

    def test_bootstrap_usa_a_mesma_lista(self):
        texto = BOOTSTRAP.read_text(encoding="utf-8")
        self.assertIn("scripts/sincronizar_regras.py", texto)
        for origem, _ in GERIDOS:
            self.assertNotIn(f'cp "$ROOT/{origem}"', texto, origem)

    def test_assuntos_e_stacks_entram_na_lista(self):
        destinos = {rel for _, rel in GERIDOS}
        self.assertIn(".vtx/template-version", destinos)
        self.assertIn("docs/instrucoes-de-uso.md", destinos)
        self.assertIn(
            ("templates/projeto/docs/instrucoes-de-uso.md", "docs/instrucoes-de-uso.md"),
            GERIDOS,
        )
        for rel in (
            ".cursor/rules/assuntos/testes-api.mdc",
            ".cursor/rules/assuntos/frontend-seguranca.mdc",
            ".cursor/rules/stacks/comum.mdc",
            ".cursor/rules/stacks/typescript.mdc",
            ".cursor/rules/stacks/react.mdc",
            ".cursor/rules/stacks/react-native.mdc",
            ".cursor/rules/stacks/python.mdc",
        ):
            self.assertIn(rel, destinos)

    def test_versao_do_cliente_sem_caminho_do_vtx_core(self):
        # VTX-236: a versão do cliente mantém os globs da regra da raiz (fora o
        # glob que só existe no vtx-core), é opt-in, curta e não cita caminho
        # que só exista no vtx-core.
        def globs(texto: str) -> list[str]:
            m = re.search(r'^globs:\s*"?([^"\n]+)"?\s*$', texto, re.MULTILINE)
            return [g.strip() for g in m.group(1).split(",")] if m else []

        for origem, rel in GERIDOS:
            if "/assuntos/" not in rel and "/stacks/" not in rel:
                continue
            cliente = (RAIZ / origem).read_text(encoding="utf-8")
            raiz = (RAIZ / rel).read_text(encoding="utf-8")
            esperado = [g for g in globs(raiz) if not g.startswith("templates/")]
            self.assertEqual(globs(cliente), esperado, rel)
            self.assertIn("alwaysApply: false", cliente, rel)
            self.assertNotIn("alwaysApply: true", cliente, rel)
            self.assertLessEqual(len(cliente.splitlines()), 40, rel)
            for trecho in ("knowledge/", "templates/", "backlog/", "agents/"):
                self.assertNotIn(trecho, cliente, f"{rel}: {trecho}")


if __name__ == "__main__":
    unittest.main()
