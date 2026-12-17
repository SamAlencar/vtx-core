import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { confirmarUploadConfiavel } from "../src/armazenamento/confirmacao-confiavel.ts";

const entrada = {
  supabaseUrl: "https://supabase.invalid",
  serviceRoleKey: "somente-fixture-sintetica",
  reservationId: "11111111-1111-4111-8111-111111111111",
  requestedBy: "22222222-2222-4222-8222-222222222222",
  objectKey: "33333333-3333-4333-8333-333333333333/44444444-4444-4444-8444-444444444444",
  contentType: "application/octet-stream",
};
const objetoId = "55555555-5555-4555-8555-555555555555";

function fakeFetch(chamadas: Array<{ url: string; init?: RequestInit }>): typeof fetch {
  return async (input, init) => {
    const url = String(input);
    chamadas.push({ url, init });
    if (url.includes("/storage/v1/object/")) {
      return new Response(new TextEncoder().encode("conteudo-sintetico"), { status: 200 });
    }
    return Response.json([{ object_id: objetoId, duplicado: false }]);
  };
}

describe("confirmação confiável VTX-154", () => {
  it("baixa bytes do bucket privado e envia tamanho/hash calculados pelo servidor à RPC", async () => {
    const bytes = new TextEncoder().encode("conteudo-sintetico");
    const chamadas: Array<{ url: string; init?: RequestInit }> = [];
    const r = await confirmarUploadConfiavel(entrada, fakeFetch(chamadas));
    expect(r).toEqual({ object_id: objetoId, duplicado: false });
    expect(chamadas).toHaveLength(2);
    expect(chamadas[0]?.init?.redirect).toBe("error");
    expect(chamadas[1]?.init?.redirect).toBe("error");
    const corpo = JSON.parse(String(chamadas[1]?.init?.body)) as Record<string, unknown>;
    expect(corpo.p_verified_size_bytes).toBe(bytes.byteLength);
    expect(corpo.p_sha256).toBe(createHash("sha256").update(bytes).digest("hex"));
    expect(corpo.p_requested_by).toBe(entrada.requestedBy);
  });

  it("rejeita objeto ausente sem chamar a RPC", async () => {
    let chamadas = 0;
    const fake: typeof fetch = async () => { chamadas++; return new Response(null, { status: 404 }); };
    await expect(confirmarUploadConfiavel(entrada, fake)).rejects.toThrow("objeto não encontrado");
    expect(chamadas).toBe(1);
  });

  it("rejeita falha de leitura do Storage sem confirmar", async () => {
    let chamadas = 0;
    const fake: typeof fetch = async () => { chamadas++; return new Response(null, { status: 503 }); };
    await expect(confirmarUploadConfiavel(entrada, fake)).rejects.toThrow("não foi possível verificar");
    expect(chamadas).toBe(1);
  });

  it("não aceita chave de objeto fora do formato aleatório por projeto", async () => {
    await expect(confirmarUploadConfiavel({ ...entrada, objectKey: "../arquivo" }, async () => Response.json([])))
      .rejects.toThrow("chave de objeto inválida");
  });

  it("não envia a chave service_role para origem HTTP ou com credencial/caminho", async () => {
    // Endurecimento 2026-12-17: a URL configurada era usada como prefixo
    // livre, então http://host-qualquer/prefixo recebia a chave privilegiada.
    for (const supabaseUrl of [
      "http://evil.invalid:8080/base?x=1",
      "https://user:pass@evil.invalid/prefixo",
      "https://supabase.invalid/prefixo",
      "https://supabase.invalid?x=1",
    ]) {
      let chamadas = 0;
      const fake: typeof fetch = async () => { chamadas++; return Response.json([]); };
      await expect(confirmarUploadConfiavel({ ...entrada, supabaseUrl }, fake))
        .rejects.toThrow("configuração de storage indisponível");
      expect(chamadas).toBe(0);
    }
    // Supabase local de desenvolvimento em loopback continua aceito.
    const chamadas: Array<{ url: string; init?: RequestInit }> = [];
    await confirmarUploadConfiavel(
      { ...entrada, supabaseUrl: "http://127.0.0.1:54321/" },
      fakeFetch(chamadas),
    );
    expect(chamadas[0]?.url).toContain("http://127.0.0.1:54321/storage/");
  });

  it("getter que troca valor entre validação e uso não muda origem nem chave", async () => {
    let leituras = 0;
    const comGetter = {
      ...entrada,
      get objectKey() {
        leituras++;
        return leituras === 1
          ? entrada.objectKey
          : "99999999-9999-4999-8999-999999999999/88888888-8888-4888-8888-888888888888";
      },
    };
    const chamadas: Array<{ url: string; init?: RequestInit }> = [];
    await confirmarUploadConfiavel(comGetter, fakeFetch(chamadas));
    expect(chamadas[0]?.url).toContain(entrada.objectKey);
    const corpo = JSON.parse(String(chamadas[1]?.init?.body)) as Record<string, unknown>;
    expect(corpo.p_object_key).toBe(entrada.objectKey);
  });

  it("recusa identificador que não é UUID e content-type com controle", async () => {
    const fake: typeof fetch = async () => Response.json([]);
    await expect(confirmarUploadConfiavel(
      { ...entrada, reservationId: "------------------------------------" }, fake,
    )).rejects.toThrow("identificador inválido");
    await expect(confirmarUploadConfiavel(
      { ...entrada, contentType: "text/html\r\nx-injetado: 1" }, fake,
    )).rejects.toThrow("content-type inválido");
    await expect(confirmarUploadConfiavel({ ...entrada, contentType: "" }, fake))
      .rejects.toThrow("content-type inválido");
  });

  it("aborta objeto acima do teto do bucket sem chamar a RPC", async () => {
    let chamadas = 0;
    const fake: typeof fetch = async () => {
      chamadas++;
      return new Response(new Uint8Array(50_000_001), { status: 200 });
    };
    await expect(confirmarUploadConfiavel(entrada, fake))
      .rejects.toThrow("acima do limite do bucket");
    expect(chamadas).toBe(1);
  });

  it("recusa resposta da RPC fora do contrato de uma linha uuid/boolean", async () => {
    for (const corpo of [
      [{ object_id: objetoId, duplicado: false }, { object_id: objetoId, duplicado: true }],
      [{ object_id: "nao-uuid", duplicado: false }],
      [{ object_id: objetoId, duplicado: false, extra: "x" }],
      { object_id: objetoId, duplicado: false },
    ]) {
      const fake: typeof fetch = async (input) =>
        String(input).includes("/storage/")
          ? new Response(new TextEncoder().encode("x"), { status: 200 })
          : Response.json(corpo);
      await expect(confirmarUploadConfiavel(entrada, fake))
        .rejects.toThrow("resposta inválida da confirmação");
    }
  });

  it("erro do fetcher é normalizado sem ecoar detalhe do provedor", async () => {
    const fake: typeof fetch = async () => {
      throw new Error("falha em https://supabase.invalid/?apikey=fixture");
    };
    await expect(confirmarUploadConfiavel(entrada, fake))
      .rejects.toThrow("não foi possível verificar o objeto no Storage");
    await expect(confirmarUploadConfiavel(entrada, fake))
      .rejects.not.toThrow("apikey");
  });

  it("variantes da resposta injetada não ecoam detalhe nem fabricam bytes", async () => {
    // Revisão independente 2026-12-17: getter de getReader/message
    // lançando, message não-textual, arrayBuffer() devolvendo string
    // numérica e byteLength mentiroso passavam ou ecoavam o provedor.
    const respostas: unknown[] = [
      { ok: true, status: 200, body: { get getReader() { throw new Error("detalhe-fixture"); } } },
      {
        ok: true, status: 200,
        body: { getReader: () => ({ read: async () => { const e = new Error("x"); Object.defineProperty(e, "message", { value: 123 }); throw e; }, cancel: async () => {} }) },
      },
      { ok: true, status: 200, body: null, arrayBuffer: async () => "5" },
    ];
    for (const resposta of respostas) {
      const fake = (async () => resposta) as unknown as typeof fetch;
      await expect(confirmarUploadConfiavel(entrada, fake))
        .rejects.toThrow("não foi possível verificar o objeto no Storage");
      await expect(confirmarUploadConfiavel(entrada, fake))
        .rejects.not.toThrow("detalhe-fixture");
    }
    // Invisível na origem configurada não é normalizado para outro host.
    let chamadas = 0;
    const fakeContagem: typeof fetch = async () => { chamadas++; return Response.json([]); };
    await expect(confirmarUploadConfiavel(
      { ...entrada, supabaseUrl: "https://supa\u200bbase.invalid" }, fakeContagem,
    )).rejects.toThrow("configuração de storage indisponível");
    expect(chamadas).toBe(0);
    // byteLength próprio mentiroso não dessincroniza tamanho e hash.
    const trecho = new Uint8Array([1, 2, 3, 4, 5]);
    Object.defineProperty(trecho, "byteLength", { value: 1 });
    let corpoRpc = "";
    const fakeFluxo = (async (input: unknown, init?: RequestInit) => {
      if (String(input).includes("/storage/")) {
        let i = 0;
        return {
          ok: true, status: 200,
          body: { getReader: () => ({ read: async () => (i++ ? { done: true } : { done: false, value: trecho }), cancel: async () => {} }) },
        };
      }
      corpoRpc = String(init?.body);
      return Response.json([{ object_id: objetoId, duplicado: false }]);
    }) as unknown as typeof fetch;
    await confirmarUploadConfiavel(entrada, fakeFluxo);
    const corpo = JSON.parse(corpoRpc) as Record<string, unknown>;
    expect(corpo.p_verified_size_bytes).toBe(5);
    expect(corpo.p_sha256).toBe(createHash("sha256").update(trecho).digest("hex"));
  });
});
