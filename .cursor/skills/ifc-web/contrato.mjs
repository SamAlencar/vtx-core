// Contrato puro e fail-closed da skill ifc-web (VTX-144).
// Sem dependências: roda igual no Node (testes) e no navegador (bundle).
// Impõe no código as regras da SKILL.md: sem CDN em runtime, entrada
// inválida gera erro claro antes de tocar WASM/Worker e nada é presumido.

const GLOBAL_ID = /^[0-9A-Za-z_$]{22}$/;
const TIPO_IFC = /^[A-Za-z][A-Za-z0-9]*$/;
const COR_HEX = /^#[0-9a-fA-F]{6}$/;
// eslint-disable-next-line no-control-regex
const CONTROLE = /[\u0000-\u001f\u007f]/;

/** Bytes de um .ifc: só Uint8Array/ArrayBuffer não vazio. */
export function validarBytesIFC(bytes) {
  const visao =
    bytes instanceof ArrayBuffer ? new Uint8Array(bytes) : bytes;
  if (!(visao instanceof Uint8Array) || visao.byteLength === 0) {
    throw new Error("bytes do modelo IFC ausentes ou vazios");
  }
  return visao;
}

/**
 * Caminho servido pelo próprio app (WASM/Worker), nunca CDN: recusa URL
 * absoluta, protocol-relative, barra invertida, segmento ".." e espaços.
 * Devolve o caminho com barra final garantida.
 */
export function validarCaminhoLocal(caminho, rotulo = "caminho") {
  if (typeof caminho !== "string" || caminho.trim() !== caminho || !caminho) {
    throw new Error(`${rotulo} local inválido: ${JSON.stringify(caminho)}`);
  }
  if (
    /^[A-Za-z][A-Za-z0-9+.-]*:/.test(caminho) ||
    caminho.startsWith("//") ||
    caminho.includes("\\") ||
    CONTROLE.test(caminho) ||
    caminho.split("/").includes("..")
  ) {
    throw new Error(
      `${rotulo} deve ser caminho do próprio domínio, sem CDN: ${caminho}`,
    );
  }
  return caminho.endsWith("/") ? caminho : `${caminho}/`;
}

/** Tipo IFC textual (ex.: "IFCWALL"); devolve em maiúsculas. */
export function validarTipoIFC(tipo) {
  if (typeof tipo !== "string" || !TIPO_IFC.test(tipo.trim())) {
    throw new Error(`tipo IFC desconhecido: ${JSON.stringify(tipo)}`);
  }
  return tipo.trim().toUpperCase();
}

/** Identificador inteiro (modelID/expressID/localId), sem presumir sinal. */
export function validarIdInteiro(valor, rotulo, { permitirZero = false } = {}) {
  const minimo = permitirZero ? 0 : 1;
  if (!Number.isInteger(valor) || valor < minimo) {
    throw new Error(`${rotulo} inválido: ${JSON.stringify(valor)}`);
  }
  return valor;
}

/** GlobalIds do diff: lista não vazia, formato IFC, sem duplicados. */
export function validarGuids(guids) {
  if (!Array.isArray(guids) || guids.length === 0) {
    throw new Error("lista de GlobalIds ausente ou vazia");
  }
  for (const guid of guids) {
    if (typeof guid !== "string" || !GLOBAL_ID.test(guid)) {
      throw new Error(`GlobalId inválido: ${JSON.stringify(guid)}`);
    }
  }
  return [...new Set(guids)];
}

/** Cor de destaque no formato #rrggbb. */
export function validarCor(cor) {
  if (typeof cor !== "string" || !COR_HEX.test(cor)) {
    throw new Error(`cor de destaque inválida: ${JSON.stringify(cor)}`);
  }
  return cor;
}

/** Nome do modelo carregado: texto curto, sem caminho nem controle. */
export function validarNomeModelo(nome) {
  if (
    typeof nome !== "string" ||
    !nome.trim() ||
    nome.trim().length > 255 ||
    /[/\\]/.test(nome) ||
    CONTROLE.test(nome)
  ) {
    throw new Error(`nome do modelo inválido: ${JSON.stringify(nome)}`);
  }
  return nome.trim();
}

/** Nome obrigatório de Pset/propriedade: nunca vira chave "undefined". */
export function nomeObrigatorio(valor, rotulo) {
  if (typeof valor !== "string" || !valor.trim()) {
    throw new Error(`${rotulo} sem nome no modelo IFC`);
  }
  return valor.trim();
}
