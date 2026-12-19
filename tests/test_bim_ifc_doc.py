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
EXERCICIO = ROOT / "docs/evidencias/vtx-143-exercicio-sintetico-2026-12-16.md"


@unittest.skipUnless(
    DOC.is_file(),
    "documento migrado em 2026-12-19 (VTX-187) para o repositório privado "
    "SamAlencar/plataforma-projetos; conteúdo conferido lá e no manifesto",
)
class TestDominioBimIfcDoc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")
        cls.exercicio = EXERCICIO.read_text(encoding="utf-8")
        # Status efetivo: diário mais recente que cita o ID, senão o mestre.
        cls.backlog, _ = carregar(str(ROOT / "backlog"))
        cls.tarefas = {item["id"]: item for item in cls.backlog["tarefas"]}

    def test_dependencia_interna_e_escopo_preservados(self):
        self.assertEqual(self.tarefas["VTX-130"]["status"], "concluído")
        self.assertEqual(self.tarefas["VTX-143"]["depende_de"], ["VTX-130"])
        self.assertEqual(self.tarefas["VTX-143"]["fase"], "F13")

    def test_aceite_contem_glossario_e_mapa_por_disciplina(self):
        self.assertIn("## 10. Glossário de referência", self.texto)
        for termo in (
            "IFC",
            "openBIM",
            "STEP / SPF",
            "IfcRoot",
            "GlobalId",
            "Pset",
            "Qto",
            "IDS",
            "BCF",
            "MVD",
            "bSDD",
        ):
            self.assertIn(f"| **{termo}** |", self.texto)
        mapa = self.texto.split("## 4. Mapa representativo de entidades por disciplina", 1)[1].split(
            "## 5. IDS:", 1
        )[0]
        for disciplina in (
            "Arquitetura",
            "Estruturas",
            "Hidrossanitário",
            "Elétrica",
            "Climatização",
            "Infraestrutura",
            "Gestão e planejamento",
        ):
            self.assertIn(disciplina, mapa)
        for entidade in ("IfcWall", "IfcBeam", "IfcPipeSegment", "IfcCableSegment", "IfcDuctSegment", "IfcAlignment"):
            self.assertIn(f"`{entidade}`", mapa)

    def test_mapa_e_tabela_contigua_sem_linha_orfa(self):
        mapa = self.texto.split("## 4. Mapa representativo de entidades por disciplina", 1)[1].split(
            "## 5. IDS:", 1
        )[0]
        linhas = mapa.splitlines()
        indices = [i for i, linha in enumerate(linhas) if linha.startswith("|")]
        self.assertTrue(indices)
        bloco = linhas[indices[0] : indices[-1] + 1]
        # Nenhuma linha em branco dentro da tabela: linha órfã quebra a renderização.
        self.assertTrue(all(linha.startswith("|") for linha in bloco))
        self.assertTrue(any("Gestão e planejamento" in linha for linha in bloco))
        self.assertTrue(any("`IfcTask`" in linha for linha in bloco))

    def test_status_concluido_com_evidencia(self):
        self.assertEqual(self.tarefas["VTX-143"]["status"], "concluído")

    def test_exercicio_sintetico_file_schema_disciplina_camada(self):
        # FILE_SCHEMA manda no esquema; extensão STEP/SPF não identifica versão.
        self.assertIn("FILE_SCHEMA(('IFC4'))", self.exercicio)
        self.assertIn("STEP/SPF", self.exercicio)
        # Disciplina/entidade pelo mapa, incluindo a linha de gestão corrigida.
        for trecho in (
            "`IfcWall` | Arquitetura",
            "`IfcPipeSegment` | Hidrossanitário e incêndio",
            "`IfcTask` | Gestão e planejamento",
            "`IfcAlignment` | Infraestrutura e terraplenagem (IFC4.3)",
        ):
            self.assertIn(trecho, self.exercicio)
        # Entidade de IFC4.3 não é presumida em IFC4 nem ganha equivalência inventada.
        self.assertIn("Não presumir em IFC4", self.exercicio)
        self.assertIn("IFC4X3_ADD2", self.exercicio)
        self.assertIn("nunca inventar equivalência", self.exercicio)
        # Camadas de validação distintas e identidade via IfcRoot/GlobalId.
        for camada in ("Sintaxe", "Esquema IFC declarado", "IDS (facetas Entity + Property)", "Geometria/clash"):
            self.assertIn(camada, self.exercicio)
        self.assertIn("IfcRoot", self.exercicio)
        self.assertIn("GlobalId", self.exercicio)
        self.assertIn("VTX-143 concluído com evidência", self.exercicio)
        # O documento de domínio aponta para o exercício aplicado.
        self.assertIn("vtx-143-exercicio-sintetico-2026-12-16.md", self.texto)

    def test_entidades_representativas_existem_nos_esquemas_oficiais(self):
        import ifcopenshell.ifcopenshell_wrapper as wrapper

        amostras = {
            "IFC2X3": ("IfcWall", "IfcBeam"),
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
