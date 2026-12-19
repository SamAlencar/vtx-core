"""Evento JSON de atualização de registro: validação, idempotência e atomicidade."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "aplicar_evento_registro", RAIZ / "scripts" / "aplicar_evento_registro.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def evento_base(**extra):
    evento = {"versao": 1, "idempotencia": "2026-12-19-vtx-001-produtor",
              "data": "2026-12-19", "tarefa": "VTX-001",
              "autor": {"papel": "produtor", "nome": "agente-produtor"},
              "status": "em andamento", "notas": "Parcial nomeada."}
    evento.update(extra)
    return evento


class EventoRegistroTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "backlog").mkdir()
        (self.raiz / "backlog" / "projeto.yaml").write_text(
            'projeto: "Teste"\nfases:\n  - {id: F1, nome: "Fase"}\ntarefas:\n'
            '  - id: VTX-001\n    titulo: "Tarefa"\n    fase: F1\n'
            '    area: "Teste"\n    prioridade: 10\n    status: "a fazer"\n',
            encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def aplicar(self, evento):
        mod.validar(evento, self.raiz)
        plano = mod.planejar(evento, self.raiz)
        if plano:
            mod.aplicar(plano, self.raiz)
        return plano

    def test_aplica_diario_e_ledger(self):
        self.aplicar(evento_base())
        diario = (self.raiz / "backlog" / "2026-12-19.yaml").read_text(encoding="utf-8")
        self.assertIn("em andamento", diario)
        self.assertTrue((self.raiz / "registro" / "eventos" / "aplicados.jsonl").is_file())

    def test_repetido_identico_e_noop_e_diferente_recusa(self):
        self.aplicar(evento_base())
        self.assertEqual(mod.planejar(evento_base(), self.raiz), {})
        with self.assertRaises(mod.EventoInvalido):
            mod.planejar(evento_base(notas="outra coisa"), self.raiz)

    def test_schema_invalido(self):
        for ruim in (evento_base(versao=2), evento_base(extra=1),
                     evento_base(status="pronto"), evento_base(autor={"papel": "x", "nome": "y"})):
            with self.assertRaises(mod.EventoInvalido):
                mod.validar(ruim, self.raiz)

    def test_tarefa_inexistente(self):
        with self.assertRaises(mod.EventoInvalido):
            mod.planejar(evento_base(tarefa="VTX-999"), self.raiz)

    def test_conclusao_sem_evidencia_recusa(self):
        with self.assertRaises(mod.EventoInvalido):
            mod.validar(evento_base(status="concluído"), self.raiz)
        self.aplicar(evento_base(status="concluído", evidencia="#123"))

    def test_aguardando_sem_motivo_recusa(self):
        evento = evento_base(status="aguardando")
        del evento["notas"]
        with self.assertRaises(mod.EventoInvalido):
            mod.validar(evento, self.raiz)

    def test_decisao_e_frequencia(self):
        evento = evento_base(
            evidencia="#123",
            decisao={"id": "A2-2026-001", "data_pedido": "2026-12-19",
                     "pedido": "Pedido sanitizado.", "respondido_em": "2026-12-19",
                     "resposta": "Resposta sanitizada.", "resultado": "aprovada"},
            frequencia={"versao": 1, "id": "2026-12-19-vtx-001-produtor",
                        "tarefa": "VTX-001"})
        self.aplicar(evento)
        decisoes = (self.raiz / "backlog" / "decisoes.yaml").read_text(encoding="utf-8")
        self.assertIn("A2-2026-001", decisoes)
        freq = (self.raiz / "registro" / "frequencia-acesso" / "2026-12.jsonl")
        self.assertIn("VTX-001", freq.read_text(encoding="utf-8"))

    def test_dry_run_nao_escreve(self):
        arquivo = self.raiz / "evento.json"
        arquivo.write_text(json.dumps(evento_base()), encoding="utf-8")
        self.assertEqual(mod.main([str(arquivo), "--raiz", str(self.raiz), "--dry-run"]), 0)
        self.assertFalse((self.raiz / "backlog" / "2026-12-19.yaml").exists())

    def test_esquema_versionado_existe(self):
        esquema = json.loads(
            (RAIZ / "registro" / "eventos" / "esquema.json").read_text(encoding="utf-8"))
        self.assertEqual(esquema["properties"]["versao"]["const"], 1)

    def test_entrada_fail_closed_vtx309(self):
        # Sondagem só com sintético (VTX-309, watchdog 17:41): cada mutação
        # passava verde e seria escrita no diário/frequência públicos.
        (self.raiz / "ok.md").write_text("ok", encoding="utf-8")
        bearer = " ".join(["bearer", "a" * 24])
        # Fixtures de credencial/token/atribuição montadas em tempo de
        # execução (fragmentos): o literal contíguo é sinalizado pelo
        # scanner de segredos que varre todas as refs e derruba PRs
        # alheios; a string final e a recusa são as mesmas.
        recusados = [
            evento_base(versao=True),
            evento_base(data="20261219"),
            evento_base(data="2026-02-30"),
            evento_base(status=["em andamento"]),
            evento_base(autor={"papel": ["produtor"], "nome": "agente"}),
            evento_base(autor={"papel": "produtor", "nome": "agente\u202eoculto"}),
            evento_base(evidencia="/etc/hostname"),
            evento_base(evidencia="../../../etc/hostname"),
            evento_base(evidencia="./ok.md"),
            evento_base(evidencia="".join(["https:", "//usua", "rio:se", "nha-si", "ntetic", "a@exem", "plo.in", "valid/", "x"])),
            evento_base(evidencia="".join(["https:", "//exem", "plo.in", "valid/", "x?toke", "n=abc1", "23sint", "etico"])),
            evento_base(notas=f"cabecalho {bearer} sintetico"),
            evento_base(notas="contato pessoa@exemplo.invalid"),
            evento_base(notas="".join(["api_ke", "y = va", "lor-si", "ntetic", "o-1234", "56"])),
            evento_base(notas="documento 123.456.789-09 sintetico"),
            evento_base(frequencia={"versao": True, "id": "x1",
                                    "tarefa": "VTX-001"}),
            evento_base(frequencia={"versao": 1, "id": "x1", "tarefa": "VTX-001",
                                    "campo_livre": "valor-sintetico"}),
            evento_base(frequencia={"versao": 1, "id": "x1", "tarefa": "VTX-001",
                                    "lacunas": [{"descricao": bearer}]}),
            evento_base(aprovacao={"pedido_em": "2026-12-19",
                                   "respondido_em": "2026-12-01"}),
            evento_base(etapa=123),
        ]
        for ruim in recusados:
            with self.assertRaises(mod.EventoInvalido):
                mod.validar(ruim, self.raiz)
        # Controles legítimos sem sobrebloqueio.
        for bom in (evento_base(evidencia="ok.md"),
                    evento_base(evidencia="#123"),
                    evento_base(evidencia="https://exemplo.invalid/pr/1"),
                    evento_base(notas="Token da VTX-305 aguarda Samuel; sem senha no registro."),
                    evento_base(frequencia={"versao": 1, "id": "x1",
                                            "tarefa": "VTX-001"})):
            mod.validar(bom, self.raiz)

    def test_leitura_json_estrita_e_espelho_template(self):
        arquivo = self.raiz / "evento.json"
        arquivo.write_text(
            '{"versao": 1, "versao": 1, "idempotencia": "x1",'
            ' "data": "2026-12-19", "tarefa": "VTX-001",'
            ' "autor": {"papel": "produtor", "nome": "agente"},'
            ' "status": "em andamento", "notas": "Parcial."}',
            encoding="utf-8")
        self.assertEqual(
            mod.main([str(arquivo), "--raiz", str(self.raiz), "--dry-run"]), 1)
        self.assertEqual(
            (RAIZ / "scripts" / "aplicar_evento_registro.py").read_text(
                encoding="utf-8"),
            (RAIZ / "templates" / "projeto" / "scripts"
             / "aplicar_evento_registro.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
