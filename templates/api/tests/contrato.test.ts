import { readFileSync } from "node:fs";
import SwaggerParser from "@apidevtools/swagger-parser";
import { Ajv2020 } from "ajv/dist/2020.js";
import addFormats from "ajv-formats";
import { describe, expect, it } from "vitest";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { gerarDocumento } from "../src/contrato/openapi.ts";
import { autenticado, criarEmissor, USUARIO_A } from "./apoio-auth.ts";

// Teste de contrato: o openapi.json commitado é o gerado, é OpenAPI 3.1 válido
// e toda resposta real da API bate com o schema que o documento promete.

const BASE = "http://api.teste";
const documento = gerarDocumento();

const ajv = new Ajv2020({ strict: false, allErrors: true });
addFormats.default(ajv);
ajv.addSchema({ ...documento, $id: "openapi" });

function ponteiro(...partes: string[]) {
  return partes.map((p) => p.replaceAll("~", "~0").replaceAll("/", "~1")).join("/");
}

type Cenario = {
  nome: string;
  caminho: string; // como no documento
  metodo: "get" | "post";
  req: (ids: Record<string, string>) => Request;
  status: number;
  guardar?: string;
  como?: "sem-token" | "anonimo"; // padrão: usuário A autenticado
};

const json = { "content-type": "application/json" };
const cenarios: Cenario[] = [
  { nome: "saúde", caminho: "/v1/saude", metodo: "get", req: () => new Request(`${BASE}/v1/saude`), status: 200 },
  {
    nome: "cria item",
    caminho: "/v1/itens",
    metodo: "post",
    req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: { ...json, "idempotency-key": "k1" }, body: JSON.stringify({ nome: "Contrato", descricao: "teste" }) }),
    status: 201,
    guardar: "item",
  },
  {
    nome: "repete com a mesma chave",
    caminho: "/v1/itens",
    metodo: "post",
    req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: { ...json, "idempotency-key": "k1" }, body: JSON.stringify({ nome: "Contrato", descricao: "teste" }) }),
    status: 200,
  },
  {
    nome: "mesma chave, outro corpo",
    caminho: "/v1/itens",
    metodo: "post",
    req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: { ...json, "idempotency-key": "k1" }, body: JSON.stringify({ nome: "Outro" }) }),
    status: 409,
  },
  { nome: "corpo inválido", caminho: "/v1/itens", metodo: "post", req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: json, body: "{}" }), status: 422 },
  { nome: "JSON malformado", caminho: "/v1/itens", metodo: "post", req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: json, body: "{" }), status: 400 },
  { nome: "sem JSON", caminho: "/v1/itens", metodo: "post", req: () => new Request(`${BASE}/v1/itens`, { method: "POST", body: "x" }), status: 415 },
  { nome: "corpo grande", caminho: "/v1/itens", metodo: "post", req: () => new Request(`${BASE}/v1/itens`, { method: "POST", headers: json, body: JSON.stringify({ nome: "x".repeat(70_000) }) }), status: 413 },
  { nome: "lê item", caminho: "/v1/itens/{id}", metodo: "get", req: (ids) => new Request(`${BASE}/v1/itens/${ids.item}`), status: 200 },
  { nome: "item inexistente", caminho: "/v1/itens/{id}", metodo: "get", req: () => new Request(`${BASE}/v1/itens/0b1c2d3e-0000-4000-8000-000000000000`), status: 404 },
  { nome: "id inválido", caminho: "/v1/itens/{id}", metodo: "get", req: () => new Request(`${BASE}/v1/itens/x`), status: 422 },
  { nome: "lista", caminho: "/v1/itens", metodo: "get", req: () => new Request(`${BASE}/v1/itens?limite=1`), status: 200 },
  { nome: "sem token", caminho: "/v1/itens", metodo: "get", req: () => new Request(`${BASE}/v1/itens`), status: 401, como: "sem-token" },
  { nome: "sessão anônima", caminho: "/v1/itens", metodo: "get", req: () => new Request(`${BASE}/v1/itens`), status: 403, como: "anonimo" },
  { nome: "lista com limite inválido", caminho: "/v1/itens", metodo: "get", req: () => new Request(`${BASE}/v1/itens?limite=0`), status: 422 },
];

describe("contrato OpenAPI", () => {
  it("openapi.json commitado está em dia com o código (rode npm run openapi:gerar)", () => {
    const commitado = JSON.parse(readFileSync(new URL("../openapi.json", import.meta.url), "utf-8"));
    expect(commitado).toEqual(JSON.parse(JSON.stringify(documento)));
  });

  it("é um OpenAPI 3.1 válido", async () => {
    expect(documento.openapi).toBe("3.1.0");
    await expect(SwaggerParser.validate(structuredClone(documento) as never)).resolves.toBeTruthy();
  });

  it("respostas reais seguem o documento e todo 2xx documentado é exercitado", async () => {
    const emissor = await criarEmissor();
    const cru = criarAppPadrao({ autenticar: emissor.autenticar });
    const apps = {
      "sem-token": cru,
      anonimo: autenticado(cru, await emissor.bearer(USUARIO_A, { anonimo: true })),
      usuario: autenticado(cru, await emissor.bearer(USUARIO_A)),
    };
    const ids: Record<string, string> = {};
    const exercitados = new Set<string>();
    for (const c of cenarios) {
      const r = await apps[c.como ?? "usuario"].fetch(c.req(ids));
      expect(r.status, c.nome).toBe(c.status);
      const op = documento.paths?.[c.caminho]?.[c.metodo];
      const resposta = op?.responses?.[String(c.status)];
      expect(resposta, `${c.nome}: status ${c.status} não documentado`).toBeDefined();
      const tipo = r.headers.get("content-type") ?? "";
      const conteudo = (resposta as { content?: Record<string, unknown> }).content ?? {};
      expect(Object.keys(conteudo), c.nome).toContain(tipo);
      const corpo = await r.json();
      const ref = `openapi#/${ponteiro("paths", c.caminho, c.metodo, "responses", String(c.status), "content", tipo, "schema")}`;
      const validar = ajv.getSchema(ref) ?? ajv.compile({ $ref: ref });
      expect(validar(corpo), `${c.nome}: ${ajv.errorsText(validar.errors)}`).toBe(true);
      if (c.guardar) ids[c.guardar] = corpo.id;
      exercitados.add(`${c.metodo} ${c.caminho} ${c.status}`);
    }
    for (const [caminho, item] of Object.entries(documento.paths ?? {})) {
      for (const metodo of ["get", "post", "put", "patch", "delete"] as const) {
        for (const status of Object.keys(item?.[metodo]?.responses ?? {})) {
          if (status.startsWith("2")) expect(exercitados, `${metodo} ${caminho} ${status} sem cenário`).toContain(`${metodo} ${caminho} ${status}`);
        }
      }
    }
  });
});
