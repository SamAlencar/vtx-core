import { mkdir, copyFile, stat } from "node:fs/promises";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = fileURLToPath(new URL(".", import.meta.url));

/**
 * Copia os binários locais exigidos pelo visualizador para a raiz pública
 * do artefato. Não baixa dependências nem acessa rede.
 */
export async function prepararAssets({
  nodeModules = resolve(raiz, "node_modules"),
  destinoPublico = resolve(raiz, "dist/public"),
} = {}) {
  const arquivos = [
    {
      origem: resolve(nodeModules, "web-ifc/web-ifc.wasm"),
      destino: resolve(destinoPublico, "wasm/web-ifc.wasm"),
    },
    {
      origem: resolve(nodeModules, "@thatopen/fragments/dist/Worker/worker.mjs"),
      destino: resolve(destinoPublico, "worker/worker.mjs"),
    },
  ];

  // Valida todas as origens antes de copiar para evitar artefato parcial.
  for (const arquivo of arquivos) {
    const info = await stat(arquivo.origem).catch(() => null);
    if (!info?.isFile()) {
      throw new Error(`Asset local obrigatório ausente: ${arquivo.origem}`);
    }
  }

  for (const arquivo of arquivos) {
    await mkdir(resolve(arquivo.destino, ".."), { recursive: true });
    await copyFile(arquivo.origem, arquivo.destino);
  }

  return arquivos.map(({ destino }) => destino);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const destinos = await prepararAssets();
    for (const destino of destinos) console.log(`Asset preparado: ${destino}`);
  } catch (erro) {
    console.error(erro instanceof Error ? erro.message : String(erro));
    process.exitCode = 1;
  }
}
