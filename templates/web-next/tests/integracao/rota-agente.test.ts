import { afterEach, describe, expect, it, vi } from "vitest";
import { saidaAssistente } from "@/src/agentes/contrato";
import { modeloFalsoSomar } from "@/src/agentes/harness/modelo-falso";
import { criarPost } from "@/src/agentes/rotas/agente";
import { executarExemplo } from "@/src/agentes/servicos/exemplo";
import { definicaoSomar } from "@/src/agentes/tools/exemplo";

function pedido(corpo: string, agente = "exemplo") {
  return {
    req: new Request(`http://localhost/api/agentes/${agente}`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: corpo,
    }),
    ctx: { params: Promise.resolve({ agente }) },
  };
}

// VTX-226: a rota exige usuário autenticado; os casos antigos rodam como Ana.
const usuarioAna = async () => ({ id: "00000000-0000-4000-8000-0000000000a1" });

describe("POST /api/agentes/[agente]", () => {
  const anterior = process.env.AGENT_MODELO_FALSO;

  afterEach(() => {
    if (anterior === undefined) {
      delete process.env.AGENT_MODELO_FALSO;
    } else {
      process.env.AGENT_MODELO_FALSO = anterior;
    }
    vi.unstubAllEnvs();
  });

  it("entrada válida devolve 200 com schema, trace_id e tool", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const POST = criarPost({ autenticar: usuarioAna });
    const { req, ctx } = pedido(JSON.stringify({ objetivo: "Some 1 e 2" }));
    const res = await POST(req, ctx);
    expect(res.status).toBe(200);
    const corpo = saidaAssistente.parse(await res.json());
    expect(corpo.dados).toEqual({ total: 3 });
    expect(corpo.toolsChamadas).toContain("somar");
    expect(corpo.trace_id).toEqual(expect.any(String));
    expect(corpo.passos).toBeGreaterThanOrEqual(2);
  });

  it("entrada inválida devolve 422 no formato RFC 9457", async () => {
    const POST = criarPost({ autenticar: usuarioAna });
    const { req, ctx } = pedido(JSON.stringify({ objetivo: "" }));
    const res = await POST(req, ctx);
    expect(res.status).toBe(422);
    const corpo = await res.json();
    expect(corpo).toMatchObject({
      type: "about:blank",
      title: "Entrada inválida",
      status: 422,
    });
    expect(typeof corpo.detail).toBe("string");
    expect(corpo.detail.length).toBeGreaterThan(0);
    expect(corpo.detail.startsWith("[")).toBe(false);
  });

  it("erro de tool devolve corpo estruturado, genérico e nunca stack trace", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const falha = new Error("falha na tool");
    falha.stack = "Error: falha na tool\n    at foo.ts:1:1\n    at bar.ts:2:2";
    const POST = criarPost({
      autenticar: usuarioAna,
      executar: (p) =>
        executarExemplo({
          ...p,
          modelo: modeloFalsoSomar(),
          tools: [
            {
              ...definicaoSomar,
              executar: () => {
                throw falha;
              },
            },
          ],
        }),
    });
    const { req, ctx } = pedido(JSON.stringify({ objetivo: "Some 1 e 2" }));
    const res = await POST(req, ctx);
    expect(res.status).toBe(500);
    const corpo = await res.json();
    const bruto = JSON.stringify(corpo);
    expect(corpo).toMatchObject({
      type: "about:blank",
      title: "Falha no agente",
      status: 500,
      codigo: "ERRO_INTERNO",
    });
    expect(typeof corpo.trace_id).toBe("string");
    expect(corpo.detail).toBe(
      `Falha interna. Informe o trace_id ${corpo.trace_id} se precisar de suporte.`,
    );
    expect(corpo).not.toHaveProperty("stack");
    expect(bruto).not.toContain("falha na tool");
    expect(bruto).not.toContain("foo.ts");
    expect(bruto).not.toContain("bar.ts");
    expect(bruto).not.toContain("at foo");
    expect(bruto).not.toMatch(/\n\s*at /);
  });

  it("recusa AGENT_MODELO_FALSO em produção e ainda devolve trace_id", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    vi.stubEnv("NODE_ENV", "production");
    const POST = criarPost({ autenticar: usuarioAna });
    const { req, ctx } = pedido(JSON.stringify({ objetivo: "Some 1 e 2" }));
    const res = await POST(req, ctx);
    expect(res.status).toBe(500);
    const corpo = await res.json();
    expect(corpo.codigo).toBe("ERRO_INTERNO");
    expect(typeof corpo.trace_id).toBe("string");
    expect(corpo.detail).not.toContain("AGENT_MODELO_FALSO");
    expect(corpo.detail).toContain(corpo.trace_id);
  });
});

