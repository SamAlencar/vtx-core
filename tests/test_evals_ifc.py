"""Testes do harness de evals de modelagem IFC (VTX-163).

IFCs sintéticos gerados em tempo de execução a partir dos casos; nenhum
modelo real, dado de cliente ou chamada de rede.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import evals_ifc


def ifc_sintetico(caso, *, esquema="IFC4", com_propriedades=True, quantidade=None):
    """Monta um IFC STEP mínimo que satisfaz (ou não) o caso."""
    total = caso.quantidade_minima if quantidade is None else quantidade
    linhas = [
        "ISO-10303-21;",
        "HEADER;",
        f"FILE_SCHEMA(('{esquema}'));",
        "ENDSEC;",
        "DATA;",
    ]
    proximo = 1
    refs_entidades = []
    for indice in range(total):
        linhas.append(
            f"#{proximo}={caso.entidade}('gid{indice}',$,'elemento {indice}',$,$,$,$,$);"
        )
        refs_entidades.append(proximo)
        proximo += 1
    if com_propriedades:
        for pset, nome, tipo in caso.propriedades:
            valor = "IFCBOOLEAN(.T.)" if tipo == "IFCBOOLEAN" else "IFCLABEL('RF-60')"
            ref_prop = proximo
            linhas.append(f"#{ref_prop}=IFCPROPERTYSINGLEVALUE('{nome}',$,{valor},$);")
            proximo += 1
            ref_pset = proximo
            linhas.append(
                f"#{ref_pset}=IFCPROPERTYSET('gidpset',$,'{pset}',$,(#{ref_prop}));"
            )
            proximo += 1
            objetos = ",".join(f"#{ref}" for ref in refs_entidades)
            linhas.append(
                f"#{proximo}=IFCRELDEFINESBYPROPERTIES('gidrel',$,$,$,"
                f"({objetos}),#{ref_pset});"
            )
            proximo += 1
    linhas.extend(["ENDSEC;", "END-ISO-10303-21;"])
    return "\n".join(linhas)


def suite_completa():
    return {caso.id: ifc_sintetico(caso) for caso in evals_ifc.CASOS}


class TestCasos(unittest.TestCase):
    def test_dez_casos_com_pedido_e_ids(self):
        self.assertEqual(len(evals_ifc.CASOS), 10)
        ids = [caso.id for caso in evals_ifc.CASOS]
        self.assertEqual(len(set(ids)), 10)
        for caso in evals_ifc.CASOS:
            self.assertTrue(caso.pedido.strip())
            self.assertIn(caso.entidade, evals_ifc.gerar_ids(caso))


class TestAvaliacao(unittest.TestCase):
    def test_suite_sintetica_completa_aprova_os_dez(self):
        relatorio = evals_ifc.executar_suite(
            suite_completa(), modelo="sintetico", prompt_versao="teste"
        )
        self.assertEqual(relatorio["aprovados"], 10)
        self.assertEqual(relatorio["desconhecidos"], [])

    def test_sem_propriedade_reprova_com_erro_nomeado(self):
        caso = evals_ifc.CASOS[0]
        resultado = evals_ifc.avaliar_caso(
            caso, ifc_sintetico(caso, com_propriedades=False)
        )
        self.assertFalse(resultado["aprovado"])
        self.assertTrue(any("Pset_WallCommon.IsExternal" in e for e in resultado["erros"]))

    def test_esquema_nao_aceito_reprova(self):
        caso = evals_ifc.CASOS[0]
        resultado = evals_ifc.avaliar_caso(caso, ifc_sintetico(caso, esquema="IFC2X3"))
        self.assertFalse(resultado["aprovado"])
        self.assertTrue(any("IFC2X3" in e for e in resultado["erros"]))

    def test_quantidade_abaixo_do_minimo_reprova(self):
        caso = evals_ifc.CASOS[0]
        resultado = evals_ifc.avaliar_caso(caso, ifc_sintetico(caso, quantidade=0))
        self.assertFalse(resultado["aprovado"])

    def test_tipo_de_propriedade_divergente_reprova(self):
        caso = evals_ifc.CASOS[0]
        ifc = ifc_sintetico(caso).replace("IFCBOOLEAN(.T.)", "IFCLABEL('sim')")
        resultado = evals_ifc.avaliar_caso(caso, ifc)
        self.assertFalse(resultado["aprovado"])
        self.assertTrue(any("esperado IFCBOOLEAN" in e for e in resultado["erros"]))

    def test_valor_sem_tipo_reprova_quando_ids_declara_tipo(self):
        caso = evals_ifc.CASOS[0]
        for valor in ("$", ".T."):
            ifc = ifc_sintetico(caso).replace("IFCBOOLEAN(.T.)", valor)
            resultado = evals_ifc.avaliar_caso(caso, ifc)
            self.assertFalse(resultado["aprovado"], valor)
            self.assertTrue(
                any("esperado IFCBOOLEAN" in e for e in resultado["erros"]), valor
            )

    def test_ifc_malformado_reprova_sem_excecao(self):
        resultado = evals_ifc.avaliar_caso(evals_ifc.CASOS[0], "isto não é IFC")
        self.assertFalse(resultado["aprovado"])

    def test_caso_ausente_e_desconhecido_sao_fail_closed(self):
        resultados = suite_completa()
        del resultados["parede-externa"]
        resultados["caso-inventado"] = resultados["porta-corta-fogo"]
        relatorio = evals_ifc.executar_suite(
            resultados, modelo="sintetico", prompt_versao="teste"
        )
        self.assertEqual(relatorio["aprovados"], 9)
        self.assertEqual(relatorio["desconhecidos"], ["caso-inventado"])


class TestIdsFailClosed(unittest.TestCase):
    def modelo(self):
        return evals_ifc.ModeloIFC(ifc_sintetico(evals_ifc.CASOS[0]))

    def test_faceta_fora_do_subconjunto_e_recusada(self):
        ids = evals_ifc.gerar_ids(evals_ifc.CASOS[0]).replace(
            "</requirements>",
            "<material><value><simpleValue>alvenaria</simpleValue></value>"
            "</material></requirements>",
        )
        erros = evals_ifc.validar_ids(self.modelo(), ids)
        self.assertTrue(any("fora do subconjunto" in e for e in erros))

    def test_doctype_entity_recusado(self):
        ids = '<!DOCTYPE ids [<!ENTITY x "y">]>' + evals_ifc.gerar_ids(
            evals_ifc.CASOS[0]
        )
        erros = evals_ifc.validar_ids(self.modelo(), ids)
        self.assertTrue(any("XXE" in e for e in erros))

    def test_faceta_de_aplicabilidade_fora_do_subconjunto_e_recusada(self):
        ids = evals_ifc.gerar_ids(evals_ifc.CASOS[0]).replace(
            "</applicability>",
            "<material><value><simpleValue>alvenaria</simpleValue></value>"
            "</material></applicability>",
        )
        erros = evals_ifc.validar_ids(self.modelo(), ids)
        self.assertTrue(any("aplicabilidade" in e for e in erros))

    def test_ids_malformado_e_sem_especificacao(self):
        self.assertTrue(evals_ifc.validar_ids(self.modelo(), "<ids>"))
        self.assertTrue(evals_ifc.validar_ids(self.modelo(), "<ids></ids>"))


class TestRegressao(unittest.TestCase):
    def relatorio(self, resultados):
        return evals_ifc.executar_suite(
            resultados, modelo="sintetico", prompt_versao="teste"
        )

    def test_regressao_e_melhoria_nomeadas(self):
        anterior = self.relatorio(suite_completa())
        resultados = suite_completa()
        caso = evals_ifc.CASOS[0]
        resultados[caso.id] = ifc_sintetico(caso, com_propriedades=False)
        atual = self.relatorio(resultados)
        comparacao = evals_ifc.comparar_regressao(anterior, atual)
        self.assertTrue(comparacao["comparavel"])
        self.assertEqual(comparacao["regressoes"], ["parede-externa"])
        inversa = evals_ifc.comparar_regressao(atual, anterior)
        self.assertEqual(inversa["melhorias"], ["parede-externa"])

    def test_conjuntos_diferentes_nao_comparaveis(self):
        comparacao = evals_ifc.comparar_regressao({"casos": []}, self.relatorio(suite_completa()))
        self.assertFalse(comparacao["comparavel"])


class TestCli(unittest.TestCase):
    def test_cli_aprova_e_reprova_com_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            manifesto = {}
            for caso in evals_ifc.CASOS:
                caminho = base / f"{caso.id}.ifc"
                caminho.write_text(ifc_sintetico(caso), encoding="utf-8")
                manifesto[caso.id] = str(caminho)
            manifesto_path = base / "resultados.json"
            manifesto_path.write_text(json.dumps(manifesto), encoding="utf-8")
            argv = [
                "--resultados",
                str(manifesto_path),
                "--modelo",
                "sintetico",
                "--prompt-versao",
                "teste",
            ]
            self.assertEqual(evals_ifc.main(argv), 0)

            manifesto["caso-inventado"] = manifesto["parede-externa"]
            manifesto_path.write_text(json.dumps(manifesto), encoding="utf-8")
            self.assertEqual(evals_ifc.main(argv), 1)
            del manifesto["caso-inventado"]
            manifesto_path.write_text(json.dumps(manifesto), encoding="utf-8")

            baseline_path = base / "baseline.json"
            baseline_path.write_text(json.dumps({"casos": []}), encoding="utf-8")
            self.assertEqual(evals_ifc.main([*argv, "--baseline", str(baseline_path)]), 1)

            manifesto_path.write_text("{invalido", encoding="utf-8")
            self.assertEqual(evals_ifc.main(argv), 2)
            manifesto_path.write_text(json.dumps({"parede-externa": 1}), encoding="utf-8")
            self.assertEqual(evals_ifc.main(argv), 2)


if __name__ == "__main__":
    unittest.main()
