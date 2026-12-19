import { describe, expect, it, vi } from "vitest";
import { prepararUploadAssinado, type DependenciasUploadAssinado } from "../src/armazenamento/url-assinada.ts";

const entrada = {
  projectId: "33333333-3333-4333-8333-333333333333",
  requestedBy: "22222222-2222-4222-8222-222222222222",
  sizeBytes: 1024,
  contentType: "application/octet-stream",
};
const reservaId = "11111111-1111-4111-8111-111111111111";
const agora = 1_800_000_000_000;

function dependencias(overrides: Partial<DependenciasUploadAssinado> = {}): DependenciasUploadAssinado {
  return {
    autorizarProjeto: vi.fn(async () => undefined),
    reservar: vi.fn(async () => ({ reservationId: reservaId })),
    criarUrlAssinada: vi.fn(async (arg) => ({
      signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${arg.objectKey}?token=sintetico`,
      expiresAt: agora / 1000 + 7200,
    })),
    liberar: vi.fn(async () => undefined),
    agora: () => agora,
    ...overrides,
  };
}

describe("preparação server-side de URL assinada VTX-154", () => {
  it("autoriza, reserva por 2h15 e só então emite URL HTTPS limitada a 2 horas", async () => {
    const ordem: string[] = [];
    const deps = dependencias({
      autorizarProjeto: vi.fn(async () => { ordem.push("autorizar"); }),
      reservar: vi.fn(async () => { ordem.push("reservar"); return { reservationId: reservaId }; }),
      criarUrlAssinada: vi.fn(async (arg) => {
        ordem.push("assinar");
        expect(arg.expiresInSeconds).toBe(7200);
        expect(arg.upsert).toBe(false);
        expect(arg.objectKey).toMatch(new RegExp(`^${entrada.projectId}/[0-9a-f-]{36}$`));
        return { signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${arg.objectKey}?token=sintetico`, expiresAt: agora / 1000 + 7200 };
      }),
    });
    const resultado = await prepararUploadAssinado(entrada, deps);
    expect(ordem).toEqual(["autorizar", "reservar", "assinar"]);
    expect(deps.reservar).toHaveBeenCalledWith({
      projectId: entrada.projectId, requestedBy: entrada.requestedBy,
      sizeBytes: entrada.sizeBytes, ttlSeconds: 8100,
    });
    expect(resultado.reservationId).toBe(reservaId);
    expect(resultado.signedUrl).toContain(resultado.objectKey);
    expect(resultado.expiresAt).toBe(agora / 1000 + 7200);
    expect(deps.liberar).not.toHaveBeenCalled();
  });

  it("não reserva nem emite URL quando a autorização falha", async () => {
    const deps = dependencias({ autorizarProjeto: vi.fn(async () => { throw new Error("não autorizado"); }) });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("não autorizado");
    expect(deps.reservar).not.toHaveBeenCalled();
    expect(deps.criarUrlAssinada).not.toHaveBeenCalled();
  });

  it("libera a reserva quando o identificador retornado é inválido", async () => {
    const deps = dependencias({ reservar: vi.fn(async () => ({ reservationId: "id-invalido" })) });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("identificador de reserva inválido; reserva liberada");
    expect(deps.liberar).toHaveBeenCalledWith("id-invalido");
    expect(deps.criarUrlAssinada).not.toHaveBeenCalled();
  });

  it("explicita falha de limpeza após identificador de reserva inválido", async () => {
    const deps = dependencias({
      reservar: vi.fn(async () => ({ reservationId: "id-invalido" })),
      liberar: vi.fn(async () => { throw new Error("falha limpeza"); }),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("reserva não pôde ser liberada");
    expect(deps.liberar).toHaveBeenCalledWith("id-invalido");
    expect(deps.criarUrlAssinada).not.toHaveBeenCalled();
  });

  it("libera a reserva se o provedor falhar ao assinar", async () => {
    const deps = dependencias({ criarUrlAssinada: vi.fn(async () => { throw new Error("falha simulada"); }) });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("não foi possível emitir a URL assinada de upload");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("falha fechado se o provedor retornar URL com validade superior a 2 horas", async () => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async (arg) => ({
        signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${arg.objectKey}?token=sintetico`,
        expiresAt: agora / 1000 + 7200 + 61,
      })),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("validade máxima de 2 horas");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("aceita expiresAt dentro da tolerância de relógio da emissão", async () => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async (arg) => ({
        signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${arg.objectKey}?token=sintetico`,
        expiresAt: agora / 1000 + 7200 + 60,
      })),
    });
    const resultado = await prepararUploadAssinado(entrada, deps);
    expect(resultado.expiresAt).toBe(agora / 1000 + 7260);
    expect(deps.liberar).not.toHaveBeenCalled();
  });

  it("não aceita URL não HTTPS e libera a reserva", async () => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async () => ({ signedUrl: "http://storage.invalid/signed", expiresAt: agora / 1000 + 60 })),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("validade máxima de 2 horas");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("rejeita tamanho inválido antes de qualquer dependência", async () => {
    const deps = dependencias();
    await expect(prepararUploadAssinado({ ...entrada, sizeBytes: 50_000_001 }, deps)).rejects.toThrow("tamanho de upload inválido");
    expect(deps.autorizarProjeto).not.toHaveBeenCalled();
    expect(deps.reservar).not.toHaveBeenCalled();
  });

  it("não esconde falha ao liberar reserva após falha na emissão", async () => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async () => { throw new Error("falha simulada"); }),
      liberar: vi.fn(async () => { throw new Error("falha limpeza"); }),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("reserva não pôde ser liberada");
  });
});


