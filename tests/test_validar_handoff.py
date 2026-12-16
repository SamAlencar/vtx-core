"""Contrato VTX-253: payload válido passa; campos ausentes e valores inválidos falham."""
import tempfile
import unittest
from pathlib import Path

from scripts.validar_handoff import validar_arquivo, validar_documento


class TestValidarHandoff(unittest.TestCase):
    def setUp(self):
        self.handoff = {
            "schema_version": 1,
            "origem": "agente-implementador",
            "destino": "agente-revisor",
            "dono": "agente-implementador",
            "tarefa": "VTX-253: entregar schema validável",
            "artefato": "knowledge/processos/handoff.md",
            "criterio_saida": "Payload validado e evidência verificável presente.",
            "estado": "pronto",
            "evidencias": [{"tipo": "teste", "referencia": "tests/test_validar_handoff.py"}],
            "pendencias": [],
            "duvidas": [],
            "decisoes": {"A1": ["Contrato sem transições de estado."], "A2": []},
            "proximo_passo": "Revisar o PR sem executar merge.",
        }

    def test_handoff_completo_e_valido(self):
        self.assertEqual(validar_documento(self.handoff), [])

    def test_cada_campo_obrigatorio_ausente_falha(self):
        campos = (
            "schema_version", "origem", "destino", "dono", "tarefa", "artefato",
            "criterio_saida", "estado", "evidencias", "pendencias", "duvidas",
            "decisoes", "proximo_passo",
        )
        for campo in campos:
            with self.subTest(campo=campo):
                documento = dict(self.handoff)
                documento.pop(campo)
                self.assertTrue(validar_documento(documento), campo)

    def test_todos_os_campos_textuais_e_itens_so_com_espacos_falham(self):
        casos = (
            ("origem", " "),
            ("destino", " "),
            ("dono", " "),
            ("tarefa", " "),
            ("artefato", " "),
            ("criterio_saida", " "),
            ("proximo_passo", " "),
        )
        for campo, valor in casos:
            with self.subTest(campo=campo):
                documento = dict(self.handoff)
                documento[campo] = valor
                self.assertTrue(validar_documento(documento), campo)

        casos_de_lista = (
            ("evidencias", [{"tipo": "teste", "referencia": " "}]),
            ("pendencias", [" "]),
            ("duvidas", [" "]),
            ("decisoes", {"A1": [" "], "A2": []}),
            ("decisoes", {"A1": [], "A2": [" "]}),
        )
        for campo, valor in casos_de_lista:
            with self.subTest(campo=campo, valor=valor):
                documento = dict(self.handoff)
                documento[campo] = valor
                self.assertTrue(validar_documento(documento), campo)

    def test_estado_e_decisao_invalidos_falham(self):
        documento = dict(self.handoff)
        documento["estado"] = "autorizado"
        self.assertTrue(validar_documento(documento))
        documento = dict(self.handoff)
        documento["decisoes"] = {"A1": []}
        self.assertTrue(validar_documento(documento))

    def test_evidencia_vazia_ou_sem_referencia_falha(self):
        documento = dict(self.handoff)
        documento["evidencias"] = []
        self.assertTrue(validar_documento(documento))
        documento = dict(self.handoff)
        documento["evidencias"] = [{"tipo": "teste"}]
        self.assertTrue(validar_documento(documento))

    def test_chave_extra_falha(self):
        documento = dict(self.handoff)
        documento["aprovar_merge"] = True
        self.assertTrue(validar_documento(documento))

    def test_arquivo_ausente_falha_com_mensagem_sem_traceback(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "ausente.yaml"
            erros = validar_arquivo(caminho)
        self.assertEqual(len(erros), 1)
        self.assertIn("Não foi possível ler o arquivo de handoff", erros[0])

    def test_prompts_vtx239_referenciam_contrato_ou_delegam_condicionalmente(self):
        raiz = Path(__file__).resolve().parents[1]
        prompts = (
            ".github/prompts/executar-tarefa.prompt.md",
            ".github/prompts/revisar-pr.prompt.md",
            ".github/prompts/auditar-repositorio.prompt.md",
            ".github/prompts/registrar-diario.prompt.md",
            ".github/prompts/buscar-repositorio.prompt.md",
        )
        for relativo in prompts:
            with self.subTest(prompt=relativo):
                conteudo = (raiz / relativo).read_text(encoding="utf-8")
                self.assertIn("knowledge/processos/handoff.schema.json", conteudo)
                self.assertIn("scripts/validar_handoff.py", conteudo)


if __name__ == "__main__":
    unittest.main()
