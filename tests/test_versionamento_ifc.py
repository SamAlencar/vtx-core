"""VTX-151: contrato do ADR de versionamento IFC e exercício sintético.

A simulação abaixo é um modelo de referência mínimo das regras das seções
2 e 6 do ADR (merge de 3 vias por elemento/propriedade e detector de
GlobalId regerado), exercitado só com dados sintéticos. Não é código de
produto: a implementação real (tabelas, script IfcOpenShell, fila de
geometria) segue nas tarefas próprias nomeadas no ADR.
"""

from __future__ import annotations

import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from backlog_lib import carregar

DOC = ROOT / "knowledge/engenharia/bim/versionamento-ifc.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-151-fechamento-versionamento-ifc-2026-12-16.md"
INDEX = ROOT / "knowledge/INDEX.md"


def merge_tres_vias(base, nosso, deles):
    """Merge por GlobalId; devolve (resultado, conflitos ordenados).

    Elemento: {"classe": str, "props": dict, "relacoes": tuple}.
    Conflito: (global_id, campo), campo "elemento", "classe", "relacoes"
    ou o nome da propriedade em disputa.
    """
    resultado = {}
    conflitos = []
    for gid in sorted(set(base) | set(nosso) | set(deles)):
        b, n, d = base.get(gid), nosso.get(gid), deles.get(gid)
        if n == d:
            if n is not None:
                resultado[gid] = n
            continue
        if b is None:
            if n is None or d is None:
                resultado[gid] = d if n is None else n
            else:
                conflitos.append((gid, "elemento"))
            continue
        if n is None or d is None:
            outro = d if n is None else n
            if outro == b:
                continue
            conflitos.append((gid, "elemento"))
            continue
        elemento = {"classe": b["classe"], "props": {}, "relacoes": b["relacoes"]}
        for campo in ("classe", "relacoes"):
            if n[campo] == d[campo]:
                elemento[campo] = n[campo]
            elif n[campo] == b[campo]:
                elemento[campo] = d[campo]
            elif d[campo] == b[campo]:
                elemento[campo] = n[campo]
            else:
                conflitos.append((gid, campo))
        for prop in sorted(set(b["props"]) | set(n["props"]) | set(d["props"])):
            vb, vn, vd = (lado["props"].get(prop) for lado in (b, n, d))
            if vn == vd:
                valor = vn
            elif vn == vb:
                valor = vd
            elif vd == vb:
                valor = vn
            else:
                conflitos.append((gid, prop))
                continue
            if valor is not None:
                elemento["props"][prop] = valor
        resultado[gid] = elemento
    return resultado, sorted(conflitos)


def globalid_regerado_suspeito(base, novo):
    """Detector da seção 2: >50% de GlobalId novos e classes parecidas.

    "Parecida" operacionalizado no exercício: mesmo conjunto de classes e
    contagem por classe igual. Fora disso, não suspeita.
    """
    if not novo:
        return False
    novos = set(novo) - set(base)
    if len(novos) / len(novo) <= 0.5:
        return False
    classes_base = Counter(elemento["classe"] for elemento in base.values())
    classes_novo = Counter(elemento["classe"] for elemento in novo.values())
    return classes_base == classes_novo


def parede(nome="Parede A", altura=2800, relacoes=()):
    return {
        "classe": "IfcWall",
        "props": {"Pset_WallCommon.Nome": nome, "Qto.Altura": altura},
        "relacoes": tuple(relacoes),
    }


