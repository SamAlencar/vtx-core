"""VTX-293: registro append-only de uso de acessos, sem segredo."""

import json
import os
import stat
import sys
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import registrar_uso_acesso as rua
import validar_eventos_auditoria as vea

AGORA = datetime(2026, 12, 15, 23, 30, tzinfo=UTC)


def evento_base(**extra):
    campos = {
        "actor_role": "agente-produtor",
        "actor_ref": "agente-vtx-293",
        "access_ref": "github-api-vtx",
        "resource_ref": "repo-vtx-core",
        "action": "escrita",
        "purpose": "abrir PR da tarefa VTX-293",
        "task_ref": "VTX-293",
        "decision": "permitido",
        "result": "sucesso",
        "agora": AGORA,
    }
    campos.update(extra)
    return rua.montar_evento(**campos)


class TestRegistrarUsoAcesso(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.registro = Path(self.tmp.name) / "uso-acessos.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_responde_quem_qual_acesso_quando_e_para_que(self):
        rua.registrar(self.registro, evento_base())
        rua.registrar(
            self.registro,
            evento_base(
                actor_role="agente-revisor",
                access_ref="github-api-vtx",
                action="leitura",
                purpose="revisar PR da tarefa VTX-293",
                event_id="evt-revisao-1",
            ),
        )
        eventos = rua.consultar(self.registro, task_ref="VTX-293")
        self.assertEqual(len(eventos), 2)
        primeiro = eventos[0]
        self.assertEqual(primeiro["actor_role"], "agente-produtor")
        self.assertEqual(primeiro["access_ref"], "github-api-vtx")
        self.assertEqual(primeiro["timestamp_utc"], "2026-12-15T23:30:00Z")
        self.assertIn("VTX-293", primeiro["purpose"])
        filtrados = rua.consultar(self.registro, actor_role="agente-revisor")
        self.assertEqual(len(filtrados), 1)
        self.assertEqual(filtrados[0]["action"], "leitura")

    def test_evento_negado_tambem_e_registrado(self):
        rua.registrar(
            self.registro,
            evento_base(decision="negado", result="falha", action="administração"),
        )
        eventos = rua.consultar(self.registro, access_ref="github-api-vtx")
        self.assertEqual(eventos[0]["decision"], "negado")
        self.assertEqual(eventos[0]["result"], "falha")

    def test_eventos_conformam_schema_e_validador_existentes(self):
        rua.registrar(self.registro, evento_base())
        extraidos = Path(self.tmp.name) / "eventos.jsonl"
        eventos = rua.consultar(self.registro)
        extraidos.write_text(
            "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in eventos),
            encoding="utf-8",
        )
        total, erros = vea.validar_arquivo(extraidos)
        self.assertEqual((total, erros), (1, []))

    def test_adulteracao_e_remocao_quebram_a_cadeia(self):
        rua.registrar(self.registro, evento_base(event_id="evt-1"))
        rua.registrar(self.registro, evento_base(event_id="evt-2"))
        linhas = self.registro.read_text(encoding="utf-8").splitlines()

        adulterado = Path(self.tmp.name) / "adulterado.jsonl"
        envelope = json.loads(linhas[0])
        envelope["evento"]["purpose"] = "finalidade trocada"
        adulterado.write_text(
            json.dumps(envelope, ensure_ascii=False) + "\n" + linhas[1] + "\n",
            encoding="utf-8",
        )
        with self.assertRaises(rua.ErroRegistro):
            rua.ler_registro(adulterado)

        removido = Path(self.tmp.name) / "removido.jsonl"
        removido.write_text(linhas[1] + "\n", encoding="utf-8")
        with self.assertRaises(rua.ErroRegistro):
            rua.ler_registro(removido)

    def test_registrar_recusa_cadeia_ja_quebrada(self):
        rua.registrar(self.registro, evento_base(event_id="evt-1"))
        texto = self.registro.read_text(encoding="utf-8")
        self.registro.write_text(texto.replace("sucesso", "falha"), encoding="utf-8")
        with self.assertRaises(rua.ErroRegistro):
            rua.registrar(self.registro, evento_base(event_id="evt-2"))

    def test_segredo_e_dado_pessoal_sao_recusados_sem_eco(self):
        casos = [
            {"purpose": "usar " + "tok" + "en: " + "abcdefgh" + "12345678"},
            {"purpose": "contato pessoa@exemplo.com"},
            {"purpose": "cpf 123.456.789-09"},
            {"access_ref": "ghp_" + "a" * 36},
            {"purpose": "abrir https://exemplo.invalid/x?k=1"},
            {"actor_role": "Nome Civil"},
            {"action": "apagar"},
            {"decision": "talvez"},
        ]
        for caso in casos:
            with self.subTest(caso=sorted(caso)):
                with self.assertRaises(rua.ErroRegistro) as ctx:
                    evento_base(**caso)
                for valor in caso.values():
                    self.assertNotIn(str(valor), ctx.exception.codigo)

    def test_event_id_validado_duplicado_recusado_e_permissao_0600(self):
        with self.assertRaises(rua.ErroRegistro):
            evento_base(event_id="nao-evt")
        rua.registrar(self.registro, evento_base(event_id="evt-1"))
        with self.assertRaises(rua.ErroRegistro):
            rua.registrar(self.registro, evento_base(event_id="evt-1"))
        self.assertEqual(len(rua.ler_registro(self.registro)), 1)
        # Arquivo preexistente mais aberto é apertado para 0600 ao registrar.
        os.chmod(self.registro, 0o644)
        rua.registrar(self.registro, evento_base(event_id="evt-2"))
        modo = stat.S_IMODE(os.stat(self.registro).st_mode)
        self.assertEqual(modo, 0o600)

    def test_cli_registrar_verificar_consultar(self):
        codigo = rua.main(
            [
                "registrar",
                "--registro",
                str(self.registro),
                "--actor-role",
                "agente-produtor",
                "--access-ref",
                "acesso-sintetico-demo",
                "--resource-ref",
                "recurso-sintetico-demo",
                "--action",
                "leitura",
                "--purpose",
                "demonstracao sintetica VTX-293",
                "--task-ref",
                "VTX-293",
                "--decision",
                "permitido",
                "--result",
                "sucesso",
            ]
        )
        self.assertEqual(codigo, 0)
        self.assertEqual(
            rua.main(["verificar", "--registro", str(self.registro)]), 0
        )
        self.assertEqual(
            rua.main(
                ["consultar", "--registro", str(self.registro), "--task-ref", "VTX-293"]
            ),
            0,
        )
        # Recusa pela CLI não grava nada novo.
        codigo = rua.main(
            [
                "registrar",
                "--registro",
                str(self.registro),
                "--actor-role",
                "agente-produtor",
                "--access-ref",
                "acesso-sintetico-demo",
                "--resource-ref",
                "recurso-sintetico-demo",
                "--action",
                "leitura",
                "--purpose",
                "sen" + "ha: nao-pode",
                "--decision",
                "permitido",
                "--result",
                "sucesso",
            ]
        )
        self.assertEqual(codigo, 1)
        self.assertEqual(len(rua.ler_registro(self.registro)), 1)


if __name__ == "__main__":
    unittest.main()
