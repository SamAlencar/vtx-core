"""Testes da skill .cursor/skills/ifc-python (VTX-145)."""
import json
import math
import pathlib
import tempfile
import unittest
from importlib.resources import files as _files
from unittest.mock import patch

from vtx_ifc import receitas as _receitas

EXEMPLO_IDS = pathlib.Path(_files("vtx_ifc").joinpath("exemplo.ids"))

try:
    import ifcopenshell
    from ifctester.ids import IdsXmlValidationError
    TEM_IFC = True
except ImportError:
    TEM_IFC = False


def carregar():
    return _receitas


@unittest.skipUnless(TEM_IFC, "ifcopenshell/ifctester não instalados")
class TestIfcPython(unittest.TestCase):
    def setUp(self):
        self.r = carregar()
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def _salvar(self, f, nome):
        caminho = self.tmp / nome
        f.write(str(caminho))
        return caminho

    def test_criar_ler_reabrir(self):
        f = self.r.criar_modelo()
        self.r.criar_parede(f, "P1", 5.0, 0.2, 3.0, {"Pset_WallCommon": {"IsExternal": True}})
        g = ifcopenshell.open(str(self._salvar(f, "a.ifc")))
        self.assertEqual(g.schema, "IFC4")
        paredes = self.r.listar(g, "IfcWall")
        self.assertEqual(len(paredes), 1)
        self.assertEqual(paredes[0]["nome"], "P1")
        psets = self.r.ler_psets(g.by_guid(paredes[0]["GlobalId"]))
        self.assertIs(psets["Pset_WallCommon"]["IsExternal"], True)

    def test_sem_pset_devolve_vazio(self):
        f = self.r.criar_modelo()
        p = self.r.criar_parede(f, "P2", 2.0, 0.1, 2.5)
        self.assertEqual(self.r.ler_psets(p), {})

    def test_criar_parede_rejeita_dimensoes_nao_positivas_sem_efeito_colateral(self):
        for campo in ("comprimento", "espessura", "altura"):
            for valor in (0, -0.1):
                with self.subTest(campo=campo, valor=valor):
                    f = self.r.criar_modelo()
                    dimensoes = {
                        "comprimento": 5.0,
                        "espessura": 0.2,
                        "altura": 3.0,
                    }
                    dimensoes[campo] = valor

                    with self.assertRaisesRegex(ValueError, f"{campo} deve ser número finito > 0"):
                        self.r.criar_parede(
                            f,
                            "Parede inválida",
                            dimensoes["comprimento"],
                            dimensoes["espessura"],
                            dimensoes["altura"],
                        )

                    # IfcOpenShell retorna tupla; a asserção deve respeitar o tipo.
                    self.assertEqual(f.by_type("IfcWall"), ())

    def test_criar_modelo_ifc2x3_serializa_e_reabre(self):
        # IFC2X3 exige OwnerHistory. Configurar identidade sintética local
        # evita depender de configuração global/credenciais do ambiente CI.
        import ifcopenshell.api.owner

        f = ifcopenshell.file(schema="IFC2X3")
        pessoa = ifcopenshell.api.owner.add_person(
            f, identification="VTX-TEST", family_name="Teste", given_name="CI"
        )
        organizacao = ifcopenshell.api.owner.add_organisation(
            f, identification="VTX", name="VTX testes"
        )
        usuario = ifcopenshell.api.owner.add_person_and_organisation(
            f, person=pessoa, organisation=organizacao
        )
        aplicacao = ifcopenshell.api.owner.add_application(
            f,
            application_developer=organizacao,
            version="test",
            application_full_name="VTX testes",
            application_identifier="VTX-TEST",
        )

        with (
            patch.object(
                ifcopenshell.api.owner.settings, "get_user", return_value=usuario
            ),
            patch.object(
                ifcopenshell.api.owner.settings,
                "get_application",
                return_value=aplicacao,
            ),
        ):
            f = self.r.criar_modelo(schema="IFC2X3", nome="Projeto legado")

        self.assertEqual(f.schema, "IFC2X3")
        self.assertEqual(len(f.by_type("IfcProject")), 1)

        g = ifcopenshell.open(str(self._salvar(f, "projeto-ifc2x3.ifc")))
        self.assertEqual(g.schema, "IFC2X3")
        self.assertEqual(g.by_type("IfcProject")[0].Name, "Projeto legado")
        self.assertEqual(len(g.by_type("IfcBuildingStorey")), 1)

    def test_criar_parede_rejeita_dimensoes_nao_finitas_sem_efeito_colateral(self):
        for campo in ("comprimento", "espessura", "altura"):
            for valor in (math.nan, math.inf, -math.inf):
                with self.subTest(campo=campo, valor=valor):
                    f = self.r.criar_modelo()
                    dimensoes = {"comprimento": 5.0, "espessura": 0.2, "altura": 3.0}
                    dimensoes[campo] = valor
                    with self.assertRaisesRegex(
                        ValueError, f"{campo} deve ser número finito > 0"
                    ):
                        self.r.criar_parede(
                            f, "Parede inválida", dimensoes["comprimento"],
                            dimensoes["espessura"], dimensoes["altura"],
                        )
                    self.assertEqual(f.by_type("IfcWall"), ())

    def test_nome_vazio_e_recusado_em_modelo_e_parede(self):
        for nome in ("", "   "):
            with self.subTest(nome=nome):
                with self.assertRaisesRegex(ValueError, "nome deve ser texto não vazio"):
                    self.r.criar_modelo(nome=nome)
                f = self.r.criar_modelo()
                with self.assertRaisesRegex(ValueError, "nome deve ser texto não vazio"):
                    self.r.criar_parede(f, nome, 5.0, 0.2, 3.0)
                self.assertEqual(f.by_type("IfcWall"), ())

    def test_criar_modelo_rejeita_esquema_nao_suportado(self):
        with self.assertRaisesRegex(ValueError, "esquema IFC não suportado"):
            self.r.criar_modelo(schema="IFC5")

    def test_criar_modelo_ifc4x3_add2_da_skill(self):
        f = self.r.criar_modelo(schema="IFC4X3_ADD2")
        self.assertTrue(f.schema.startswith("IFC4X3"))
        self.assertEqual(len(f.by_type("IfcBuildingStorey")), 1)

    def test_criar_parede_sem_pavimento_falha_com_mensagem_clara(self):
        f = ifcopenshell.file(schema="IFC4")
        with self.assertRaisesRegex(ValueError, "modelo sem pavimento"):
            self.r.criar_parede(f, "P1", 5.0, 0.2, 3.0)
        self.assertEqual(f.by_type("IfcWall"), ())

    def test_diff_por_globalid_ordenado(self):
        a = self.r.criar_modelo()
        b = self.r.criar_modelo()
        for nome in ("P1", "P2", "P3"):
            self.r.criar_parede(b, nome, 3.0, 0.15, 3.0)
        d = self.r.diff_por_globalid(a, b)
        ids = [x["GlobalId"] for x in d["adicionados"]]
        self.assertEqual(ids, sorted(ids))
        d2 = self.r.diff_por_globalid(b, a)
        ids2 = [x["GlobalId"] for x in d2["removidos"]]
        self.assertEqual(ids2, sorted(ids2))
        self.assertEqual(ids, ids2)


    def test_listar_ifc2x3(self):
        f = ifcopenshell.file(schema="IFC2X3")
        f.createIfcWall(ifcopenshell.guid.new(), None, "Antiga")
        self.assertEqual([p["nome"] for p in self.r.listar(f, "IfcWall")], ["Antiga"])

    def test_validar_ids(self):
        ids = EXEMPLO_IDS
        f = self.r.criar_modelo()
        self.r.criar_parede(f, "Ext", 5.0, 0.2, 3.0, {"Pset_WallCommon": {"IsExternal": True}})
        ok = self.r.validar_ids(self._salvar(f, "ok.ifc"), ids)
        self.assertTrue(ok["aprovado"])
        f2 = self.r.criar_modelo()
        self.r.criar_parede(f2, "SemPset", 5.0, 0.2, 3.0)
        ruim = self.r.validar_ids(self._salvar(f2, "ruim.ifc"), ids)
        self.assertFalse(ruim["aprovado"])
        self.assertTrue(ruim["especificacoes"])
        self.assertTrue(any(spec["falhas"] for spec in ruim["especificacoes"]))
        json.dumps(ruim)

    def test_esquema_ids_local_valida_exemplo_e_rejeita_xml_invalido(self):
        schema = self.r.esquema_ids()
        self.assertTrue(schema.is_valid(str(EXEMPLO_IDS)))

        invalido = self.tmp / "ids-fora-do-xsd.ids"
        invalido.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<ids xmlns="http://standards.buildingsmart.org/IDS">'
            "<elemento-nao-previsto/></ids>",
            encoding="utf-8",
        )
        self.assertFalse(schema.is_valid(str(invalido)))

    def test_validar_ids_com_xsd_local(self):
        f = self.r.criar_modelo()
        self.r.criar_parede(f, "Ext", 5.0, 0.2, 3.0, {"Pset_WallCommon": {"IsExternal": True}})
        resultado = self.r.validar_ids(
            self._salvar(f, "ids-xsd.ifc"), EXEMPLO_IDS, validar_xsd=True
        )
        self.assertTrue(resultado["aprovado"])
        self.assertEqual(len(resultado["especificacoes"]), 1)

    def test_validar_ids_rejeita_xml_invalido_antes_de_abrir_ifc(self):
        invalido = self.tmp / "ids-estruturalmente-invalido.ids"
        invalido.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<ids xmlns="http://standards.buildingsmart.org/IDS">'
            "<elemento-nao-previsto/></ids>",
            encoding="utf-8",
        )
        # O IDS inválido deve falhar no XSD antes de tentar abrir o IFC inexistente.
        with self.assertRaises(IdsXmlValidationError):
            self.r.validar_ids(
                self.tmp / "nao-existe.ifc", invalido, validar_xsd=True
            )

    def test_diff_por_globalid(self):
        a = self.r.criar_modelo()
        self.r.criar_parede(a, "P1", 5.0, 0.2, 3.0, {"Pset_WallCommon": {"IsExternal": False}})
        b = ifcopenshell.open(str(self._salvar(a, "v1.ifc")))
        parede = b.by_type("IfcWall")[0]
        self.r.definir_pset(b, parede, {"Pset_WallCommon": {"IsExternal": True}})
        self.r.criar_parede(b, "P2", 3.0, 0.15, 3.0)
        d = self.r.diff_por_globalid(a, b)
        self.assertEqual(len(d["adicionados"]), 1)
        self.assertEqual(d["removidos"], [])
        self.assertEqual([x["GlobalId"] for x in d["alterados"]], [parede.GlobalId])


if __name__ == "__main__":
    unittest.main()
