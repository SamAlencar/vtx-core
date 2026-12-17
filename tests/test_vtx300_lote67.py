"""VTX-300 lote 67: metadado sensível, campo extra e YAML duplicado.

Sondagem adversarial sintética sobre o validador mesclado: chave YAML
duplicada escondia registro/maturidade (última vencia em silêncio),
campo extra e segredo/dado pessoal em metadado livre passavam, valor
inválido de enum era ecoado sem sanitização no achado, referência ao
próprio catálogo ou a arquivo de segredo contava como evidência e
recurso adotado com caixa divergente escapava da licença declarada.
Nenhum registro vigente é promovido ou alterado; os 10 bloqueados da
A2-2026-003/tarefas donas seguem intactos.
"""
import importlib.util
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "validar_catalogo", ROOT / "scripts" / "validar_catalogo.py"
)
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

HOJE = date(2026, 12, 17)
SEGREDO = "ghp_" + "sintetico" * 4


def registro(**kw):
    item = {
        "caminho": "knowledge/a.md",
        "tipo": "guia",
        "maturidade": "validado",
        "proprietario": "equipe",
        "revisado_em": "2026-12-01",
        "revisar_em_dias": 90,
        "evidencia": "teste sintético referenciado",
        "referencias": ["knowledge/evidencia.md"],
    }
    item.update(kw)
    return item


