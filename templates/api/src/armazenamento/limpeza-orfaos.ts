/**
 * Limpeza física de objetos órfãos do armazenamento VTX-154.
 *
 * Um objeto vira órfão quando o upload assinado acontece mas a confirmação
 * confiável não registra metadados (abandono ou tamanho divergente do
 * reservado). Este módulo fecha a parte executável sem ambiente real:
 * planeja candidatos a partir de snapshots injetados e executa a remoção
 * somente por dependência injetada do backend (service_role), com
 * confirmação explícita. Não cria cliente, não lê ambiente, não agenda
 * execuções e não registra conteúdo, URL assinada ou credencial.
 *
 * Regras fail-closed do planejamento:
 * - objeto com metadado lógico nunca é candidato;
 * - reserva `pending` ainda válida (URL de 2h + margem de confirmação de
 *   15 min) ou `committed` retém o objeto;
 * - chave fora do padrão `<uuid-projeto>/<uuid-objeto>` nunca é removida
 *   (pode ser objeto estranho ao fluxo VTX-154);
 * - retenção mínima de 2h15 desde a última atualização do objeto, com
 *   padrão de 24h; retenção menor é recusada, nunca ajustada em silêncio;
 * - snapshot malformado (duplicidade, número inválido, estado desconhecido)
 *   aborta o plano inteiro em vez de planejar sobre dado duvidoso;
 * - cada propriedade é lida uma única vez e copiada para objeto simples:
 *   getter/proxy que troca o valor entre validação e uso não muda o plano
 *   nem a remoção; arrays são lidos por índice com o `length` lido uma
 *   única vez, nunca pelo iterador, para iterador divergente não esconder
 *   metadado/reserva nem entregar lote acima do máximo; a comparação de
 *   chaves ignora a caixa (UUID canônico é
 *   minúsculo), então metadado/reserva em outra caixa retém o objeto e
 *   duplicidade só por caixa aborta o snapshot;
 * - objeto acima do limite do bucket (50.000.000 bytes da migração) é
 *   estranho ao fluxo: aborta o snapshot e invalida o plano;
 * - lote limitado (padrão 250, máximo 1.000, como a expiração de reservas);
 *   o excedente fica retido para o próximo lote, nunca removido junto.
 */

export const RETENCAO_MINIMA_ORFAO_MS = (7_200 + 900) * 1_000;
export const RETENCAO_PADRAO_ORFAO_MS = 24 * 60 * 60 * 1_000;
export const LIMITE_PADRAO_LIMPEZA_ORFAOS = 250;
export const LIMITE_MAXIMO_LIMPEZA_ORFAOS = 1_000;
/** Limite por arquivo do bucket `vtx-project-files` na migração VTX-154. */
export const TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000;

export type ObjetoFisicoInventario = {
  chave: string;
  atualizadoEmMs: number;
  tamanhoBytes: number;
};

export type ReservaInventario = {
  chave: string;
  status: "pending" | "committed" | "released";
  expiraEmMs: number;
};

export type MotivoRetencaoOrfao =
  | "metadado_logico_presente"
  | "reserva_pendente_valida"
  | "reserva_confirmada"
  | "chave_fora_do_padrao"
  | "retencao_nao_vencida"
  | "limite_do_lote";

export type CandidatoLimpezaOrfao = {
  chave: string;
  tamanhoBytes: number;
  idadeMs: number;
};

export type ObjetoRetidoLimpeza = {
  chave: string;
  motivo: MotivoRetencaoOrfao;
};

export type PlanoLimpezaOrfaos = {
  candidatos: CandidatoLimpezaOrfao[];
  retidos: ObjetoRetidoLimpeza[];
  bytesCandidatos: number;
  truncado: boolean;
};

export type OpcoesPlanoLimpezaOrfaos = {
  agoraMs: number;
  retencaoMs?: number;
  limite?: number;
};

export type DependenciasLimpezaOrfaos = {
  /** Deve ser fornecido exclusivamente pelo backend com service_role. */
  removerObjetos(
    chaves: string[],
  ): Promise<{ data: unknown; error: unknown | null }>;
};

export type ResultadoLimpezaOrfaos = {
  solicitados: number;
  removidos: number;
  jaAusentes: number;
  bytesSolicitados: number;
};

function uuid(valor: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(
    valor,
  );
}

function chaveNoPadrao(valor: unknown): valor is string {
  if (typeof valor !== "string") return false;
  const partes = valor.split("/");
  return partes.length === 2 && uuid(partes[0] ?? "") && uuid(partes[1] ?? "");
}

