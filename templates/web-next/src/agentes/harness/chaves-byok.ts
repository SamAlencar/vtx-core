import { createCipheriv, createDecipheriv, randomBytes } from "node:crypto";
import { permiteByok } from "./medicao";

export type ContextoChave = Readonly<{
  usuarioRef: string;
  projetoRef: string;
  provedor: string;
}>;

export type ChaveCifrada = Readonly<{
  versao: 1;
  algoritmo: "aes-256-gcm";
  iv: string;
  tag: string;
  ciphertext: string;
}>;

const CAMPOS_CONTEXTO = ["usuarioRef", "projetoRef", "provedor"] as const;

function validarContexto(contexto: ContextoChave): string {
  if (!contexto || typeof contexto !== "object" || Array.isArray(contexto)) {
    throw new TypeError("contexto da chave BYOK é obrigatório.");
  }
  // Campo extra não entra no AAD: recusar em vez de ignorar em silêncio,
  // para ninguém supor que ele vincula o envelope.
  for (const campo of Object.keys(contexto)) {
    if (!(CAMPOS_CONTEXTO as readonly string[]).includes(campo)) {
      throw new TypeError("campo de contexto BYOK não suportado: " + campo + ".");
    }
  }
  const valores = CAMPOS_CONTEXTO.map((campo) => {
    const valor = contexto[campo];
    if (typeof valor !== "string" || valor.trim().length === 0) {
      throw new TypeError(campo + " é obrigatório.");
    }
    const texto = valor.trim();
    if (/\s/.test(texto)) {
      throw new TypeError(campo + " deve ser uma referência opaca sem espaços.");
    }
    return texto;
  });
  // A ordem é fixa, os valores vão aparados e os identificadores são
  // referências opacas, não PII: " usr " e "usr" geram o mesmo AAD.
  return valores.join("\u0000");
}

/** Base64 canônica de tamanho exato; Buffer.from sozinho ignora lixo. */
function lerBase64(valor: string, bytesEsperados: number, campo: string): Buffer {
  if (typeof valor !== "string" || valor.length === 0 || /\s/.test(valor)) {
    throw new Error("Envelope BYOK inválido: " + campo + " ausente ou malformado.");
  }
  const bytes = Buffer.from(valor, "base64");
  if (
    bytes.length !== bytesEsperados ||
    bytes.toString("base64").replace(/=+$/, "") !== valor.replace(/=+$/, "")
  ) {
    throw new Error("Envelope BYOK inválido: " + campo + " ausente ou malformado.");
  }
  return bytes;
}

function validarChaveProvedor(chaveProvedor: string): string {
  if (
    typeof chaveProvedor !== "string" ||
    chaveProvedor.length === 0 ||
    chaveProvedor.length > 8192
  ) {
    throw new TypeError("A chave do provedor deve conter entre 1 e 8192 caracteres.");
  }
  // Espaço ou quebra de linha nas pontas é colagem defeituosa: recusar em
  // vez de cifrar como veio (quebra no provedor) ou aparar em silêncio
  // (muda o segredo sem o chamador saber).
  if (chaveProvedor.trim() !== chaveProvedor || chaveProvedor.includes("\u0000")) {
    throw new TypeError("A chave do provedor não pode ter espaços nas pontas.");
  }
  return chaveProvedor;
}

function lerChaveMestra(base64: string): Buffer {
  if (typeof base64 !== "string" || base64.length === 0) {
    throw new Error("BYOK_MASTER_KEY não configurada.");
  }
  const chave = Buffer.from(base64, "base64");
  if (chave.length !== 32 || chave.toString("base64").replace(/=+$/, "") !== base64.replace(/=+$/, "")) {
    throw new Error("BYOK_MASTER_KEY deve ser base64 canônica de 32 bytes.");
  }
  return chave;
}

/**
 * Cifra a chave do provedor com AES-256-GCM e AAD vinculada ao usuário,
 * projeto e provedor. Chame apenas em runtime Node no servidor.
 */
export function cifrarChaveByok(
  plano: "free" | "premium",
  chaveProvedor: string,
  chaveMestraBase64: string,
  contexto: ContextoChave,
): ChaveCifrada {
  if (!permiteByok(plano)) {
    throw new Error("BYOK disponível somente no plano Premium.");
  }
  const chave = validarChaveProvedor(chaveProvedor);
  const aad = Buffer.from(validarContexto(contexto), "utf8");
  const chaveMestra = lerChaveMestra(chaveMestraBase64);
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", chaveMestra, iv);
  cipher.setAAD(aad);
  const ciphertext = Buffer.concat([
    cipher.update(chave, "utf8"),
    cipher.final(),
  ]);
  return {
    versao: 1,
    algoritmo: "aes-256-gcm",
    iv: iv.toString("base64"),
    tag: cipher.getAuthTag().toString("base64"),
    ciphertext: ciphertext.toString("base64"),
  };
}

/** Decifra somente no servidor e no mesmo contexto que originou o envelope. */
export function decifrarChaveByok(
  plano: "free" | "premium",
  envelope: ChaveCifrada,
  chaveMestraBase64: string,
  contexto: ContextoChave,
): string {
  if (!permiteByok(plano)) {
    throw new Error("BYOK disponível somente no plano Premium.");
  }
  if (!envelope || typeof envelope !== "object" || Array.isArray(envelope)) {
    throw new Error("Envelope BYOK inválido: objeto ausente ou malformado.");
  }
  if (envelope.versao !== 1 || envelope.algoritmo !== "aes-256-gcm") {
    throw new Error("Versão ou algoritmo de chave BYOK não suportado.");
  }
  // IV de 96 bits e tag GCM de 128 bits, em base64 canônica; ciphertext
  // não vazio e dentro do teto de 8192 caracteres UTF-8 da cifra.
  const iv = lerBase64(envelope.iv, 12, "iv");
  const tag = lerBase64(envelope.tag, 16, "tag");
  if (typeof envelope.ciphertext !== "string" || envelope.ciphertext.length === 0) {
    throw new Error("Envelope BYOK inválido: ciphertext ausente ou malformado.");
  }
  const ciphertext = Buffer.from(envelope.ciphertext, "base64");
  if (
    ciphertext.length === 0 ||
    ciphertext.length > 32768 ||
    ciphertext.toString("base64").replace(/=+$/, "") !==
      envelope.ciphertext.replace(/=+$/, "")
  ) {
    throw new Error("Envelope BYOK inválido: ciphertext ausente ou malformado.");
  }
  const aad = Buffer.from(validarContexto(contexto), "utf8");
  let chave: string;
  try {
    const decipher = createDecipheriv("aes-256-gcm", lerChaveMestra(chaveMestraBase64), iv);
    decipher.setAAD(aad);
    decipher.setAuthTag(tag);
    chave = Buffer.concat([decipher.update(ciphertext), decipher.final()]).toString("utf8");
  } catch (erro) {
    // Erro da chave mestra já é claro e não vaza segredo; o restante vira
    // mensagem genérica, sem ecoar envelope, contexto ou causa interna.
    if (erro instanceof Error && erro.message.startsWith("BYOK_MASTER_KEY")) throw erro;
    throw new Error("Envelope BYOK inválido ou contexto divergente.");
  }
  // Envelope forjado com tag válida de outra origem não pode devolver
  // chave vazia ou defeituosa que a cifra jamais aceitaria.
  return validarChaveProvedor(chave);
}
