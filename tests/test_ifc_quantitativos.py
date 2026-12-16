"""Testes da skill ifc-quantitativos (VTX-159) em modelo de exemplo sintético."""

import pathlib
import tempfile
import unittest
import zipfile

from vtx_ifc import quantitativos as q

RAIZ = pathlib.Path(__file__).resolve().parents[1]

# Modelo de exemplo: duas paredes e uma laje com quantidades declaradas,
# uma porta sem quantidades e um conjunto órfão (aviso, não descarte).
MODELO = """ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition[DesignTransferView]'),'2;1');
FILE_NAME('exemplo.ifc','2026-12-16T00:00:00',(''),(''),'VTX','VTX','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCPROJECT('0ProjetoExemplo000001',$,'Exemplo',$,$,$,$,$,#2);
#2=IFCUNITASSIGNMENT((#3,#4,#5));
#3=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
#4=IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.);
#5=IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.);
#10=IFCWALL('1ParedeExterna0000001',$,'Parede externa',$,$,$,$,$,$);
#11=IFCWALL('1ParedeInterna0000002',$,'Parede interna',$,$,$,$,$,$);
#12=IFCSLAB('1LajeExemplo000000003',$,'Laje',$,$,$,$,$,$);
#13=IFCDOOR('1PortaExemplo00000004',$,'Porta',$,$,$,$,$,$,$);
#20=IFCQUANTITYLENGTH('Length',$,$,5.0,$);
#21=IFCQUANTITYAREA('GrossSideArea',$,#4,15.0,$);
#22=IFCQUANTITYVOLUME('GrossVolume',$,#5,3.0,$);
#23=IFCELEMENTQUANTITY('2QtoParedeExterna0001',$,'Qto_WallBaseQuantities',$,$,(#20,#21,#22));
#24=IFCRELDEFINESBYPROPERTIES('3RelParedeExterna0001',$,$,$,(#10),#23);
#30=IFCQUANTITYLENGTH('Length',$,$,3.0,$);
#31=IFCQUANTITYAREA('GrossSideArea',$,#4,8.4,$);
#32=IFCELEMENTQUANTITY('2QtoParedeInterna0002',$,'Qto_WallBaseQuantities',$,$,(#30,#31));
#33=IFCRELDEFINESBYPROPERTIES('3RelParedeInterna0002',$,$,$,(#11),#32);
#40=IFCQUANTITYAREA('GrossArea',$,#4,20.0,$);
#41=IFCQUANTITYVOLUME('GrossVolume',$,#5,4.0,$);
#42=IFCQUANTITYCOUNT('Count',$,$,1,$);
#43=IFCELEMENTQUANTITY('2QtoLajeExemplo000003',$,'Qto_SlabBaseQuantities',$,$,(#40,#41,#42));
#44=IFCRELDEFINESBYPROPERTIES('3RelLajeExemplo000003',$,$,$,(#12),#43);
#50=IFCPROPERTYSET('2PsetPortaExemplo0004',$,'Pset_DoorCommon',$,());
#51=IFCRELDEFINESBYPROPERTIES('3RelPortaExemplo00004',$,$,$,(#13),#50);
#70=IFCBUILDINGSTOREY('4PavimentoExemplo0001',$,'Térreo',$,$,$,$,$,$);
#71=IFCRELCONTAINEDINSPATIALSTRUCTURE('5RelContidoExemplo001',$,$,$,(#10,#11,#12,#13),#70);
#60=IFCQUANTITYLENGTH('Length',$,$,1.0,$);
#61=IFCELEMENTQUANTITY('2QtoOrfaoExemplo00005',$,'Qto_Orfao',$,$,(#60));
ENDSEC;
END-ISO-10303-21;
"""


