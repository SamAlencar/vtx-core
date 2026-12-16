"""VTX-291: registro LGPD por projeto verificavel e fail-closed."""

import copy
import subprocess
import sys
import unittest
from pathlib import Path

import yaml
from scripts.validar_registro_lgpd import CHECKLIST_ENTREGA, validar

RAIZ = Path(__file__).resolve().parents[1]
EXEMPLO = RAIZ / "docs/evidencias/vtx-291-registro-sintetico.yaml"
GUIA = RAIZ / "knowledge/seguranca/lgpd-por-projeto.md"


def carregar_exemplo() -> dict:
    return yaml.safe_load(EXEMPLO.read_text(encoding="utf-8"))


class TestRegistroLgpd(unittest.TestCase):
    def test_exemplo_sintetico_e_valido_e_cobre_o_aceite(self):
        dados = carregar_exemplo()
        self.assertEqual(validar(dados), [])
        self.assertEqual(len(dados["registros"]), 3)
        for registro in dados["registros"]:
            with self.subTest(registro=registro["id"]):
                self.assertTrue(registro["finalidade"])
                self.assertIn(registro["base_legal"]["artigo"], (7, 11, 14))
                self.assertTrue(registro["retencao"]["prazo_ou_evento"])
                self.assertTrue(registro["acesso"])
        self.assertEqual(set(dados["checklist_entrega"]), set(CHECKLIST_ENTREGA))

    def test_cli_aceita_exemplo_e_reprova_arquivo_inexistente(self):
        ok = subprocess.run(
            [sys.executable, "scripts/validar_registro_lgpd.py", str(EXEMPLO)],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("Registro LGPD valido", ok.stdout)
        ausente = subprocess.run(
            [sys.executable, "scripts/validar_registro_lgpd.py", "nao-existe.yaml"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ausente.returncode, 1)

    def test_finalidade_generica_e_placeholder_reprovam(self):
        dados = carregar_exemplo()
        dados["registros"][0]["finalidade"] = "melhorar o servico"
        self.assertTrue(any("finalidade generica" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["projeto"]["controlador"] = "[controlador]"
        self.assertTrue(any("placeholder" in erro for erro in validar(dados)))

    def test_base_legal_incompativel_com_classe_reprova(self):
        dados = carregar_exemplo()
        dados["registros"][2]["base_legal"] = {
            "hipotese": "execucao_contrato",
            "artigo": 7,
            "decisao_controlador": "decisao simulada do controlador ficticio",
        }
        erros = validar(dados)
        self.assertTrue(any("incompativel com a classe 'sensivel'" in erro for erro in erros))

    def test_legitimo_interesse_sem_balanceamento_e_consentimento_sem_revogacao(self):
        dados = carregar_exemplo()
        dados["registros"][0]["base_legal"]["hipotese"] = "legitimo_interesse"
        self.assertTrue(any("balanceamento" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        del dados["registros"][2]["base_legal"]["revogacao"]
        self.assertTrue(any("revogacao" in erro for erro in validar(dados)))

    def test_retencao_indefinida_e_sem_evento_reprova(self):
        for prazo in ("indefinido", "para sempre", "quando der"):
            with self.subTest(prazo=prazo):
                dados = carregar_exemplo()
                dados["registros"][0]["retencao"]["prazo_ou_evento"] = prazo
                self.assertTrue(any("prazo_ou_evento" in erro or "indefinida" in erro for erro in validar(dados)))

    def test_acesso_generico_e_agente_em_producao_sem_excecao_reprovam(self):
        dados = carregar_exemplo()
        dados["registros"][0]["acesso"][0]["funcao"] = "equipe"
        self.assertTrue(any("funcao generica" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["acesso"].append(
            {
                "funcao": "agente_ia",
                "ambiente": "producao",
                "operacoes": ["consulta"],
                "justificativa": "consulta de conteudo real pelo agente",
            }
        )
        self.assertTrue(any("exige excecao" in erro for erro in validar(dados)))
        dados["registros"][0]["acesso"][-1]["excepcional"] = {
            "justificativa": "incidente simulado com escopo minimo",
            "escopo": "somente metadados da conta ficticia afetada",
            "janela": "janela simulada de uma hora",
            "responsavel": "suporte_operacao",
            "trilha_auditoria": "registro opaco do acesso excepcional simulado",
            "aprovacao": "aprovacao simulada registrada",
        }
        self.assertEqual(validar(dados), [])

    def test_transferencia_internacional_sem_mecanismo_reprova(self):
        dados = carregar_exemplo()
        dados["registros"][0]["sistemas"][0]["pais"] = "US"
        self.assertTrue(any("transferencia_mecanismo" in erro for erro in validar(dados)))

    def test_checklist_pendente_ou_incompleto_bloqueia_entrega(self):
        dados = carregar_exemplo()
        dados["checklist_entrega"]["isolamento_testado"] = {"status": "pendente"}
        self.assertTrue(any("bloqueia a entrega" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        del dados["checklist_entrega"]["direitos_titular"]
        self.assertTrue(any("item ausente: direitos_titular" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["checklist_entrega"]["logs_sanitizados"] = {"status": "nao_aplicavel"}
        self.assertTrue(any("justificativa" in erro for erro in validar(dados)))

    def test_dado_pessoal_real_no_registro_reprova(self):
        dados = carregar_exemplo()
        dados["registros"][0]["evidencia"] = "contato de exemplo pessoa@exemplo.com"
        self.assertTrue(any("dado pessoal real" in erro for erro in validar(dados)))

    def test_id_duplicado_e_linha_duplicada_reprovam(self):
        dados = carregar_exemplo()
        copia = copy.deepcopy(dados["registros"][0])
        dados["registros"].append(copia)
        erros = validar(dados)
        self.assertTrue(any("id duplicado" in erro for erro in erros))
        self.assertTrue(any("categoria/finalidade duplicada" in erro for erro in erros))

    def test_contornos_de_texto_livre_e_checklist_reprovam(self):
        # Funcao restrita escrita em texto livre nao contorna a regra de producao,
        # nem com operacao destrutiva em vez de consulta/exportacao.
        for funcao, operacoes in (
            ("agente de IA", ["consulta"]),
            ("desenvolvedor", ["eliminacao"]),
            ("agente_ia", ["eliminacao", "compartilhamento"]),
            ("quality assurance", ["alteracao"]),
        ):
            with self.subTest(funcao=funcao):
                dados = carregar_exemplo()
                dados["registros"][0]["acesso"].append(
                    {
                        "funcao": funcao,
                        "ambiente": "producao",
                        "operacoes": operacoes,
                        "justificativa": "acesso direto a dados reais em producao",
                    }
                )
                self.assertTrue(any("exige excecao" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["acesso"][0]["funcao"] = "todos os operadores"
        self.assertTrue(any("funcao generica" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["direitos_titular"]["responsavel_funcao"] = "todos"
        self.assertTrue(any("responsavel_funcao generica" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["projeto"]["controlador"] = "<preencher controlador> TODO"
        self.assertTrue(any("placeholder" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["evidencia"] = "titular 12345678901 conferido no desenho"
        self.assertTrue(any("dado pessoal real" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["retencao"]["prazo_ou_evento"] = "0 dias"
        self.assertTrue(any("prazo_ou_evento deve ser positivo" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["finalidade"] = (
            "melhorar o servico para todos os usuarios da plataforma sempre"
        )
        self.assertTrue(any("finalidade generica" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        dados["registros"][0]["base_legal"]["artigo"] = 7.0
        self.assertTrue(any("artigo deve ser inteiro" in erro for erro in validar(dados)))
        dados = carregar_exemplo()
        for item in dados["checklist_entrega"]:
            dados["checklist_entrega"][item] = {
                "status": "nao_aplicavel",
                "justificativa": "nao se aplica a este projeto simulado",
            }
        self.assertTrue(any("nao pode ser nao_aplicavel" in erro for erro in validar(dados)))

    def test_guia_aponta_validador_e_exemplo(self):
        texto = GUIA.read_text(encoding="utf-8")
        self.assertIn("scripts/validar_registro_lgpd.py", texto)
        self.assertIn("vtx-291-registro-sintetico.yaml", texto)
        self.assertIn("tests/test_registro_lgpd.py", texto)


if __name__ == "__main__":
    unittest.main()
