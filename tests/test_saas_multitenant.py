"""Contrato documental da VTX-156 (SaaS multi-inquilino).

O comportamento da política é provado pelos testes Vitest do template
(templates/web-next/tests/unit/multitenant-politica.test.ts); aqui se
confere que documento, código, índice e roteamento contam a mesma
história e que os limites fora do aceite continuam nomeados.
"""

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/saas-multitenant-auth.md"
POLITICA = RAIZ / "templates/web-next/src/multitenant/politica.ts"
TESTE_TS = RAIZ / "templates/web-next/tests/unit/multitenant-politica.test.ts"


class TestSaasMultitenant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = DOC.read_text(encoding="utf-8")
        cls.politica = POLITICA.read_text(encoding="utf-8")
        cls.teste_ts = TESTE_TS.read_text(encoding="utf-8")

    def test_papeis_e_acoes_da_matriz(self):
        for termo in ("dono", "colega", "contratante"):
            self.assertIn(termo, self.doc)
            self.assertIn(f'"{termo}"', self.politica)
        for acao in (
            "projeto.ler",
            "projeto.editar",
            "projeto.comentar",
            "membro.convidar",
            "membro.remover",
            "organizacao.administrar",
        ):
            self.assertIn(acao, self.doc)
            self.assertIn(f'"{acao}"', self.politica)

    def test_isolamento_e_convite_nomeados(self):
        for termo in (
            "organizacao_id",
            "enable row level security",
            "auth.uid()",
            "tokenHash",
            "emailConvidado",
            "membros_projetos",
            "membros_disciplinas",
            "expirado",
            "revogado",
            "papel_excede_convidante",
            "último dono",
            "PKCE",
        ):
            self.assertIn(termo, self.doc)
        for motivo in (
            "expirado",
            "usado",
            "revogado",
            "papel_excede_convidante",
            "email_divergente",
            "token_invalido",
        ):
            self.assertIn(f'"{motivo}"', self.politica)
            self.assertIn(motivo, self.teste_ts)

    def test_teste_ts_cobre_isolamento_entre_inquilinos(self):
        self.assertIn("isolamento entre inquilinos", self.teste_ts)
        self.assertIn("org-b", self.teste_ts)
        self.assertIn("contratante", self.teste_ts)

    def test_limites_fora_do_aceite_continuam_nomeados(self):
        # OAuth/convite reais e migração em banco do piloto não são
        # declarados prontos: seguem como itens abertos do checklist.
        self.assertIn("- [ ] OAuth Google e convite por e-mail reais", self.doc)
        self.assertIn("- [ ] Migração RLS aplicada em banco real", self.doc)
        self.assertIn("- [x] Modelo de permissões", self.doc)
        self.assertIn("- [x] Testes de isolamento entre inquilinos", self.doc)

    def test_index_e_roteamento_apontam_o_documento(self):
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("engenharia/saas-multitenant-auth.md", indice)
        roteamento = json.loads(
            (RAIZ / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        caminhos = {
            entrada["caminho"]
            for chave in ("documentos", "fora_roteamento")
            for entrada in roteamento.get(chave, [])
        }
        self.assertIn("knowledge/engenharia/saas-multitenant-auth.md", caminhos)


if __name__ == "__main__":
    unittest.main()
