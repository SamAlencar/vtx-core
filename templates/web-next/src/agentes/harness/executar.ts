import {
  APICallError,
  generateText,
  InvalidToolInputError,
  NoSuchToolError,
  tool,
  type LanguageModel,
} from "ai";
import { z } from "zod";
import type {
  AcaoPendente,
  ContextoRetomada,
  RepositorioAcoes,
} from "@/src/agentes/memoria/acoes";
import { ErroAgente } from "./erros";

export type ModeloAgente = LanguageModel;

/**
 * Autorização explícita do fallback (VTX-148): o modelo alternativo só pode
 * receber o pedido se estiver autorizado para a mesma classificação de dados,
 * região, retenção e orçamento do principal. Sem isso, o harness recusa o
 * fallback antes de qualquer chamada — nunca troca silenciosamente para
 * contornar credencial inválida ou autorização ausente.
 */
export type AutorizacaoFallback = {
  classeDados: string;
  regiao: string;
  retencao: string;
  orcamento: string;
};

export type FallbackAgente = {
  modelo: ModeloAgente;
  autorizacao: AutorizacaoFallback;
};

function validarLimites(maxTokensSaida: number | undefined): void {
  if (
    maxTokensSaida !== undefined &&
    (!Number.isInteger(maxTokensSaida) || maxTokensSaida <= 0)
  ) {
    throw new ErroAgente(
      "PARAMETRO_INVALIDO",
      "maxTokensSaida deve ser um inteiro positivo.",
      "maxTokensSaida",
    );
  }
}

function validarFallback(fallback: FallbackAgente | undefined): void {
  if (!fallback) return;
  const campos: Array<keyof AutorizacaoFallback> = [
    "classeDados",
    "regiao",
    "retencao",
    "orcamento",
  ];
  for (const campo of campos) {
    const valor = fallback.autorizacao?.[campo];
    if (typeof valor !== "string" || valor.trim().length === 0) {
      throw new ErroAgente(
        "REGRA_VIOLADA",
        `Fallback sem autorização explícita completa: campo ${campo} ausente.`,
        campo,
      );
    }
  }
}

/** Contexto repassado à tool: o signal dispara no TIMEOUT e ao fim da execução. */
export type ContextoTool = { signal: AbortSignal };

export type ToolDefinicao<Entrada = unknown, Saida = unknown> = {
  nome: string;
  descricao: string;
  entrada: z.ZodType<Entrada>;
  saida: z.ZodType<Saida>;
  /**
   * Gasto, dado pessoal, publicação ou efeito irreversível. O harness não executa:
   * grava a ação pendente e devolve PENDENTE_APROVACAO (VTX-213).
   */
  critica?: boolean;
  executar: (input: Entrada, ctx: ContextoTool) => Promise<Saida> | Saida;
};

/** Versão apagada para listas heterogêneas (parâmetro de executar é contravariante). */
export type ToolRegistro = {
  nome: string;
  descricao: string;
  entrada: z.ZodType;
  saida: z.ZodType;
  critica?: boolean;
  executar: (input: never, ctx: ContextoTool) => Promise<unknown> | unknown;
};

/** Onde gravar a ação pendente de tool crítica e de quem ela é. */
export type AprovacaoAgente = {
  repositorio: RepositorioAcoes;
  usuarioId: string;
};

export type PedidoAgente<Saida = unknown> = {
  objetivo: string;
  /** Prompt de sistema, enviado em `instructions` do generateText — nunca concatenado ao objetivo. */
  sistema?: string;
  tools: ToolRegistro[];
  modelo: ModeloAgente;
  maxIteracoes?: number;
  /** Teto de tokens de saída por chamada (orçamento da rota, VTX-148). */
  maxTokensSaida?: number;
  /** Prazo da execução inteira, inclusive das tools — não só da chamada ao modelo. */
  timeoutMs?: number;
  /**
   * Modelo alternativo autorizado se o principal falhar, inclusive em erro
   * não transitório (por exemplo 401). Exige `autorizacao` completa para a
   * mesma classe de dados, região, retenção e orçamento (VTX-148). Erro
   * transitório (429, 5xx, isRetryable) ainda tenta retry com backoff no
   * modelo corrente antes de trocar.
   */
  fallback?: FallbackAgente;
  saida?: z.ZodType<Saida>;
  /** Obrigatório se alguma tool for crítica; sem ele a chamada crítica falha com REGRA_VIOLADA. */
  aprovacao?: AprovacaoAgente;
  /** Só para testes: substitui o atraso do backoff. */
  esperar?: (ms: number) => Promise<void>;
};

