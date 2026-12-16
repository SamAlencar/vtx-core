"""Testes do padrão de funções de domínio para tool-calling (VTX-146)."""
import json
import math
import unittest

from vtx_ifc import funcoes as _funcoes

try:
    import ifcopenshell
    import ifcopenshell.geom
    import ifcopenshell.util.element
    import jsonschema  # noqa: F401
    TEM = True
except ImportError:
    TEM = False


def carregar():
    return _funcoes


@unittest.skipUnless(TEM, "ifcopenshell/jsonschema não instalados")
class TestFuncoesDominio(unittest.TestCase):
    def setUp(self):
        self.fn = carregar()
        self.f = self.fn.receitas.criar_modelo()

    def parede(self):
        r = self.fn.chamar(self.f, "criar_parede", {"nome": "P1", "comprimento_mm": 5000,
                                                     "espessura_mm": 150, "altura_mm": 2800, "externa": True})
        self.assertTrue(r["ok"], r)
        return r["resultado"]["GlobalId"]

    def test_criar_parede_em_mm(self):
        gid = self.parede()
        w = self.f.by_guid(gid)
        self.assertEqual(w.is_a(), "IfcWall")
        self.assertTrue(ifcopenshell.util.element.get_psets(w)["Pset_WallCommon"]["IsExternal"])

    def test_abrir_vao(self):
        gid = self.parede()
        r = self.fn.chamar(self.f, "abrir_vao", {"parede": gid, "largura_mm": 900, "altura_mm": 2100,
                                                 "peitoril_mm": 0, "posicao_mm": 1000})
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(self.f.by_type("IfcRelVoidsElement")), 1)

    def test_vao_em_parede_inexistente(self):
        r = self.fn.chamar(self.f, "abrir_vao", {"parede": "0" * 22, "largura_mm": 900, "altura_mm": 2100,
                                                 "peitoril_mm": 0, "posicao_mm": 0})
        self.assertEqual(r["erro"]["codigo"], "ELEMENTO_NAO_ENCONTRADO")

    def test_vao_maior_que_parede(self):
        gid = self.parede()
        r = self.fn.chamar(self.f, "abrir_vao", {"parede": gid, "largura_mm": 900, "altura_mm": 2100,
                                                 "peitoril_mm": 0, "posicao_mm": 4500})
        self.assertEqual(r["erro"]["codigo"], "REGRA_VIOLADA")

    def test_pilar_altura_negativa(self):
        r = self.fn.chamar(self.f, "lancar_pilar", {"nome": "P1", "largura_mm": 200, "profundidade_mm": 400,
                                                    "altura_mm": -1, "x_mm": 0, "y_mm": 0})
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")
        self.assertEqual(r["erro"]["campo"], "altura_mm")

    def test_pilar_ok_e_campo_extra(self):
        ok = self.fn.chamar(self.f, "lancar_pilar", {"nome": "P1", "largura_mm": 200, "profundidade_mm": 400,
                                                     "altura_mm": 2800, "x_mm": 1000, "y_mm": 0})
        self.assertTrue(ok["ok"], ok)
        sh = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), self.f.by_guid(ok["resultado"]["GlobalId"]))
        xs, ys, zs = sh.geometry.verts[0::3], sh.geometry.verts[1::3], sh.geometry.verts[2::3]
        self.assertAlmostEqual(max(xs) - min(xs), 0.2, places=4)  # geometria em metro: 200 mm
        self.assertAlmostEqual(max(ys) - min(ys), 0.4, places=4)
        self.assertAlmostEqual(max(zs) - min(zs), 2.8, places=4)
        extra = self.fn.chamar(self.f, "lancar_pilar", {"nome": "P2", "largura_mm": 200, "profundidade_mm": 400,
                                                        "altura_mm": 2800, "x_mm": 0, "y_mm": 0, "fck": 30})
        self.assertEqual(extra["erro"]["codigo"], "PARAMETRO_INVALIDO")

    def test_funcao_desconhecida_e_ferramentas(self):
        self.assertEqual(self.fn.chamar(self.f, "demolir", {})["erro"]["codigo"], "FUNCAO_DESCONHECIDA")
        tools = self.fn.ferramentas()
        self.assertEqual({t["name"] for t in tools}, {"criar_parede", "abrir_vao", "lancar_pilar"})
        json.dumps(tools)  # serializável para a API da IA

    def test_nome_nao_textual_retorna_erro_sem_lancar(self):
        r = self.fn.chamar(self.f, [], {})
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "FUNCAO_DESCONHECIDA")

    def test_catalogo_nao_expoe_schema_mutavel(self):
        tools = self.fn.ferramentas()
        tools[0]["input_schema"]["additionalProperties"] = True
        tools[0]["input_schema"]["properties"]["campo_extra"] = {"type": "string"}
        args = {"nome": "P1", "comprimento_mm": 5000, "espessura_mm": 150,
                "altura_mm": 2800, "campo_extra": "não permitido"}
        r = self.fn.chamar(self.f, "criar_parede", args)
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")

    def test_erro_interno_nao_vaza_detalhes(self):
        original = self.fn.FUNCOES["criar_parede"]["executar"]

        def falhar(_f, _args):
            raise RuntimeError("segredo-interno-/caminho/privado")
        self.fn.FUNCOES["criar_parede"]["executar"] = falhar
        try:
            r = self.fn.chamar(self.f, "criar_parede", {
                "nome": "P1", "comprimento_mm": 5000, "espessura_mm": 150, "altura_mm": 2800
            })
        finally:
            self.fn.FUNCOES["criar_parede"]["executar"] = original
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "ERRO_INTERNO")
        self.assertNotIn("segredo-interno", r["erro"]["mensagem"])
        json.dumps(r)


    def test_vao_acima_da_altura_da_parede_nao_cria_abertura(self):
        gid = self.parede()
        antes = len(self.f.by_type("IfcOpeningElement"))
        r = self.fn.chamar(self.f, "abrir_vao", {
            "parede": gid, "largura_mm": 900, "altura_mm": 2100,
            "peitoril_mm": 800, "posicao_mm": 1000,
        })
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "REGRA_VIOLADA")
        self.assertEqual(r["erro"]["campo"], "altura_mm")
        self.assertEqual(len(self.f.by_type("IfcOpeningElement")), antes)
        self.assertEqual(len(self.f.by_type("IfcRelVoidsElement")), 0)

    def test_vao_em_elemento_que_nao_e_parede_e_rejeitado(self):
        coluna = ifcopenshell.api.root.create_entity(
            self.f, ifc_class="IfcColumn", name="C1"
        )
        r = self.fn.chamar(self.f, "abrir_vao", {
            "parede": coluna.GlobalId, "largura_mm": 900, "altura_mm": 2100,
            "peitoril_mm": 0, "posicao_mm": 0,
        })
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"]["codigo"], "ELEMENTO_NAO_ENCONTRADO")
        self.assertEqual(len(self.f.by_type("IfcOpeningElement")), 0)


    def test_argumentos_raiz_nao_objeto_retornam_erro_estruturado(self):
        for args in (None, [], "texto", 42):
            with self.subTest(tipo=type(args).__name__):
                antes = {
                    "IfcWall": len(self.f.by_type("IfcWall")),
                    "IfcOpeningElement": len(self.f.by_type("IfcOpeningElement")),
                    "IfcColumn": len(self.f.by_type("IfcColumn")),
                }
                resultado = self.fn.chamar(self.f, "criar_parede", args)
                self.assertFalse(resultado["ok"])
                self.assertEqual(resultado["erro"]["codigo"], "PARAMETRO_INVALIDO")
                self.assertIsNone(resultado["erro"]["campo"])
                json.dumps(resultado)
                depois = {
                    "IfcWall": len(self.f.by_type("IfcWall")),
                    "IfcOpeningElement": len(self.f.by_type("IfcOpeningElement")),
                    "IfcColumn": len(self.f.by_type("IfcColumn")),
                }
                self.assertEqual(depois, antes)

    def test_numero_nao_finito_e_rejeitado_sem_criar_elemento(self):
        # NaN atravessaria minimum/maximum do JSON Schema (comparação sempre falsa).
        for valor in (math.nan, math.inf, -math.inf):
            with self.subTest(valor=valor):
                antes = len(self.f.by_type("IfcWall"))
                r = self.fn.chamar(self.f, "criar_parede", {
                    "nome": "P1", "comprimento_mm": valor,
                    "espessura_mm": 150, "altura_mm": 2800,
                })
                self.assertFalse(r["ok"])
                self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")
                self.assertEqual(r["erro"]["campo"], "comprimento_mm")
                self.assertIn("número finito", r["erro"]["mensagem"])
                self.assertEqual(len(self.f.by_type("IfcWall")), antes)
                json.dumps(r)

    def test_mensagens_de_parametro_em_pt_br_com_valor_e_limite(self):
        casos = [
            ({"nome": "P1", "largura_mm": 200, "profundidade_mm": 400,
              "altura_mm": -1, "x_mm": 0, "y_mm": 0}, "lancar_pilar", "altura_mm",
             "deve ser maior que 0", "-1"),
            ({"nome": "P1", "comprimento_mm": 5000, "espessura_mm": 150},
             "criar_parede", "altura_mm", "campo obrigatório ausente", None),
            ({"nome": "P1", "comprimento_mm": 5000, "espessura_mm": 150,
              "altura_mm": 2800, "fck": 30}, "criar_parede", "fck",
             "campo não permitido", "30"),
            ({"nome": "P1", "comprimento_mm": "cinco", "espessura_mm": 150,
              "altura_mm": 2800}, "criar_parede", "comprimento_mm",
             "deve ser um número", "cinco"),
        ]
        for args, funcao, campo, trecho, recebido in casos:
            with self.subTest(campo=campo):
                r = self.fn.chamar(self.f, funcao, args)
                self.assertFalse(r["ok"])
                self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")
                self.assertEqual(r["erro"]["campo"], campo)
                self.assertIn(trecho, r["erro"]["mensagem"])
                if recebido is not None:
                    self.assertIn(recebido, r["erro"]["mensagem"])
                for ingles in ("is not", "is greater", "is less", "required property",
                               "Additional properties"):
                    self.assertNotIn(ingles, r["erro"]["mensagem"])

    def test_nome_so_com_espacos_e_rejeitado(self):
        for funcao, args in (
            ("criar_parede", {"nome": "   ", "comprimento_mm": 5000,
                              "espessura_mm": 150, "altura_mm": 2800}),
            ("lancar_pilar", {"nome": "\t ", "largura_mm": 200, "profundidade_mm": 400,
                              "altura_mm": 2800, "x_mm": 0, "y_mm": 0}),
        ):
            with self.subTest(funcao=funcao):
                r = self.fn.chamar(self.f, funcao, args)
                self.assertFalse(r["ok"])
                self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")
                self.assertEqual(r["erro"]["campo"], "nome")
                self.assertIn("só espaços", r["erro"]["mensagem"])
        self.assertEqual(len(self.f.by_type("IfcWall")), 0)
        self.assertEqual(len(self.f.by_type("IfcColumn")), 0)

    def test_peitoril_e_posicao_tem_teto(self):
        gid = self.parede()
        for campo in ("peitoril_mm", "posicao_mm"):
            with self.subTest(campo=campo):
                args = {"parede": gid, "largura_mm": 900, "altura_mm": 2100,
                        "peitoril_mm": 0, "posicao_mm": 0}
                args[campo] = 100001
                r = self.fn.chamar(self.f, "abrir_vao", args)
                self.assertFalse(r["ok"])
                self.assertEqual(r["erro"]["codigo"], "PARAMETRO_INVALIDO")
                self.assertEqual(r["erro"]["campo"], campo)
                self.assertIn("menor ou igual a 100000", r["erro"]["mensagem"])
        self.assertEqual(len(self.f.by_type("IfcOpeningElement")), 0)
        schemas = {t["name"]: t["input_schema"] for t in self.fn.ferramentas()}
        props = schemas["abrir_vao"]["properties"]
        self.assertEqual(props["peitoril_mm"]["maximum"], 100000)
        self.assertEqual(props["posicao_mm"]["maximum"], 100000)


if __name__ == "__main__":
    unittest.main()