function inteiroNaoNegativo(valor: unknown): valor is number {
  return typeof valor === "number" && Number.isSafeInteger(valor) && valor >= 0;
}

function snapshotInvalido(): Error {
  return new Error("snapshot de inventário inválido para limpeza de órfãos");
}

/**
 * Lê os itens de um array por índice, com o `length` lido uma única vez.
 * Iterador customizado divergente do `length` não esconde item (metadado
 * ou reserva que reteria o objeto) nem entrega itens além do declarado
 * (lote acima do máximo). `null` quando não é array ou o `length` lido
 * não é inteiro seguro não negativo; exceção de getter propaga para o
 * chamador normalizar.
 */
function lerItensArray(valor: unknown, maximo?: number): unknown[] | null {
  if (!Array.isArray(valor)) return null;
  const comprimento: unknown = valor.length;
  if (!inteiroNaoNegativo(comprimento)) return null;
  if (maximo !== undefined && comprimento > maximo) return null;
  const itens: unknown[] = [];
  for (let indice = 0; indice < comprimento; indice += 1) {
    itens.push(valor[indice]);
  }
  return itens;
}

function validarFisicos(
  fisicos: ObjetoFisicoInventario[],
): ObjetoFisicoInventario[] {
  const vistos = new Set<string>();
  const copia: ObjetoFisicoInventario[] = [];
  try {
    const itens = lerItensArray(fisicos);
    if (itens === null) throw snapshotInvalido();
    for (const item of itens) {
      if (item === null || typeof item !== "object" || Array.isArray(item)) {
        throw snapshotInvalido();
      }
      // Leitura única: o valor validado é o valor usado, mesmo com getter.
      const registro = item as Record<string, unknown>;
      const chave = registro.chave;
      const atualizadoEmMs = registro.atualizadoEmMs;
      const tamanhoBytes = registro.tamanhoBytes;
      if (typeof chave !== "string" || chave.length === 0) {
        throw snapshotInvalido();
      }
      const canonica = chave.toLowerCase();
      if (vistos.has(canonica)) throw snapshotInvalido();
      vistos.add(canonica);
      if (!inteiroNaoNegativo(atualizadoEmMs)) throw snapshotInvalido();
      if (
        !inteiroNaoNegativo(tamanhoBytes) ||
        tamanhoBytes > TAMANHO_MAXIMO_OBJETO_BYTES
      ) {
        throw snapshotInvalido();
      }
      copia.push({ chave, atualizadoEmMs, tamanhoBytes });
    }
  } catch {
    throw snapshotInvalido();
  }
  return copia;
}

function validarChavesLogicas(chavesLogicas: string[]): Set<string> {
  const conjunto = new Set<string>();
  try {
    const itens = lerItensArray(chavesLogicas);
    if (itens === null) throw snapshotInvalido();
    for (const chave of itens) {
      if (typeof chave !== "string" || chave.length === 0) {
        throw snapshotInvalido();
      }
      const canonica = chave.toLowerCase();
      if (conjunto.has(canonica)) throw snapshotInvalido();
      conjunto.add(canonica);
    }
  } catch {
    throw snapshotInvalido();
  }
  return conjunto;
}

function validarReservas(
  reservas: ReservaInventario[],
): Map<string, ReservaInventario[]> {
  const porChave = new Map<string, ReservaInventario[]>();
  try {
    const itens = lerItensArray(reservas);
    if (itens === null) throw snapshotInvalido();
    for (const reserva of itens) {
      if (
        reserva === null ||
        typeof reserva !== "object" ||
        Array.isArray(reserva)
      ) {
        throw snapshotInvalido();
      }
      const registro = reserva as Record<string, unknown>;
      const chave = registro.chave;
      const status = registro.status;
      const expiraEmMs = registro.expiraEmMs;
      if (typeof chave !== "string" || chave.length === 0) {
        throw snapshotInvalido();
      }
      if (
        status !== "pending" &&
        status !== "committed" &&
        status !== "released"
      ) {
        throw snapshotInvalido();
      }
      if (!inteiroNaoNegativo(expiraEmMs)) throw snapshotInvalido();
      const canonica = chave.toLowerCase();
      const lista = porChave.get(canonica) ?? [];
      lista.push({ chave, status, expiraEmMs });
      porChave.set(canonica, lista);
    }
  } catch {
    throw snapshotInvalido();
  }
  return porChave;
}

/**
 * Planeja a limpeza sem tocar o provedor (dry-run por construção).
 * O chamador obtém os snapshots por adaptador autorizado e consistente;
 * um candidato é sinal para remoção confirmada, nunca remoção automática.
 */