export type ResultadoAgente<Saida = unknown> = {
  status: "CONCLUIDO" | "PENDENTE_APROVACAO";
  /** Presente quando status é PENDENTE_APROVACAO. */
  acao_id?: string;
  texto: string;
  trace_id: string;
  passos: number;
  toolsChamadas: string[];
  dados?: Saida;
};

/** Modelo, tools e prazos para retomar o loop depois da aprovação. */
export type PedidoRetomada<Saida = unknown> = {
  tools: ToolRegistro[];
  modelo: ModeloAgente;
  sistema?: string;
  saida?: z.ZodType<Saida>;
  fallback?: FallbackAgente;
  maxIteracoes?: number;
  maxTokensSaida?: number;
  timeoutMs?: number;
  esperar?: (ms: number) => Promise<void>;
  aprovacao?: AprovacaoAgente;
};

const MAX_STEPS_PADRAO = 8;
const TIMEOUT_PADRAO_MS = 30_000;
const TENTATIVAS_TRANSITORIAS = 3;

export function lerMaxIteracoes(): number {
  const bruto = Number(process.env.AGENT_MAX_STEPS);
  return Number.isFinite(bruto) && bruto > 0 ? bruto : MAX_STEPS_PADRAO;
}

export function lerTimeoutMs(): number {
  const bruto = Number(process.env.AGENT_TIMEOUT_MS);
  return Number.isFinite(bruto) && bruto > 0 ? bruto : TIMEOUT_PADRAO_MS;
}

function campoDe(erro: unknown): string {
  const fila: unknown[] = [erro];
  const vistos = new Set<unknown>();
  while (fila.length > 0) {
    const atual = fila.shift();
    if (!atual || typeof atual !== "object" || vistos.has(atual)) {
      continue;
    }
    vistos.add(atual);
    const rec = atual as Record<string, unknown>;
    if (Array.isArray(rec.path) && rec.path.length > 0) {
      return String(rec.path[0]);
    }
    if (Array.isArray(rec.issues)) {
      fila.push(...rec.issues);
    }
    if ("cause" in rec) {
      fila.push(rec.cause);
    }
  }
  const msg = erro instanceof Error ? erro.message : "";
  const m = msg.match(/"path":\s*\[\s*"([^"]+)"/);
  if (m) {
    return m[1];
  }
  return "entrada";
}

/** 401/403: credencial inválida; não adianta chamar o mesmo provedor de novo. */
function ehErroDeAutenticacao(erro: unknown): boolean {
  return APICallError.isInstance(erro) && (erro.statusCode === 401 || erro.statusCode === 403);
}

function ehTransitorio(erro: unknown): boolean {
  if (APICallError.isInstance(erro)) {
    if (erro.isRetryable) {
      return true;
    }
    const status = erro.statusCode ?? 0;
    return status === 429 || status >= 500;
  }
  return false;
}

/** Teto do atraso entre tentativas, mesmo se o provedor pedir mais. */
const ATRASO_RETRY_MAX_MS = 60_000;

/**
 * Atraso do retry transitório (VTX-148): backoff exponencial curto
 * (`10 * 2 ** n` ms) com jitter de metade do valor, respeitando o
 * `Retry-After` do provedor (segundos ou data HTTP) quando ele for maior,
 * limitado a `ATRASO_RETRY_MAX_MS` e ao prazo da execução pelo signal.
 */
