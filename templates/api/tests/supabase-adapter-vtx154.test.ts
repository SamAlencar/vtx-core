import { describe, expect, it, vi } from "vitest";
import { prepararUploadAssinado } from "../src/armazenamento/url-assinada.ts";
import { criarDependenciasSupabase, type ClienteSupabaseArmazenamento } from "../src/armazenamento/supabase-adapter.ts";

const projeto = "33333333-3333-4333-8333-333333333333";
const usuario = "22222222-2222-4222-8222-222222222222";
const reserva = "11111111-1111-4111-8111-111111111111";
const objeto = "55555555-5555-4555-8555-555555555555";
const chave = `${projeto}/66666666-6666-4666-8666-666666666666`;
const agora = 1_800_000_000_000;

function cliente(role: string | null = "owner", opcoes: { objectKey?: string; liberar?: boolean } = {}) {
  let tabelaAtual = "";
  const maybeSingle = vi.fn(async () => ({
    data: role === null ? null : tabelaAtual === "vtx_storage_project_members" ? { role } : { object_key: opcoes.objectKey ?? chave },
    error: null,
  }));
  type ConsultaFake = { eq(coluna: string, valor: string): ConsultaFake; maybeSingle: typeof maybeSingle };
  const consulta: ConsultaFake = { eq: () => consulta, maybeSingle };
  const select = vi.fn(() => consulta);
  const from = vi.fn((tabela: string) => { tabelaAtual = tabela; return { select }; });
  const rpc = vi.fn(async (nome: string) => ({
    data: nome === "vtx_storage_reservar_upload" ? reserva : (opcoes.liberar ?? true),
    error: null,
  }));
  const createSignedUrl = vi.fn(async () => ({
    data: { signedUrl: "https://storage.invalid/download/signed-token-sintetico" }, error: null,
  }));
  const storageFrom = vi.fn(() => ({ createSignedUrl }));
  const result: ClienteSupabaseArmazenamento = { from, rpc, storage: { from: storageFrom } };
  return { result, from, rpc, storageFrom, createSignedUrl };
}

describe("adaptador Supabase Storage VTX-154", () => {
  it("usa cliente autenticado para membership/reserva e consulta metadados sob RLS", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario });
    const reservado = await deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 4096, ttlSeconds: 600 });
    expect(reservado).toEqual({ reservationId: reserva });
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 4096, p_ttl: "600 seconds",
    });
    await expect(deps.resolverObjeto({ projectId: projeto, objectId: objeto })).resolves.toEqual({ objectKey: chave });
    expect(user.from).toHaveBeenCalledWith("vtx_storage_objects");
    expect(service.from).not.toHaveBeenCalled();
  });

  it.each(["viewer", null, "unknown"])("nega upload sem papel owner/editor (%s)", async (role) => {
    const user = cliente(role);
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario })).rejects.toThrow("projeto não autorizado");
    expect(user.rpc).not.toHaveBeenCalled();
    expect(service.storageFrom).not.toHaveBeenCalled();
  });

  it("bloqueia upload porque o token Supabase dura 2h, sem emitir credencial incompatível", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 600, upsert: false,
    })).rejects.toThrow("validade fixa de 2 horas excede o limite de 10 minutos");
    expect(service.storageFrom).not.toHaveBeenCalled();
  });

  it("libera a reserva se a emissão incompatível falhar na orquestração", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(prepararUploadAssinado({
      projectId: projeto, requestedBy: usuario, sizeBytes: 4096, contentType: "application/octet-stream",
    }, deps)).rejects.toThrow("validade fixa de 2 horas");
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 4096, p_ttl: "600 seconds",
    });
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_liberar_upload", { p_reservation_id: reserva });
    expect(service.storageFrom).not.toHaveBeenCalled();
  });

  it("permite leitura viewer e assina download no cliente privilegiado por até cinco minutos", async () => {
    const user = cliente("viewer");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.autorizarLeitura({ projectId: projeto, requestedBy: usuario })).resolves.toBeUndefined();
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

  it("rejeita reserva inválida sem chamar a RPC", async () => {
    const user = cliente("editor");
    const deps = criarDependenciasSupabase(user.result, cliente().result);
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 0, ttlSeconds: 600 }))
      .rejects.toThrow("reserva de cota inválida");
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 601 }))
      .rejects.toThrow("reserva de cota inválida");
    expect(user.rpc).not.toHaveBeenCalled();
  });

  it("não declara liberada reserva que a RPC não confirmou", async () => {
    const user = cliente("owner", { liberar: false });
    const deps = criarDependenciasSupabase(user.result, cliente().result);
    await expect(deps.liberar(reserva)).rejects.toThrow("operação de armazenamento indisponível");
  });

  it("rejeita metadado de objeto fora do namespace do projeto", async () => {
    const user = cliente("viewer", { objectKey: "44444444-4444-4444-8444-444444444444/66666666-6666-4666-8666-666666666666" });
    const deps = criarDependenciasSupabase(user.result, cliente().result);
    await expect(deps.resolverObjeto({ projectId: projeto, objectId: objeto }))
      .rejects.toThrow("metadado de objeto inválido");
  });

  it("normaliza erro do provedor sem expor detalhe", async () => {
    const user = cliente();
    const service = cliente();
    user.rpc.mockRejectedValueOnce(new Error("token secreto do provedor"));
    const deps = criarDependenciasSupabase(user.result, service.result);
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 600 }))
      .rejects.toThrow("operação de armazenamento indisponível");
  });
});