class Lote67Test(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge" / "a.md").write_text("a", encoding="utf-8")
        (self.root / "knowledge" / "evidencia.md").write_text(
            "e", encoding="utf-8"
        )
        (self.root / "knowledge" / "catalogo.yaml").write_text(
            "documentos: []\n", encoding="utf-8"
        )
        (self.root / ".env").write_text("X=1\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def erros(self, item, catalogo=None):
        # evidencia.md é documento da knowledge sem registro próprio:
        # o achado esperado dele é filtrado para isolar o registro.
        catalogo = catalogo or {"documentos": [item]}
        return [
            erro
            for erro in vc.validar_documentos(
                catalogo, root=self.root, hoje=HOJE
            )
            if "evidencia.md: sem registro" not in erro
        ]

    def test_registro_valido_sem_achado(self):
        self.assertEqual(self.erros(registro()), [])

    def test_campo_extra_e_segredo_em_metadado_recusados_sem_eco(self):
        for item in (
            registro(token=SEGREDO),
            registro(evidencia=f"token={SEGREDO}"),
            registro(proprietario="pessoa@exemplo.com"),
            registro(
                uso={
                    "classe": "operacional",
                    "carga": "sob_demanda",
                    "criterio": f"senha={SEGREDO}",
                    "quando": "x",
                    "nao_carregar_por_padrao": "x",
                }
            ),
            registro(
                uso={
                    "classe": "operacional",
                    "carga": "sob_demanda",
                    "criterio": "x",
                    "quando": "x",
                    "nao_carregar_por_padrao": "x",
                    "extra": "y",
                }
            ),
        ):
            erros = self.erros(item)
            self.assertTrue(erros, item)
            self.assertNotIn(SEGREDO, "\n".join(erros))
        raiz = {"documentos": [registro()], "extra": SEGREDO}
        erros = self.erros(registro(), catalogo=raiz)
        self.assertTrue(any("raiz" in erro for erro in erros))
        self.assertNotIn(SEGREDO, "\n".join(erros))

    def test_enum_invalido_nao_e_ecoado(self):
        erros = self.erros(registro(maturidade=f"validado\n{SEGREDO}"))
        self.assertTrue(any("maturidade inválida" in erro for erro in erros))
        self.assertNotIn(SEGREDO, "\n".join(erros))
        self.assertNotIn("\nFAKE", "\n".join(erros))

    def test_referencia_catalogo_ou_segredo_nao_e_evidencia(self):
        for referencia in ("knowledge/catalogo.yaml", ".env"):
            erros = self.erros(registro(referencias=[referencia]))
            self.assertTrue(
                any("não é evidência verificável" in erro for erro in erros),
                referencia,
            )

    def test_yaml_chave_duplicada_recusada_sem_eco(self):
        for texto in (
            "documentos: []\ndocumentos: []\n",
            "documentos:\n  - caminho: knowledge/a.md\n"
            "    maturidade: rascunho\n    maturidade: validado\n",
        ):
            with self.assertRaises(ValueError):
                vc.carregar_yaml_estrito(texto)
        self.assertEqual(
            vc.carregar_yaml_estrito("documentos: []\n"), {"documentos": []}
        )

    def test_recurso_adotado_exige_licenca_e_status_exato(self):
        base = {
            "id": "r1",
            "nome": "Recurso sintético",
            "link": "https://exemplo.invalid",
            "licenca": "sem licença",
            "status": "adotado",
            "uso_agentes": "uso",
            "riscos": "risco",
            "responsavel": "equipe",
            "revisado_em": "2026-12-01",
        }
        for status in ("adotado", "adotado com restrições", "Adotado"):
            self.assertTrue(vc.validar([dict(base, status=status)]), status)
        self.assertEqual(
            vc.validar([dict(base, licenca="MIT")]), []
        )
        self.assertTrue(vc.validar(["não-objeto"]))
        self.assertTrue(vc.validar([dict(base, id=["x"])]))
        self.assertTrue(
            vc.validar([dict(base, licenca="MIT", link="javascript:x")])
        )

    def test_recurso_todo_campo_livre_recusa_sensivel_sem_eco(self):
        # Regressão do revisor: link/licenca/uso_agentes/riscos não
        # passavam pela verificação (só nome/responsavel), e o mesmo
        # mecanismo alcançava revisado_em textual, campo extra e
        # valor aninhado de campo opcional.
        base = {
            "id": "r1",
            "nome": "Recurso sintético",
            "link": "https://exemplo.invalid",
            "licenca": "MIT",
            "status": "adotado",
            "uso_agentes": "uso",
            "riscos": "risco",
            "responsavel": "equipe",
            "revisado_em": "2026-12-01",
        }
        self.assertEqual(vc.validar([base]), [])
        variantes = (
            dict(base, link=f"https://exemplo.invalid/?token={SEGREDO}"),
            dict(base, licenca=f"MIT {SEGREDO}"),
            dict(base, uso_agentes="contato pessoa@exemplo.com"),
            dict(base, riscos=f"senha={SEGREDO}"),
            dict(base, revisado_em=SEGREDO),
            dict(base, token=SEGREDO),
            dict(base, auditoria={"nota": f"Bearer {SEGREDO}"}),
            dict(base, link="https://exemplo.invalid/\u200b"),
            dict(base, licenca="MIT\u202e"),
            dict(base, uso_agentes="123.456.789-09"),
            dict(base, riscos="-----BEGIN PRIVATE KEY-----"),
            dict(base, **{SEGREDO: "x"}),
        )
        for recurso in variantes:
            erros = vc.validar([recurso])
            self.assertTrue(erros, recurso)
            self.assertNotIn(SEGREDO, "\n".join(erros))
            self.assertNotIn("pessoa@exemplo.com", "\n".join(erros))

    def test_variantes_do_mesmo_mecanismo_sem_eco_nem_sobrebloco(self):
        # Segunda correção do revisor: segredo partido por invisível
        # fora de Cc/Cf, atribuição em outra grafia, documento sem
        # formatação, e-mail ofuscado, campo de credencial opaco,
        # licença não declarada em outra grafia e referência com
        # controle ecoando o segredo reconstruído.
        base = {
            "id": "r1",
            "nome": "Recurso sintético",
            "link": "https://exemplo.invalid",
            "licenca": "MIT",
            "status": "adotado",
            "uso_agentes": "uso",
            "riscos": "risco",
            "responsavel": "equipe",
            "revisado_em": "2026-12-01",
        }
        variantes = (
            dict(base, riscos="secretKey: valor-sintetico-123"),
            dict(base, riscos="accessToken: valor-sintetico-123"),
            dict(base, riscos="Authorization: Token abcdefgh12345678"),
            dict(base, riscos="-----begin private key-----"),
            dict(base, riscos="documento 52998224725"),
            dict(base, riscos="documento 529 982 247 25"),
            dict(base, riscos="pessoa [at] exemplo.com"),
            dict(base, riscos="pessoa arroba exemplo.com"),
            dict(base, riscos="ghp_\ufe0f" + "sintetico" * 4),
            dict(base, riscos="ghp_\u034f" + "sintetico" * 4),
            dict(base, credencial="valor-opaco-123456"),
            dict(base, licenca="N/A"),
            dict(base, licenca="não informada"),
            dict(base, licenca="desconhecido"),
        )
        for recurso in variantes:
            erros = vc.validar([recurso])
            self.assertTrue(erros, recurso)
            self.assertNotIn(SEGREDO, "\n".join(erros))
        # Prosa legítima não dispara: token como substantivo e
        # número de 11 dígitos sem dígito verificador de CPF.
        self.assertEqual(
            vc.validar([dict(base, riscos="token dedicado aguardando")]),
            [],
        )
        self.assertEqual(
            vc.validar([dict(base, riscos="token_count habilitado")]), []
        )
        self.assertEqual(
            vc.validar([dict(base, riscos="pedido 12345678901")]), []
        )
        erros = self.erros(
            registro(referencias=["ghp_\x00" + "sintetico" * 4])
        )
        self.assertTrue(erros)
        self.assertNotIn(SEGREDO, "\n".join(erros))
        with self.assertRaises(ValueError) as ctx:
            vc.carregar_yaml_estrito(f"documentos: [{SEGREDO}\n")
        self.assertNotIn(SEGREDO, str(ctx.exception))

    def test_catalogo_vigente_e_bloqueados_intactos(self):
        catalogo = vc.carregar_yaml_estrito(
            (ROOT / "knowledge" / "catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        pendentes = [
            item for item in documentos if item.get("curadoria") == "pendente"
        ]
        self.assertEqual(len(documentos), 144)
        self.assertEqual(len(pendentes), 10)
        self.assertEqual(len(documentos) - len(pendentes), 134)
        erros = vc.validar_documentos(catalogo, root=ROOT, hoje=HOJE)
        self.assertEqual(erros, [])
        recursos = vc.carregar_yaml_estrito(
            (ROOT / "knowledge" / "ferramentas" / "recursos.yaml").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(vc.validar(recursos["recursos"]), [])


if __name__ == "__main__":
    unittest.main()