export function planejarLimpezaOrfaos(
  fisicos: ObjetoFisicoInventario[],
  chavesLogicas: string[],
  reservas: ReservaInventario[],
  opcoes: OpcoesPlanoLimpezaOrfaos,
): PlanoLimpezaOrfaos {
  if (opcoes === null || typeof opcoes !== "object" || Array.isArray(opcoes)) {
    throw new Error("opções de limpeza de órfãos inválidas");
  }
  let agoraMs: number;
  let retencaoBruta: number | undefined;
  let limiteBruto: number | undefined;
  try {
    agoraMs = opcoes.agoraMs;
    retencaoBruta = opcoes.retencaoMs;
    limiteBruto = opcoes.limite;
  } catch {
    throw new Error("opções de limpeza de órfãos inválidas");
  }
  if (!inteiroNaoNegativo(agoraMs) || agoraMs === 0) {
    throw new Error("instante de referência da limpeza deve ser positivo");
  }
  const retencaoMs = retencaoBruta ?? RETENCAO_PADRAO_ORFAO_MS;
  if (
    !inteiroNaoNegativo(retencaoMs) ||
    retencaoMs < RETENCAO_MINIMA_ORFAO_MS
  ) {
    throw new Error(
      "retenção de órfão deve ser de pelo menos 2h15 " +
        "(URL de 2h + margem de confirmação)",
    );
  }
  const limite = limiteBruto ?? LIMITE_PADRAO_LIMPEZA_ORFAOS;
  if (
    !Number.isSafeInteger(limite) ||
    limite < 1 ||
    limite > LIMITE_MAXIMO_LIMPEZA_ORFAOS
  ) {
    throw new Error("limite de limpeza deve ser um inteiro entre 1 e 1000");
  }

  const inventario = validarFisicos(fisicos);
  const logicas = validarChavesLogicas(chavesLogicas);
  const reservasPorChave = validarReservas(reservas);

  const candidatos: CandidatoLimpezaOrfao[] = [];
  const retidos: ObjetoRetidoLimpeza[] = [];

  const ordenados = [...inventario].sort((a, b) =>
    a.chave < b.chave ? -1 : a.chave > b.chave ? 1 : 0,
  );
  for (const objeto of ordenados) {
    const reter = (motivo: MotivoRetencaoOrfao): void => {
      retidos.push({ chave: objeto.chave, motivo });
    };
    if (!chaveNoPadrao(objeto.chave)) {
      reter("chave_fora_do_padrao");
      continue;
    }
    if (logicas.has(objeto.chave.toLowerCase())) {
      reter("metadado_logico_presente");
      continue;
    }
    const reservasDaChave =
      reservasPorChave.get(objeto.chave.toLowerCase()) ?? [];
    if (reservasDaChave.some((reserva) => reserva.status === "committed")) {
      reter("reserva_confirmada");
      continue;
    }
    if (
      reservasDaChave.some(
        (reserva) =>
          reserva.status === "pending" && reserva.expiraEmMs > agoraMs,
      )
    ) {
      reter("reserva_pendente_valida");
      continue;
    }
    const idadeMs = agoraMs - objeto.atualizadoEmMs;
    if (idadeMs < retencaoMs) {
      reter("retencao_nao_vencida");
      continue;
    }
    if (candidatos.length >= limite) {
      reter("limite_do_lote");
      continue;
    }
    candidatos.push({
      chave: objeto.chave,
      tamanhoBytes: objeto.tamanhoBytes,
      idadeMs,
    });
  }

  return {
    candidatos,
    retidos,
    bytesCandidatos: candidatos.reduce(
      (total, candidato) => total + candidato.tamanhoBytes,
      0,
    ),
    truncado: retidos.some((retido) => retido.motivo === "limite_do_lote"),
  };
}

