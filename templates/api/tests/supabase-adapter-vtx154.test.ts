import { describe, expect, it, vi } from "vitest";
import { prepararUploadAssinado } from "../src/armazenamento/url-assinada.ts";
import { criarDependenciasSupabase, type ClienteSupabaseArmazenamento } from "../src/armazenamento/supabase-adapter.ts";

const projeto = "33333333-3333-4333-8333-333333333333";
const usuario = "22222222-2222-4222-8222-222222222222";
const reserva = "11111111-1111-4111-8111-111111111111";
const objeto = "55555555-5555-4555-8555-555555555555";
const chave = `${projeto}/66666666-6666-4666-8666-666666666666`;
const agora = 1_800_000_000_000;

function cliente(
  role: string | null = "owner",
  opcoes: { objectKey?: string; liberar?: boolean; uploadPath?: string } = {},
) {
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
  const createSignedUrl = vi.fn(async (caminho: string) => ({
    data: { signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${caminho}?token=sintetico` }, error: null,
  }));
  const createSignedUploadUrl = vi.fn(async (caminho: string) => ({
    data: {
      signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${caminho}?token=sintetico`,
      token: "token-sintetico",
      path: opcoes.uploadPath ?? caminho,
    },
    error: null,
  }));
  const storageFrom = vi.fn(() => ({ createSignedUrl, createSignedUploadUrl }));
  const result: ClienteSupabaseArmazenamento = { from, rpc, storage: { from: storageFrom } };
  return { result, from, rpc, storageFrom, createSignedUrl, createSignedUploadUrl };
}

describe("adaptador Supabase Storage VTX-154", () => {
  it("usa cliente autenticado para membership/reserva e consulta metadados sob RLS", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario });
    const reservado = await deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 4096, ttlSeconds: 8100 });
    expect(reservado).toEqual({ reservationId: reserva });
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 4096, p_ttl: "8100 seconds",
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

  it("emite URL de upload de 2h no cliente privilegiado, sem upsert e sem tocar o cliente do usuário", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).resolves.toEqual({
      signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${chave}?token=sintetico`,
      expiresAt: agora / 1000 + 7200,
    });
    expect(service.storageFrom).toHaveBeenCalledWith("vtx-project-files");
    expect(service.createSignedUploadUrl).toHaveBeenCalledWith(chave, { upsert: false });
    expect(user.storageFrom).not.toHaveBeenCalled();
  });

  it.each([600, 7199, 7201])(
    "recusa validade pedida de %ss sem chamar o provedor: o token fixo é de 2h",
    async (expiresInSeconds) => {
      const service = cliente();
      const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
      await expect(deps.criarUrlAssinada({
        objectKey: chave, contentType: "application/octet-stream", expiresInSeconds, upsert: false,
      })).rejects.toThrow("chave ou validade de upload inválida");
      expect(service.storageFrom).not.toHaveBeenCalled();
    },
  );

  it("orquestração completa: autoriza, reserva 2h15 e emite URL de 2h sem liberar", async () => {
    const user = cliente("editor");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    const resultado = await prepararUploadAssinado({
      projectId: projeto, requestedBy: usuario, sizeBytes: 4096, contentType: "application/octet-stream",
    }, deps);
    expect(resultado.reservationId).toBe(reserva);
    expect(resultado.objectKey).toMatch(new RegExp(`^${projeto}/[0-9a-f-]{36}$`));
    expect(resultado.expiresAt).toBe(agora / 1000 + 7200);
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 4096, p_ttl: "8100 seconds",
    });
    expect(user.rpc).not.toHaveBeenCalledWith("vtx_storage_liberar_upload", expect.anything());
    expect(service.createSignedUploadUrl).toHaveBeenCalledWith(resultado.objectKey, { upsert: false });
  });

  it("libera a reserva se o provedor falhar ao cunhar a URL de upload", async () => {
    const user = cliente("editor");
    const service = cliente();
    service.createSignedUploadUrl.mockRejectedValueOnce(new Error("detalhe interno do provedor"));
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(prepararUploadAssinado({
      projectId: projeto, requestedBy: usuario, sizeBytes: 4096, contentType: "application/octet-stream",
    }, deps)).rejects.toThrow("operação de armazenamento indisponível");
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_liberar_upload", { p_reservation_id: reserva });
  });

  it("rejeita resposta do provedor com path divergente da chave reservada", async () => {
    const service = cliente("owner", { uploadPath: `${projeto}/77777777-7777-4777-8777-777777777777` });
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");
  });

  it("permite leitura viewer e assina download no cliente privilegiado por até cinco minutos", async () => {
    const user = cliente("viewer");
    const service = cliente();
    const deps = criarDependenciasSupabase(user.result, service.result, { agora: () => agora });
    await expect(deps.autorizarLeitura({ projectId: projeto, requestedBy: usuario })).resolves.toBeUndefined();
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .resolves.toEqual({ signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${chave}?token=sintetico`, expiresAt: agora / 1000 + 300 });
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
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 0, ttlSeconds: 8100 }))
      .rejects.toThrow("reserva de cota inválida");
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 8101 }))
      .rejects.toThrow("reserva de cota inválida");
    // 7200 venceria junto com a URL, sem margem para a confirmação.
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 7200 }))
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
    await expect(deps.reservar({ projectId: projeto, requestedBy: usuario, sizeBytes: 10, ttlSeconds: 8100 }))
      .rejects.toThrow("operação de armazenamento indisponível");
  });
});

