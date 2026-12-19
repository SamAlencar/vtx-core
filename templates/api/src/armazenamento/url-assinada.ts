import { randomUUID } from "node:crypto";

/**
 * Teto de validade da URL assinada de upload: 2 horas, decidido por Samuel em
 * 2026-12-15 22:53. É a validade fixa do `createSignedUploadUrl` do Supabase,
 * que não aceita prazo menor nem revogação individual do token.
 */
export const VALIDADE_UPLOAD_ASSINADO_SEGUNDOS = 2 * 60 * 60;
/**
 * Margem entre o fim da validade da URL e o vencimento da reserva de cota.
 * A reserva nasce antes da URL; sem margem, ela venceria com a URL ainda viva
 * e a confirmação (download dos bytes, SHA-256 e RPC) disputaria o relógio.
 */
export const MARGEM_CONFIRMACAO_RESERVA_SEGUNDOS = 15 * 60;
/** TTL da reserva: cobre toda a validade da URL mais a margem de confirmação. */
export const TTL_RESERVA_UPLOAD_SEGUNDOS =
  VALIDADE_UPLOAD_ASSINADO_SEGUNDOS + MARGEM_CONFIRMACAO_RESERVA_SEGUNDOS;
/**
 * Tolerância só na conferência do `expiresAt` devolvido pelo provedor: a
 * validade fixa conta da emissão, posterior ao instante medido aqui, e os
 * relógios podem divergir. Não amplia a validade real do token.
 */
const TOLERANCIA_RELOGIO_SEGUNDOS = 60;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
// MIME tipo/subtipo com parâmetros simples; sem controle, CR/LF ou espaço
// livre. O limite de 160 espelha a conferência da RPC de confirmação.
const TOKEN_MIME = "[A-Za-z0-9!#$&^_.+\\-]+";
const CONTENT_TYPE = new RegExp(
  `^${TOKEN_MIME}/${TOKEN_MIME}(?:;\\s?${TOKEN_MIME}=(?:${TOKEN_MIME}|"[^"\\\\\\u0000-\\u001f\\u007f-\u00a0]{1,64}"))*$`,
);
// URL assinada é bearer secret entregue ao cliente: teto generoso só para
// recusar resposta absurda do provedor sem truncar token legítimo.
const TAMANHO_MAXIMO_URL_ASSINADA = 8192;

function ehUuid(valor: unknown): valor is string {
  return typeof valor === "string" && UUID.test(valor);
}

function contentTypeValido(valor: unknown): valor is string {
  return (
    typeof valor === "string" &&
    valor.length >= 3 &&
    valor.length <= 160 &&
    CONTENT_TYPE.test(valor)
  );
}

/**
 * URL assinada devolvida pelo provedor só é aceita como URL HTTPS completa:
 * prefixo `https://` sozinho aceitava host vazio, credencial embutida,
 * espaço e controle (que o parser de URL apaga, mudando o destino). Sem
 * credencial embutida nem fragmento; o valor devolvido é o conferido.
 */