describe("preparação server-side de URL assinada para download VTX-154", () => {
  const downloadEntrada = {
    projectId: entrada.projectId,
    requestedBy: entrada.requestedBy,
    objectId: "55555555-5555-4555-8555-555555555555",
  };
  const objectKey = `${entrada.projectId}/66666666-6666-4666-8666-666666666666`;

  function depsDownload(overrides: Partial<import("../src/armazenamento/url-assinada.ts").DependenciasDownloadAssinado> = {}) {
    return {
      autorizarLeitura: vi.fn(async () => undefined),
      resolverObjeto: vi.fn(async () => ({ objectKey })),
      criarUrlDownload: vi.fn(async () => ({
        signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${objectKey}?token=sintetico`,
        expiresAt: agora / 1000 + 300,
      })),
      agora: () => agora,
      ...overrides,
    };
  }

  it("autoriza antes de consultar metadados e emitir URL de leitura de até cinco minutos", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const ordem: string[] = [];
    const deps = depsDownload({
      autorizarLeitura: vi.fn(async () => { ordem.push("autorizar"); }),
      resolverObjeto: vi.fn(async () => { ordem.push("resolver"); return { objectKey }; }),
      criarUrlDownload: vi.fn(async (arg) => {
        ordem.push("assinar");
        expect(arg).toEqual({ objectKey, expiresInSeconds: 300, download: false });
        return { signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${objectKey}?token=sintetico`, expiresAt: agora / 1000 + 300 };
      }),
    });

    const resultado = await prepararDownloadAssinado(downloadEntrada, deps);
    expect(ordem).toEqual(["autorizar", "resolver", "assinar"]);
    expect(resultado).toEqual({
      signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${objectKey}?token=sintetico`,
      expiresAt: agora / 1000 + 300,
    });
  });

  it("não consulta nem emite URL quando a autorização falha", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const deps = depsDownload({
      autorizarLeitura: vi.fn(async () => { throw new Error("não autorizado"); }),
    });
    await expect(prepararDownloadAssinado(downloadEntrada, deps)).rejects.toThrow("não autorizado");
    expect(deps.resolverObjeto).not.toHaveBeenCalled();
    expect(deps.criarUrlDownload).not.toHaveBeenCalled();
  });

  it("não emite URL para objeto ausente nem para chave de outro projeto", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const ausente = depsDownload({ resolverObjeto: vi.fn(async () => null) });
    await expect(prepararDownloadAssinado(downloadEntrada, ausente)).rejects.toThrow("objeto não encontrado");
    expect(ausente.criarUrlDownload).not.toHaveBeenCalled();

    const cruzado = depsDownload({ resolverObjeto: vi.fn(async () => ({
      objectKey: "77777777-7777-4777-8777-777777777777/66666666-6666-4666-8666-666666666666",
    })) });
    await expect(prepararDownloadAssinado(downloadEntrada, cruzado)).rejects.toThrow("não pertence ao projeto");
    expect(cruzado.criarUrlDownload).not.toHaveBeenCalled();
  });

  it("rejeita validade acima de cinco minutos e URL sem HTTPS", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const longa = depsDownload({
      criarUrlDownload: vi.fn(async () => ({
        signedUrl: "https://storage.invalid/download",
        expiresAt: agora / 1000 + 301,
      })),
    });
    await expect(prepararDownloadAssinado(downloadEntrada, longa)).rejects.toThrow("validade máxima de 5 minutos");

    const insegura = depsDownload({
      criarUrlDownload: vi.fn(async () => ({
        signedUrl: "http://storage.invalid/download",
        expiresAt: agora / 1000 + 60,
      })),
    });
    await expect(prepararDownloadAssinado(downloadEntrada, insegura)).rejects.toThrow("validade máxima de 5 minutos");
  });

  it("normaliza falha do provedor sem expor detalhes internos", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const deps = depsDownload({
      criarUrlDownload: vi.fn(async () => { throw new Error("token interno do provedor"); }),
    });
    await expect(prepararDownloadAssinado(downloadEntrada, deps)).rejects.toThrow("não foi possível emitir acesso temporário");
  });
});

describe("endurecimento fail-closed da URL assinada VTX-154", () => {
  it("getter que troca valor entre validação e uso não muda o projeto autorizado", async () => {
    const outroProjeto = "77777777-7777-4777-8777-777777777777";
    let leituras = 0;
    const entradaGetter = {
      get projectId() { leituras += 1; return leituras <= 2 ? entrada.projectId : outroProjeto; },
      requestedBy: entrada.requestedBy,
      sizeBytes: entrada.sizeBytes,
      contentType: entrada.contentType,
    };
    const deps = dependencias();
    const resultado = await prepararUploadAssinado(entradaGetter, deps);
    expect(deps.autorizarProjeto).toHaveBeenCalledWith({
      projectId: entrada.projectId, requestedBy: entrada.requestedBy,
    });
    expect(deps.reservar).toHaveBeenCalledWith(expect.objectContaining({ projectId: entrada.projectId }));
    expect(resultado.objectKey.startsWith(`${entrada.projectId}/`)).toBe(true);
  });

  it.each([
    "https://",
    "https://usuario:senha@storage.invalid/upload",
    "https://storage.invalid/upload\nX-Inject: 1",
    "https://storage .invalid/upload",
    "https://storage.invalid/upload#fragmento",
  ])("recusa URL assinada fora do formato HTTPS completo (%s) e libera a reserva", async (signedUrl) => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async () => ({ signedUrl, expiresAt: agora / 1000 + 7200 })),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("validade máxima de 2 horas");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("relógio malformado não desliga a conferência de validade nem reserva cota", async () => {
    const deps = dependencias({ agora: () => Number.NaN });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("relógio de emissão inválido");
    expect(deps.autorizarProjeto).not.toHaveBeenCalled();
    expect(deps.reservar).not.toHaveBeenCalled();
  });

  it("recusa content-type com CR/LF antes de qualquer dependência", async () => {
    const deps = dependencias();
    await expect(prepararUploadAssinado(
      { ...entrada, contentType: "text/plain\r\nX-Inject: 1" }, deps,
    )).rejects.toThrow("content-type inválido");
    expect(deps.autorizarProjeto).not.toHaveBeenCalled();
  });

  it("getter na chave do objeto não cunha download de outro projeto", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const chaveAutorizada = `${entrada.projectId}/66666666-6666-4666-8666-666666666666`;
    const chaveOutroProjeto = "77777777-7777-4777-8777-777777777777/66666666-6666-4666-8666-666666666666";
    let leituras = 0;
    const objeto = { get objectKey() { leituras += 1; return leituras <= 2 ? chaveAutorizada : chaveOutroProjeto; } };
    const criarUrlDownload = vi.fn(async () => ({
      signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${chaveAutorizada}?token=sintetico`, expiresAt: agora / 1000 + 300,
    }));
    await prepararDownloadAssinado(
      { projectId: entrada.projectId, requestedBy: entrada.requestedBy, objectId: "55555555-5555-4555-8555-555555555555" },
      {
        autorizarLeitura: vi.fn(async () => undefined),
        resolverObjeto: vi.fn(async () => objeto),
        criarUrlDownload,
        agora: () => agora,
      },
    );
    expect(criarUrlDownload).toHaveBeenCalledWith(expect.objectContaining({ objectKey: chaveAutorizada }));
  });
});

