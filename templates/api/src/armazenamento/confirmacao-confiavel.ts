import { createHash } from "node:crypto";

export type ConfirmacaoConfiavel = {
  supabaseUrl: string;
  serviceRoleKey: string;
  reservationId: string;
  requestedBy: string;
  objectKey: string;
  contentType: string;
};

export type ResultadoConfirmacao = { object_id: string; duplicado: boolean };

/** Limite por arquivo do bucket `vtx-project-files` na migração VTX-154. */
export const TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000;

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const CHAVE_OBJETO = new RegExp(`^${UUID.source.slice(1, -1)}/${UUID.source.slice(1, -1)}$`, "i");
// MIME tipo/subtipo com parâmetros simples; sem controle, CR/LF ou espaço
// livre. O limite de 160 espelha a conferência da RPC de confirmação.
const TOKEN_MIME = "[A-Za-z0-9!#$&^_.+\\-]+";
const CONTENT_TYPE = new RegExp(
  `^${TOKEN_MIME}/${TOKEN_MIME}(?:;\\s?${TOKEN_MIME}=(?:${TOKEN_MIME}|"[^"\\\\\\u0000-\\u001f\\u007f]{1,64}"))*$`,
);

function temEspacoOuControle(valor: string): boolean {
  for (let i = 0; i < valor.length; i++) {
    const codigo = valor.charCodeAt(i);
    if (codigo <= 0x20 || codigo === 0x7f) return true;
  }
  return false;
}

function origemSupabase(valor: unknown): string {
  // A chave service_role só sai para a origem configurada, em HTTPS (HTTP
  // apenas em loopback, para o Supabase local de desenvolvimento). URL com
  // credencial embutida, caminho, query ou fragmento é recusada: o caminho
  // das chamadas é fixo neste módulo, nunca vem da configuração.
  if (typeof valor !== "string" || valor.length < 1 || valor.length > 512 || temEspacoOuControle(valor)) {
    throw new Error("configuração de storage indisponível");
  }
  let url: URL;
  try {
    url = new URL(valor);
  } catch {
    throw new Error("configuração de storage indisponível");
  }
  const loopback =
    url.hostname === "localhost" || url.hostname === "127.0.0.1" || url.hostname === "[::1]";
  if (
    (url.protocol !== "https:" && !(url.protocol === "http:" && loopback)) ||
    url.username !== "" ||
    url.password !== "" ||
    url.hostname === "" ||
    (url.pathname !== "" && url.pathname !== "/") ||
    url.search !== "" ||
    url.hash !== ""
  ) {
    throw new Error("configuração de storage indisponível");
  }
  return url.origin;
}

function chaveServiceRole(valor: unknown): string {
  if (
    typeof valor !== "string" ||
    valor.length < 1 ||
    valor.length > 4_096 ||
    temEspacoOuControle(valor)
  ) {
    throw new Error("configuração de storage indisponível");
  }
  return valor;
}

type EstadoResposta = { ok: boolean; status: number };

function estadoResposta(resposta: unknown): EstadoResposta {
  // Resposta injetada pode ser objeto não-JSON (getter/proxy): cada
  // propriedade é lida uma única vez e falha de leitura vira erro
  // normalizado, sem ecoar detalhe do provedor.
  let ok: unknown;
  let status: unknown;
  try {
    if (resposta === null || typeof resposta !== "object") throw new Error("inválida");
    ok = (resposta as { ok: unknown }).ok;
    status = (resposta as { status: unknown }).status;
  } catch {
    throw new Error("resposta inválida do Storage");
  }
  if (
    typeof ok !== "boolean" ||
    !Number.isSafeInteger(status) ||
    (status as number) < 100 ||
    (status as number) > 599 ||
    ok !== ((status as number) >= 200 && (status as number) < 300)
  ) {
    throw new Error("resposta inválida do Storage");
  }
  return { ok, status: status as number };
}