describe("POST /api/agentes/[agente]: autenticação e limite de taxa (VTX-226)", () => {
  const ANA = { id: "00000000-0000-4000-8000-0000000000a1" };
  const BIA = { id: "00000000-0000-4000-8000-0000000000b2" };
  const anterior = process.env.AGENT_MODELO_FALSO;

  afterEach(() => {
    if (anterior === undefined) {
      delete process.env.AGENT_MODELO_FALSO;
    } else {
      process.env.AGENT_MODELO_FALSO = anterior;
    }
    vi.unstubAllEnvs();
  });

  function comToken(token?: string) {
    return {
      req: new Request("http://localhost/api/agentes/exemplo", {
        method: "POST",
        headers: {
          "content-type": "application/json",
          ...(token ? { authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ objetivo: "Some 1 e 2" }),
      }),
      ctx: { params: Promise.resolve({ agente: "exemplo" }) },
    };
  }

  // Aceita só "tok-ana" e "tok-bia"; qualquer outro token é inválido.
  const autenticar = async (req: Request) => {
    const h = req.headers.get("authorization");
    if (h === "Bearer tok-ana") return ANA;
    if (h === "Bearer tok-bia") return BIA;
    return null;
  };

  it("sem autenticação e sem modo demo devolve 401 e não chama o agente", async () => {
    delete process.env.AGENT_MODELO_FALSO;
    const executar = vi.fn(executarExemplo);
    const POST = criarPost({ autenticar, executar });
    const { req, ctx } = comToken();
    const res = await POST(req, ctx);
    expect(res.status).toBe(401);
    expect(await res.json()).toMatchObject({
      type: "about:blank",
      title: "Não autenticado",
      status: 401,
    });
    expect(executar).not.toHaveBeenCalled();
  });

  it("token inválido devolve 401 mesmo com o modelo falso ligado", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const executar = vi.fn(executarExemplo);
    const POST = criarPost({ autenticar, executar });
    const { req, ctx } = comToken("tok-falso");
    const res = await POST(req, ctx);
    expect(res.status).toBe(401);
    expect(executar).not.toHaveBeenCalled();
  });

  it("sem autenticação em produção devolve 401 mesmo com o modelo falso ligado", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    vi.stubEnv("NODE_ENV", "production");
    const executar = vi.fn(executarExemplo);
    const POST = criarPost({ autenticar, executar });
    const { req, ctx } = comToken();
    const res = await POST(req, ctx);
    expect(res.status).toBe(401);
    expect(executar).not.toHaveBeenCalled();
  });

  it("modo demo local (modelo falso, fora de produção) segue sem token para a tela /assistente", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const POST = criarPost({ autenticar });
    const { req, ctx } = comToken();
    const res = await POST(req, ctx);
    expect(res.status).toBe(200);
    expect(saidaAssistente.parse(await res.json()).dados).toEqual({ total: 3 });
  });

  it("usuário autenticado recebe 200", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const POST = criarPost({ autenticar });
    const { req, ctx } = comToken("tok-ana");
    const res = await POST(req, ctx);
    expect(res.status).toBe(200);
  });

  it("excesso de chamadas do mesmo usuário devolve 429 estruturado e não chama o agente", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const executar = vi.fn(executarExemplo);
    let agora = 1_000_000;
    const POST = criarPost({
      autenticar,
      executar,
      limite: { maximo: 2, janelaMs: 60_000, agora: () => agora },
    });
    for (let i = 0; i < 2; i += 1) {
      const { req, ctx } = comToken("tok-ana");
      expect((await POST(req, ctx)).status).toBe(200);
    }
    const { req, ctx } = comToken("tok-ana");
    const res = await POST(req, ctx);
    expect(res.status).toBe(429);
    expect(res.headers.get("retry-after")).toBe("60");
    expect(await res.json()).toMatchObject({
      type: "about:blank",
      title: "Muitas requisições",
      status: 429,
      codigo: "LIMITE_EXCEDIDO",
    });
    expect(executar).toHaveBeenCalledTimes(2);

    // Outro usuário tem a própria contagem.
    const bia = comToken("tok-bia");
    expect((await POST(bia.req, bia.ctx)).status).toBe(200);

    // A janela vencida libera a Ana.
    agora += 60_000;
    const depois = comToken("tok-ana");
    expect((await POST(depois.req, depois.ctx)).status).toBe(200);
  });

  it("o modo demo também tem limite", async () => {
    process.env.AGENT_MODELO_FALSO = "1";
    const POST = criarPost({
      autenticar,
      limite: { maximo: 1, janelaMs: 60_000 },
    });
    const a = comToken();
    expect((await POST(a.req, a.ctx)).status).toBe(200);
    const b = comToken();
    expect((await POST(b.req, b.ctx)).status).toBe(429);
  });
});
