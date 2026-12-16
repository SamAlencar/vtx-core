import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const ler = (nome) => readFile(new URL(nome, import.meta.url), "utf8");

test("pins diretos coincidem entre package.json e package-lock.json", async () => {
  const pkg = JSON.parse(await ler("./package.json"));
  const lock = JSON.parse(await ler("./package-lock.json"));
  for (const nome of ["@thatopen/components", "@thatopen/fragments", "web-ifc", "three", "camera-controls"]) {
    assert.equal(lock.packages[""].dependencies[nome], pkg.dependencies[nome], nome);
    assert.equal(lock.packages[`node_modules/${nome}`].version, pkg.dependencies[nome], nome);
  }
});

test("visualizador usa WASM e Worker locais sem fallback de CDN", async () => {
  const fonte = await ler("./visualizador.ts");
  const codigo = fonte.replace(/^\s*\/\/.*$/gm, "").replace(/\/\/[^\n]*$/gm, "");
  assert.match(fonte, /fragments\.init\(\`\$\{base\}worker\/worker\.mjs\`\)/);
  assert.match(fonte, /autoSetWasm:\s*false/);
  assert.match(fonte, /wasm:\s*\{\s*path:\s*\`\$\{base\}wasm\/\`,\s*absolute:\s*true\s*\}/);
  assert.doesNotMatch(codigo, /unpkg\.com|FragmentsManager\.getWorker\s*\(/i);
  assert.doesNotMatch(codigo, /https?:\/\//i);
});

test("visualizador mantém operações e descarte explícitos", async () => {
  const fonte = await ler("./visualizador.ts");
  for (const trecho of [
    "async function carregar(",
    "async function selecionar(",
    "async function destacar(",
    "getLocalIdsByGuids(guids)",
    "async function dados(",
    "descartar: () => components.dispose()",
  ]) assert.ok(fonte.includes(trecho), trecho);
});

test("documentação distingue contrato estático de validação em navegador", async () => {
  const doc = await ler("./SKILL.md");
  assert.match(doc, /Aceite verificado por contrato e por execução real no navegador/);
  assert.match(doc, /VTX-144 foi concluída/);
  assert.match(doc, /não.*iniciam navegador, servidor HTTP, Worker ou WebAssembly/);
  assert.match(doc, /VTX-026/);
  assert.match(doc, /VTX-152/);
  assert.match(doc, /WASM e Worker servidos do próprio domínio/);
});