async function medirObjeto(resposta: Response): Promise<{ sha256: string; tamanho: number }> {
  // Leitura em fluxo com teto do bucket: objeto acima de 50.000.000 bytes
  // aborta sem acumular o corpo inteiro em memória nem chamar a RPC.
  const hash = createHash("sha256");
  let tamanho = 0;
  const consumir = (trecho: Uint8Array): void => {
    tamanho += trecho.byteLength;
    if (tamanho > TAMANHO_MAXIMO_OBJETO_BYTES) {
      throw new Error("objeto acima do limite do bucket não pode ser confirmado");
    }
    hash.update(trecho);
  };
  let corpo: ReadableStream<Uint8Array> | null;
  try {
    corpo = resposta.body;
  } catch {
    throw new Error("não foi possível verificar o objeto no Storage");
  }
  if (corpo !== null && typeof corpo === "object" && typeof corpo.getReader === "function") {
    let leitor: ReadableStreamDefaultReader<Uint8Array>;
    try {
      leitor = corpo.getReader();
    } catch {
      throw new Error("não foi possível verificar o objeto no Storage");
    }
    let falhaLeitura: unknown;
    let falhou = false;
    try {
      for (;;) {
        const { done, value } = await leitor.read();
        if (done) break;
        if (!(value instanceof Uint8Array)) {
          throw new Error("não foi possível verificar o objeto no Storage");
        }
        consumir(value);
      }
    } catch (erro) {
      falhou = true;
      falhaLeitura = erro;
      try {
        await leitor.cancel();
      } catch {
        // Cancelamento é só liberação de recurso; o erro original decide.
      }
    }
    if (falhou) {
      // Erro do provedor é normalizado sem ecoar detalhe nem anexar a
      // causa original, que pode conter URL ou credencial.
      const conhecida =
        falhaLeitura instanceof Error &&
        (falhaLeitura.message.startsWith("objeto acima do limite") ||
          falhaLeitura.message === "não foi possível verificar o objeto no Storage");
      if (conhecida) throw falhaLeitura;
      throw new Error("não foi possível verificar o objeto no Storage");
    }
  } else {
    let bytes: Uint8Array;
    try {
      bytes = new Uint8Array(await resposta.arrayBuffer());
    } catch {
      throw new Error("não foi possível verificar o objeto no Storage");
    }
    consumir(bytes);
  }
  if (tamanho <= 0) throw new Error("objeto vazio não pode ser confirmado");
  return { sha256: hash.digest("hex"), tamanho };
}

/**
 * Fluxo exclusivamente servidor-servidor. requestedBy deve vir da identidade
 * autenticada já validada pelo backend, nunca do corpo enviado pelo cliente.
 * Baixa os bytes do bucket privado, mede o tamanho e calcula SHA-256 localmente;
 * só então chama a RPC protegida por service_role.
 *
 * Fail-closed: cada campo da entrada é lido uma única vez e copiado antes de
 * qualquer chamada (getter que troca valor entre validação e uso não muda
 * origem, chave nem identificadores); a chave service_role só vai para a
 * origem HTTPS configurada (HTTP só em loopback), sem redirecionamento; o
 * corpo é medido em fluxo com o teto do bucket; erros do fetcher/provedor são
 * normalizados sem ecoar URL ou credencial; a resposta da RPC precisa ser
 * exatamente uma linha `{object_id: uuid, duplicado: boolean}`.
 */
