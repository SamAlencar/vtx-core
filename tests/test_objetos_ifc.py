"""Testes da camada de objetos IFC <-> JSON (VTX-152, partes 1 e 2)."""
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

TEK_MODEL = pathlib.Path("/workspace/repos/tekto-model/tests/dados/catalogo_parede_exemplo.ifc")
from importlib.resources import files as _files

from vtx_ifc import objetos, receitas

EXEMPLO_IDS = pathlib.Path(_files("vtx_ifc").joinpath("exemplo.ids"))

try:
    import ifcopenshell
    import ifcopenshell.api.group
    import ifcopenshell.api.material
    import ifcopenshell.api.type
    import ifcopenshell.validate
    import ifctester  # noqa: F401
    TEM = True
except ImportError:
    TEM = False


def mod(nome):
    return receitas if nome == "receitas" else objetos


@unittest.skipUnless(TEM, "ifcopenshell/ifctester não instalados")
class TestObjetos(unittest.TestCase):
    def setUp(self):
        self.r, self.o = mod("receitas"), mod("objetos")
        api = ifcopenshell.api
        f = self.f = self.r.criar_modelo()
        predio = f.by_type("IfcBuilding")[0]
        self.andar2 = api.root.create_entity(f, ifc_class="IfcBuildingStorey", name="Pav 2")
        api.aggregate.assign_object(f, products=[self.andar2], relating_object=predio)
        tipo = api.root.create_entity(f, ifc_class="IfcWallType", name="Bloco 14")
        cam = api.material.add_material_set(f, name="Bloco 14", set_type="IfcMaterialLayerSet")
        for nome, esp in (("Reboco", 20.0), ("Bloco", 140.0)):
            api.material.add_layer(f, layer_set=cam, material=api.material.add_material(f, name=nome)).LayerThickness = esp
        api.material.assign_material(f, products=[tipo], material=cam)
        self.p1 = self.r.criar_parede(f, "P1", 4, 0.18, 3, {"Pset_WallCommon": {"IsExternal": True}})
        api.type.assign_type(f, related_objects=[self.p1], relating_type=tipo)
        self.p2 = self.r.criar_parede(f, "P2", 2, 0.15, 3)  # sem tipo, sem material, sem grupo
        self.grupo = api.group.add_group(f, name="Fachada norte")
        api.group.assign_group(f, products=[self.p1], group=self.grupo)

    def por_id(self, objs):
        return {x["globalid"]: x for x in objs}

    def test_camada_sem_material_mantem_posicao(self):
        api = ifcopenshell.api
        cam = api.material.add_material_set(self.f, name="Misto", set_type="IfcMaterialLayerSet")
        api.material.add_layer(self.f, layer_set=cam, material=api.material.add_material(self.f, name="Reboco"))
        vazia = api.material.add_layer(self.f, layer_set=cam, material=api.material.add_material(self.f, name="tmp"))
        vazia.Material = None
        api.material.assign_material(self.f, products=[self.p2], material=cam)
        b = self.por_id(self.o.extrair(self.f))[self.p2.GlobalId]
        self.assertEqual(b["materiais"], ["Reboco", None])

    def test_extrai_campos(self):
        o = self.por_id(self.o.extrair(self.f))
        a, b = o[self.p1.GlobalId], o[self.p2.GlobalId]
        self.assertEqual((a["classe"], a["nome"], a["tipo"]["nome"], a["andar"]["nome"]), ("IfcWall", "P1", "Bloco 14", "Terreo"))
        self.assertEqual(a["materiais"], ["Reboco", "Bloco"])
        self.assertEqual(a["grupos"][0]["nome"], "Fachada norte")
        self.assertIs(a["psets"]["Pset_WallCommon"]["IsExternal"], True)
        self.assertEqual((b["tipo"], b["materiais"], b["grupos"]), (None, [], []))
        json.dumps(list(o.values()))  # serializável para jsonb

    def test_ida_e_volta_sem_edicao_idempotente(self):
        antes = self.o.extrair(self.f)
        res = self.o.aplicar(self.f, json.loads(json.dumps(antes)))
        self.assertEqual((res["alterados"], res["erros"]), (0, []))
        with tempfile.TemporaryDirectory() as d:
            self.f.write(f"{d}/v.ifc")
            g = ifcopenshell.open(f"{d}/v.ifc")
        self.assertEqual(self.o.extrair(g), antes)

    def test_edicao_volta_para_o_ifc(self):
        objs = self.por_id(self.o.extrair(self.f))
        x = objs[self.p2.GlobalId]
        x["nome"] = "P2-editada"
        x["psets"]["Pset_WallCommon"] = {"IsExternal": False, "LoadBearing": True}
        x["andar"] = {"globalid": self.andar2.GlobalId}
        x["grupos"] = [{"globalid": self.grupo.GlobalId}]
        res = self.o.aplicar(self.f, list(objs.values()))
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        y = self.por_id(self.o.extrair(self.f))[self.p2.GlobalId]
        self.assertEqual((y["nome"], y["andar"]["nome"], y["grupos"][0]["nome"]), ("P2-editada", "Pav 2", "Fachada norte"))
        self.assertIs(y["psets"]["Pset_WallCommon"]["LoadBearing"], True)
        self.assertEqual(self.p2.GlobalId, y["globalid"])
        logger = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(self.f, logger)
        self.assertEqual(logger.statements, [])

    def test_lote_invalido_nao_muta_objeto_anterior(self):
        antes = self.f.to_string()
        lote = [
            {"globalid": self.p1.GlobalId, "nome": "P1 alterada"},
            {"globalid": self.p2.GlobalId, "nome": "P2", "classe": "IfcSlab"},
        ]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("campo_somente_leitura", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)

    def test_referencia_invalida_no_lote_nao_muta(self):
        antes = self.f.to_string()
        lote = [
            {"globalid": self.p1.GlobalId, "nome": "P1 alterada"},
            {"globalid": self.p2.GlobalId, "andar": {"globalid": "0000000000000000000000"}},
        ]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("referencia_invalida", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)

    def test_falha_na_segunda_operacao_reverte_lote_inteiro(self):
        antes = self.f.to_string()
        lote = [
            {"globalid": self.p1.GlobalId, "nome": "P1 alterada"},
            {"globalid": self.p2.GlobalId, "psets": {"Pset_Novo": {"Valor": 10}}},
        ]
        with patch.object(
            ifcopenshell.api.pset,
            "edit_pset",
            side_effect=RuntimeError("falha injetada na segunda operação"),
        ):
            res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("falha_aplicacao", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)
        self.assertEqual(self.p1.Name, "P1")
        self.assertNotIn("Pset_Novo", ifcopenshell.util.element.get_psets(self.p2, should_inherit=False))

    def test_globalid_inexistente_vira_erro(self):
        res = self.o.aplicar(self.f, [{"globalid": "0000000000000000000000", "nome": "x"}])
        self.assertEqual(res["alterados"], 0)
        self.assertIn("globalid_inexistente", res["erros"][0]["codigo"])

    def test_ids_reprova_depois_de_tirar_isexternal(self):
        def ids():
            with tempfile.TemporaryDirectory() as d:
                self.f.write(f"{d}/v.ifc")
                return self.r.validar_ids(f"{d}/v.ifc", EXEMPLO_IDS)["aprovado"]
        objs = self.por_id(self.o.extrair(self.f))
        objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"] = {"IsExternal": False}
        self.o.aplicar(self.f, list(objs.values()))
        self.assertTrue(ids())
        objs = self.por_id(self.o.extrair(self.f))
        objs[self.p1.GlobalId]["psets"]["Pset_WallCommon"].pop("IsExternal")
        self.o.aplicar(self.f, list(objs.values()))
        self.assertFalse(ids())

    def test_aplicar_diferenca_envia_so_alterados(self):
        antes = self.o.extrair(self.f)
        depois = json.loads(json.dumps(antes))
        alvo = next(x for x in depois if x["globalid"] == self.p2.GlobalId)
        alvo["nome"] = "P2-diff"
        alvo["psets"]["Pset_WallCommon"] = {"IsExternal": False}
        res = self.o.aplicar_diferenca(self.f, antes, depois)
        self.assertEqual(res["erros"], [])
        self.assertEqual((res["enviados"], res["alterados"]), (1, 1))
        self.assertEqual(res["inalterados"], len(antes) - 1)
        self.assertEqual(res["destaque"]["alterados"], [self.p2.GlobalId])
        y = self.por_id(self.o.extrair(self.f))[self.p2.GlobalId]
        self.assertEqual(y["nome"], "P2-diff")
        self.assertIs(y["psets"]["Pset_WallCommon"]["IsExternal"], False)

    def test_aplicar_diferenca_sem_mudanca_nao_envia_nada(self):
        antes = self.o.extrair(self.f)
        res = self.o.aplicar_diferenca(self.f, antes, json.loads(json.dumps(antes)))
        self.assertEqual((res["enviados"], res["alterados"], res["erros"]), (0, 0, []))
        self.assertEqual(res["inalterados"], len(antes))

    def test_aplicar_diferenca_recusa_adicionado_sem_mutar(self):
        antes = self.o.extrair(self.f)
        depois = json.loads(json.dumps(antes))
        depois[0]["nome"] = "não pode aplicar"
        extra = json.loads(json.dumps(depois[0]))
        extra["globalid"] = "novoElemento0000000001"
        depois.append(extra)
        texto = self.f.to_string()
        res = self.o.aplicar_diferenca(self.f, antes, depois)
        self.assertEqual((res["enviados"], res["alterados"]), (0, 0))
        self.assertEqual(res["erros"][0]["codigo"], "criacao_exclusao_fora_da_camada")
        # Mensagem traz contagem, não a lista de ids ecoada (ids no destaque).
        self.assertIn("adicionados=1", res["erros"][0]["mensagem"])
        self.assertNotIn("novoElemento0000000001", res["erros"][0]["mensagem"])
        self.assertEqual(self.f.to_string(), texto)

    def test_aplicar_diferenca_remove_pset_inteiro_e_andar(self):
        # Endurecimento 2026-12-17: Pset ausente do snapshot novo e
        # andar null eram ignorados em silêncio, com sucesso reportado.
        antes = self.o.extrair(self.f)
        depois = json.loads(json.dumps(antes))
        alvo = next(x for x in depois if x["globalid"] == self.p1.GlobalId)
        alvo["psets"] = {}
        alvo["andar"] = None
        alvo["grupos"] = []
        res = self.o.aplicar_diferenca(self.f, antes, depois)
        self.assertEqual(res["erros"], [])
        self.assertEqual((res["enviados"], res["alterados"]), (1, 1))
        y = self.por_id(self.o.extrair(self.f))[self.p1.GlobalId]
        self.assertEqual(y, alvo)

    def test_aplicar_diferenca_remove_tipo_preserva_material_da_ocorrencia(self):
        # O IfcOpenShell mantém a associação material na ocorrência ao
        # desvincular o tipo; a ida e volta deve refletir o IFC real, não
        # presumir que a remoção do tipo apaga material automaticamente.
        antes = self.o.extrair(self.f)
        depois = json.loads(json.dumps(antes))
        alvo = next(x for x in depois if x["globalid"] == self.p1.GlobalId)
        self.assertEqual(alvo["materiais"], ["Reboco", "Bloco"])
        alvo["tipo"] = None
        res = self.o.aplicar_diferenca(self.f, antes, depois)
        self.assertEqual(res["erros"], [])
        self.assertEqual((res["enviados"], res["alterados"]), (1, 1))
        y = self.por_id(self.o.extrair(self.f))[self.p1.GlobalId]
        self.assertEqual(y, alvo)

    def test_aplicar_recusa_materiais_divergentes_apos_remover_tipo(self):
        # Materiais não são editáveis nesta camada. Se a remoção do tipo
        # não produzir o material declarado pelo snapshot, deve haver
        # rollback, nunca sucesso silencioso.
        antes = self.f.to_string()
        lote = [{
            "globalid": self.p1.GlobalId,
            "tipo": None,
            "materiais": [],
        }]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("falha_aplicacao", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)

    def test_lote_parcial_sem_andar_tipo_preserva_relacoes(self):
        # Campo ausente no lote parcial é "não mexer"; só null explícito
        # remove. Sem esta distinção, edição de nome derrubaria o andar.
        res = self.o.aplicar(self.f, [{"globalid": self.p1.GlobalId, "nome": "P1-novo"}])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        y = self.por_id(self.o.extrair(self.f))[self.p1.GlobalId]
        self.assertEqual(y["nome"], "P1-novo")
        self.assertEqual(y["andar"]["nome"], "Terreo")
        self.assertEqual(y["tipo"]["nome"], "Bloco 14")
        self.assertEqual([g["nome"] for g in y["grupos"]], ["Fachada norte"])

    def test_referencia_com_nome_divergente_recusa_sem_mutar(self):
        antes = self.f.to_string()
        lote = [{"globalid": self.p2.GlobalId,
                 "andar": {"globalid": self.andar2.GlobalId, "nome": "Nome inventado"}}]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("referencia_invalida", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)

    def test_valor_de_pset_invalido_recusa_sem_mutar(self):
        antes = self.f.to_string()
        for valor in ({"aninhado": 1}, float("nan"), float("inf")):
            with self.subTest(valor=repr(valor)):
                lote = [{"globalid": self.p2.GlobalId,
                         "psets": {"Pset_Novo": {"Valor": valor}}}]
                res = self.o.aplicar(self.f, lote)
                self.assertEqual(res["alterados"], 0)
                self.assertIn("valor_invalido", [e["codigo"] for e in res["erros"]])
                self.assertEqual(self.f.to_string(), antes)

    def test_pos_condicao_recusa_propriedade_null_sem_mutar(self):
        # Pós-condição completa 2026-12-17: valor null em propriedade é
        # interpretado pelo edit_pset como remoção; antes só materiais
        # eram conferidos após aplicar, então o lote reportava sucesso e
        # a próxima extração divergia do snapshot aprovado. Agora a
        # divergência reverte o lote inteiro.
        antes = self.f.to_string()
        lote = [
            {"globalid": self.p1.GlobalId, "nome": "P1 alterada"},
            {"globalid": self.p2.GlobalId,
             "psets": {"Pset_WallCommon": {"IsExternal": None}}},
        ]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual(res["alterados"], 0)
        self.assertIn("falha_aplicacao", [e["codigo"] for e in res["erros"]])
        self.assertEqual(self.f.to_string(), antes)
        self.assertEqual(self.p1.Name, "P1")

    def test_texto_nao_armazenavel_recusa_sem_mutar(self):
        # NUL/surrogate isolado não é armazenável no jsonb da camada;
        # recusar na validação, antes de qualquer mutação.
        antes = self.f.to_string()
        for lote in (
            [{"globalid": self.p1.GlobalId, "nome": "P1\x00x"}],
            [{"globalid": self.p1.GlobalId, "psets": {"P": {"X": "a\ud800"}}}],
        ):
            with self.subTest(lote=repr(lote)):
                res = self.o.aplicar(self.f, lote)
                self.assertEqual(res["alterados"], 0)
                self.assertIn("valor_invalido", [e["codigo"] for e in res["erros"]])
                self.assertEqual(self.f.to_string(), antes)

    def test_aplicar_diferenca_grupos_reordenados_nao_envia(self):
        # Reordenar grupos não é edição: nada é enviado à volta ao IFC.
        api = ifcopenshell.api
        outro = api.group.add_group(self.f, name="Estrutura")
        api.group.assign_group(self.f, products=[self.p1], group=outro)
        antes = self.o.extrair(self.f)
        depois = json.loads(json.dumps(antes))
        alvo = next(x for x in depois if x["globalid"] == self.p1.GlobalId)
        alvo["grupos"] = list(reversed(alvo["grupos"]))
        res = self.o.aplicar_diferenca(self.f, antes, depois)
        self.assertEqual((res["enviados"], res["alterados"], res["erros"]), (0, 0, []))

    def _compartilhar_pset_p1_com_p2(self):
        # Mesmo IfcPropertySet definindo p1 e p2 (exportação BIM comum):
        # a relação de p1 passa a relacionar também p2.
        rel = next(
            r for r in self.p1.IsDefinedBy
            if r.is_a("IfcRelDefinesByProperties")
            and r.RelatingPropertyDefinition.Name == "Pset_WallCommon"
        )
        rel.RelatedObjects = [*list(rel.RelatedObjects), self.p2]
        objs = self.por_id(self.o.extrair(self.f))
        self.assertIs(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], True)
        return rel

    def test_editar_pset_compartilhado_nao_muta_outro_elemento(self):
        # Pset compartilhado 2026-12-18: editar pela ocorrência de p1
        # mutava p2 em silêncio, fora do lote e da pós-condição.
        self._compartilhar_pset_p1_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertIs(
            objs[self.p1.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], False)
        self.assertIs(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], True)

    def test_remover_pset_compartilhado_nao_muta_outro_elemento(self):
        self._compartilhar_pset_p1_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId, "psets": {},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {})
        self.assertIs(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], True)

    def _relacao_solo_do_mesmo_pset(self, rel):
        # Segunda relação, solo, definindo o mesmo Pset para p1: sem sair
        # dela também, o Pset velho seguiria definindo p1.
        solo = ifcopenshell.api.root.create_entity(
            self.f, ifc_class="IfcRelDefinesByProperties")
        solo.RelatedObjects = [self.p1]
        solo.RelatingPropertyDefinition = rel.RelatingPropertyDefinition

    def test_remover_pset_compartilhado_com_relacao_solo(self):
        rel = self._compartilhar_pset_p1_com_p2()
        self._relacao_solo_do_mesmo_pset(rel)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId, "psets": {},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {})
        self.assertIs(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], True)

    def test_editar_pset_compartilhado_com_relacao_solo(self):
        rel = self._compartilhar_pset_p1_com_p2()
        self._relacao_solo_do_mesmo_pset(rel)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertIs(
            objs[self.p1.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], False)
        self.assertIs(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]["IsExternal"], True)

    def _segundo_pset_mesmo_nome_compartilhado_com_p2(self):
        # Segundo IfcPropertySet com o mesmo nome definindo p1 (e p2):
        # get_psets colapsa por nome e devolve um id só.
        api = ifcopenshell.api
        segundo = api.pset.add_pset(
            self.f, product=self.p1, name="Pset_WallCommon")
        api.pset.edit_pset(self.f, pset=segundo, properties={
            "IsExternal": True, "FireRating": "REI60"})
        rel = next(
            r for r in self.p1.IsDefinedBy
            if r.is_a("IfcRelDefinesByProperties")
            and r.RelatingPropertyDefinition == segundo)
        rel.RelatedObjects = [*list(rel.RelatedObjects), self.p2]
        return segundo

    def _relacoes_pset(self, elemento, nome="Pset_WallCommon"):
        def definicoes(r):
            d = r.RelatingPropertyDefinition
            if d is None:
                return []
            if isinstance(d, (list, tuple)):
                return list(d)
            if d.is_a("IfcPropertySetDefinitionSet"):
                return list(d.wrappedValue or [])
            return [d]
        return [r for r in elemento.IsDefinedBy
                if r.is_a("IfcRelDefinesByProperties")
                and any(d.Name == nome for d in definicoes(r))]

    def test_editar_pset_duplicado_mesmo_nome_nao_deixa_velho(self):
        self._segundo_pset_mesmo_nome_compartilhado_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"],
                         {"Pset_WallCommon": {"IsExternal": False}})
        self.assertEqual(len(self._relacoes_pset(self.p1)), 1)
        # O segundo Pset segue valendo para p2, intacto.
        self.assertEqual(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"],
            {"IsExternal": True, "FireRating": "REI60"})

    def test_remover_pset_duplicado_mesmo_nome_remove_todos(self):
        self._segundo_pset_mesmo_nome_compartilhado_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId, "psets": {},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {})
        self.assertEqual(self._relacoes_pset(self.p1), [])
        self.assertEqual(
            objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"],
            {"IsExternal": True, "FireRating": "REI60"})

    def test_remover_pset_com_elemento_duplicado_sem_relacao_vazia(self):
        # RelatedObjects só com o próprio elemento duplicado não é
        # compartilhamento: remover não pode deixar relação vazia órfã.
        rel = self._relacoes_pset(self.p1)[0]
        rel.RelatedObjects = [self.p1, self.p1]
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId, "psets": {},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {})
        self.assertEqual(self._relacoes_pset(self.p1), [])
        for relacao in self.f.by_type("IfcRelDefinesByProperties"):
            self.assertTrue(list(relacao.RelatedObjects or []))

    def test_editar_pset_com_elemento_duplicado_sem_relacao_vazia(self):
        # Mesmo duplicado, editando: sair de todas as ocorrências e
        # ganhar Pset próprio, sem relação vazia órfã.
        rel = self._relacoes_pset(self.p1)[0]
        rel.RelatedObjects = [self.p1, self.p1]
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"],
                         {"Pset_WallCommon": {"IsExternal": False}})
        self.assertEqual(len(self._relacoes_pset(self.p1)), 1)
        for relacao in self.f.by_type("IfcRelDefinesByProperties"):
            self.assertTrue(list(relacao.RelatedObjects or []))

    def _conjunto_de_definicoes_compartilhado_com_p2(
            self, compartilhado=True, duplicado=False):
        # Pset_WallCommon dentro de um conjunto de definições
        # (IfcPropertySetDefinitionSet) junto de Pset_Extra e
        # Pset_Extra2 (três definições: ao sair restam duas),
        # definindo p1 e p2: editar/remover o primeiro não pode mutar
        # p2 nem levar os demais Psets de p1 junto. O setter do
        # IfcOpenShell não aceita atribuir o conjunto (Attribute not
        # set com lista ou tupla), então a fixture válida é montada
        # no STEP e relida, como um arquivo de ferramenta BIM chega:
        # o conjunto é tipo definido e exige o invólucro
        # IFCPROPERTYSETDEFINITIONSET((...)) — sem ele o atributo
        # relê como tupla crua e até o get_psets quebra.
        api = ifcopenshell.api
        extras = []
        for nome, codigo in (("Pset_Extra", "E1"), ("Pset_Extra2", "E2")):
            extra = api.pset.add_pset(self.f, product=self.p1, name=nome)
            api.pset.edit_pset(
                self.f, pset=extra, properties={"Codigo": codigo})
            extras.append(extra)
        rels_extra = [
            next(r for r in self.p1.IsDefinedBy
                 if r.is_a("IfcRelDefinesByProperties")
                 and r.RelatingPropertyDefinition == extra)
            for extra in extras]
        rel_wall = self._relacoes_pset(self.p1)[0]
        wall = rel_wall.RelatingPropertyDefinition
        objetos = f"(#{self.p1.id()}"
        if compartilhado:
            objetos += f",#{self.p2.id()}"
        objetos += ")"
        definicoes = ",".join(
            f"#{d.id()}" for d in ([wall, wall] if duplicado
                                   else [wall, *extras]))
        linhas = []
        for linha in self.f.to_string().splitlines():
            if any(linha.startswith(f"#{r.id()}=") for r in rels_extra):
                continue
            if linha.startswith(f"#{rel_wall.id()}="):
                conjunto = f"IFCPROPERTYSETDEFINITIONSET(({definicoes}))"
                nova_linha = linha.replace(
                    f",(#{self.p1.id()}),#{wall.id()});",
                    f",{objetos},{conjunto});")
                self.assertIn(conjunto, nova_linha)
                linhas.append(nova_linha)
                continue
            linhas.append(linha)
        gid_p1, gid_p2 = self.p1.GlobalId, self.p2.GlobalId
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/conjunto.ifc"
            pathlib.Path(caminho).write_text(
                "\n".join(linhas) + "\n", encoding="utf-8")
            self.f = ifcopenshell.open(caminho)
        self.p1 = self.f.by_guid(gid_p1)
        self.p2 = self.f.by_guid(gid_p2)
        objs = self.por_id(self.o.extrair(self.f))
        if duplicado:
            # Mesmo Pset repetido no conjunto, sem definição distinta.
            self.assertEqual(objs[self.p1.GlobalId]["psets"],
                             {"Pset_WallCommon": {"IsExternal": True}})
            return wall, extras
        self.assertEqual(
            objs[self.p1.GlobalId]["psets"]["Pset_Extra"], {"Codigo": "E1"})
        self.assertEqual(
            objs[self.p1.GlobalId]["psets"]["Pset_Extra2"], {"Codigo": "E2"})
        if compartilhado:
            self.assertIs(
                objs[self.p2.GlobalId]["psets"]["Pset_WallCommon"]
                ["IsExternal"], True)
        return wall, extras

    def test_editar_pset_em_conjunto_compartilhado_preserva_demais(self):
        self._conjunto_de_definicoes_compartilhado_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False},
                      "Pset_Extra": {"Codigo": "E1"},
                      "Pset_Extra2": {"Codigo": "E2"}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {
            "Pset_WallCommon": {"IsExternal": False},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {
            "Pset_WallCommon": {"IsExternal": True},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})

    def test_remover_pset_em_conjunto_compartilhado_preserva_demais(self):
        self._conjunto_de_definicoes_compartilhado_com_p2()
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_Extra": {"Codigo": "E1"},
                      "Pset_Extra2": {"Codigo": "E2"}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {
            "Pset_WallCommon": {"IsExternal": True},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})

    def test_editar_pset_em_conjunto_solo_preserva_demais(self):
        # Conjunto de definições sem outro elemento: editar um Pset
        # não pode levar os demais do conjunto junto.
        self._conjunto_de_definicoes_compartilhado_com_p2(
            compartilhado=False)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False},
                      "Pset_Extra": {"Codigo": "E1"},
                      "Pset_Extra2": {"Codigo": "E2"}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {
            "Pset_WallCommon": {"IsExternal": False},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {})

    def test_conjunto_sem_involucro_tupla_crua_extrai(self):
        # Sem o invólucro do tipo definido o atributo relê como tupla
        # crua e o get_psets quebra; a extração abre as definições.
        self._conjunto_de_definicoes_compartilhado_com_p2()
        linhas = []
        for linha in self.f.to_string().splitlines():
            if "IFCPROPERTYSETDEFINITIONSET" in linha:
                linha_sem_involucro = linha.replace(
                    "IFCPROPERTYSETDEFINITIONSET((", "(").replace(
                    "));", ");")
                linhas.append(linha_sem_involucro)
                continue
            linhas.append(linha)
        gid = self.p1.GlobalId
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/tupla.ifc"
            pathlib.Path(caminho).write_text(
                "\n".join(linhas) + "\n", encoding="utf-8")
            f = ifcopenshell.open(caminho)
        objs = self.por_id(self.o.extrair(f))
        self.assertEqual(objs[gid]["psets"], {
            "Pset_WallCommon": {"IsExternal": True},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})

    def test_remover_pset_em_conjunto_solo_preserva_demais(self):
        self._conjunto_de_definicoes_compartilhado_com_p2(
            compartilhado=False)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_Extra": {"Codigo": "E1"},
                      "Pset_Extra2": {"Codigo": "E2"}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {})

    def test_lote_dois_elementos_do_conjunto_compartilhado(self):
        # Os dois definidos pelo conjunto editam no mesmo lote: cada
        # um sai sem tirar definição do outro.
        self._conjunto_de_definicoes_compartilhado_com_p2()
        lote = [{"globalid": gid, "psets": {
            "Pset_WallCommon": {"IsExternal": False},
            "Pset_Extra": {"Codigo": "E1"},
            "Pset_Extra2": {"Codigo": "E2"}}}
            for gid in (self.p1.GlobalId, self.p2.GlobalId)]
        res = self.o.aplicar(self.f, lote)
        self.assertEqual((res["alterados"], res["erros"]), (2, []))
        objs = self.por_id(self.o.extrair(self.f))
        for gid in (self.p1.GlobalId, self.p2.GlobalId):
            self.assertEqual(objs[gid]["psets"], {
                "Pset_WallCommon": {"IsExternal": False},
                "Pset_Extra": {"Codigo": "E1"},
                "Pset_Extra2": {"Codigo": "E2"}})

    def test_editar_pset_duplicado_no_conjunto_solo(self):
        # Mesmo Pset repetido no conjunto solo não é conjunto de
        # definições distintas: editar não pode deixar o velho
        # definindo o elemento ao lado do novo.
        self._conjunto_de_definicoes_compartilhado_com_p2(
            compartilhado=False, duplicado=True)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId,
            "psets": {"Pset_WallCommon": {"IsExternal": False}},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"],
                         {"Pset_WallCommon": {"IsExternal": False}})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {})

    def test_remover_pset_duplicado_no_conjunto_solo(self):
        self._conjunto_de_definicoes_compartilhado_com_p2(
            compartilhado=False, duplicado=True)
        res = self.o.aplicar(self.f, [{
            "globalid": self.p1.GlobalId, "psets": {},
        }])
        self.assertEqual((res["alterados"], res["erros"]), (1, []))
        objs = self.por_id(self.o.extrair(self.f))
        self.assertEqual(objs[self.p1.GlobalId]["psets"], {})
        self.assertEqual(objs[self.p2.GlobalId]["psets"], {})
        for relacao in self.f.by_type("IfcRelDefinesByProperties"):
            self.assertTrue(list(relacao.RelatedObjects or []))

    @unittest.skipUnless(TEK_MODEL.exists(), "tekto-model não clonado (só local)")
    def test_tipo_do_tek_model(self):
        tipos = self.o.extrair(ifcopenshell.open(str(TEK_MODEL)), classe="IfcElementType")
        self.assertEqual(tipos[0]["materiais"], ["Reboco exemplo", "Bloco exemplo", "Reboco exemplo"])
        self.assertIs(tipos[0]["psets"]["Pset_WallCommon"]["IsExternal"], False)


if __name__ == "__main__":
    unittest.main()
