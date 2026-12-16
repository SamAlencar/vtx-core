import type { DependenciasDownloadAssinado, DependenciasUploadAssinado } from "./url-assinada.ts";

const BUCKET_PADRAO = "vtx-project-files";
const BLOQUEIO_UPLOAD = "upload assinado Supabase bloqueado: validade fixa de 2 horas excede o limite de 10 minutos";
type Resultado<T> = { data: T | null; error: unknown | null };
type Consulta = { eq(coluna: string, valor: string): Consulta; maybeSingle(): PromiseLike<Resultado<unknown>> };
type Tabela = { select(colunas: string): Consulta };
type StorageBucket = {
  createSignedUrl(caminho: string, validadeSegundos: number, opcoes: { download: false }): Promise<Resultado<{ signedUrl?: string }>>;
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
function exigirSucesso<T>(resultado: Resultado<T>): T {
  if ((resultado.error !== null && resultado.error !== undefined) || resultado.data === null || resultado.data === undefined) {
    throw falhaProvedor();
  }
  return resultado.data;
}
function exigirUrl(valor: unknown): string {
  if (typeof valor !== "string") throw falhaProvedor();
  try {
    const url = new URL(valor);
    if (url.protocol !== "https:") throw falhaProvedor();
    return url.toString();
  } catch {
    throw falhaProvedor();
  }
}
function uuid(valor: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(valor);
}
function chaveValida(valor: string): boolean {
  const partes = valor.split("/");
  return partes.length === 2 && uuid(partes[0] ?? "") && uuid(partes[1] ?? "");
}

/**
 * Adapta clientes Supabase já construídos às portas de armazenamento.
 * userClient carrega o JWT da sessão autenticada; serviceClient usa service_role
 * e permanece exclusivamente no backend. Nenhum cliente é criado aqui.
 *
 * Upload assinado permanece fail-closed: Supabase fixa a validade desse token
 * em 2 horas, acima do limite de 10 minutos da orquestração VTX-154.
 */
export function criarDependenciasSupabase(
  userClient: ClienteSupabaseArmazenamento,
  serviceClient: ClienteSupabaseArmazenamento,
  opcoes: OpcoesAdaptadorSupabase = {},
): DependenciasUploadAssinado & DependenciasDownloadAssinado {
  const bucket = opcoes.bucket ?? BUCKET_PADRAO;
  const agora = opcoes.agora ?? Date.now;

  async function papelDoMembro(projectId: string, requestedBy: string): Promise<string> {
    if (!uuid(projectId) || !uuid(requestedBy)) throw new Error("identidade ou projeto inválido");
    let resultado: Resultado<unknown>;
    try {
      resultado = await userClient.from("vtx_storage_project_members").select("role")
        .eq("project_id", projectId).eq("user_id", requestedBy).maybeSingle();
    } catch {
      throw falhaProvedor();
    }
    if (resultado.error !== null && resultado.error !== undefined) throw falhaProvedor();
    const registro = resultado.data;
    if (typeof registro !== "object" || registro === null || !("role" in registro) || typeof registro.role !== "string") {
      throw new Error("projeto não autorizado");
    }
    return registro.role;
  }

  const autorizarProjeto = async (input: { projectId: string; requestedBy: string }): Promise<void> => {
    const papel = await papelDoMembro(input.projectId, input.requestedBy);
    if (papel !== "owner" && papel !== "editor") throw new Error("projeto não autorizado para upload");
  };
  const autorizarLeitura = async (input: { projectId: string; requestedBy: string }): Promise<void> => {
    const papel = await papelDoMembro(input.projectId, input.requestedBy);
    if (papel !== "owner" && papel !== "editor" && papel !== "viewer") {
      throw new Error("projeto não autorizado para leitura");
    }
  };

  const upload: DependenciasUploadAssinado = {
    autorizarProjeto,
    async reservar(input) {
      if (!uuid(input.projectId) || !uuid(input.requestedBy) ||
          !Number.isSafeInteger(input.sizeBytes) || input.sizeBytes < 1 ||
          !Number.isSafeInteger(input.ttlSeconds) || input.ttlSeconds < 1 || input.ttlSeconds > 600) {
        throw new Error("reserva de cota inválida");
      }
      let resultado: Resultado<unknown>;
      try {
        resultado = await userClient.rpc("vtx_storage_reservar_upload", {
          p_project_id: input.projectId,
          p_size_bytes: input.sizeBytes,
          p_ttl: `${input.ttlSeconds} seconds`,
        });
      } catch {
        throw falhaProvedor();
      }
      const id = exigirSucesso(resultado);
      if (typeof id !== "string" || !uuid(id)) throw new Error("resposta inválida ao reservar cota");
      return { reservationId: id };
    },
    async criarUrlAssinada(input) {
      if (input.upsert !== false || !chaveValida(input.objectKey) ||
          !Number.isSafeInteger(input.expiresInSeconds) || input.expiresInSeconds < 1 || input.expiresInSeconds > 600) {
        throw new Error("chave ou validade de upload inválida");
      }
      // Não chama o provedor: o token Supabase seria válido por 2h e não pode
      // cumprir o teto de 10 min nem ser revogado individualmente.
      throw new Error(BLOQUEIO_UPLOAD);
    },
    async liberar(reservationId) {
      if (!uuid(reservationId)) throw new Error("identificador de reserva inválido");
      let resultado: Resultado<unknown>;
      try {
        resultado = await userClient.rpc("vtx_storage_liberar_upload", { p_reservation_id: reservationId });
      } catch {
        throw falhaProvedor();
      }
      // A RPC retorna false quando a reserva não existe ou não está pendente:
      // não declarar liberada uma reserva que o banco não confirmou.
      if (exigirSucesso(resultado) !== true) throw falhaProvedor();
    },
    agora,
  };

  const download: DependenciasDownloadAssinado = {
    autorizarLeitura,
    async resolverObjeto(input) {
      if (!uuid(input.projectId) || !uuid(input.objectId)) throw new Error("identificador de objeto inválido");
      let resultado: Resultado<unknown>;
      try {
        resultado = await userClient.from("vtx_storage_objects").select("object_key")
          .eq("project_id", input.projectId).eq("id", input.objectId).maybeSingle();
      } catch {
        throw falhaProvedor();
      }
      if (resultado.error !== null && resultado.error !== undefined) throw falhaProvedor();
      if (resultado.data === null) return null;
      const registro = resultado.data;
      if (typeof registro !== "object" || registro === null || !("object_key" in registro) || typeof registro.object_key !== "string" ||
          !chaveValida(registro.object_key) ||
          !registro.object_key.toLowerCase().startsWith(`${input.projectId.toLowerCase()}/`)) {
        throw new Error("metadado de objeto inválido");
      }
      return { objectKey: registro.object_key };
    },
    async criarUrlDownload(input) {
      if (input.download !== false || !Number.isSafeInteger(input.expiresInSeconds) ||
          input.expiresInSeconds < 1 || input.expiresInSeconds > 300 || !chaveValida(input.objectKey)) {
        throw new Error("validade ou chave de download inválida");
      }
      let resultado: Resultado<{ signedUrl?: string }>;
      try {
        resultado = await serviceClient.storage.from(bucket).createSignedUrl(
          input.objectKey, input.expiresInSeconds, { download: false },
        );
      } catch {
        throw falhaProvedor();
      }
      const dados = exigirSucesso(resultado);
      return { signedUrl: exigirUrl(dados.signedUrl), expiresAt: Math.floor(agora() / 1000) + input.expiresInSeconds };
    },
    agora,
  };
  return { ...upload, ...download };
}
