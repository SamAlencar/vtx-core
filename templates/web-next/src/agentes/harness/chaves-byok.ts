import { createCipheriv, createDecipheriv, randomBytes } from "node:crypto";
import { lerCampo, permiteByok, recusarCamposExtras, referenciaOpaca } from "./medicao";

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
const CAMPOS_ENVELOPE = ["versao", "algoritmo", "iv", "tag", "ciphertext"] as const;

function validarContexto(contexto: ContextoChave): string {
  if (!contexto || typeof contexto !== "object" || Array.isArray(contexto)) {
    throw new TypeError("contexto da chave BYOK é obrigatório.");
  }
  // Campo extra não entra no AAD: recusar em vez de ignorar em silêncio,
  // para ninguém supor que ele vincula o envelope. O erro não ecoa o nome
  // do campo, que pode ser o próprio dado colado por engano.
  recusarCamposExtras(contexto, CAMPOS_CONTEXTO, "contexto da chave BYOK");
  const valores = CAMPOS_CONTEXTO.map((campo) =>
    referenciaOpaca(lerCampo(contexto, campo, "contexto da chave BYOK") as string, campo),
  );
  // A ordem é fixa, os valores vão aparados e a referência opaca exclui
  // NUL e demais controles: a junção com \u0000 é inequívoca entre
  // contextos distintos e idêntica à de envelopes já cifrados com
  // referências válidas (" usr " e "usr" geram o mesmo AAD).
  return valores.join("\u0000");
}

/**
 * Base64 canônica de tamanho exato, com ou sem o padding final; padding
 * excessivo ou deslocado, espaço e lixo são recusados. O teto de
 * comprimento é conferido antes de decodificar. Buffer.from sozinho
 * ignoraria caracteres inválidos.
 */
function lerBase64(valor: string, bytesEsperados: number, campo: string): Buffer {
  const comprimentoMaximo = Math.ceil(bytesEsperados / 3) * 4;
  if (
    typeof valor !== "string" ||
    valor.length === 0 ||
    valor.length > comprimentoMaximo ||
    /\s/.test(valor)
  ) {
    throw new Error("Envelope BYOK inválido: " + campo + " ausente ou malformado.");
  }
  const bytes = Buffer.from(valor, "base64");
  const canonico = bytes.toString("base64");
  if (
    bytes.length !== bytesEsperados ||
    (valor !== canonico && valor !== canonico.replace(/=+$/, ""))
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
  if (chaveProvedor.trim() !== chaveProvedor) {
    throw new TypeError("A chave do provedor não pode ter espaços nas pontas.");
  }
  // Controle interno (NUL, ESC, DEL, C1), invisível/bidi, espaço unicode,
  // caractere de substituição e surrogate solto são colagem defeituosa ou
  // decodificação mutilada; quebra de linha e tabulação seguem aceitas
  // para chave multilinha.
  if (
    /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u00A0\u00AD\u034F\u061C\u1680\u17B4\u17B5\u180B-\u180E\u2000-\u200F\u2028\u2029\u202A-\u202E\u202F\u205F\u2060-\u206F\u3000\uFE00-\uFE0F\uFEFF\uFFF0-\uFFFD]/.test(
      chaveProvedor,
    ) ||
    /[\u{E0100}-\u{E01EF}]/u.test(chaveProvedor) ||
    /[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/.test(
      chaveProvedor,
    )
  ) {
    throw new TypeError("A chave do provedor contém caracteres de controle não suportados.");
  }
  return chaveProvedor;
}

function lerChaveMestra(base64: string): Buffer {
  if (typeof base64 !== "string" || base64.length === 0) {
    throw new Error("BYOK_MASTER_KEY não configurada.");
  }
  // Canônica de 32 bytes, com ou sem o padding final; padding excessivo,
  // espaço ou comprimento fora do formato são recusados antes de decodificar.
  if (base64.length > 44 || /\s/.test(base64)) {
    throw new Error("BYOK_MASTER_KEY deve ser base64 canônica de 32 bytes.");
  }
  const chave = Buffer.from(base64, "base64");
  const canonico = chave.toString("base64");
  if (
    chave.length !== 32 ||
    (base64 !== canonico && base64 !== canonico.replace(/=+$/, ""))
  ) {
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
  // Campo extra (por exemplo, a chave em claro ao lado do envelope) é
  // recusado, não ignorado: o envelope contém só os cinco campos do
  // contrato, e o erro não ecoa nome nem valor do campo.
  try {
    recusarCamposExtras(envelope, CAMPOS_ENVELOPE, "envelope BYOK");
  } catch {
    throw new Error("Envelope BYOK inválido: campo não suportado.");
  }
  // Cada campo é lido uma única vez: getter que muda entre a validação e
  // a decifração não troca o material validado.
  const versao = lerCampo(envelope, "versao", "envelope BYOK");
  const algoritmo = lerCampo(envelope, "algoritmo", "envelope BYOK");
  const ivBruto = lerCampo(envelope, "iv", "envelope BYOK") as string;
  const tagBruta = lerCampo(envelope, "tag", "envelope BYOK") as string;
  const ciphertextBruto = lerCampo(envelope, "ciphertext", "envelope BYOK") as string;
  if (versao !== 1 || algoritmo !== "aes-256-gcm") {
    throw new Error("Versão ou algoritmo de chave BYOK não suportado.");
  }
  // IV de 96 bits e tag GCM de 128 bits, em base64 canônica; ciphertext
  // não vazio e dentro do teto da cifra (8192 caracteres, até 3 bytes
  // UTF-8 por unidade BMP: 24576 bytes, 32768 em base64), com o teto de
  // comprimento conferido antes de decodificar.
  const iv = lerBase64(ivBruto, 12, "iv");
  const tag = lerBase64(tagBruta, 16, "tag");
  if (
    typeof ciphertextBruto !== "string" ||
    ciphertextBruto.length === 0 ||
    ciphertextBruto.length > 32768 ||
    /\s/.test(ciphertextBruto)
  ) {
    throw new Error("Envelope BYOK inválido: ciphertext ausente ou malformado.");
  }
  const ciphertext = Buffer.from(ciphertextBruto, "base64");
  const canonico = ciphertext.toString("base64");
  if (
    ciphertext.length === 0 ||
    ciphertext.length > 24576 ||
    (ciphertextBruto !== canonico && ciphertextBruto !== canonico.replace(/=+$/, ""))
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