function validarPlano(plano: PlanoLimpezaOrfaos): CandidatoLimpezaOrfao[] {
  if (plano === null || typeof plano !== "object" || Array.isArray(plano)) {
    throw new Error("plano de limpeza de órfãos inválido");
  }
  let candidatos: CandidatoLimpezaOrfao[];
  try {
    candidatos = plano.candidatos;
  } catch {
    throw new Error("plano de limpeza de órfãos inválido");
  }
  const vistos = new Set<string>();
  const copia: CandidatoLimpezaOrfao[] = [];
  try {
    const itens = lerItensArray(candidatos, LIMITE_MAXIMO_LIMPEZA_ORFAOS);
    if (itens === null) {
      throw new Error("plano de limpeza de órfãos inválido");
    }
    for (const candidato of itens) {
      if (
        candidato === null ||
        typeof candidato !== "object" ||
        Array.isArray(candidato)
      ) {
        throw new Error("plano de limpeza de órfãos inválido");
      }
      // Leitura única e cópia: getter que troca a chave depois da
      // validação não muda o que será removido.
      const registro = candidato as Record<string, unknown>;
      const chave = registro.chave;
      const tamanhoBytes = registro.tamanhoBytes;
      const idadeMs = registro.idadeMs;
      if (
        !chaveNoPadrao(chave) ||
        vistos.has(chave.toLowerCase()) ||
        !inteiroNaoNegativo(tamanhoBytes) ||
        tamanhoBytes > TAMANHO_MAXIMO_OBJETO_BYTES ||
        !inteiroNaoNegativo(idadeMs) ||
        idadeMs < RETENCAO_MINIMA_ORFAO_MS
      ) {
        throw new Error("plano de limpeza de órfãos inválido");
      }
      vistos.add(chave.toLowerCase());
      copia.push({ chave, tamanhoBytes, idadeMs });
    }
  } catch {
    throw new Error("plano de limpeza de órfãos inválido");
  }
  return copia;
}

/**
 * Executa um plano já revisado. Sem `confirmar: true` explícito nada é
 * removido (dry-run é o comportamento padrão de quem só planeja).
 * Objeto já ausente no provedor conta como sucesso idempotente; resposta
 * com chave fora do plano, duplicada ou malformada é recusada inteira.
 */
export async function executarLimpezaOrfaos(
  deps: DependenciasLimpezaOrfaos,
  plano: PlanoLimpezaOrfaos,
  opcoes: { confirmar: boolean },
): Promise<ResultadoLimpezaOrfaos> {
  const candidatos = validarPlano(plano);
  let confirmado: boolean;
  try {
    confirmado =
      opcoes !== null &&
      typeof opcoes === "object" &&
      opcoes.confirmar === true;
  } catch {
    confirmado = false;
  }
  if (!confirmado) {
    throw new Error(
      "limpeza de órfãos exige confirmação explícita; " +
        "sem ela, apenas planeje (dry-run)",
    );
  }
  const bytesSolicitados = candidatos.reduce(
    (total, candidato) => total + candidato.tamanhoBytes,
    0,
  );
  if (candidatos.length === 0) {
    return { solicitados: 0, removidos: 0, jaAusentes: 0, bytesSolicitados: 0 };
  }

  let remover: DependenciasLimpezaOrfaos["removerObjetos"];
  try {
    if (deps === null || typeof deps !== "object" || Array.isArray(deps)) {
      throw new Error("dependência inválida");
    }
    remover = deps.removerObjetos;
    if (typeof remover !== "function") {
      throw new Error("dependência inválida");
    }
  } catch {
    throw new Error("dependência de limpeza de órfãos inválida");
  }

  const chaves = candidatos.map((candidato) => candidato.chave);
  // Conjunto solicitado fixado antes da chamada: mutação do array pela
  // dependência não amplia o que a resposta pode declarar removido.
  const solicitadas = new Set(chaves);
  let resposta: { data: unknown; error: unknown | null };
  try {
    resposta = await remover.call(deps, [...chaves]);
  } catch {
    throw new Error("remoção de objetos órfãos indisponível");
  }
  if (
    resposta === null ||
    typeof resposta !== "object" ||
    Array.isArray(resposta)
  ) {
    throw new Error("resposta inválida da remoção de objetos órfãos");
  }
  let erro: unknown;
  let dados: unknown;
  try {
    erro = resposta.error;
    dados = resposta.data;
  } catch {
    throw new Error("resposta inválida da remoção de objetos órfãos");
  }
  if (erro !== null && erro !== undefined) {
    throw new Error("remoção de objetos órfãos indisponível");
  }
  let itensDados: unknown[] | null;
  try {
    itensDados = lerItensArray(dados, chaves.length);
  } catch {
    throw new Error("resposta inválida da remoção de objetos órfãos");
  }
  if (itensDados === null) {
    throw new Error("resposta inválida da remoção de objetos órfãos");
  }
  const removidas = new Set<string>();
  for (const item of itensDados) {
    if (
      typeof item !== "string" ||
      !solicitadas.has(item) ||
      removidas.has(item)
    ) {
      throw new Error("resposta inválida da remoção de objetos órfãos");
    }
    removidas.add(item);
  }
  return {
    solicitados: chaves.length,
    removidos: removidas.size,
    jaAusentes: chaves.length - removidas.size,
    bytesSolicitados,
  };
}
