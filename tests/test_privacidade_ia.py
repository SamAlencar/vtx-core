"""VTX-150: privacidade em IA — checklist por provedor e minimização.

Só dados sintéticos, montados em tempo de execução; nenhum provedor,
conta ou dado real. A política é fail-closed: sem checklist completo e
vigente, dado pessoal não sai; dado sensível nunca vai ao prompt.
"""

import importlib.util
import json
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOJE = date(2026, 12, 16)


def _carregar():
    caminho = ROOT / "core" / "privacidade_ia.py"
    spec = importlib.util.spec_from_file_location("privacidade_ia", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


priv = _carregar()


def registro_aprovado(**ajustes):
    registro = {
        "provedor": "provedor-ficticio",
        "modelo": "modelo-ficticio",
        "endpoint": "https://exemplo.invalid/v1",
        "nao_treina": True,
        "retencao_zero_aprovada": True,
        "retencao_dias": 0,
        "dpa_assinado": True,
        "mecanismo_transferencia": "clausulas-padrao-anpd",
        "subprocessadores": [],
        "regiao": "exemplo",
        "exclusao_solicitavel": True,
        "byok": False,
        "fonte": "documento-ficticio",
        "revisado_em": HOJE,
    }
    registro.update(ajustes)
    return registro


class TestMinimizarPrompt(unittest.TestCase):
    def test_redige_identificadores_sem_devolver_valor(self):
        cpf = ".".join(["123", "456", "789"]) + "-" + "09"
        email = "pessoa" + "@" + "exemplo.invalid"
        texto, achados = priv.minimizar_prompt(f"contato {cpf} e {email}")
        self.assertNotIn(cpf, texto)
        self.assertNotIn(email, texto)
        self.assertIn("[CPF]", texto)
        self.assertIn("[EMAIL]", texto)
        self.assertEqual(achados, {"cpf": 1, "email": 1})

    def test_redige_telefone_e_cartao(self):
        telefone = "(" + "11" + ") " + "98765" + "-" + "4321"
        cartao = " ".join(["4111", "1111", "1111", "1111"])
        texto, achados = priv.minimizar_prompt(f"{telefone} {cartao}")
        self.assertNotIn(telefone, texto)
        self.assertNotIn(cartao, texto)
        self.assertEqual(achados, {"telefone": 1, "cartao": 1})

    def test_redige_cpf_e_celular_sem_mascara(self):
        cpf_puro = "".join(["123", "456", "789", "09"])
        celular = "".join(["11", "9", "8765", "4321"])
        texto, achados = priv.minimizar_prompt(f"{cpf_puro} e {celular}")
        self.assertNotIn(cpf_puro, texto)
        self.assertNotIn(celular, texto)
        self.assertEqual(achados, {"cpf": 1, "telefone": 1})

    def test_texto_limpo_passa_intacto(self):
        texto, achados = priv.minimizar_prompt("resuma o projeto ficticio")
        self.assertEqual(texto, "resuma o projeto ficticio")
        self.assertEqual(achados, {})

    def test_tipo_invalido(self):
        with self.assertRaises(TypeError):
            priv.minimizar_prompt(None)


class TestChecklistProvedor(unittest.TestCase):
    def test_registro_completo_aprova(self):
        self.assertEqual(priv.pendencias_provedor(registro_aprovado(), HOJE), [])

    def test_campo_ausente_bloqueia(self):
        registro = registro_aprovado()
        del registro["dpa_assinado"]
        pendencias = priv.pendencias_provedor(registro, HOJE)
        self.assertTrue(any("dpa_assinado" in p for p in pendencias))

    def test_sem_zdr_ou_com_retencao_bloqueia(self):
        for ajustes in (
            {"retencao_zero_aprovada": False},
            {"retencao_dias": 30},
            {"nao_treina": False},
            {"mecanismo_transferencia": "nenhum"},
            {"subprocessadores": "desconhecido"},
        ):
            with self.subTest(ajustes=ajustes):
                self.assertTrue(
                    priv.pendencias_provedor(registro_aprovado(**ajustes), HOJE)
                )

    def test_revisao_vencida_ou_futura_bloqueia(self):
        vencida = registro_aprovado(
            revisado_em=HOJE - timedelta(days=priv.VALIDADE_REVISAO_DIAS + 1)
        )
        futura = registro_aprovado(revisado_em=HOJE + timedelta(days=1))
        self.assertTrue(priv.pendencias_provedor(vencida, HOJE))
        self.assertTrue(priv.pendencias_provedor(futura, HOJE))

    def test_byok_exige_titular_da_conta(self):
        self.assertTrue(
            priv.pendencias_provedor(registro_aprovado(byok=True), HOJE)
        )
        aprovado = registro_aprovado(byok=True, titular_conta_byok="cliente")
        self.assertEqual(priv.pendencias_provedor(aprovado, HOJE), [])

    def test_tipos_invalidos_bloqueiam_sem_quebrar(self):
        for ajustes in (
            {"retencao_dias": False},
            {"provedor": "   "},
            {"subprocessadores": [""]},
            {"byok": "sim"},
            {"revisado_em": datetime(2026, 12, 16)},
        ):
            with self.subTest(ajustes=ajustes):
                self.assertTrue(
                    priv.pendencias_provedor(registro_aprovado(**ajustes), HOJE)
                )
        sem_byok = registro_aprovado()
        del sem_byok["byok"]
        self.assertTrue(priv.pendencias_provedor(sem_byok, HOJE))


class TestDecidirEnvio(unittest.TestCase):
    def test_sensivel_nunca_vai(self):
        decisao = priv.decidir_envio(
            "sensivel", "texto ficticio", registro_aprovado(), HOJE
        )
        self.assertFalse(decisao["permitido"])

    def test_pessoal_so_com_provedor_aprovado_e_minimizado(self):
        cpf = ".".join(["123", "456", "789"]) + "-" + "09"
        sem_registro = priv.decidir_envio("pessoal", cpf, None, HOJE)
        self.assertFalse(sem_registro["permitido"])
        com_registro = priv.decidir_envio(
            "pessoal", cpf, registro_aprovado(), HOJE
        )
        self.assertTrue(com_registro["permitido"])
        self.assertNotIn(cpf, com_registro["texto_minimizado"])
        self.assertEqual(com_registro["achados"], {"cpf": 1})

    def test_sintetico_permitido_minimizado(self):
        decisao = priv.decidir_envio("sintetico", "caso ficticio", None, HOJE)
        self.assertTrue(decisao["permitido"])

    def test_classe_desconhecida_bloqueia(self):
        decisao = priv.decidir_envio("outra", "texto", registro_aprovado(), HOJE)
        self.assertFalse(decisao["permitido"])


class TestDocumento(unittest.TestCase):
    def test_checklist_e_minimizacao_no_documento(self):
        texto = (ROOT / "knowledge/conformidade/ia-privacidade.md").read_text(
            encoding="utf-8"
        )
        for campo in priv.CAMPOS_OBRIGATORIOS:
            with self.subTest(campo=campo):
                self.assertIn(f"`{campo}`", texto)
        for trecho in ("VTX-150", "fail-closed", "BYOK", "Sensível não vai"):
            self.assertIn(trecho, texto)

    def test_index_e_roteamento(self):
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(conformidade/ia-privacidade.md)", index)
        roteamento = json.loads(
            (ROOT / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        caminhos = [d["caminho"] for d in roteamento["documentos"]]
        self.assertIn("knowledge/conformidade/ia-privacidade.md", caminhos)
        esperados = [i["esperado"] for i in roteamento["intencoes"]]
        self.assertIn("knowledge/conformidade/ia-privacidade.md", esperados)


if __name__ == "__main__":
    unittest.main()
