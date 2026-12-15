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

describe("confirmação confiável VTX-154", () => {
  it("baixa bytes do bucket privado e envia tamanho/hash calculados pelo servidor à RPC", async () => {
    const bytes = new TextEncoder().encode("conteudo-sintetico");
    const chamadas: Array<{ url: string; init?: RequestInit }> = [];
    const fakeFetch: typeof fetch = async (input, init) => {
      const url = String(input);
      chamadas.push({ url, init });
      if (url.includes("/storage/v1/object/")) return new Response(bytes, { status: 200 });
      return Response.json([{ object_id: "objeto-sintetico", duplicado: false }]);
    };
    const r = await confirmarUploadConfiavel(entrada, fakeFetch);
    expect(r.object_id).toBe("objeto-sintetico");
    expect(chamadas).toHaveLength(2);
    const corpo = JSON.parse(String(chamadas[1]?.init?.body)) as Record<string, unknown>;
    expect(corpo.p_verified_size_bytes).toBe(bytes.byteLength);
    expect(corpo.p_sha256).toBe(createHash("sha256").update(bytes).digest("hex"));
    expect(corpo.p_requested_by).toBe(entrada.requestedBy);
  });

  it("rejeita objeto ausente sem chamar a RPC", async () => {
    let chamadas = 0;
    const fakeFetch: typeof fetch = async () => { chamadas++; return new Response(null, { status: 404 }); };
    await expect(confirmarUploadConfiavel(entrada, fakeFetch)).rejects.toThrow("objeto não encontrado");
    expect(chamadas).toBe(1);
  });

  it("rejeita falha de leitura do Storage sem confirmar", async () => {
    let chamadas = 0;
    const fakeFetch: typeof fetch = async () => { chamadas++; return new Response(null, { status: 503 }); };
    await expect(confirmarUploadConfiavel(entrada, fakeFetch)).rejects.toThrow("não foi possível verificar");
    expect(chamadas).toBe(1);
  });

  it("não aceita chave de objeto fora do formato aleatório por projeto", async () => {
    await expect(confirmarUploadConfiavel({ ...entrada, objectKey: "../arquivo" }, async () => Response.json([])))
      .rejects.toThrow("chave de objeto inválida");
  });
});