export function calcularAtrasoRetryMs(
  tentativa: number,
  erro: unknown,
  aleatorio: () => number = Math.random,
  agora: number = Date.now(),
): number {
  const base = 10 * 2 ** tentativa;
  const comJitter = Math.round(base / 2 + aleatorio() * (base / 2));
  let retryAfterMs = 0;
  if (APICallError.isInstance(erro)) {
    const cabecalhos = erro.responseHeaders ?? {};
    const bruto = Object.entries(cabecalhos).find(
      ([nome]) => nome.toLowerCase() === "retry-after",
    )?.[1];
    if (bruto) {
      const segundos = Number(bruto);
      if (Number.isFinite(segundos) && segundos >= 0) {
        retryAfterMs = segundos * 1000;
      } else {
        const data = Date.parse(bruto);
        if (Number.isFinite(data)) retryAfterMs = Math.max(0, data - agora);
      }
    }
  }
  return Math.min(Math.max(comJitter, retryAfterMs), ATRASO_RETRY_MAX_MS);
}

/**
 * Espera entre tentativas limitada pelo prazo total: se o signal disparar
 * (timeout da execução), a espera encerra na hora com TIMEOUT em vez de
 * segurar a execução pelo `Retry-After` inteiro.
 */
async function dormir(
  ms: number,
  esperar: ((ms: number) => Promise<void>) | undefined,
  signal: AbortSignal,
) {
  if (signal.aborted) {
    throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
  }
  if (!esperar) {
    await new Promise<void>((resolve, reject) => {
      const temporizador = setTimeout(() => {
        signal.removeEventListener("abort", aoAbortar);
        resolve();
      }, ms);
      const aoAbortar = () => {
        clearTimeout(temporizador);
        reject(new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs."));
      };
      signal.addEventListener("abort", aoAbortar, { once: true });
    });
    return;
  }
  let aoAbortar: () => void = () => undefined;
  const abortada = new Promise<never>((_, reject) => {
    aoAbortar = () =>
      reject(new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs."));
    signal.addEventListener("abort", aoAbortar, { once: true });
  });
  try {
    await Promise.race([esperar(ms), abortada]);
  } finally {
    signal.removeEventListener("abort", aoAbortar);
  }
}

/** Encerra com TIMEOUT se o signal disparar enquanto a promessa ainda corre. */
async function comTimeout<T>(promessa: Promise<T>, signal: AbortSignal): Promise<T> {
  if (signal.aborted) {
    throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
  }
  return await new Promise<T>((resolve, reject) => {
    const aoAbortar = () => {
      signal.removeEventListener("abort", aoAbortar);
      reject(new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs."));
    };
    signal.addEventListener("abort", aoAbortar, { once: true });
    promessa.then(
      (valor) => {
        signal.removeEventListener("abort", aoAbortar);
        resolve(valor);
      },
      (erro) => {
        signal.removeEventListener("abort", aoAbortar);
        reject(erro);
      },
    );
  });
}

function ferramentasSdk(tools: ToolRegistro[]) {
  return Object.fromEntries(
    tools.map((t) => [
      t.nome,
      tool({
        description: t.descricao,
        inputSchema: t.entrada,
      }),
    ]),
  );
}

type Mensagem = Parameters<typeof generateText>[0] extends { messages?: infer M }
  ? M extends (infer I)[]
    ? I
    : never
  : never;

async function gerarPasso(args: {
  modelo: ModeloAgente;
  mensagens: Mensagem[];
  tools: ToolRegistro[];
  signal: AbortSignal;
  esperar?: (ms: number) => Promise<void>;
  fallback?: FallbackAgente;
  maxTokensSaida?: number;
  sistema?: string;
  /** Circuit breaker da execução: true depois de 401/403 do principal. */
  disjuntor: { principalInvalido: boolean };
}) {
  const tentar = async (modelo: ModeloAgente) =>
    generateText({
      model: modelo,
      messages: args.mensagens,
      ...(args.sistema ? { instructions: args.sistema } : {}),
      tools: ferramentasSdk(args.tools),
      ...(args.maxTokensSaida ? { maxOutputTokens: args.maxTokensSaida } : {}),
      abortSignal: args.signal,
      maxRetries: 0,
    });

  const chamarComRetry = async (modelo: ModeloAgente) => {
    let ultimo: unknown;
    for (let n = 0; n < TENTATIVAS_TRANSITORIAS; n += 1) {
      try {
        return await tentar(modelo);
      } catch (erro) {
        if (args.signal.aborted || erro instanceof ErroAgente && erro.codigo === "TIMEOUT") {
          throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
        }
        ultimo = erro;
        if (!ehTransitorio(erro) || n === TENTATIVAS_TRANSITORIAS - 1) {
          break;
        }
        await dormir(calcularAtrasoRetryMs(n, erro), args.esperar, args.signal);
      }
    }
    throw ultimo;
  };

  const principalLiberado = !(args.disjuntor.principalInvalido && args.fallback);
  try {
    if (!principalLiberado) {
      throw new Error("Modelo principal desligado nesta execução (erro de autenticação).");
    }
    return await chamarComRetry(args.modelo);
  } catch (erro) {
    if (ehErroDeAutenticacao(erro)) {
      args.disjuntor.principalInvalido = true;
    }
    if (erro instanceof ErroAgente) {
      throw erro;
    }
    if (args.signal.aborted) {
      throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
    }
    if (args.fallback) {
      try {
        return await chamarComRetry(args.fallback.modelo);
      } catch (erroFallback) {
        if (erroFallback instanceof ErroAgente) {
          throw erroFallback;
        }
        if (args.signal.aborted) {
          throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
        }
        throw new ErroAgente(
          "ERRO_INTERNO",
          erroFallback instanceof Error ? erroFallback.message : "Falha ao chamar o modelo.",
        );
      }
    }
    throw new ErroAgente(
      "ERRO_INTERNO",
      erro instanceof Error ? erro.message : "Falha ao chamar o modelo.",
    );
  }
}

function validarSaida<Saida>(texto: string, saida?: z.ZodType<Saida>): Saida | undefined {
  if (!saida) {
    return undefined;
  }
  let bruto: unknown = { texto };
  try {
    bruto = JSON.parse(texto) as unknown;
  } catch {
    bruto = { texto };
  }
  const lido = saida.safeParse(bruto);
  if (!lido.success) {
    throw new ErroAgente("ERRO_INTERNO", z.prettifyError(lido.error));
  }
  return lido.data;
}

export async function executarAgente<Saida = unknown>(
  pedido: PedidoAgente<Saida>,
): Promise<ResultadoAgente<Saida>> {
  validarFallback(pedido.fallback);
  validarLimites(pedido.maxTokensSaida);
  const timeoutMs = pedido.timeoutMs ?? lerTimeoutMs();
  const trace_id = crypto.randomUUID();
  const inicio = Date.now();
  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), timeoutMs);
  const disjuntor = { principalInvalido: false };
  const mensagens: Mensagem[] = [
    { role: "user", content: pedido.objetivo } as Mensagem,
  ];

  try {
    return await rodarLoop({
      pedido,
      mensagens,
      passoInicial: 1,
      toolsChamadas: [],
      trace_id,
      inicio,
      controlador,
      disjuntor,
    });
  } catch (erro) {
    if (erro instanceof ErroAgente) {
      throw erro.comTrace(trace_id);
    }
    if (controlador.signal.aborted) {
      throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.", undefined, trace_id);
    }
    throw new ErroAgente(
      "ERRO_INTERNO",
      erro instanceof Error ? erro.message : "Falha interna no harness.",
      undefined,
      trace_id,
    );
  } finally {
    clearTimeout(temporizador);
    // Encerra tool que ainda esteja rodando (erro, timeout ou pendência).
    controlador.abort();
  }
}

/**
 * Continua o loop a partir do contexto gravado na ação, incluindo o resultado
 * da tool crítica aprovada e os resultados não críticos do mesmo passo.
 */
export async function retomarAgente<Saida = unknown>(
  acao: AcaoPendente,
  resultadoTool: unknown,
  pedido: PedidoRetomada<Saida>,
): Promise<ResultadoAgente<Saida>> {
  const ctx = acao.contexto_retomada;
  if (!ctx) {
    throw new ErroAgente(
      "ERRO_INTERNO",
      "A ação não tem contexto de retomada.",
      undefined,
      acao.trace_id,
    );
  }
  validarFallback(pedido.fallback);
  validarLimites(pedido.maxTokensSaida);
  const timeoutMs = pedido.timeoutMs ?? lerTimeoutMs();
  const inicio = Date.now();
  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), timeoutMs);
  const disjuntor = { principalInvalido: false };
  const mensagens: Mensagem[] = [
    ...(ctx.mensagens as Mensagem[]),
    ...(ctx.mensagensAssistente as Mensagem[]),
    {
      role: "tool",
      content: [
        ...ctx.resultadosParciais,
        {
          type: "tool-result",
          toolCallId: ctx.toolCallId,
          toolName: acao.tool,
          output: resultadoTool,
        },
      ],
    } as Mensagem,
  ];
  const pedidoLoop: PedidoAgente<Saida> = {
    objetivo: "",
    sistema: pedido.sistema ?? ctx.sistema,
    tools: pedido.tools,
    modelo: pedido.modelo,
    maxIteracoes: pedido.maxIteracoes ?? ctx.maxIteracoes,
    maxTokensSaida: pedido.maxTokensSaida,
    timeoutMs,
    fallback: pedido.fallback,
    saida: pedido.saida,
    aprovacao: pedido.aprovacao,
    esperar: pedido.esperar,
  };
  try {
    return await rodarLoop({
      pedido: pedidoLoop,
      mensagens,
      passoInicial: ctx.passo + 1,
      toolsChamadas: [...ctx.toolsChamadas],
      trace_id: acao.trace_id,
      inicio,
      controlador,
      disjuntor,
    });
  } catch (erro) {
    if (erro instanceof ErroAgente) {
      throw erro.comTrace(acao.trace_id);
    }
    if (controlador.signal.aborted) {
      throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.", undefined, acao.trace_id);
    }
    throw new ErroAgente(
      "ERRO_INTERNO",
      erro instanceof Error ? erro.message : "Falha interna no harness.",
      undefined,
      acao.trace_id,
    );
  } finally {
    clearTimeout(temporizador);
    controlador.abort();
  }
}