describe("correção do revisor VTX-154 (variantes do mesmo mecanismo)", () => {
  it.each([
    "https://storage.invalid/a/../b?token=sintetico",
    "https://storage.invalid/%2e%2e/b?token=sintetico",
    "https://@storage.invalid/upload?token=sintetico",
    "https://storage.invalid/upload?token=sintetico#",
    "https://storage.invalid/upload\u00a0x?token=sintetico",
    "https://storage.invalid/upload\u0085x?token=sintetico",
  ])("recusa URL que o parser normalizaria para outro destino (%s)", async (signedUrl) => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async () => ({ signedUrl, expiresAt: agora / 1000 + 7200 })),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("validade máxima de 2 horas");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("recusa content-type com controle C1 entre aspas", async () => {
    const deps = dependencias();
    await expect(prepararUploadAssinado(
      { ...entrada, contentType: "text/plain; x=\"a\u0085b\"" }, deps,
    )).rejects.toThrow("content-type inválido");
    expect(deps.autorizarProjeto).not.toHaveBeenCalled();
  });
});

describe("URL assinada vinculada à chave e erros sem eco VTX-154 (watchdog 14:20)", () => {
  const outraChave = "77777777-7777-4777-8777-777777777777/88888888-8888-4888-8888-888888888888";

  it.each([
    `https://storage.invalid/storage/v1/object/upload/sign/outro-bucket/${outraChave}?token=sintetico`,
    "https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files?token=sintetico",
  ])("recusa URL de upload que não aponta para a chave pedida (%s) e libera a reserva", async (signedUrl) => {
    const deps = dependencias({
      criarUrlAssinada: vi.fn(async () => ({ signedUrl, expiresAt: agora / 1000 + 7200 })),
    });
    await expect(prepararUploadAssinado(entrada, deps)).rejects.toThrow("validade máxima de 2 horas");
    expect(deps.liberar).toHaveBeenCalledWith(reservaId);
  });

  it("recusa URL de upload com sufixo após a chave e aceita prefixo do provedor", async () => {
    const sufixo = dependencias({
      criarUrlAssinada: vi.fn(async (arg) => ({
        signedUrl: `https://storage.invalid/storage/v1/object/upload/sign/vtx-project-files/${arg.objectKey}/extra?token=sintetico`,
        expiresAt: agora / 1000 + 7200,
      })),
    });
    await expect(prepararUploadAssinado(entrada, sufixo)).rejects.toThrow("validade máxima de 2 horas");
    const legitima = dependencias();
    const resultado = await prepararUploadAssinado(entrada, legitima);
    expect(resultado.signedUrl).toContain(`/vtx-project-files/${resultado.objectKey}?`);
  });

  it("recusa URL de download de outro objeto", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const objectKey = `${entrada.projectId}/66666666-6666-4666-8666-666666666666`;
    const deps = {
      autorizarLeitura: vi.fn(async () => undefined),
      resolverObjeto: vi.fn(async () => ({ objectKey })),
      criarUrlDownload: vi.fn(async () => ({
        signedUrl: `https://storage.invalid/storage/v1/object/sign/outro-bucket/${outraChave}?token=sintetico`,
        expiresAt: agora / 1000 + 300,
      })),
      agora: () => agora,
    };
    await expect(prepararDownloadAssinado(
      { projectId: entrada.projectId, requestedBy: entrada.requestedBy, objectId: "55555555-5555-4555-8555-555555555555" },
      deps,
    )).rejects.toThrow("validade máxima de 5 minutos");
  });

  it("normaliza erro de dependência sem ecoar detalhe nem URL, preservando mensagem de domínio conhecida", async () => {
    const detalhe = "detalhe interno sintetico https://storage.invalid/x?token=sintetico";
    const casos: Array<[Partial<DependenciasUploadAssinado>, string]> = [
      [{ autorizarProjeto: vi.fn(async () => { throw new Error(detalhe); }) }, "não foi possível autorizar o upload"],
      [{ reservar: vi.fn(async () => { throw new Error(detalhe); }) }, "não foi possível reservar cota para o upload"],
      [{ criarUrlAssinada: vi.fn(async () => { throw new Error(detalhe); }) }, "não foi possível emitir a URL assinada de upload"],
    ];
    for (const [overrides, esperado] of casos) {
      const deps = dependencias(overrides);
      const erro: unknown = await prepararUploadAssinado(entrada, deps).then(
        () => null,
        (e: unknown) => e,
      );
      expect(erro).toBeInstanceOf(Error);
      expect((erro as Error).message).toBe(esperado);
      expect((erro as Error).message).not.toContain("detalhe interno");
    }
    const dominio = dependencias({
      autorizarProjeto: vi.fn(async () => { throw new Error("projeto não autorizado para upload"); }),
    });
    await expect(prepararUploadAssinado(entrada, dominio)).rejects.toThrow("projeto não autorizado para upload");
  });

  it("normaliza erro de autorizar/resolver no download sem eco", async () => {
    const { prepararDownloadAssinado } = await import("../src/armazenamento/url-assinada.ts");
    const objectKey = `${entrada.projectId}/66666666-6666-4666-8666-666666666666`;
    const base = {
      autorizarLeitura: vi.fn(async () => undefined),
      resolverObjeto: vi.fn(async () => ({ objectKey })),
      criarUrlDownload: vi.fn(async () => ({
        signedUrl: `https://storage.invalid/storage/v1/object/sign/vtx-project-files/${objectKey}?token=sintetico`,
        expiresAt: agora / 1000 + 300,
      })),
      agora: () => agora,
    };
    const entradaDownload = {
      projectId: entrada.projectId, requestedBy: entrada.requestedBy,
      objectId: "55555555-5555-4555-8555-555555555555",
    };
    const semAutorizacao = {
      ...base,
      autorizarLeitura: vi.fn(async () => { throw new Error("detalhe interno sintetico"); }),
    };
    await expect(prepararDownloadAssinado(entradaDownload, semAutorizacao))
      .rejects.toThrow("não foi possível autorizar a leitura");
    const semResolver = {
      ...base,
      resolverObjeto: vi.fn(async () => { throw new Error("detalhe interno sintetico"); }),
    };
    await expect(prepararDownloadAssinado(entradaDownload, semResolver))
      .rejects.toThrow("não foi possível resolver o objeto");
  });
});