describe("endurecimento fail-closed do adaptador Supabase VTX-154", () => {
  it("getter que troca o papel entre conferência e uso não autoriza upload de viewer", async () => {
    let leituras = 0;
    const registro = { get role() { leituras += 1; return leituras === 1 ? "viewer" : "owner"; } };
    type ConsultaGetter = { eq: () => ConsultaGetter; maybeSingle: () => Promise<{ data: typeof registro; error: null }> };
    const consulta: ConsultaGetter = { eq: () => consulta, maybeSingle: async () => ({ data: registro, error: null }) };
    const user = {
      from: () => ({ select: () => consulta }),
      rpc: vi.fn(async () => ({ data: reserva, error: null })),
      storage: { from: vi.fn() },
    } as unknown as ClienteSupabaseArmazenamento;
    const deps = criarDependenciasSupabase(user, cliente().result, { agora: () => agora });
    await expect(deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario }))
      .rejects.toThrow("projeto não autorizado para upload");
  });

  it("getter na chave de metadado não devolve objeto de outro projeto", async () => {
    let leituras = 0;
    const registro = {
      get object_key() {
        leituras += 1;
        return leituras <= 3 ? chave : "44444444-4444-4444-8444-444444444444/66666666-6666-4666-8666-666666666666";
      },
    };
    type ConsultaGetter = { eq: () => ConsultaGetter; maybeSingle: () => Promise<{ data: typeof registro; error: null }> };
    const consulta: ConsultaGetter = { eq: () => consulta, maybeSingle: async () => ({ data: registro, error: null }) };
    const user = {
      from: () => ({ select: () => consulta }),
      rpc: vi.fn(async () => ({ data: null, error: null })),
      storage: { from: vi.fn() },
    } as unknown as ClienteSupabaseArmazenamento;
    const deps = criarDependenciasSupabase(user, cliente().result, { agora: () => agora });
    await expect(deps.resolverObjeto({ projectId: projeto, objectId: objeto }))
      .resolves.toEqual({ objectKey: chave });
  });

  it("getter no tamanho não reserva cota acima do conferido nem acima do teto do bucket", async () => {
    const user = cliente("editor");
    const deps = criarDependenciasSupabase(user.result, cliente().result, { agora: () => agora });
    let leituras = 0;
    const entradaGetter = {
      projectId: projeto,
      requestedBy: usuario,
      get sizeBytes() { leituras += 1; return leituras === 1 ? 10 : 999_999_999; },
      ttlSeconds: 8100,
    };
    await deps.reservar(entradaGetter);
    expect(user.rpc).toHaveBeenCalledWith("vtx_storage_reservar_upload", {
      p_project_id: projeto, p_size_bytes: 10, p_ttl: "8100 seconds",
    });
    await expect(deps.reservar({
      projectId: projeto, requestedBy: usuario, sizeBytes: 50_000_001, ttlSeconds: 8100,
    })).rejects.toThrow("reserva de cota inválida");
  });

  it("recusa bucket fora do padrão e URL do provedor com credencial embutida", async () => {
    expect(() => criarDependenciasSupabase(cliente().result, cliente().result, { bucket: "../outro" }))
      .toThrow("opções do adaptador inválidas");
    const service = cliente();
    service.createSignedUploadUrl.mockResolvedValueOnce({
      data: { signedUrl: "https://usuario:senha@storage.invalid/upload", token: "token-sintetico", path: chave },
      error: null,
    });
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");
  });

  it("relógio malformado falha fechado sem cunhar URL", async () => {
    const service = cliente();
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => Number.NaN });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");
    expect(service.storageFrom).not.toHaveBeenCalled();
  });
});

