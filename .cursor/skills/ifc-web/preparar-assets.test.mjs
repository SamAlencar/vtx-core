import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { prepararAssets } from "./preparar-assets.mjs";

async function ambiente(t) {
  const raiz = await mkdtemp(join(tmpdir(), "vtx-ifc-assets-"));
  t.after(() => rm(raiz, { recursive: true, force: true }));
  const nodeModules = join(raiz, "node_modules");
  const destinoPublico = join(raiz, "public");
  const wasm = join(nodeModules, "web-ifc", "web-ifc.wasm");
  const worker = join(nodeModules, "@thatopen", "fragments", "dist", "Worker", "worker.mjs");
  await mkdir(join(wasm, ".."), { recursive: true });
  await mkdir(join(worker, ".."), { recursive: true });
  await writeFile(wasm, "wasm-fixture");
  await writeFile(worker, "worker-fixture");
  return { nodeModules, destinoPublico, wasm, worker };
}

test("prepara WASM e Worker locais nos caminhos públicos contratados", async (t) => {
  const env = await ambiente(t);
  const destinos = await prepararAssets(env);
  assert.deepEqual(destinos, [
    join(env.destinoPublico, "wasm", "web-ifc.wasm"),
    join(env.destinoPublico, "worker", "worker.mjs"),
  ]);
  assert.equal(await readFile(destinos[0], "utf8"), "wasm-fixture");
  assert.equal(await readFile(destinos[1], "utf8"), "worker-fixture");
});

test("falha antes de copiar qualquer asset quando uma origem está ausente", async (t) => {
  const env = await ambiente(t);
  await rm(env.worker);
  await assert.rejects(
    prepararAssets(env),
    /Asset local obrigatório ausente: .*worker\.mjs/,
  );
  await assert.rejects(readFile(join(env.destinoPublico, "wasm", "web-ifc.wasm")));
});
