import { describe, expect, it, vi } from "vitest";
import { criarDependenciasSupabase, type ClienteSupabaseArmazenamento } from "../src/armazenamento/supabase-adapter.ts";

const projeto = "33333333-3333-4333-8333-333333333333";
const usuario = "22222222-2222-4222-8222-222222222222";
const reserva = "11111111-1111-4111-8111-111111111111";
const objeto = "55555555-5555-4555-8555-555555555555";
const chave = `${projeto}/66666666-6666-4666-8666-666666666666`;
const agora = 1_800_000_000_000;

function cliente(role: string | null = "owner") {
  let tabelaAtual = "";
  const maybeSingle = vi.fn(async () => ({
    data: role === null ? null : tabelaAtual === "vtx_storage_project_members" ? { role } : { object_key: chave },
    error: null,
  }));
  type ConsultaFake = { eq(coluna: string, valor: string): ConsultaFake; maybeSingle: typeof maybeSingle };
  const consulta: ConsultaFake = { eq: () => consulta, maybeSingle };
  const select = vi.fn(() => consulta);
  const from = vi.fn((tabela: string) => { tabelaAtual = tabela; return { select }; });
  const rpc = vi.fn(async (nome: string, _args: Record<string, unknown>) => ({
    data: nome === "vtx_storage_reservar_upload" ? reserva : true,
    error: null,
  }));
  const createSignedUploadUrl = vi.fn(async () => ({
    data: { signedUrl: "https://storage.invalid/upload/signed-token-sintetico" }, error: null,
  }));
  const createSignedUrl = vi.fn(async () => ({
    data: { signedUrl: "https://storage.invalid/download/signed-token-sintetico" }, error: null,
  }));
  const storageFrom = vi.fn(() => ({ createSignedUploadUrl, createSignedUrl }));
  const result: ClienteSupabaseArmazenamento = { from, rpc, storage: { from: storageFrom } };
  return { result, from, rpc, storageFrom, createSignedUploadUrl, createSignedUrl };
}

describe("adaptador concreto Supabase Storage VTX-154", () => {
  it("usa cliente autenticado para membership/reserva e service_role apenas para assinar upload", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario });
    const reservado = await deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 4096, ttlSeconds: 600 });
    const assinado = await deps.criarUrlAssinada({ objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 600, upsert: false });
    expect(reservado).toEqual({ reservationId: reserva });
    expect(assinado).toEqual({ signedUrl: "https://storage.invalid/upload/signed-token-sintetico", expiresAt: agora / 1000 + 600 });
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 4096, p_ttl: "600 seconds",
    });
    expect(user.createSignedUploadUrl).not.toHaveBeenCalled();
    expect(service.createSignedUploadUrl).toHaveBeenCalledWith(chave, { upsert: false });
  });

  it.each(["viewer", null, "unknown"])("nega upload sem papel owner/editor (%s)", async (role) => {
    const user = cliente(role);
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario })).rejects.toThrow("projeto não autorizado");
    expect(user.rpc).not.toHaveBeenCalled();
    expect(service.createSignedUploadUrl).not.toHaveBeenCalled();
  });

  it("permite leitura viewer e consulta metadados com o cliente sob RLS", async () => {
    const user = cliente("viewer");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.autorizarLeitura({ projectId: projeto, requestedBy: usuario })).resolves.toBeUndefined();
    await expect(deps.resolverObjeto({ projectId: projeto, objectId: objeto })).resolves.toEqual({ objectKey: chave });
    expect(user.from).toHaveBeenCalledWith("vtx_storage_objects");
    expect(service.from).not.toHaveBeenCalled();
  });

  it("assina download no cliente privilegiado e limita validade a cinco minutos", async () => {
    const user = cliente("viewer");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .resolves.toEqual({ signedUrl: "https://storage.invalid/download/signed-token-sintetico", expiresAt: agora / 1000 + 300 });
    expect(service.createSignedUrl).toHaveBeenCalledWith(chave, 300, { download: false });
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 301, download: false }))
      .rejects.toThrow("validade ou chave de download inválida");
  });

  it("libera reserva usando RPC autenticada, não service_role", async () => {
    const user = cliente();
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.liberar(reserva)).resolves.toBeUndefined();
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_liberar_upload", { p_reservation_id: reserva });
    expect(service.rpc).not.toHaveBeenCalled();
  });

  it("normaliza erro do provedor sem expor detalhe", async () => {
    const user = cliente();
    const service = cliente();
    user.rpc.mockRejectedValueOnce(new Error("token secreto do provedor"));
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 600 }))
      .rejects.toThrow("operação de armazenamento indisponível");
  });

  it("rejeita URL insegura e chave física fora do formato", async () => {
    const user = cliente();
    const service = cliente();
    service.createSignedUploadUrl.mockResolvedValueOnce({ data: { signedUrl: "http://storage.invalid/signed" }, error: null });
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({ objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 600, upsert: false }))
      .rejects.toThrow("operação de armazenamento indisponível");
    await expect(deps.criarUrlAssinada({ objectKey: "../fora", contentType: "application/octet-stream", expiresInSeconds: 600, upsert: false }))
      .rejects.toThrow("chave de objeto ou política de upload inválida");
  });
});