function temControleEspacoOuBarra(valor: string): boolean {
  for (let i = 0; i < valor.length; i += 1) {
    const codigo = valor.charCodeAt(i);
    // C0, espaço, DEL, C1 e NBSP: o parser de URL apaga ou recodifica
    // esses caracteres, mudando o destino conferido.
    if (codigo <= 0x20 || (codigo >= 0x7f && codigo <= 0xa0) || codigo === 0x5c) return true;
  }
  return false;
}
// Segmento "." ou ".." (inclusive com %2e) é resolvido pelo parser/cliente
// e muda o caminho assinado: a URL entregue apontaria para outro objeto.
function temSegmentoPonto(valor: string): boolean {
  const caminho = valor.split(/[?#]/, 1)[0] ?? "";
  return caminho.split("/").some((segmento) => {
    const decodificado = segmento.replace(/%2e/gi, ".");
    return decodificado === "." || decodificado === "..";
  });
}
// "@" na autoridade é credencial embutida mesmo vazia ("https://@host"),
// que o parser esconde ao expor username/password vazios; "#" idem para
// fragmento vazio.
function temCredencialOuFragmento(valor: string): boolean {
  if (valor.includes("#")) return true;
  const autoridade = valor.slice("https://".length).split(/[/?]/, 1)[0] ?? "";
  return autoridade.includes("@");
}
/**
 * A URL entregue precisa apontar para a chave pedida: os dois últimos
 * segmentos do caminho (decodificados) são exatamente o projeto e o
 * objeto da `objectKey`, sem caixa. URL HTTPS bem-formada para outro
 * objeto/bucket é bearer secret de outro recurso e falha fechada, mesmo
 * com `path` correto na resposta do provedor. Prefixo de caminho livre
 * (ex.: `/storage/v1/object/sign/<bucket>/`) é aceito; sufixo após a
 * chave, segmento malformado ou chave só na query não é.
 */
function caminhoApontaParaChave(url: URL, objectKey: string): boolean {
  const segmentos = url.pathname.split("/").slice(1);
  const esperados = objectKey.toLowerCase().split("/");
  if (segmentos.length < esperados.length) return false;
  const finais = segmentos.slice(-esperados.length);
  for (let i = 0; i < esperados.length; i += 1) {
    let decodificado: string;
    try {
      decodificado = decodeURIComponent(finais[i] ?? "");
    } catch {
      return false;
    }
    if (decodificado.toLowerCase() !== esperados[i]) return false;
  }
  return true;
}

function urlAssinadaValida(valor: unknown, objectKey: string): valor is string {
  if (
    typeof valor !== "string" ||
    valor.length < 1 ||
    valor.length > TAMANHO_MAXIMO_URL_ASSINADA ||
    temControleEspacoOuBarra(valor) ||
    temSegmentoPonto(valor) ||
    temCredencialOuFragmento(valor)
  ) {
    return false;
  }
  try {
    const url = new URL(valor);
    return (
      url.protocol === "https:" &&
      url.hostname.length > 0 &&
      url.username === "" &&
      url.password === "" &&
      url.hash === "" &&
      caminhoApontaParaChave(url, objectKey)
    );
  } catch {
    return false;
  }
}

/**
 * Relógio injetado malformado (NaN, texto, negativo) não pode desligar a
 * conferência de validade: comparações com NaN são sempre falsas e qualquer
 * `expiresAt` passaria. Falha fechado antes de reservar ou emitir.
 */
function instanteSegundos(agora: () => number): number {
  let milissegundos: unknown;
  try {
    milissegundos = agora();
  } catch {
    throw new Error("relógio de emissão inválido");
  }
  if (
    typeof milissegundos !== "number" ||
    !Number.isFinite(milissegundos) ||
    milissegundos <= 0
  ) {
    throw new Error("relógio de emissão inválido");
  }
  return Math.floor(milissegundos / 1000);
}

/**
 * Erro de dependência é normalizado sem eco: só mensagens de domínio
 * conhecidas e exatas atravessam (são seguras por construção e permitem
 * ao chamador distinguir não autorizado de indisponível); qualquer outro
 * erro — inclusive com URL assinada ou detalhe do provedor na mensagem —
 * vira a mensagem genérica da etapa, sem anexar a causa original.
 */
function erroSeguro(erro: unknown, permitidas: readonly string[], generica: string): Error {
  let mensagem: unknown;
  try {
    mensagem = erro instanceof Error ? erro.message : undefined;
  } catch {
    mensagem = undefined;
  }
  if (typeof mensagem === "string" && permitidas.includes(mensagem)) {
    return new Error(mensagem);
  }
  return new Error(generica);
}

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
 * A URL é um bearer secret válido por 2 horas e sem revogação individual: deve
 * ser entregue somente ao usuário autorizado, sem logging, persistência ou
 * inclusão em telemetria. A reserva de cota vive 15 minutos além da URL para a
 * confirmação não disputar o vencimento; a expiração em lote só libera a cota
 * depois desse prazo.
 *
 * Cada campo da entrada, das dependências e das respostas é lido uma única
 * vez e copiado antes do uso: getter que troca valor entre validação e uso
 * não muda o projeto autorizado, a reserva liberada nem a URL entregue.
 */
export async function prepararUploadAssinado(
  entrada: PrepararUploadAssinado,
  deps: DependenciasUploadAssinado,
): Promise<UploadAssinadoPreparado> {
  let projectId: unknown;
  let requestedBy: unknown;
  let sizeBytes: unknown;
  let contentType: unknown;
  let autorizarProjeto: DependenciasUploadAssinado["autorizarProjeto"];
  let reservar: DependenciasUploadAssinado["reservar"];
  let criarUrlAssinada: DependenciasUploadAssinado["criarUrlAssinada"];
  let liberar: DependenciasUploadAssinado["liberar"];
  let agora: () => number;
  try {
    projectId = entrada.projectId;
    requestedBy = entrada.requestedBy;
    sizeBytes = entrada.sizeBytes;
    contentType = entrada.contentType;
    autorizarProjeto = deps.autorizarProjeto;
    reservar = deps.reservar;
    criarUrlAssinada = deps.criarUrlAssinada;
    liberar = deps.liberar;
    agora = deps.agora ?? Date.now;
  } catch {
    throw new Error("entrada de upload inválida");
  }
  if (!ehUuid(projectId) || !ehUuid(requestedBy)) {
    throw new Error("identidade ou projeto inválido");
  }
  if (!Number.isSafeInteger(sizeBytes) || (sizeBytes as number) <= 0 || (sizeBytes as number) > 50_000_000) {
    throw new Error("tamanho de upload inválido");
  }
  if (!contentTypeValido(contentType)) {
    throw new Error("content-type inválido");
  }
  if (
    typeof autorizarProjeto !== "function" ||
    typeof reservar !== "function" ||
    typeof criarUrlAssinada !== "function" ||
    typeof liberar !== "function" ||
    typeof agora !== "function"
  ) {
    throw new Error("dependência de upload inválida");
  }
  const inicio = instanteSegundos(agora);

  // Autorização precede qualquer reserva ou emissão de credencial temporária.
  try {
    await autorizarProjeto.call(deps, { projectId, requestedBy });
  } catch (erro) {
    throw erroSeguro(
      erro,
      [
        "não autorizado", "projeto não autorizado",
        "projeto não autorizado para upload", "identidade ou projeto inválido",
      ],
      "não foi possível autorizar o upload",
    );
  }
  let reserva: { reservationId: string };
  try {
    reserva = await reservar.call(deps, {
      projectId,
      requestedBy,
      sizeBytes: sizeBytes as number,
      ttlSeconds: TTL_RESERVA_UPLOAD_SEGUNDOS,
    });
  } catch (erro) {
    throw erroSeguro(
      erro,
      [
        "reserva de cota inválida", "resposta inválida ao reservar cota",
        "operação de armazenamento indisponível",
      ],
      "não foi possível reservar cota para o upload",
    );
  }
  let reservationId: unknown;
  try {
    reservationId = reserva.reservationId;
  } catch {
    reservationId = undefined;
  }
  if (!ehUuid(reservationId)) {
    // A reserva já pode existir: tente liberá-la mesmo diante de resposta inválida.
    try {
      await liberar.call(deps, reservationId as string);
    } catch {
      throw new Error("identificador de reserva inválido e a reserva não pôde ser liberada; aguarda expiração");
    }
    throw new Error("identificador de reserva inválido; reserva liberada");
  }

  // Chave opaca, imutável e limitada ao namespace do projeto autorizado.
  const objectKey = `${projectId}/${randomUUID()}`;
  try {
    const assinada = await criarUrlAssinada.call(deps, {
      objectKey,
      contentType,
      expiresInSeconds: VALIDADE_UPLOAD_ASSINADO_SEGUNDOS,
      upsert: false,
    });
    let signedUrl: unknown;
    let expiresAt: unknown;
    try {
      signedUrl = assinada.signedUrl;
      expiresAt = assinada.expiresAt;
    } catch {
      signedUrl = undefined;
      expiresAt = undefined;
    }
    if (
      !urlAssinadaValida(signedUrl, objectKey) ||
      !Number.isSafeInteger(expiresAt) ||
      (expiresAt as number) <= inicio ||
      (expiresAt as number) > inicio + VALIDADE_UPLOAD_ASSINADO_SEGUNDOS + TOLERANCIA_RELOGIO_SEGUNDOS
    ) {
      throw new Error("provedor não confirmou URL HTTPS com validade máxima de 2 horas");
    }
    return {
      reservationId,
      objectKey,
      signedUrl,
      expiresAt: expiresAt as number,
    };
  } catch (erro) {
    // A reserva é liberada se a emissão falhar; se a limpeza também falhar,
    // a expiração curta no banco limita o impacto e a falha é explicitada.
    try {
      await liberar.call(deps, reservationId);
    } catch {
      throw new Error("emissão da URL falhou e a reserva não pôde ser liberada; aguarda expiração");
    }
    throw erroSeguro(
      erro,
      [
        "provedor não confirmou URL HTTPS com validade máxima de 2 horas",
        "chave ou validade de upload inválida",
        "operação de armazenamento indisponível",
      ],
      "não foi possível emitir a URL assinada de upload",
    );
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
 * persistir, registrar em log ou incluir em telemetria. Entrada, dependências
 * e respostas são lidas uma única vez e copiadas antes do uso.
 */
export async function prepararDownloadAssinado(
  entrada: PrepararDownloadAssinado,
  deps: DependenciasDownloadAssinado,
): Promise<DownloadAssinadoPreparado> {
  let projectId: unknown;
  let requestedBy: unknown;
  let objectId: unknown;
  let autorizarLeitura: DependenciasDownloadAssinado["autorizarLeitura"];
  let resolverObjeto: DependenciasDownloadAssinado["resolverObjeto"];
  let criarUrlDownload: DependenciasDownloadAssinado["criarUrlDownload"];
  let agora: () => number;
  try {
    projectId = entrada.projectId;
    requestedBy = entrada.requestedBy;
    objectId = entrada.objectId;
    autorizarLeitura = deps.autorizarLeitura;
    resolverObjeto = deps.resolverObjeto;
    criarUrlDownload = deps.criarUrlDownload;
    agora = deps.agora ?? Date.now;
  } catch {
    throw new Error("entrada de download inválida");
  }
  if (!ehUuid(projectId) || !ehUuid(requestedBy) || !ehUuid(objectId)) {
    throw new Error("identidade, projeto ou objeto inválido");
  }
  if (
    typeof autorizarLeitura !== "function" ||
    typeof resolverObjeto !== "function" ||
    typeof criarUrlDownload !== "function" ||
    typeof agora !== "function"
  ) {
    throw new Error("dependência de download inválida");
  }
  const inicio = instanteSegundos(agora);

  try {
    await autorizarLeitura.call(deps, { projectId, requestedBy });
  } catch (erro) {
    throw erroSeguro(
      erro,
      [
        "não autorizado", "projeto não autorizado",
        "projeto não autorizado para leitura", "identidade ou projeto inválido",
      ],
      "não foi possível autorizar a leitura",
    );
  }

  let objeto: { objectKey: string } | null;
  try {
    objeto = await resolverObjeto.call(deps, { projectId, objectId });
  } catch (erro) {
    throw erroSeguro(
      erro,
      [
        "identificador de objeto inválido", "metadado de objeto inválido",
        "operação de armazenamento indisponível",
      ],
      "não foi possível resolver o objeto",
    );
  }
  let objectKey: unknown;
  try {
    objectKey = objeto?.objectKey;
  } catch {
    objectKey = undefined;
  }
  if (typeof objectKey !== "string") {
    throw new Error("objeto não encontrado");
  }

  // Impede que metadados inconsistentes gerem uma URL fora do namespace autorizado.
  if (!new RegExp(`^${projectId}/[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`, "i").test(objectKey)) {
    throw new Error("objeto não pertence ao projeto autorizado");
  }

  let assinada: { signedUrl: string; expiresAt: number };
  try {
    assinada = await criarUrlDownload.call(deps, {
      objectKey,
      expiresInSeconds: TTL_DOWNLOAD_SEGUNDOS,
      download: false,
    });
  } catch {
    throw new Error("não foi possível emitir acesso temporário ao objeto");
  }

  let signedUrl: unknown;
  let expiresAt: unknown;
  try {
    signedUrl = assinada.signedUrl;
    expiresAt = assinada.expiresAt;
  } catch {
    signedUrl = undefined;
    expiresAt = undefined;
  }
  if (
    !urlAssinadaValida(signedUrl, objectKey) ||
    !Number.isSafeInteger(expiresAt) ||
    (expiresAt as number) <= inicio ||
    (expiresAt as number) > inicio + TTL_DOWNLOAD_SEGUNDOS
  ) {
    throw new Error("provedor não confirmou URL HTTPS com validade máxima de 5 minutos");
  }

  return { signedUrl, expiresAt: expiresAt as number };
}