class TestAdrVersionamentoIfc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")
        backlog, _ = carregar(str(ROOT / "backlog"))
        cls.tarefas = {item["id"]: item for item in backlog["tarefas"]}

    def test_aceite_adr_com_opcoes_pros_contras_e_decisao(self):
        for opcao in (
            "**A. Snapshot completo**",
            "B. Delta textual (estilo git)",
            "C. Objetos por hash (estilo Speckle)",
            "**D. Híbrido (proposto)**",
        ):
            self.assertIn(opcao, self.texto)
        self.assertIn("| Opção | Como | Prós | Contras |", self.texto)
        self.assertIn("Adotar **D (snapshot completo + índice por elemento)**", self.texto)
        self.assertIn("2.000 paredes", self.texto)
        self.assertIn("[Versionamento de modelos IFC](engenharia/bim/versionamento-ifc.md)", self.indice)

    def test_backlog_concluido_com_dependencias_preservadas(self):
        tarefa = self.tarefas["VTX-151"]
        self.assertEqual(tarefa["status"], "concluído")
        self.assertEqual(tarefa["depende_de"], ["VTX-145", "VTX-025"])

    def test_evidencia_nomeia_limites_fora_do_aceite(self):
        for limite in ("VTX-144", "VTX-145", "VTX-152", "simulação sintética"):
            self.assertIn(limite, self.evidencia)


class TestExercicioMerge(unittest.TestCase):
    def test_sem_conflito_propriedades_distintas_e_adicao(self):
        base = {"g1": parede()}
        nosso = {"g1": parede(nome="Parede A revisada")}
        deles = {"g1": parede(altura=3000), "g2": parede(nome="Parede B")}
        resultado, conflitos = merge_tres_vias(base, nosso, deles)
        self.assertEqual(conflitos, [])
        self.assertEqual(resultado["g1"]["props"]["Pset_WallCommon.Nome"], "Parede A revisada")
        self.assertEqual(resultado["g1"]["props"]["Qto.Altura"], 3000)
        self.assertIn("g2", resultado)

    def test_conflito_de_pset_mesma_propriedade(self):
        base = {"g1": parede()}
        nosso = {"g1": parede(altura=3000)}
        deles = {"g1": parede(altura=3200)}
        resultado, conflitos = merge_tres_vias(base, nosso, deles)
        self.assertEqual(conflitos, [("g1", "Qto.Altura")])
        self.assertNotIn("Qto.Altura", resultado["g1"]["props"])

    def test_remocao_contra_edicao_e_contra_relacao(self):
        base = {"g1": parede(), "g2": parede(nome="Parede B")}
        nosso = {}
        deles = {
            "g1": parede(nome="Parede A editada"),
            "g2": parede(nome="Parede B", relacoes=("IfcRelVoidsElement:janela-1",)),
        }
        resultado, conflitos = merge_tres_vias(base, nosso, deles)
        self.assertEqual(conflitos, [("g1", "elemento"), ("g2", "elemento")])
        self.assertEqual(resultado, {})

    def test_remocao_sem_edicao_do_outro_lado_aplica(self):
        base = {"g1": parede(), "g2": parede(nome="Parede B")}
        resultado, conflitos = merge_tres_vias(base, {"g1": parede()}, dict(base))
        self.assertEqual(conflitos, [])
        self.assertEqual(sorted(resultado), ["g1"])


class TestDetectorGlobalId(unittest.TestCase):
    def test_regerado_com_classes_iguais_suspeita(self):
        base = {f"g{i}": parede(nome=f"P{i}") for i in range(4)}
        novo = {f"h{i}": parede(nome=f"P{i}") for i in range(4)}
        self.assertTrue(globalid_regerado_suspeito(base, novo))

    def test_edicao_normal_nao_suspeita(self):
        base = {f"g{i}": parede(nome=f"P{i}") for i in range(4)}
        novo = dict(base)
        novo["g4"] = parede(nome="P4")
        self.assertFalse(globalid_regerado_suspeito(base, novo))

    def test_regerado_com_classes_diferentes_nao_suspeita(self):
        base = {f"g{i}": parede(nome=f"P{i}") for i in range(4)}
        novo = {
            f"h{i}": {"classe": "IfcBeam", "props": {}, "relacoes": ()} for i in range(4)
        }
        self.assertFalse(globalid_regerado_suspeito(base, novo))


if __name__ == "__main__":
    unittest.main()
