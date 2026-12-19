import {
  TTL_RESERVA_UPLOAD_SEGUNDOS,
  VALIDADE_UPLOAD_ASSINADO_SEGUNDOS,
  type DependenciasDownloadAssinado,
  type DependenciasUploadAssinado,
} from "./url-assinada.ts";

const BUCKET_PADRAO = "vtx-project-files";
// Nome de bucket é configuração do backend, nunca entrada do cliente:
// padrão fechado recusa caminho, caixa trocada e nome vazio sem chamar o
// provedor privilegiado em bucket diverso do esperado.
const BUCKET = /^[a-z0-9][a-z0-9._-]{0,62}$/;
const TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000;
const TAMANHO_MAXIMO_URL_ASSINADA = 8192;
const TOKEN_MIME = "[A-Za-z0-9!#$&^_.+\\-]+";
const CONTENT_TYPE = new RegExp(
  `^${TOKEN_MIME}/${TOKEN_MIME}(?:;\\s?${TOKEN_MIME}=(?:${TOKEN_MIME}|"[^"\\\\\\u0000-\\u001f\\u007f-\u00a0]{1,64}"))*$`,
);
type Resultado<T> = { data: T | null; error: unknown | null };
type Consulta = { eq(coluna: string, valor: string): Consulta; maybeSingle(): PromiseLike<Resultado<unknown>> };
type Tabela = { select(colunas: string): Consulta };
type StorageBucket = {
  createSignedUrl(caminho: string, validadeSegundos: number, opcoes: { download: false }): Promise<Resultado<{ signedUrl?: string }>>;
  createSignedUploadUrl(
    caminho: string,
    opcoes: { upsert: false },
  ): Promise<Resultado<{ signedUrl?: string; token?: string; path?: string }>>;
};
export type ClienteSupabaseArmazenamento = {
  from(tabela: string): Tabela;
  rpc(funcao: string, argumentos: Record<string, unknown>): PromiseLike<Resultado<unknown>>;
  storage: { from(bucket: string): StorageBucket };
};
export type OpcoesAdaptadorSupabase = { bucket?: string; agora?: () => number };

function falhaProvedor(): Error {
  return new Error("operação de armazenamento indisponível");
}
/**
 * Envelope do provedor é lido uma única vez e copiado: getter que troca
 * `error`/`data` entre a conferência e o uso não fabrica sucesso.
 */
