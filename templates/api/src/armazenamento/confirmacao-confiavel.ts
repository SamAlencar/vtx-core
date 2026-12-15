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

/**
 * Fluxo exclusivamente servidor-servidor. requestedBy deve vir da identidade
 * autenticada já validada pelo backend, nunca do corpo enviado pelo cliente.
 * Baixa os bytes do bucket privado, mede o tamanho e calcula SHA-256 localmente;
 * só então chama a RPC protegida por service_role.
 */
export async function confirmarUploadConfiavel(
  entrada: ConfirmacaoConfiavel,
  fetcher: typeof fetch = fetch,
): Promise<ResultadoConfirmacao> {
  if (!entrada.supabaseUrl || !entrada.serviceRoleKey) throw new Error("configuração de storage indisponível");
  if (!/^[0-9a-f-]{36}$/i.test(entrada.reservationId) || !/^[0-9a-f-]{36}$/i.test(entrada.requestedBy)) {
    throw new Error("identificador inválido");
  }
  if (!/^[0-9a-f-]{36}\\/[0-9a-f-]{36}$/i.test(entrada.objectKey)) throw new Error("chave de objeto inválida");

  const base = entrada.supabaseUrl.replace(/\\/+$/, "");
  const caminho = entrada.objectKey.split("/").map(encodeURIComponent).join("/");
  const headers = { apikey: entrada.serviceRoleKey, authorization: `Bearer ${entrada.serviceRoleKey}` };
  const objeto = await fetcher(`${base}/storage/v1/object/authenticated/vtx-project-files/${caminho}`, { headers });
  if (!objeto.ok) throw new Error(objeto.status === 404 ? "objeto não encontrado no Storage" : "não foi possível verificar o objeto no Storage");

  const bytes = new Uint8Array(await objeto.arrayBuffer());
  if (bytes.byteLength <= 0) throw new Error("objeto vazio não pode ser confirmado");
  const sha256 = createHash("sha256").update(bytes).digest("hex");
  const rpc = await fetcher(`${base}/rest/v1/rpc/vtx_storage_confirmar_upload`, {
    method: "POST",
    headers: { ...headers, "content-type": "application/json" },
    body: JSON.stringify({
      p_reservation_id: entrada.reservationId,
      p_requested_by: entrada.requestedBy,
      p_object_key: entrada.objectKey,
      p_sha256: sha256,
      p_verified_size_bytes: bytes.byteLength,
      p_content_type: entrada.contentType,
    }),
  });
  if (!rpc.ok) throw new Error("RPC recusou a confirmação do upload verificado");
  const resultado = await rpc.json() as ResultadoConfirmacao[] | ResultadoConfirmacao;
  const item = Array.isArray(resultado) ? resultado[0] : resultado;
  if (!item || typeof item.object_id !== "string" || typeof item.duplicado !== "boolean") {
    throw new Error("resposta inválida da confirmação de upload");
  }
  return item;
}
