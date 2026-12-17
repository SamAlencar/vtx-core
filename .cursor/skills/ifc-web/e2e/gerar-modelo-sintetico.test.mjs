// Testes puros do modelo sintético da VTX-152 (sem navegador nem rede):
// determinismo, GlobalId válido e único, categorias do diff disjuntas a 1%
// e resumo de quadros fail-closed. A medição real roda no job ifc-web.
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  categoriasDiff,
  gerarIfcSintetico,
  globalIdSintetico,
  resumirQuadros,
} from "./gerar-modelo-sintetico.mjs";

const PADRAO_GUID = /^[0-9A-Za-z_$]{22}$/;

test("GlobalId sintético é válido, determinístico e único", () => {
  const guids = new Set();
  for (const i of [0, 1, 63, 64, 1999, 9999, 49999]) {
    const guid = globalIdSintetico(i);
    assert.match(guid, PADRAO_GUID);
    assert.equal(guid, globalIdSintetico(i));
    guids.add(guid);
  }
  assert.equal(guids.size, 7);
  assert.throws(() => globalIdSintetico(-1));
  assert.throws(() => globalIdSintetico(1.5));
});

test("categorias do diff: 1% cada, disjuntas, nas escalas medidas", () => {
  for (const total of [2000, 10000]) {
    const { alterados, adicionados, removidos } = categoriasDiff(total);
    assert.equal(alterados.length, total / 100);
    assert.equal(adicionados.length, total / 100);
    assert.equal(removidos.length, total / 100);
    const todos = [...alterados, ...adicionados, ...removidos];
    assert.equal(new Set(todos).size, todos.length);
    for (const guid of todos) assert.match(guid, PADRAO_GUID);
  }
  assert.throws(() => categoriasDiff(50));
});

test("IFC sintético: N paredes, GlobalIds únicos, estrutura IFC4", () => {
  const texto = gerarIfcSintetico(2000);
  assert.ok(texto.startsWith("ISO-10303-21;"));
  assert.ok(texto.includes("FILE_SCHEMA(('IFC4'));"));
  assert.ok(texto.trimEnd().endsWith("END-ISO-10303-21;"));
  const paredes = [...texto.matchAll(/IFCWALL\('([^']+)'/g)].map((m) => m[1]);
  assert.equal(paredes.length, 2000);
  assert.equal(new Set(paredes).size, 2000);
  assert.equal(paredes[0], globalIdSintetico(0));
  assert.equal(paredes.at(-1), globalIdSintetico(1999));
  // Determinístico: gerar de novo produz o mesmo arquivo.
  assert.equal(gerarIfcSintetico(2000), texto);
  assert.throws(() => gerarIfcSintetico(99));
  assert.throws(() => gerarIfcSintetico(50001));
  assert.throws(() => gerarIfcSintetico(2000.5));
});

test("resumo de quadros: média, p95, máximo e fps", () => {
  const deltas = Array.from({ length: 60 }, (_, i) => 16 + (i % 5));
  const resumo = resumirQuadros(deltas);
  assert.equal(resumo.quadros, 60);
  assert.equal(resumo.mediaMs, 18);
  assert.equal(resumo.maxMs, 20);
  assert.ok(resumo.p95Ms >= 19 && resumo.p95Ms <= 20);
  assert.equal(resumo.fpsMedio, 55.6);
  assert.throws(() => resumirQuadros([]));
  assert.throws(() => resumirQuadros([16, Number.NaN]));
  assert.throws(() => resumirQuadros([-1]));
});
