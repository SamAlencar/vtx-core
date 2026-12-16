import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/orquestracao-cursor.md"
FLUXOS = ROOT / "knowledge/processos/fluxos"

# Tipo principal da triagem -> documento do fluxo.
TIPOS = {
    "sistema-web-saas": "sistema-web-saas.md",
    "app-mobile": "app-mobile.md",
    "api-integracoes": "api-integracoes.md",
    "site-landing-page": "site-landing-page.md",
    "manutencao-evolucao": "manutencao-evolucao.md",
    "mvp-poc": "mvp-poc.md",
    "agente-ia": "agente-ia.md",
}

PAPEIS = (
    "orquestrador",
    "produto",
    "arquiteto",
    "dev-backend",
    "dev-frontend-mobile",
    "qa",
    "devops-sre",
    "especialistas",
    "revisor",
)

ESTADOS = (
    "triagem",
    "pronto",
    "em-execucao",
    "em-revisao",
    "bloqueado",
    "aguardando-aprovacao",
    "concluido",
)


class TestOrquestracaoCursor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_cada_fluxo_tem_label_tipo_e_link(self):
        for tipo, arquivo in TIPOS.items():
            with self.subTest(tipo=tipo):
                self.assertTrue((FLUXOS / arquivo).exists(), arquivo)
                self.assertIn(f"`tipo:{tipo}`", self.texto)
                self.assertIn(f"`modulo:{tipo}`", self.texto)
                self.assertIn(f"(fluxos/{arquivo})", self.texto)

    def test_triagem_e_entrevista_como_etapas_transversais(self):
        self.assertIn("(fluxos/triagem.md)", self.texto)
        self.assertIn("(fluxos/entrevista-cliente.md)", self.texto)

    def test_papeis_tem_label_e_agente(self):
        for papel in PAPEIS:
            with self.subTest(papel=papel):
                self.assertIn(f"`papel:{papel}`", self.texto)
                self.assertTrue((ROOT / "agents" / f"{papel}.md").exists())

    def test_estados_e_aprovacao(self):
        for estado in ESTADOS:
            with self.subTest(estado=estado):
                self.assertIn(f"`estado:{estado}`", self.texto)
        for nivel in ("a0", "a1", "a2"):
            self.assertIn(f"`aprovacao:{nivel}`", self.texto)

    def test_regras_de_orquestracao(self):
        for trecho in (
            "WIP = 1 por agente",
            "Produtor não revisa nem mescla o próprio PR",
            "veredito na HEAD final exata",
            "bloqueador e dono nomeados",
            "tarefas concluídas com evidência",
        ):
            self.assertIn(trecho, self.texto)

    def test_exercicio_sintetico_cobre_casos(self):
        secao = self.texto.split("## 5. Exercício sintético", 1)[1]
        for caso in (
            "SaaS com integração",
            "Hotfix em produção",
            "Validar ideia",
            "Assistente no produto",
            "Pedido sem aceite",
        ):
            self.assertIn(caso, secao)

    def test_links_internos_existem(self):
        for alvo in re.findall(r"\]\(([^)#]+)\)", self.texto):
            if alvo.startswith("http"):
                continue
            with self.subTest(alvo=alvo):
                self.assertTrue((DOC.parent / alvo).resolve().exists(), alvo)

    def test_index_e_roteamento_apontam_o_documento(self):
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(processos/orquestracao-cursor.md)", index)
        roteamento = (ROOT / "knowledge/roteamento.json").read_text(
            encoding="utf-8"
        )
        self.assertIn("knowledge/processos/orquestracao-cursor.md", roteamento)


if __name__ == "__main__":
    unittest.main()
