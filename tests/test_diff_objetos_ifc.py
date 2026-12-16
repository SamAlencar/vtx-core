"""Testes do diff semântico da camada de objetos IFC (VTX-152, parte 2).

Contrato puro: não precisa de IfcOpenShell, roda em qualquer ambiente.
Os snapshots são sintéticos e nomeados como tal; modelo real do
tek-catalog/tek-model é a parte 3 da VTX-152.
"""
import copy
import unittest

from vtx_ifc.diff_objetos import diferenca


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

    def test_codigos_de_erro(self):
        d = diferenca([objeto("a"), objeto("a")], [{k: v for k, v in objeto("b").items() if k != "nome"}])
        codigos = [e["codigo"] for e in d["erros"]]
        self.assertIn("globalid_duplicado", codigos)
        self.assertIn("campo_ausente", codigos)


if __name__ == "__main__":
    unittest.main()
