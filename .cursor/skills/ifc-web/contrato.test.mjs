import { test } from "node:test";
import assert from "node:assert/strict";
import {
  nomeObrigatorio,
  validarBytesIFC,
  validarCaminhoLocal,
  validarCor,
  validarGuids,
  validarIdInteiro,
  validarNomeModelo,
  validarTipoIFC,
} from "./contrato.mjs";

test("bytes: aceita Uint8Array/ArrayBuffer e recusa vazio ou texto", () => {
  assert.equal(validarBytesIFC(new Uint8Array([1, 2])).byteLength, 2);
  assert.equal(validarBytesIFC(new ArrayBuffer(3)).byteLength, 3);
  for (const invalido of [new Uint8Array(0), "", "ISO-10303-21;", [1], null]) {
    assert.throws(() => validarBytesIFC(invalido), /ausentes ou vazios/);
  }
});

test("caminho local: garante barra final e recusa CDN ou fuga", () => {
  assert.equal(validarCaminhoLocal("/wasm"), "/wasm/");
  assert.equal(validarCaminhoLocal("app/wasm/"), "app/wasm/");
  for (const externo of [
    "https://unpkg.com/web-ifc/",
    "//unpkg.com/web-ifc/",
    "http:evil",
    "/wasm/../segredo/",
    "/wasm\\worker/",
    "",
    42,
  ]) {
    assert.throws(() => validarCaminhoLocal(externo), /local inválido|sem CDN/);
  }
});

test("tipo IFC: normaliza caixa e recusa não textual", () => {
  assert.equal(validarTipoIFC(" IfcWall "), "IFCWALL");
  for (const invalido of [42, "", "IFC WALL", null]) {
    assert.throws(() => validarTipoIFC(invalido), /tipo IFC desconhecido/);
  }
});

test("ids inteiros: recusa fracionário, texto e negativo", () => {
  assert.equal(validarIdInteiro(0, "modelID", { permitirZero: true }), 0);
  assert.equal(validarIdInteiro(7, "expressID"), 7);
  for (const invalido of [0, -1, 1.5, "7", null]) {
    assert.throws(() => validarIdInteiro(invalido, "expressID"), /inválido/);
  }
});

test("guids: exige formato GlobalId e remove duplicados", () => {
  const guid = "0aB_$1234567890abcDEF1";
  assert.equal(guid.length, 22);
  assert.deepEqual(validarGuids([guid, guid]), [guid]);
  for (const invalido of [[], ["curto"], [42], "não-lista"]) {
    assert.throws(() => validarGuids(invalido), /GlobalId/);
  }
});

test("cor, nome do modelo e nome obrigatório falham fechado", () => {
  assert.equal(validarCor("#F5c400"), "#F5c400");
  assert.throws(() => validarCor("amarelo"), /cor de destaque inválida/);
  assert.equal(validarNomeModelo(" torre-a.ifc "), "torre-a.ifc");
  for (const invalido of ["", "pasta/torre.ifc", 42]) {
    assert.throws(() => validarNomeModelo(invalido), /nome do modelo inválido/);
  }
  assert.equal(nomeObrigatorio(" Pset_WallCommon ", "Pset"), "Pset_WallCommon");
  for (const invalido of [undefined, null, "  "]) {
    assert.throws(() => nomeObrigatorio(invalido, "Pset"), /sem nome/);
  }
});
