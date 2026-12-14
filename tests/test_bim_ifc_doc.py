"""VTX-143: contrato documental da base de domínio BIM/IFC."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from backlog_lib import carregar

DOC = ROOT / "projects/plataforma-projetos/conhecimento/bim-ifc.md"
INDEX = ROOT / "knowledge/INDEX.md"


class TestDominioBimIfcDoc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")
        # Status efetivo: diário mais recente que cita o ID, senão o mestre.
        cls.backlog, _ = carregar(str(ROOT / "backlog"))
        cls.tarefas = {item["id"]: item for item in cls.backlog["tarefas"]}

    def test_dependencia_interna_e_escopo_preservados(self):
        self.assertEqual(self.tarefas["VTX-130"]["status"], "concluído")
        self.assertEqual(self.tarefas["VTX-143"]["depende_de"], ["VTX-130"])
        self.assertEqual(self.tarefas["VTX-143"]["fase"], "F13")

    def test_aceite_contem_glossario_e_mapa_por_disciplina(self):
        self.assertIn("## 10. Glossário de referência", self.texto)
        for termo in ("IFC", "openBIM", "GlobalId", "Pset", "Qto", "IDS", "BCF", "MVD", "bSDD"):
            self.assertIn(f"| **{termo}** |", self.texto)
        mapa = self.texto.split("## 4. Mapa representativo de entidades por disciplina", 1)[1].split(
            "## 5. IDS:", 1
        )[0]
        for disciplina in ("Arquitetura", "Estruturas", "Hidrossanitário", "Elétrica", "Climatização", "Infraestrutura"):
            self.assertIn(disciplina, mapa)
        for entidade in ("IfcWall", "IfcBeam", "IfcPipeSegment", "IfcCableSegment", "IfcDuctSegment", "IfcAlignment"):
            self.assertIn(f"`{entidade}`", mapa)

    def test_entidades_representativas_existem_nos_esquemas_oficiais(self):
        import ifcopenshell.ifcopenshell_wrapper as wrapper

        amostras = {
            "IFC2X3": ("IfcWall", "IfcBeam", "IfcPipeSegment", "IfcCableSegment", "IfcDuctSegment"),
            "IFC4": ("IfcWall", "IfcBeam", "IfcPipeSegment", "IfcCableSegment", "IfcDuctSegment"),
            "IFC4X3_ADD2": ("IfcWall", "IfcBeam", "IfcAlignment", "IfcRoad", "IfcBridge"),
        }
        for nome_esquema, entidades in amostras.items():
            with self.subTest(esquema=nome_esquema):
                esquema = wrapper.schema_by_name(nome_esquema)
                for entidade in entidades:
                    with self.subTest(entidade=entidade):
                        self.assertIsNotNone(esquema.declaration_by_name(entidade))


    def test_fontes_publicas_sao_linkadas_e_rastreaveis(self):
        fontes = self.texto.split("## 11. Fontes públicas", 1)[1]
        self.assertIn("buildingSMART", fontes)
        self.assertIn("ISO 16739-1:2024", fontes)
        self.assertIn("IfcOpenShell", fontes)
        self.assertIn("That Open", fontes)
        links = [linha for linha in fontes.splitlines() if "](" in linha]
        self.assertGreaterEqual(len(links), 8)
        self.assertTrue(all("https://" in linha or "../docs/lacunas-vtx.md" in linha for linha in links))

    def test_limites_ids_mvd_e_implementacao_nao_sao_confundidos(self):
        self.assertIn("IDS verifica requisitos de informação", self.texto)
        self.assertIn("não verifica, por si só, geometria", self.texto)
        self.assertIn("IFC4.3 ADD2", self.texto)
        self.assertIn("Design Transfer View", self.texto)
        self.assertIn("não significa que a plataforma já tenha integração", self.texto)
        self.assertIn("Não implementa essas capacidades", self.texto)

    def test_documento_esta_indexado(self):
        self.assertIn("../projects/plataforma-projetos/conhecimento/bim-ifc.md", self.indice)


if __name__ == "__main__":
    unittest.main()