async function rodarLoop<Saida>(args: {
  pedido: PedidoAgente<Saida>;
  mensagens: Mensagem[];
  passoInicial: number;
  toolsChamadas: string[];
  trace_id: string;
  inicio: number;
  controlador: AbortController;
  disjuntor: { principalInvalido: boolean };
}): Promise<ResultadoAgente<Saida>> {
  const { pedido, mensagens, toolsChamadas, trace_id, inicio, controlador, disjuntor } = args;
  const maxIteracoes = pedido.maxIteracoes ?? lerMaxIteracoes();
  const timeoutMs = pedido.timeoutMs ?? lerTimeoutMs();

  for (let passo = args.passoInicial; passo <= maxIteracoes; passo += 1) {
    if (Date.now() - inicio >= timeoutMs || controlador.signal.aborted) {
      throw new ErroAgente("TIMEOUT", "A execução excedeu o timeoutMs.");
    }
    const gerado = await gerarPasso({
      modelo: pedido.modelo,
      mensagens,
      tools: pedido.tools,
      signal: controlador.signal,
      esperar: pedido.esperar,
      fallback: pedido.fallback,
      maxTokensSaida: pedido.maxTokensSaida,
      sistema: pedido.sistema,
      disjuntor,
    });

    const chamadas = gerado.toolCalls ?? [];
    const invalida = chamadas.find((c) => "invalid" in c && c.invalid);
    if (invalida && "error" in invalida) {
      const erro = invalida.error;
      if (NoSuchToolError.isInstance(erro)) {
        throw new ErroAgente(
          "FUNCAO_DESCONHECIDA",
          `Ferramenta desconhecida: ${invalida.toolName}.`,
        );
      }
      if (InvalidToolInputError.isInstance(erro)) {
        throw new ErroAgente(
          "PARAMETRO_INVALIDO",
          erro.message,
          campoDe(erro),
        );
      }
      throw new ErroAgente("ERRO_INTERNO", erro instanceof Error ? erro.message : "Tool inválida.");
    }

    if (chamadas.length === 0) {
      const texto = gerado.text;
      const dados = validarSaida(texto, pedido.saida);
      return { status: "CONCLUIDO", texto, trace_id, passos: passo, toolsChamadas, dados };
    }

    const resultados: Array<{
      type: "tool-result";
      toolCallId: string;
      toolName: string;
      output: unknown;
    }> = [];
    let critica:
      | { def: ToolRegistro; chamada: (typeof chamadas)[number] }
      | undefined;

    for (const chamada of chamadas) {
      const def = pedido.tools.find((t) => t.nome === chamada.toolName);
      if (!def) {
        throw new ErroAgente(
          "FUNCAO_DESCONHECIDA",
          `Ferramenta desconhecida: ${chamada.toolName}.`,
        );
      }
      toolsChamadas.push(chamada.toolName);
      if (def.critica) {
        if (critica) {
          throw new ErroAgente(
            "REGRA_VIOLADA",
            "No máximo uma tool crítica por passo do harness.",
          );
        }
        critica = { def, chamada };
        continue;
      }
      try {
        const executar = def.executar as (input: unknown, ctx: ContextoTool) => Promise<unknown> | unknown;
        const bruto = await comTimeout(
          Promise.resolve(executar(chamada.input, { signal: controlador.signal })),
          controlador.signal,
        );
        const saidaTool = def.saida.parse(bruto);
        resultados.push({
          type: "tool-result",
          toolCallId: chamada.toolCallId,
          toolName: chamada.toolName,
          output: saidaTool,
        });
      } catch (erro) {
        if (erro instanceof ErroAgente) {
          throw erro;
        }
        if (erro instanceof z.ZodError) {
          throw new ErroAgente("ERRO_INTERNO", z.prettifyError(erro));
        }
        throw new ErroAgente(
          "ERRO_INTERNO",
          erro instanceof Error ? erro.message : "Falha ao executar a tool.",
        );
      }
    }

    if (critica) {
      const contexto: ContextoRetomada = {
        mensagens: structuredClone(mensagens),
        mensagensAssistente: structuredClone(gerado.response.messages),
        resultadosParciais: resultados,
        toolCallId: critica.chamada.toolCallId,
        passo,
        toolsChamadas: [...toolsChamadas],
        maxIteracoes,
        sistema: pedido.sistema,
      };
      const acao_id = await registrarPendente(
        critica.def,
        critica.chamada.input,
        trace_id,
        pedido.aprovacao,
        contexto,
      );
      return {
        status: "PENDENTE_APROVACAO",
        acao_id,
        texto: `A ação ${critica.def.nome} aguarda aprovação (acao_id ${acao_id}).`,
        trace_id,
        passos: passo,
        toolsChamadas,
      };
    }

    mensagens.push(...(gerado.response.messages as Mensagem[]));
    mensagens.push({
      role: "tool",
      content: resultados,
    } as Mensagem);
  }

  throw new ErroAgente(
    "MAX_ITERACOES",
    `Parou em maxIteracoes (${maxIteracoes}).`,
  );
}

async function registrarPendente(
  def: ToolRegistro,
  input: unknown,
  trace_id: string,
  aprovacao: AprovacaoAgente | undefined,
  contexto: ContextoRetomada,
): Promise<string> {
  if (!aprovacao) {
    throw new ErroAgente(
      "REGRA_VIOLADA",
      `A tool ${def.nome} é crítica e exige aprovação; configure pedido.aprovacao.`,
    );
  }
  const id = crypto.randomUUID();
  const em = new Date().toISOString();
  await aprovacao.repositorio.criar({
    id,
    usuario_id: aprovacao.usuarioId,
    tool: def.nome,
    input,
    status: "pendente",
    trace_id,
    criado_em: em,
    contexto_retomada: contexto,
  });
  await aprovacao.repositorio.auditar({
    acao_id: id,
    usuario_id: aprovacao.usuarioId,
    evento: "criada",
    em,
  });
  return id;
}

export type { CodigoErro } from "./erros";
export { ErroAgente, ehErroAgente } from "./erros";