function lerEnvelope<T>(resultado: Resultado<T>): { data: T | null; error: unknown } {
  try {
    if (resultado === null || typeof resultado !== "object" || Array.isArray(resultado)) {
      throw falhaProvedor();
    }
    const error = resultado.error;
    const data = resultado.data;
    return { data, error };
  } catch {
    throw falhaProvedor();
  }
}
function exigirSucesso<T>(resultado: Resultado<T>): T {
  const { data, error } = lerEnvelope(resultado);
  if ((error !== null && error !== undefined) || data === null || data === undefined) {
    throw falhaProvedor();
  }
  return data;
}
function temControleEspacoOuBarra(valor: string): boolean {
  for (let i = 0; i < valor.length; i += 1) {
    const codigo = valor.charCodeAt(i);
    if (codigo <= 0x20 || (codigo >= 0x7f && codigo <= 0xa0) || codigo === 0x5c) return true;
  }
  return false;
}
function temSegmentoPonto(valor: string): boolean {
  const caminho = valor.split(/[?#]/, 1)[0] ?? "";
  return caminho.split("/").some((segmento) => {
    const decodificado = segmento.replace(/%2e/gi, ".");
    return decodificado === "." || decodificado === "..";
  });
}
function temCredencialOuFragmento(valor: string): boolean {
  if (valor.includes("#")) return true;
  const autoridade = valor.slice("https://".length).split(/[/?]/, 1)[0] ?? "";
  return autoridade.includes("@");
}
function registroValido(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}
/**
 * A URL do provedor precisa apontar para o bucket e a chave pedidos: os
 * três últimos segmentos do caminho (decodificados) são exatamente
 * `<bucket>/<projeto>/<objeto>`: bucket exato, sem caixa só nos UUIDs
 * (nome de bucket não é UUID; variante de caixa é outro nome). URL HTTPS
 * bem-formada para outro bucket/objeto é bearer secret de outro recurso
 * e falha fechada, mesmo com `path` correto na resposta; prefixo livre
 * (ex.: `/storage/v1/object/sign/`) é aceito, sufixo após a chave não.
 */
function caminhoApontaParaBucketEChave(url: URL, bucket: string, objectKey: string): boolean {
  const segmentos = url.pathname.split("/").slice(1);
  const esperados = [bucket, ...objectKey.toLowerCase().split("/")];
  if (segmentos.length < esperados.length) return false;
  const finais = segmentos.slice(-esperados.length);
  for (let i = 0; i < esperados.length; i += 1) {
    let decodificado: string;
    try {
      decodificado = decodeURIComponent(finais[i] ?? "");
    } catch {
      return false;
    }
    const conferido = i === 0 ? decodificado : decodificado.toLowerCase();
    if (conferido !== esperados[i]) return false;
  }
  return true;
}
function exigirUrl(valor: unknown, bucket: string, objectKey: string): string {
  if (
    typeof valor !== "string" ||
    valor.length < 1 ||
    valor.length > TAMANHO_MAXIMO_URL_ASSINADA ||
    temControleEspacoOuBarra(valor) ||
    temSegmentoPonto(valor) ||
    temCredencialOuFragmento(valor)
  ) {
    throw falhaProvedor();
  }
  try {
    const url = new URL(valor);
    if (
      url.protocol !== "https:" ||
      url.hostname.length === 0 ||
      url.username !== "" ||
      url.password !== "" ||
      url.hash !== "" ||
      !caminhoApontaParaBucketEChave(url, bucket, objectKey)
    ) {
      throw falhaProvedor();
    }
    // Devolve o valor conferido, sem normalizar: normalizar resolve
    // dot-segments e muda o caminho que o provedor assinou.
    return valor;
  } catch {
    throw falhaProvedor();
  }
}
function uuid(valor: unknown): valor is string {
  return typeof valor === "string" &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(valor);
}
function chaveValida(valor: unknown): valor is string {
  if (typeof valor !== "string") return false;
  const partes = valor.split("/");
  return partes.length === 2 && uuid(partes[0]) && uuid(partes[1]);
}
function contentTypeValido(valor: unknown): valor is string {
  return typeof valor === "string" && valor.length >= 3 && valor.length <= 160 &&
    CONTENT_TYPE.test(valor);
}
function instanteSegundos(agora: () => number): number {
  let milissegundos: unknown;
  try {
    milissegundos = agora();
  } catch {
    throw falhaProvedor();
  }
  if (typeof milissegundos !== "number" || !Number.isFinite(milissegundos) || milissegundos <= 0) {
    throw falhaProvedor();
  }
  return Math.floor(milissegundos / 1000);
}

/**
 * Adapta clientes Supabase já construídos às portas de armazenamento.
 * userClient carrega o JWT da sessão autenticada; serviceClient usa service_role
 * e permanece exclusivamente no backend. Nenhum cliente é criado aqui.
 *
 * A URL de upload é cunhada pelo serviceClient, nunca pelo userClient: não há
 * política de INSERT em storage.objects para authenticated, e concedê-la
 * permitiria upload direto furando a reserva de cota. O Supabase fixa a
 * validade dessa URL em 2 horas (teto decidido por Samuel em 2026-12-15
 * 22:53), sem prazo menor nem revogação individual; por isso a reserva exige
 * TTL exato de 2h15 e a emissão exige validade pedida exata de 2h — pedir
 * menos seria declarar uma validade que o provedor não cumpre.
 *
 * Entradas, opções e respostas do provedor são lidas uma única vez e
 * copiadas antes do uso: getter que troca valor entre validação e uso não
 * muda papel, chave, tamanho nem bucket.
 */
export function criarDependenciasSupabase(
  userClient: ClienteSupabaseArmazenamento,
  serviceClient: ClienteSupabaseArmazenamento,
  opcoes: OpcoesAdaptadorSupabase = {},
): DependenciasUploadAssinado & DependenciasDownloadAssinado {
  let bucket: unknown;
  let agora: () => number;
  try {
    bucket = opcoes.bucket ?? BUCKET_PADRAO;
    agora = opcoes.agora ?? Date.now;
  } catch {
    throw new Error("opções do adaptador inválidas");
  }
  if (typeof bucket !== "string" || !BUCKET.test(bucket) || typeof agora !== "function") {
    throw new Error("opções do adaptador inválidas");
  }
  // Métodos dos clientes capturados uma única vez na construção: getter
  // que troca `from`/`rpc`/`storage` entre autorizar e reservar/cunhar
  // não substitui o cliente conferido por outro mais privilegiado.
  let fromUsuario: unknown;
  let rpcUsuario: unknown;
  let storageServico: unknown;
  let fromStorageServico: unknown;
  try {
    fromUsuario = userClient.from;
    rpcUsuario = userClient.rpc;
    storageServico = serviceClient.storage;
    fromStorageServico = (storageServico as { from?: unknown } | null)?.from;
  } catch {
    fromUsuario = undefined;
    rpcUsuario = undefined;
    storageServico = undefined;
    fromStorageServico = undefined;
  }

  async function consultarMembroOuObjeto(
    tabela: string,
    colunas: string,
    filtros: Array<[string, string]>,
  ): Promise<Resultado<unknown>> {
    try {
      if (typeof fromUsuario !== "function") throw falhaProvedor();
      const tabelaRef = (fromUsuario as ClienteSupabaseArmazenamento["from"]).call(userClient, tabela);
      const select = tabelaRef.select;
      if (typeof select !== "function") throw falhaProvedor();
      let consulta = select.call(tabelaRef, colunas);
      for (const [coluna, valor] of filtros) {
        const eq = consulta.eq;
        if (typeof eq !== "function") throw falhaProvedor();
        consulta = eq.call(consulta, coluna, valor);
      }
      const maybeSingle = consulta.maybeSingle;
      if (typeof maybeSingle !== "function") throw falhaProvedor();
      return await maybeSingle.call(consulta);
    } catch {
      throw falhaProvedor();
    }
  }

  async function chamarRpcUsuario(
    funcao: string,
    argumentos: Record<string, unknown>,
  ): Promise<Resultado<unknown>> {
    try {
      if (typeof rpcUsuario !== "function") throw falhaProvedor();
      return await (rpcUsuario as ClienteSupabaseArmazenamento["rpc"]).call(userClient, funcao, argumentos);
    } catch {
      throw falhaProvedor();
    }
  }

  function bucketPrivilegiado(): StorageBucket {
    try {
      if (typeof fromStorageServico !== "function") throw falhaProvedor();
      return (fromStorageServico as (bucket: string) => StorageBucket).call(storageServico, bucket as string);
    } catch {
      throw falhaProvedor();
    }
  }

  async function papelDoMembro(projectId: unknown, requestedBy: unknown): Promise<string> {
    if (!uuid(projectId) || !uuid(requestedBy)) throw new Error("identidade ou projeto inválido");
    const resultado = await consultarMembroOuObjeto(
      "vtx_storage_project_members",
      "role",
      [["project_id", projectId], ["user_id", requestedBy]],
    );
    const { data: registro, error } = lerEnvelope(resultado);
    if (error !== null && error !== undefined) throw falhaProvedor();
    let papel: unknown;
    try {
      papel = (registro as { role?: unknown } | null)?.role;
    } catch {
      papel = undefined;
    }
    if (!registroValido(registro) || typeof papel !== "string") {
      throw new Error("projeto não autorizado");
    }
    return papel;
  }

  const autorizarProjeto = async (input: { projectId: string; requestedBy: string }): Promise<void> => {
    let projectId: unknown;
    let requestedBy: unknown;
    try {
      projectId = input.projectId;
      requestedBy = input.requestedBy;
    } catch {
      throw new Error("identidade ou projeto inválido");
    }
    const papel = await papelDoMembro(projectId, requestedBy);
    if (papel !== "owner" && papel !== "editor") throw new Error("projeto não autorizado para upload");
  };
  const autorizarLeitura = async (input: { projectId: string; requestedBy: string }): Promise<void> => {
    let projectId: unknown;
    let requestedBy: unknown;
    try {
      projectId = input.projectId;
      requestedBy = input.requestedBy;
    } catch {
      throw new Error("identidade ou projeto inválido");
    }
    const papel = await papelDoMembro(projectId, requestedBy);
    if (papel !== "owner" && papel !== "editor" && papel !== "viewer") {
      throw new Error("projeto não autorizado para leitura");
    }
  };

  const upload: DependenciasUploadAssinado = {
    autorizarProjeto,
    async reservar(input) {
      let projectId: unknown;
      let requestedBy: unknown;
      let sizeBytes: unknown;
      let ttlSeconds: unknown;
      try {
        projectId = input.projectId;
        requestedBy = input.requestedBy;
        sizeBytes = input.sizeBytes;
        ttlSeconds = input.ttlSeconds;
      } catch {
        throw new Error("reserva de cota inválida");
      }
      // TTL exato coordenado: reserva mais curta venceria com a URL de 2h
      // ainda viva; mais longa seguraria cota além do necessário. Tamanho
      // também respeita o teto do bucket, sem reservar cota impossível.
      if (!uuid(projectId) || !uuid(requestedBy) ||
          !Number.isSafeInteger(sizeBytes) || (sizeBytes as number) < 1 ||
          (sizeBytes as number) > TAMANHO_MAXIMO_OBJETO_BYTES ||
          ttlSeconds !== TTL_RESERVA_UPLOAD_SEGUNDOS) {
        throw new Error("reserva de cota inválida");
      }
      const resultado = await chamarRpcUsuario("vtx_storage_reservar_upload", {
        p_project_id: projectId,
        p_size_bytes: sizeBytes,
        p_ttl: `${ttlSeconds} seconds`,
      });
      const id = exigirSucesso(resultado);
      if (!uuid(id)) throw new Error("resposta inválida ao reservar cota");
      return { reservationId: id };
    },
    async criarUrlAssinada(input) {
      let objectKey: unknown;
      let contentType: unknown;
      let expiresInSeconds: unknown;
      let upsert: unknown;
      try {
        objectKey = input.objectKey;
        contentType = input.contentType;
        expiresInSeconds = input.expiresInSeconds;
        upsert = input.upsert;
      } catch {
        throw new Error("chave ou validade de upload inválida");
      }
      // Validade exata: o provedor sempre emite 2h. Pedir menos não encurta o
      // token e pedir mais excede o teto decidido; ambos falham fechados sem
      // chamar o provedor. O content-type não é vinculado pelo provedor à URL:
      // quem o confere é a confirmação confiável sobre os bytes baixados.
      if (upsert !== false || !chaveValida(objectKey) ||
          expiresInSeconds !== VALIDADE_UPLOAD_ASSINADO_SEGUNDOS ||
          !contentTypeValido(contentType)) {
        throw new Error("chave ou validade de upload inválida");
      }
      const inicio = instanteSegundos(agora);
      let resultado: Resultado<{ signedUrl?: string; token?: string; path?: string }>;
      try {
        const bucketRef = bucketPrivilegiado();
        const criar = bucketRef.createSignedUploadUrl;
        if (typeof criar !== "function") throw falhaProvedor();
        resultado = await criar.call(bucketRef, objectKey, { upsert: false });
      } catch {
        throw falhaProvedor();
      }
      const dados = exigirSucesso(resultado);
      if (!registroValido(dados)) throw falhaProvedor();
      let caminho: unknown;
      let signedUrl: unknown;
      try {
        caminho = dados.path;
        signedUrl = dados.signedUrl;
      } catch {
        throw falhaProvedor();
      }
      if (caminho !== undefined && caminho !== objectKey) throw falhaProvedor();
      return {
        signedUrl: exigirUrl(signedUrl, bucket as string, objectKey as string),
        expiresAt: inicio + VALIDADE_UPLOAD_ASSINADO_SEGUNDOS,
      };
    },
    async liberar(reservationId) {
      if (!uuid(reservationId)) throw new Error("identificador de reserva inválido");
      const resultado = await chamarRpcUsuario("vtx_storage_liberar_upload", {
        p_reservation_id: reservationId,
      });
      // A RPC retorna false quando a reserva não existe ou não está pendente:
      // não declarar liberada uma reserva que o banco não confirmou.
      if (exigirSucesso(resultado) !== true) throw falhaProvedor();
    },
    agora,
  };

  const download: DependenciasDownloadAssinado = {
    autorizarLeitura,
    async resolverObjeto(input) {
      let projectId: unknown;
      let objectId: unknown;
      try {
        projectId = input.projectId;
        objectId = input.objectId;
      } catch {
        throw new Error("identificador de objeto inválido");
      }
      if (!uuid(projectId) || !uuid(objectId)) throw new Error("identificador de objeto inválido");
      const resultado = await consultarMembroOuObjeto(
        "vtx_storage_objects",
        "object_key",
        [["project_id", projectId], ["id", objectId]],
      );
      const { data: registro, error } = lerEnvelope(resultado);
      if (error !== null && error !== undefined) throw falhaProvedor();
      if (registro === null) return null;
      let objectKey: unknown;
      try {
        objectKey = (registro as { object_key?: unknown }).object_key;
      } catch {
        objectKey = undefined;
      }
      if (!registroValido(registro) || !chaveValida(objectKey) ||
          !objectKey.toLowerCase().startsWith(`${projectId.toLowerCase()}/`)) {
        throw new Error("metadado de objeto inválido");
      }
      return { objectKey };
    },
    async criarUrlDownload(input) {
      let objectKey: unknown;
      let expiresInSeconds: unknown;
      let downloadFlag: unknown;
      try {
        objectKey = input.objectKey;
        expiresInSeconds = input.expiresInSeconds;
        downloadFlag = input.download;
      } catch {
        throw new Error("validade ou chave de download inválida");
      }
      if (downloadFlag !== false || !Number.isSafeInteger(expiresInSeconds) ||
          (expiresInSeconds as number) < 1 || (expiresInSeconds as number) > 300 ||
          !chaveValida(objectKey)) {
        throw new Error("validade ou chave de download inválida");
      }
      const inicio = instanteSegundos(agora);
      let resultado: Resultado<{ signedUrl?: string }>;
      try {
        const bucketRef = bucketPrivilegiado();
        const criar = bucketRef.createSignedUrl;
        if (typeof criar !== "function") throw falhaProvedor();
        resultado = await criar.call(bucketRef, objectKey, expiresInSeconds as number, { download: false });
      } catch {
        throw falhaProvedor();
      }
      const dados = exigirSucesso(resultado);
      if (!registroValido(dados)) throw falhaProvedor();
      let signedUrl: unknown;
      try {
        signedUrl = dados.signedUrl;
      } catch {
        throw falhaProvedor();
      }
      return {
    signedUrl: exigirUrl(signedUrl, bucket as string, objectKey as string),
    expiresAt: inicio + (expiresInSeconds as number),
  };
    },
    agora,
  };
  return { ...upload, ...download };
}