class TestQuantitativos(unittest.TestCase):
    def test_extrai_quantidades_por_elemento(self):
        resultado = q.extrair(MODELO)
        self.assertEqual(len(resultado.linhas), 8)
        parede = [linha for linha in resultado.linhas if linha.elemento == "Parede externa"]
        self.assertEqual(
            {(linha.quantidade, linha.valor, linha.unidade) for linha in parede},
            {
                ("Length", 5.0, "(comprimento, unidade do projeto)"),
                ("GrossSideArea", 15.0, "m²"),
                ("GrossVolume", 3.0, "m³"),
            },
        )
        self.assertTrue(all(linha.origem == "elemento" for linha in resultado.linhas))

    def test_totais_por_quantidade_e_unidade(self):
        totais = {total[0]: total for total in q.extrair(MODELO).totais}
        self.assertEqual(totais["GrossSideArea"][3:], (23.4, 2))
        self.assertEqual(totais["GrossVolume"][3:], (7.0, 2))
        self.assertEqual(totais["Count"][3:], (1.0, 1))

    def test_sem_quantidades_e_orfao_sao_explicitos(self):
        resultado = q.extrair(MODELO)
        self.assertEqual(len(resultado.sem_quantidades), 1)
        self.assertIn("Porta", resultado.sem_quantidades[0])
        self.assertTrue(any("Qto_Orfao" in aviso for aviso in resultado.avisos))

    def test_xlsx_e_memorial(self):
        resultado = q.extrair(MODELO)
        with tempfile.TemporaryDirectory() as tmp:
            destino = pathlib.Path(tmp) / "quantitativos.xlsx"
            q.gerar_xlsx(resultado, destino)
            with zipfile.ZipFile(destino) as pacote:
                detalhe = pacote.read("xl/worksheets/sheet1.xml").decode()
                totais = pacote.read("xl/worksheets/sheet2.xml").decode()
            self.assertIn("Parede externa", detalhe)
            self.assertIn("23.4", totais)
        memorial = q.gerar_memorial(resultado)
        self.assertIn("rascunho", memorial)
        self.assertIn("revisão do projetista", memorial)
        self.assertIn("GrossSideArea", memorial)
        self.assertIn("Elementos sem quantidades declaradas", memorial)
        self.assertIn("Não contém texto de norma", memorial)

    def test_recusa_valor_negativo_e_referencia_quebrada(self):
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair(MODELO.replace("5.0,$);\n#21", "-5.0,$);\n#21"))
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair(MODELO.replace("(#10),#23", "(#10),#999"))
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair("não é um IFC")

    def test_recusa_quantidade_duplicada_no_elemento(self):
        duplicado = MODELO.replace(
            "#24=IFCRELDEFINESBYPROPERTIES('3RelParedeExterna0001',$,$,$,(#10),#23);",
            "#24=IFCRELDEFINESBYPROPERTIES('3RelParedeExterna0001',$,$,$,(#10),#23);\n"
            "#25=IFCRELDEFINESBYPROPERTIES('3RelParedeExterna0002',$,$,$,(#10),#23);",
        )
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair(duplicado)

    def test_elemento_prevalece_sobre_tipo_sem_duplicar_total(self):
        modelo = MODELO.replace(
            "ENDSEC;\nEND-ISO-10303-21;",
            "#960=IFCQUANTITYAREA('GrossSideArea',$,#4,99.0,$);\n"
            "#961=IFCELEMENTQUANTITY('2QtoTipoParede0000001',$,'Qto_Tipo',$,$,(#960));\n"
            "#962=IFCWALLTYPE('1TipoParede0000000001',$,'Tipo parede',$,$,(#961),$,$,$,$);\n"
            "#963=IFCRELDEFINESBYTYPE('3RelTipoParede0000001',$,$,$,(#10),#962);\n"
            "ENDSEC;\nEND-ISO-10303-21;",
            1,
        )
        resultado = q.extrair(modelo)
        linhas = [linha for linha in resultado.linhas
                  if linha.quantidade == "GrossSideArea"
                  and linha.elemento == "Parede externa"]
        self.assertEqual([(linha.valor, linha.origem) for linha in linhas], [(15.0, "elemento")])
        self.assertTrue(any("prevalecer a do elemento" in a for a in resultado.avisos))

    def test_recusa_referencia_quebrada_em_contencao_e_no_tipo(self):
        contido = MODELO.replace(
            "ENDSEC;\nEND-ISO-10303-21;",
            "#970=IFCRELCONTAINEDINSPATIALSTRUCTURE('3RelContem0000000001',$,$,$,(#999),#1);\n"
            "ENDSEC;\nEND-ISO-10303-21;",
            1,
        )
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair(contido)
        tipo_quebrado = MODELO.replace(
            "ENDSEC;\nEND-ISO-10303-21;",
            "#962=IFCWALLTYPE('1TipoParede0000000001',$,'Tipo parede',$,$,(#999),$,$,$,$);\n"
            "#963=IFCRELDEFINESBYTYPE('3RelTipoParede0000001',$,$,$,(#10),#962);\n"
            "ENDSEC;\nEND-ISO-10303-21;",
            1,
        )
        with self.assertRaises(q.ErroQuantitativos):
            q.extrair(tipo_quebrado)

    def test_skill_existe_e_manda_revisao_do_projetista(self):
        skill = RAIZ / ".cursor" / "skills" / "ifc-quantitativos" / "SKILL.md"
        texto = skill.read_text(encoding="utf-8")
        self.assertIn("name: ifc-quantitativos", texto)
        self.assertIn("vtx_ifc.quantitativos", texto)
        self.assertIn("revisão do projetista", texto)
        self.assertIn("nunca invente", texto.lower())


if __name__ == "__main__":
    unittest.main()
