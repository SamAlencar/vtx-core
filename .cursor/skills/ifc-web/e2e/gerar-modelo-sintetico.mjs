// Modelo IFC4 sintético determinístico da VTX-152 (parte 3, lado That Open):
// N paredes idênticas em grade, GlobalId derivado do índice, para medir
// carga, diff visual (destaque por GlobalId) e fluidez 3D em navegador real
// sem modelo real, sem rede e sem dependência nova. Dado 100% sintético:
// nenhum número daqui representa modelo do Eng (TM-261/TM-264 pendentes).
//
// A geometria compartilhada segue o padrão da fixture parede-ifc4.ifc
// (IfcExtrudedAreaSolid de perfil retangular); cada parede só muda o
// IfcLocalPlacement. Categorias do diff são disjuntas e determinísticas:
// alterados/adicionados/removidos = 1% cada (índices ≡ 0/33/66 mod 100),
// a mesma proporção de edição das medições das partes 1 e 2.

const ALFABETO_GUID =
  "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$";

/** GlobalId IFC (22 caracteres) determinístico a partir do índice. */
export function globalIdSintetico(indice) {
  if (!Number.isInteger(indice) || indice < 0) {
    throw new Error(`índice inválido para GlobalId sintético: ${indice}`);
  }
  let resto = indice + 1;
  let guid = "";
  while (resto > 0) {
    guid = ALFABETO_GUID[resto % 64] + guid;
    resto = Math.floor(resto / 64);
  }
  // Prefixo fixo "1" + zeros: 22 caracteres, primeiro nunca é "$" nem "_".
  return ("1" + guid.padStart(21, "0")).slice(0, 22);
}

/** Categorias do diff visual: listas de GlobalId disjuntas, 1% cada. */
export function categoriasDiff(total) {
  if (!Number.isInteger(total) || total < 100) {
    throw new Error(`total inválido para categorias do diff: ${total}`);
  }
  const alterados = [];
  const adicionados = [];
  const removidos = [];
  for (let i = 0; i < total; i++) {
    if (i % 100 === 0) alterados.push(globalIdSintetico(i));
    else if (i % 100 === 33) adicionados.push(globalIdSintetico(i));
    else if (i % 100 === 66) removidos.push(globalIdSintetico(i));
  }
  return { alterados, adicionados, removidos };
}

/**
 * IFC4 (STEP) com `total` paredes em grade quadrada, espaçamento de
 * 6.000 mm, parede de 5.000 × 200 × 3.000 mm. Devolve texto; quem chama
 * codifica em bytes. Fail-closed fora de 100..50.000 paredes.
 */