export async function confirmarUploadConfiavel(
  entrada: ConfirmacaoConfiavel,
  fetcher: typeof fetch = fetch,
): Promise<ResultadoConfirmacao> {
  let supabaseUrl: unknown;
  let serviceRoleKey: unknown;
  let reservationId: unknown;
  let requestedBy: unknown;
  let objectKey: unknown;
  let contentType: unknown;
  try {
    if (entrada === null || typeof entrada !== "object" || Array.isArray(entrada)) {
      throw new Error("inválida");
    }
    supabaseUrl = entrada.supabaseUrl;
    serviceRoleKey = entrada.serviceRoleKey;
    reservationId = entrada.reservationId;
    requestedBy = entrada.requestedBy;
    objectKey = entrada.objectKey;
    contentType = entrada.contentType;
  } catch {
    throw new Error("configuração de storage indisponível");
  }
  if (typeof fetcher !== "function") throw new Error("configuração de storage indisponível");
  const base = origemSupabase(supabaseUrl);
  const chave = chaveServiceRole(serviceRoleKey);
  if (
    typeof reservationId !== "string" ||
    !UUID.test(reservationId) ||
    typeof requestedBy !== "string" ||
    !UUID.test(requestedBy)
  ) {
    throw new Error("identificador inválido");
  }
  if (typeof objectKey !== "string" || !CHAVE_OBJETO.test(objectKey)) {
    throw new Error("chave de objeto inválida");
  }
  if (
    typeof contentType !== "string" ||
    contentType.length < 3 ||
    contentType.length > 160 ||
    !CONTENT_TYPE.test(contentType)
  ) {
    throw new Error("content-type inválido");
  }

  const caminho = objectKey.split("/").map(encodeURIComponent).join("/");
  const headers = { apikey: chave, authorization: `Bearer ${chave}` };
  let objeto: Response;
  try {
    objeto = await fetcher(`${base}/storage/v1/object/authenticated/vtx-project-files/${caminho}`, {
      method: "GET",
      headers,
      redirect: "error",
    });
  } catch {
    throw new Error("não foi possível verificar o objeto no Storage");
  }
  const estadoObjeto = estadoResposta(objeto);
  if (!estadoObjeto.ok) {
    throw new Error(
      estadoObjeto.status === 404
        ? "objeto não encontrado no Storage"
        : "não foi possível verificar o objeto no Storage",
    );
  }
  const { sha256, tamanho } = await medirObjeto(objeto);

  let rpc: Response;
  try {
    rpc = await fetcher(`${base}/rest/v1/rpc/vtx_storage_confirmar_upload`, {
      method: "POST",
      headers: { ...headers, "content-type": "application/json" },
      redirect: "error",
      body: JSON.stringify({
        p_reservation_id: reservationId,
        p_requested_by: requestedBy,
        p_object_key: objectKey,
        p_sha256: sha256,
        p_verified_size_bytes: tamanho,
        p_content_type: contentType,
      }),
    });
  } catch {
    throw new Error("RPC recusou a confirmação do upload verificado");
  }
  let estadoRpc: EstadoResposta;
  try {
    estadoRpc = estadoResposta(rpc);
  } catch {
    throw new Error("resposta inválida da confirmação de upload");
  }
  if (!estadoRpc.ok) throw new Error("RPC recusou a confirmação do upload verificado");
  let resultado: unknown;
  try {
    resultado = await rpc.json();
  } catch {
    throw new Error("resposta inválida da confirmação de upload");
  }
  // A RPC retorna table (object_id uuid, duplicado boolean): exatamente uma
  // linha, sem campo extra. Cada propriedade é lida uma única vez e o
  // resultado devolvido é objeto novo, nunca o objeto injetado.
  let objectId: unknown;
  let duplicado: unknown;
  try {
    if (!Array.isArray(resultado) || resultado.length !== 1) throw new Error("inválida");
    const item: unknown = resultado[0];
    if (item === null || typeof item !== "object" || Array.isArray(item)) throw new Error("inválida");
    const campos = Object.keys(item).sort();
    if (campos.length !== 2 || campos[0] !== "duplicado" || campos[1] !== "object_id") {
      throw new Error("inválida");
    }
    objectId = (item as { object_id: unknown }).object_id;
    duplicado = (item as { duplicado: unknown }).duplicado;
  } catch {
    throw new Error("resposta inválida da confirmação de upload");
  }
  if (typeof objectId !== "string" || !UUID.test(objectId) || typeof duplicado !== "boolean") {
    throw new Error("resposta inválida da confirmação de upload");
  }
  return { object_id: objectId, duplicado };
}
