import { randomUUID } from "node:crypto";

const TTL_SEGUNDOS = 10 * 60;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export type PrepararUploadAssinado = {
  projectId: string;
  /** Identidade já autenticada pelo backend; nunca ler do body do cliente. */
  requestedBy: string;
  sizeBytes: number;
  contentType: string;
};

export type DependenciasUploadAssinado = {
  autorizarProjeto(input: { projectId: string; requestedBy: string }): Promise<void>;
  reservar(input: {
    projectId: string;
    requestedBy: string;
    sizeBytes: number;
    ttlSeconds: number;
  }): Promise<{ reservationId: string }>;
  criarUrlAssinada(input: {
    objectKey: string;
    contentType: string;
    expiresInSeconds: number;
    upsert: false;
  }): Promise<{ signedUrl: string; expiresAt: number }>;
  liberar(reservationId: string): Promise<void>;
  agora?: () => number;
};

export type UploadAssinadoPreparado = {
  reservationId: string;
  objectKey: string;
  signedUrl: string;
  expiresAt: number;
};

/**
 * Orquestração server-side preparatória. Não implementa adaptador de provedor:
 * todas as operações externas são injetadas e exercitadas por mocks nos testes.
 * A URL é um bearer secret e deve ser entregue somente ao usuário autorizado,
 * sem logging, persistência ou inclusão em telemetria.
 */
export async function prepararUploadAssinado(
  entrada: PrepararUploadAssinado,
  deps: DependenciasUploadAssinado,
): Promise<UploadAssinadoPreparado> {
  if (!UUID.test(entrada.projectId) || !UUID.test(entrada.requestedBy)) {
    throw new Error("identidade ou projeto inválido");
  }
  if (!Number.isSafeInteger(entrada.sizeBytes) || entrada.sizeBytes <= 0 || entrada.sizeBytes > 50_000_000) {
    throw new Error("tamanho de upload inválido");
  }
  if (typeof entrada.contentType !== "string" || entrada.contentType.length < 1 || entrada.contentType.length > 160) {
    throw new Error("content-type inválido");
  }

  // Autorização precede qualquer reserva ou emissão de credencial temporária.
  await deps.autorizarProjeto({ projectId: entrada.projectId, requestedBy: entrada.requestedBy });
  const reserva = await deps.reservar({
    projectId: entrada.projectId,
    requestedBy: entrada.requestedBy,
    sizeBytes: entrada.sizeBytes,
    ttlSeconds: TTL_SEGUNDOS,
  });
  if (!UUID.test(reserva.reservationId)) {
    // A reserva já pode existir: tente liberá-la mesmo diante de resposta inválida.
    try {
      await deps.liberar(reserva.reservationId);
    } catch {
      throw new Error("identificador de reserva inválido e a reserva não pôde ser liberada; aguarda expiração");
    }
    throw new Error("identificador de reserva inválido; reserva liberada");
  }

  // Chave opaca, imutável e limitada ao namespace do projeto.
  const objectKey = `${entrada.projectId}/${randomUUID()}`;
  const agora = deps.agora ?? Date.now;
  const inicio = Math.floor(agora() / 1000);
  try {
    const assinada = await deps.criarUrlAssinada({
      objectKey,
      contentType: entrada.contentType,
      expiresInSeconds: TTL_SEGUNDOS,
      upsert: false,
    });
    if (
      typeof assinada.signedUrl !== "string" ||
      !assinada.signedUrl.startsWith("https://") ||
      !Number.isSafeInteger(assinada.expiresAt) ||
      assinada.expiresAt <= inicio ||
      assinada.expiresAt > inicio + TTL_SEGUNDOS
    ) {
      throw new Error("provedor não confirmou URL HTTPS com validade máxima de 10 minutos");
    }
    return {
      reservationId: reserva.reservationId,
      objectKey,
      signedUrl: assinada.signedUrl,
      expiresAt: assinada.expiresAt,
    };
  } catch (erro) {
    // A reserva é liberada se a emissão falhar; se a limpeza também falhar,
    // a expiração curta no banco limita o impacto e a falha é explicitada.
    try {
      await deps.liberar(reserva.reservationId);
    } catch {
      throw new Error("emissão da URL falhou e a reserva não pôde ser liberada; aguarda expiração");
    }
    throw erro;
  }
}


const TTL_DOWNLOAD_SEGUNDOS = 5 * 60;

export type PrepararDownloadAssinado = {
  projectId: string;
  /** Identidade obtida exclusivamente da sessão validada no backend. */
  requestedBy: string;
  objectId: string;
};

export type DependenciasDownloadAssinado = {
  /** Deve validar vínculo e papel de leitura antes de consultar o objeto. */
  autorizarLeitura(input: { projectId: string; requestedBy: string }): Promise<void>;
  /** Consulta metadados somente depois da autorização; null representa não encontrado. */
  resolverObjeto(input: { projectId: string; objectId: string }): Promise<{ objectKey: string } | null>;
  criarUrlDownload(input: {
    objectKey: string;
    expiresInSeconds: number;
    download: false;
  }): Promise<{ signedUrl: string; expiresAt: number }>;
  agora?: () => number;
};

export type DownloadAssinadoPreparado = {
  signedUrl: string;
  expiresAt: number;
};

/**
 * Emite acesso temporário de leitura após autorização do projeto.
 * A URL é um bearer secret: entregar somente ao solicitante autorizado e nunca
 * persistir, registrar em log ou incluir em telemetria.
 */
export async function prepararDownloadAssinado(
  entrada: PrepararDownloadAssinado,
  deps: DependenciasDownloadAssinado,
): Promise<DownloadAssinadoPreparado> {
  if (
    !UUID.test(entrada.projectId) ||
    !UUID.test(entrada.requestedBy) ||
    !UUID.test(entrada.objectId)
  ) {
    throw new Error("identidade, projeto ou objeto inválido");
  }

  await deps.autorizarLeitura({
    projectId: entrada.projectId,
    requestedBy: entrada.requestedBy,
  });

  const objeto = await deps.resolverObjeto({
    projectId: entrada.projectId,
    objectId: entrada.objectId,
  });
  if (!objeto || typeof objeto.objectKey !== "string") {
    throw new Error("objeto não encontrado");
  }

  // Impede que metadados inconsistentes gerem uma URL fora do namespace autorizado.
  if (!new RegExp(`^${entrada.projectId}/[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`, "i").test(objeto.objectKey)) {
    throw new Error("objeto não pertence ao projeto autorizado");
  }

  const agora = deps.agora ?? Date.now;
  const inicio = Math.floor(agora() / 1000);
  let assinada: { signedUrl: string; expiresAt: number };
  try {
    assinada = await deps.criarUrlDownload({
      objectKey: objeto.objectKey,
      expiresInSeconds: TTL_DOWNLOAD_SEGUNDOS,
      download: false,
    });
  } catch {
    throw new Error("não foi possível emitir acesso temporário ao objeto");
  }

  if (
    typeof assinada.signedUrl !== "string" ||
    !assinada.signedUrl.startsWith("https://") ||
    !Number.isSafeInteger(assinada.expiresAt) ||
    assinada.expiresAt <= inicio ||
    assinada.expiresAt > inicio + TTL_DOWNLOAD_SEGUNDOS
  ) {
    throw new Error("provedor não confirmou URL HTTPS com validade máxima de 5 minutos");
  }

  return { signedUrl: assinada.signedUrl, expiresAt: assinada.expiresAt };
}