export function gerarIfcSintetico(total) {
  if (!Number.isInteger(total) || total < 100 || total > 50_000) {
    throw new Error(`total de paredes fora do intervalo suportado: ${total}`);
  }
  const colunas = Math.ceil(Math.sqrt(total));
  const linhas = [
    "ISO-10303-21;",
    "HEADER;",
    "FILE_DESCRIPTION(('ViewDefinition[DesignTransferView]'),'2;1');",
    "FILE_NAME('sintetico-vtx152.ifc','2026-12-17T00:00:00',(''),(''),'VTX-152','VTX-152','');",
    "FILE_SCHEMA(('IFC4'));",
    "ENDSEC;",
    "DATA;",
    "#1=IFCPROJECT('0Oq3Li8SL0yBEEKtPDu8ph',$,'Sintetico VTX-152',$,$,$,$,(#10),#5);",
    "#2=IFCSIUNIT(*,.LENGTHUNIT.,.MILLI.,.METRE.);",
    "#3=IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.);",
    "#4=IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.);",
    "#5=IFCUNITASSIGNMENT((#2,#3,#4));",
    "#6=IFCCARTESIANPOINT((0.,0.,0.));",
    "#7=IFCDIRECTION((0.,0.,1.));",
    "#8=IFCDIRECTION((1.,0.,0.));",
    "#9=IFCAXIS2PLACEMENT3D(#6,#7,#8);",
    "#10=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-05,#9,$);",
    "#11=IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body','Model',*,*,*,*,#10,$,.MODEL_VIEW.,$);",
    "#12=IFCSITE('3kBGbOlODFufWPOs__Ogdz',$,'Terreno',$,$,$,$,$,$,$,$,$,$,$);",
    "#13=IFCRELAGGREGATES('1$4OPzOeX1FuRyVLQkcMEC',$,$,$,#1,(#12));",
    "#14=IFCBUILDING('28lwYQ4I595fusSr1UudoC',$,'Edificio',$,$,$,$,$,$,$,$,$);",
    "#15=IFCRELAGGREGATES('23zU9dxXvEEfkyZe45Fwjb',$,$,$,#12,(#14));",
    "#16=IFCBUILDINGSTOREY('2RUsu1hhD4heO_Kly9Qelx',$,'Terreo',$,$,$,$,$,$,$);",
    "#17=IFCRELAGGREGATES('0PNoNJ8jLE5vX70IUvAgFJ',$,$,$,#14,(#16));",
    // Forma compartilhada por todas as paredes (mesmo padrão da fixture).
    "#18=IFCCARTESIANPOINTLIST2D(((0.,0.),(0.,200.),(5000.,200.),(5000.,0.),(0.,0.)));",
    "#19=IFCINDEXEDPOLYCURVE(#18,$,.F.);",
    "#20=IFCDIRECTION((0.,0.,1.));",
    "#21=IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,$,#19);",
    "#22=IFCCARTESIANPOINT((0.,0.,0.));",
    "#23=IFCDIRECTION((0.,0.,1.));",
    "#24=IFCDIRECTION((1.,0.,0.));",
    "#25=IFCAXIS2PLACEMENT3D(#22,#23,#24);",
    "#26=IFCEXTRUDEDAREASOLID(#21,#25,#20,3000.);",
    "#27=IFCSHAPEREPRESENTATION(#11,'Body','SweptSolid',(#26));",
    "#28=IFCPRODUCTDEFINITIONSHAPE($,$,(#27));",
  ];
  const paredes = [];
  let proximo = 29;
  for (let i = 0; i < total; i++) {
    const x = (i % colunas) * 6000;
    const y = Math.floor(i / colunas) * 6000;
    const ponto = proximo++;
    const eixo = proximo++;
    const local = proximo++;
    const parede = proximo++;
    linhas.push(`#${ponto}=IFCCARTESIANPOINT((${x}.,${y}.,0.));`);
    linhas.push(`#${eixo}=IFCAXIS2PLACEMENT3D(#${ponto},$,$);`);
    linhas.push(`#${local}=IFCLOCALPLACEMENT($,#${eixo});`);
    linhas.push(
      `#${parede}=IFCWALL('${globalIdSintetico(i)}',$,'Parede sintetica ${i}',$,$,#${local},#28,$,$);`,
    );
    paredes.push(`#${parede}`);
  }
  linhas.push(
    `#${proximo}=IFCRELCONTAINEDINSPATIALSTRUCTURE('3nPB_645f6Px_vip3hnG$z',$,$,$,(${paredes.join(",")}),#16);`,
    "ENDSEC;",
    "END-ISO-10303-21;",
  );
  return linhas.join("\n") + "\n";
}

/** Resumo puro dos tempos de quadro (ms) medidos via requestAnimationFrame. */
export function resumirQuadros(deltasMs) {
  if (!Array.isArray(deltasMs) || deltasMs.length === 0) {
    throw new Error("sem quadros para resumir");
  }
  for (const delta of deltasMs) {
    if (!Number.isFinite(delta) || delta < 0) {
      throw new Error(`tempo de quadro inválido: ${delta}`);
    }
  }
  const ordenados = [...deltasMs].sort((a, b) => a - b);
  const soma = ordenados.reduce((acc, valor) => acc + valor, 0);
  const mediaMs = soma / ordenados.length;
  const indiceP95 = Math.min(
    ordenados.length - 1,
    Math.ceil(0.95 * ordenados.length) - 1,
  );
  return {
    quadros: ordenados.length,
    mediaMs: Math.round(mediaMs * 100) / 100,
    p95Ms: Math.round(ordenados[indiceP95] * 100) / 100,
    maxMs: Math.round(ordenados.at(-1) * 100) / 100,
    fpsMedio: mediaMs > 0 ? Math.round((1000 / mediaMs) * 10) / 10 : null,
  };
}
