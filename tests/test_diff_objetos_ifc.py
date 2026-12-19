"""Testes do diff semântico da camada de objetos IFC (VTX-152, parte 2).

Contrato puro: não precisa de IfcOpenShell, roda em qualquer ambiente.
Os snapshots são sintéticos e nomeados como tal; modelo real do
tek-catalog/tek-model é a parte 3 da VTX-152.
"""
import copy
import unittest

from vtx_ifc.diff_objetos import _erro, diferenca, valor_json_valido


def objeto(gid, nome="Parede", **kw):
    base = {
        "globalid": gid, "classe": "IfcWall", "nome": nome, "tipo": None,
        "psets": {"Pset_WallCommon": {"IsExternal": True}}, "qtos": {},
        "materiais": ["Bloco"], "andar": {"globalid": "andar1", "nome": "Terreo"},
        "grupos": [],
    }
    base.update(kw)
    return base


class TestDiferenca(unittest.TestCase):
    def test_sem_mudanca_tudo_inalterado(self):
        antes = [objeto("a"), objeto("b")]
        d = diferenca(antes, copy.deepcopy(antes))
        self.assertEqual(d["erros"], [])
        self.assertEqual((d["adicionados"], d["removidos"], d["alterados"]), ([], [], []))
        self.assertEqual(d["inalterados"], 2)
        self.assertEqual(d["destaque"], {"adicionados": [], "removidos": [], "alterados": []})

    def test_alterado_lista_campos_na_ordem_do_contrato(self):
        antes = [objeto("a"), objeto("b")]
        depois = copy.deepcopy(antes)
        depois[0]["andar"] = {"globalid": "andar2", "nome": "Pav 2"}
        depois[0]["nome"] = "Parede editada"
        depois[0]["psets"]["Pset_WallCommon"]["IsExternal"] = False
        d = diferenca(antes, depois)
        self.assertEqual(d["erros"], [])
        self.assertEqual(len(d["alterados"]), 1)
        self.assertEqual(d["alterados"][0]["globalid"], "a")
        self.assertEqual(d["alterados"][0]["campos"], ["nome", "psets", "andar"])
        self.assertEqual(d["alterados"][0]["objeto"], depois[0])
        self.assertEqual(d["inalterados"], 1)
        self.assertEqual(d["destaque"]["alterados"], ["a"])

    def test_adicionado_e_removido_ordenados(self):
        antes = [objeto("b"), objeto("a")]
        depois = [objeto("c"), objeto("a"), objeto("d")]
        d = diferenca(antes, depois)
        self.assertEqual(d["adicionados"], ["c", "d"])
        self.assertEqual(d["removidos"], ["b"])
        self.assertEqual(d["inalterados"], 1)
        self.assertEqual(d["destaque"]["adicionados"], ["c", "d"])
        self.assertEqual(d["destaque"]["removidos"], ["b"])

    def test_campo_somente_leitura_mudado_aparece_no_diff(self):
        # O diff mostra; quem recusa aplicar é objetos.aplicar (campo_somente_leitura).
        antes = [objeto("a")]
        depois = [objeto("a", materiais=["Outro"])]
        d = diferenca(antes, depois)
        self.assertEqual(d["alterados"][0]["campos"], ["materiais"])

    def test_snapshot_malformado_nao_devolve_diff_parcial(self):
        casos = [
            ("não-lista", "x", []),
            ("item não-objeto", [42], []),
            ("globalid vazio", [objeto("")], []),
            ("globalid duplicado", [objeto("a"), objeto("a")], []),
            ("campo desconhecido", [objeto("a", cor="azul")], []),
            ("campo ausente", [{k: v for k, v in objeto("a").items() if k != "psets"}], []),
            ("erro no depois", [objeto("a")], [objeto("a"), objeto("a")]),
        ]
        for nome, antes, depois in casos:
            with self.subTest(nome):
                d = diferenca(antes, depois)
                self.assertTrue(d["erros"], nome)
                self.assertEqual((d["adicionados"], d["removidos"], d["alterados"]), ([], [], []))
                self.assertEqual(d["inalterados"], 0)

    def test_valor_fora_do_tipo_do_snapshot_recusa_sem_diff_parcial(self):
        # Endurecimento 2026-12-17: antes, cada caso abaixo passava como
        # "alterado" e só quebrava (ou era ignorado) na volta ao IFC.
        casos = [
            ("psets em texto", objeto("a", psets="Pset_WallCommon")),
            ("nome numérico", objeto("a", nome=123)),
            ("nome booleano", objeto("a", nome=True)),
            ("classe nula", objeto("a", classe=None)),
            ("classe sem prefixo Ifc", objeto("a", classe="Parede")),
            ("materiais em objeto", objeto("a", materiais={"Bloco": True})),
            ("material numérico", objeto("a", materiais=[42])),
            ("andar em texto", objeto("a", andar="Terreo")),
            ("andar com chave extra", objeto("a", andar={"globalid": "andar1", "cor": "azul"})),
            ("tipo numérico", objeto("a", tipo=42)),
            ("qtos em lista", objeto("a", qtos=[])),
            ("grupos em objeto", objeto("a", grupos={"globalid": "g1"})),
            ("grupo repetido", objeto("a", grupos=[{"globalid": "g1"}, {"globalid": "g1"}])),
            ("valor de pset aninhado", objeto("a", psets={"P": {"X": {"aninhado": 1}}})),
            ("valor de pset NaN", objeto("a", psets={"P": {"X": float("nan")}})),
            ("valor de pset infinito", objeto("a", psets={"P": {"X": float("inf")}})),
            ("propriedade id escondida", objeto("a", psets={"P": {"id": 7}})),
            ("globalid com espaço", objeto("a b")),
        ]
        for nome, depois in casos:
            with self.subTest(nome):
                d = diferenca([objeto("a")], [depois])
                self.assertTrue(d["erros"], nome)
                self.assertEqual((d["adicionados"], d["removidos"], d["alterados"]), ([], [], []))
                self.assertEqual(d["inalterados"], 0)

    def test_tipo_json_distinto_aparece_no_diff(self):
        # 1 (inteiro), 1.0 (real) e True (booleano) são valores IFC
        # distintos; o == do Python escondia a edição.
        for antes_v, depois_v in ((1, True), (1, 1.0), (0, False)):
            with self.subTest(antes=antes_v, depois=depois_v):
                antes = [objeto("a", psets={"P": {"X": antes_v}})]
                depois = [objeto("a", psets={"P": {"X": depois_v}})]
                d = diferenca(antes, depois)
                self.assertEqual(d["erros"], [])
                self.assertEqual(d["alterados"][0]["campos"], ["psets"])

    def test_valores_validos_da_extracao_nao_geram_erro(self):
        obj = objeto(
            "a", nome=None, tipo={"globalid": "tipo1", "nome": None},
            psets={"P": {"Texto": "x", "Real": 1.5, "Lista": [1, "dois"], "Nulo": None}},
            materiais=["Bloco", None], andar=None,
            grupos=[{"globalid": "g1", "nome": "Fachada"}],
        )
        d = diferenca([obj], [copy.deepcopy(obj)])
        self.assertEqual(d["erros"], [])
        self.assertEqual(d["inalterados"], 1)

    def test_grupos_reordenados_nao_sao_edicao(self):
        # Pós-condição/semântica 2026-12-17: grupo é relação de conjunto;
        # reordenar a lista destacava o elemento no diff visual e enviava
        # objeto sem mudança real para a volta ao IFC.
        grupos = [{"globalid": "g1", "nome": "A"}, {"globalid": "g2", "nome": "B"}]
        antes = [objeto("a", grupos=grupos)]
        depois = [objeto("a", grupos=list(reversed(copy.deepcopy(grupos))))]
        d = diferenca(antes, depois)
        self.assertEqual(d["erros"], [])
        self.assertEqual(d["alterados"], [])
        self.assertEqual(d["inalterados"], 1)

    def test_referencia_sem_nome_e_texto_nao_armazenavel_recusam(self):
        # Snapshot completo tem referência {globalid, nome} como extrair
        # produz; omitir nome passava como "alterado" sem mudança real.
        # NUL/surrogate isolado não é armazenável no jsonb da camada.
        casos = [
            ("andar sem nome", objeto("a", andar={"globalid": "andar1"})),
            ("grupo sem nome", objeto("a", grupos=[{"globalid": "g1"}])),
            ("nome com NUL", objeto("a", nome="Parede\x00x")),
            ("nome com surrogate", objeto("a", nome="Parede\ud800x")),
            ("valor de pset com NUL", objeto("a", psets={"P": {"X": "a\x00b"}})),
            ("nome de pset com surrogate", objeto("a", psets={"P\udfff": {"X": 1}})),
            ("material com surrogate", objeto("a", materiais=["Bloco\udfff"])),
            ("referência com NUL", objeto("a", andar={"globalid": "andar1", "nome": "T\x00"})),
        ]
        for nome, depois in casos:
            with self.subTest(nome):
                d = diferenca([objeto("a")], [depois])
                self.assertTrue(d["erros"], nome)
                self.assertEqual(d["alterados"], [])
                self.assertEqual(d["inalterados"], 0)

    def test_erro_nao_ecoa_entrada_nao_armazenavel(self):
        # O erro também é gravado na camada (jsonb/log): GlobalId ou nome
        # de campo com surrogate isolado não pode quebrar o próprio erro.
        import json

        for depois in (
            objeto("a\ud800"),
            objeto("a", **{"cor\ud800": 1}),
            objeto("a " * 100),
        ):
            with self.subTest(depois=repr(depois)[:40]):
                d = diferenca([objeto("a")], [depois])
                self.assertTrue(d["erros"])
                json.dumps(d["erros"]).encode("utf-8")  # sem surrogate ecoado
                for erro in d["erros"]:
                    self.assertNotIn("\ud800", erro["mensagem"])
                    self.assertTrue(
                        erro["globalid"] is None or len(erro["globalid"]) <= 64)

    def test_mensagem_de_erro_sanitizada(self):
        # Exceção ecoada pode trazer entrada não armazenável/gigante: a
        # mensagem gravada na camada sai sem NUL/surrogate e limitada.
        import json

        erro = _erro(None, "falha_aplicacao", "nome\ud800\x00" + "x" * 5000)
        json.dumps(erro, ensure_ascii=False).encode("utf-8")
        self.assertNotIn("\ud800", erro["mensagem"])
        self.assertNotIn("\x00", erro["mensagem"])
        self.assertLessEqual(len(erro["mensagem"]), 500)

    def test_erro_nao_ecoa_controle_ansi_nem_quebra_de_linha(self):
        # Controle ecoado forja linha de log e ANSI/bidi inverte a
        # leitura do erro gravado na camada; texto comum passa intacto.
        erro = _erro("a\nb\x1b[31m", "falha_aplicacao",
                     "linha1\nlinha2\x1b[31m\u202e fim")
        self.assertIsNone(erro["globalid"])
        for controle in ("\n", "\x1b", "\u202e"):
            self.assertNotIn(controle, erro["mensagem"])
        legitimo = _erro("abc", "valor_invalido",
                         "Parede (exemplo): valor inválido.")
        self.assertEqual(legitimo["globalid"], "abc")
        self.assertEqual(legitimo["mensagem"],
                         "Parede (exemplo): valor inválido.")

    def test_erro_nao_ecoa_controle_c1_nem_invisivel(self):
        # NEL/CSI (C1) também forjam linha/ANSI, e invisível ecoado
        # (zero-width, BOM, seletor de variação, tag, filler) esconde o
        # que entrou no erro gravado; texto comum passa intacto.
        invisiveis = ("\x85", "\x9b", "\u061c", "\u200b", "\u200e",
                      "\u2060", "\ufeff", "\u00ad", "\ufe0f",
                      "\U000e0061", "\u3164", "\u2800", "\u034f",
                      "\u17b4", "\u180b", "\u206a", "\u206f",
                      "\ufff9", "\ufffc", "\u0600", "\u06dd",
                      "\u070f", "\u0890", "\u08e2", "\U000110bd",
                      "\U00013430", "\U0001bca0", "\U0001d173",
                      "\ufff0", "\ufffe")
        for invisivel in invisiveis:
            with self.subTest(invisivel=repr(invisivel)):
                erro = _erro(f"a{invisivel}b", "falha_aplicacao",
                             f"msg{invisivel}fim")
                self.assertIsNone(erro["globalid"])
                self.assertNotIn(invisivel, erro["mensagem"])
        # Acento combinante legítimo (e + U+0301) não é invisível
        # de formato: passa intacto, sem sobrebloquear.
        legitimo = _erro("abc_$123", "valor_invalido",
                         "Parede ção — 1,5 m² (exemplo): inválido "
                         "cafe\u0301.")
        self.assertEqual(legitimo["globalid"], "abc_$123")
        self.assertEqual(legitimo["mensagem"],
                         "Parede ção — 1,5 m² (exemplo): inválido "
                         "cafe\u0301.")

    def test_inteiro_fora_da_faixa_segura_json_recusado(self):
        # Inteiro além de ±(2**53-1) perde precisão no JSON.parse do
        # visualizador: dois valores distintos virariam o mesmo número
        # e o diff aprovaria/aplicaria valor diferente do snapshot.
        limite = 2**53 - 1
        for valor in (limite + 1, -limite - 1, 10**400, [limite + 1]):
            with self.subTest(valor=str(valor)[:24]):
                self.assertFalse(valor_json_valido(valor))
                depois = [objeto("a", psets={"P": {"x": valor}})]
                d = diferenca([objeto("a")], depois)
                self.assertTrue(d["erros"])
                self.assertEqual(d["alterados"], [])
        # Controles: o limite exato e inteiro comum seguem válidos e
        # a edição dentro da faixa aparece no diff.
        for valor in (limite, -limite, 0, [limite, -limite]):
            self.assertTrue(valor_json_valido(valor))
        d = diferenca([objeto("a")],
                      [objeto("a", psets={"P": {"x": limite}})])
        self.assertEqual(d["erros"], [])
        self.assertEqual(d["alterados"][0]["campos"], ["psets"])

    def test_erro_nao_ecoa_nao_atribuido_nem_uso_privado(self):
        # Cn (não atribuído, incl. não-caractere) e Co (uso privado)
        # ecoados são glifo sem significado compartilhado: escondem o
        # que entrou no erro gravado, como invisível. Acento
        # combinante legítimo segue intacto (controle no teste acima).
        for invisivel in ("\u0378", "\ud7ff", "\U0010ffff",
                          "\ue000", "\uf8ff", "\U000f0000"):
            with self.subTest(invisivel=repr(invisivel)):
                erro = _erro(f"a{invisivel}b", "falha_aplicacao",
                             f"msg{invisivel}fim")
                self.assertIsNone(erro["globalid"])
                self.assertNotIn(invisivel, erro["mensagem"])

    def test_codigos_de_erro(self):
        d = diferenca([objeto("a"), objeto("a")], [{k: v for k, v in objeto("b").items() if k != "nome"}])
        codigos = [e["codigo"] for e in d["erros"]]
        self.assertIn("globalid_duplicado", codigos)
        self.assertIn("campo_ausente", codigos)


if __name__ == "__main__":
    unittest.main()
