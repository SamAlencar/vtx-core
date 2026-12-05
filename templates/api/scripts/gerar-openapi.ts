// Gera openapi.json a partir do contrato. --check falha se o arquivo estiver desatualizado.
import { readFileSync, writeFileSync } from "node:fs";
import { gerarDocumento } from "../src/contrato/openapi.ts";

const arquivo = new URL("../openapi.json", import.meta.url);
const novo = JSON.stringify(gerarDocumento(), null, 2) + "\n";

if (process.argv.includes("--check")) {
  let atual = "";
  try {
    atual = readFileSync(arquivo, "utf-8");
  } catch {
    // ausente conta como desatualizado
  }
  if (atual !== novo) {
    console.error("openapi.json desatualizado: rode npm run openapi:gerar e commite.");
    process.exit(1);
  }
  console.log("openapi.json em dia.");
} else {
  writeFileSync(arquivo, novo);
  console.log("openapi.json gerado.");
}