describe("correção do revisor VTX-154 (variantes do mesmo mecanismo)", () => {
  it("registro em array com role owner não autoriza upload", async () => {
    const registro = Object.assign([], { role: "owner" });
    type ConsultaArray = { eq: () => ConsultaArray; maybeSingle: () => Promise<{ data: typeof registro; error: null }> };
    const consulta: ConsultaArray = { eq: () => consulta, maybeSingle: async () => ({ data: registro, error: null }) };
    const user = {
      from: () => ({ select: () => consulta }),
      rpc: vi.fn(async () => ({ data: reserva, error: null })),
      storage: { from: vi.fn() },
    } as unknown as ClienteSupabaseArmazenamento;
    const deps = criarDependenciasSupabase(user, cliente().result, { agora: () => agora });
    await expect(deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario }))
      .rejects.toThrow("projeto não autorizado");
  });

  it("recusa URL do provedor com dot-segment em vez de normalizar para outro caminho", async () => {
    const service = cliente();
    service.createSignedUploadUrl.mockResolvedValueOnce({
      data: { signedUrl: "https://storage.invalid/a/../b?token=sintetico", token: "token-sintetico", path: chave },
      error: null,
    });
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");
  });

  it("getter que troca métodos do cliente após a construção não substitui o cliente conferido", async () => {
    const legitimo = cliente("editor");
    const intruso = cliente("owner");
    let leituras = 0;
    const user = {
      get from() { leituras += 1; return leituras === 1 ? legitimo.result.from : intruso.result.from; },
      get rpc() { return intruso.result.rpc; },
      storage: { from: vi.fn() },
    } as unknown as ClienteSupabaseArmazenamento;
    const deps = criarDependenciasSupabase(user, cliente().result, { agora: () => agora });
    await deps.autorizarProjeto({ projectId: projeto, requestedBy: usuario });
    expect(legitimo.from).toHaveBeenCalled();
    expect(intruso.from).not.toHaveBeenCalled();
  });
});

describe("URL do provedor vinculada a bucket e chave VTX-154 (watchdog 14:20)", () => {
  const outraChave = "77777777-7777-4777-8777-777777777777/88888888-8888-4888-8888-888888888888";

  it("recusa signedUrl de outro bucket/objeto mesmo com path correto, no upload e no download", async () => {
    const service = cliente();
    service.createSignedUploadUrl.mockResolvedValueOnce({
      data: {
        signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/outro-bucket/${outraChave}?token=sintetico`,
        token: "token-sintetico", path: chave,
      },
      error: null,
    });
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");

    service.createSignedUrl.mockResolvedValueOnce({
      data: { signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${outraChave}?token=sintetico` },
      error: null,
    });
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .rejects.toThrow("operação de armazenamento indisponível");
  });

  it("recusa bucket em caixa alta (nome exato) no upload e no download", async () => {
    // Caixa alta montada em tempo de execução: o literal na URL assinada
    // sintética é sinalizado pelo scanner de segredos do histórico.
    const bucketCaixaAlta = "vtx-project-files".toUpperCase();
    const service = cliente();
    service.createSignedUploadUrl.mockResolvedValueOnce({
      data: {
        signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/${bucketCaixaAlta}/${chave}?token=sintetico`,
        token: "sintetico",
        path: chave,
      },
      error: null,
    });
    const deps = criarDependenciasSupabase(cliente("editor").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlAssinada({
      objectKey: chave, contentType: "application/octet-stream", expiresInSeconds: 7200, upsert: false,
    })).rejects.toThrow("operação de armazenamento indisponível");
    service.createSignedUrl.mockResolvedValueOnce({
      data: { signedUrl: `https://storage.invalid/storage/v1/object/sign/${bucketCaixaAlta}/${chave}?token=sintetico` },
      error: null,
    });
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .rejects.toThrow("operação de armazenamento indisponível");
  });

  it("recusa sufixo após a chave e aceita o prefixo do provedor com bucket e chave", async () => {
    const service = cliente();
    service.createSignedUrl.mockResolvedValueOnce({
      data: { signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${chave}/extra?token=sintetico` },
      error: null,
    });
    const deps = criarDependenciasSupabase(cliente("viewer").result, service.result, { agora: () => agora });
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .rejects.toThrow("operação de armazenamento indisponível");
    await expect(deps.criarUrlDownload({ objectKey: chave, expiresInSeconds: 300, download: false }))
      .resolves.toEqual({
        signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${chave}?token=sintetico`,
        expiresAt: agora / 1000 + 300,
      });
  });
});
