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

function validarContexto(contexto: ContextoChave): string {
  for (const [campo, valor] of Object.entries(contexto)) {
    if (typeof valor !== "string" || valor.trim().length === 0) {
      throw new TypeError(campo + " é obrigatório.");
    }
  }
  // A ordem é fixa e os identificadores são referências opacas, não PII.
  return [contexto.usuarioRef, contexto.projetoRef, contexto.provedor].join("\u0000");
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
  if (typeof chaveProvedor !== "string" || chaveProvedor.trim().length === 0 || chaveProvedor.length > 8192) {
    throw new TypeError("A chave do provedor deve conter entre 1 e 8192 caracteres.");
  }
  const chaveMestra = lerChaveMestra(chaveMestraBase64);
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", chaveMestra, iv);
  cipher.setAAD(Buffer.from(validarContexto(contexto), "utf8"));
  const ciphertext = Buffer.concat([
    cipher.update(chaveProvedor, "utf8"),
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
  if (envelope.versao !== 1 || envelope.algoritmo !== "aes-256-gcm") {
    throw new Error("Versão ou algoritmo de chave BYOK não suportado.");
  }
  const decipher = createDecipheriv(
    "aes-256-gcm",
    lerChaveMestra(chaveMestraBase64),
    Buffer.from(envelope.iv, "base64"),
  );
  decipher.setAAD(Buffer.from(validarContexto(contexto), "utf8"));
  decipher.setAuthTag(Buffer.from(envelope.tag, "base64"));
  return Buffer.concat([
    decipher.update(Buffer.from(envelope.ciphertext, "base64")),
    decipher.final(),
  ]).toString("utf8");
}
