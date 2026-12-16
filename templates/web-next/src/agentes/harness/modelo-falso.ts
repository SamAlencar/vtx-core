import { MockLanguageModelV4 } from "ai/test";
import type { ModeloAgente } from "./executar";

const uso = {
  inputTokens: {
    total: 1,
    noCache: 1,
    cacheRead: undefined,
    cacheWrite: undefined,
  },
  outputTokens: { total: 1, text: 1, reasoning: undefined },
};

/**
 * Modelo de referência para testes e e2e: chama a tool `somar` com 1 e 2
 * e devolve `{"total":3}`. Sem rede.
 */
export function modeloFalsoSomar(): ModeloAgente {
  let passo = 0;
  return new MockLanguageModelV4({
    doGenerate: async () => {
      passo += 1;
      if (passo === 1) {
        return {
          content: [
            {
              type: "tool-call",
              toolCallId: "c1",
              toolName: "somar",
              input: JSON.stringify({ a: 1, b: 2 }),
            },
          ],
          finishReason: { unified: "tool-calls" as const, raw: undefined },
          usage: uso,
          warnings: [],
        };
      }
      return {
        content: [{ type: "text", text: '{"total":3}' }],
        finishReason: { unified: "stop" as const, raw: undefined },
        usage: uso,
        warnings: [],
      };
    },
  });
}

export type PassoGravado =
  | { tipo: "texto"; texto: string }
  | { tipo: "tool"; nome: string; input: unknown };

/** Sequência gravada, sem rede — para evals e testes. */
export function modeloGravado(passos: PassoGravado[]): ModeloAgente {
  let i = 0;
  return new MockLanguageModelV4({
    doGenerate: async () => {
      const atual = passos[Math.min(i, passos.length - 1)] ?? {
        tipo: "texto" as const,
        texto: "{}",
      };
      i += 1;
      if (atual.tipo === "texto") {
        return {
          content: [{ type: "text", text: atual.texto }],
          finishReason: { unified: "stop" as const, raw: undefined },
          usage: uso,
          warnings: [],
        };
      }
      return {
        content: [
          {
            type: "tool-call",
            toolCallId: `c${i}`,
            toolName: atual.nome,
            input: JSON.stringify(atual.input),
          },
        ],
        finishReason: { unified: "tool-calls" as const, raw: undefined },
        usage: uso,
        warnings: [],
      };
    },
  });
}

/**
 * Modelo de referência de streaming para testes: emite os fragmentos dados,
 * sem rede. Com `erroAposFragmentos`, falha no meio da transmissão para
 * exercitar a resposta parcial incompleta (VTX-148).
 */
export function modeloFalsoTextoStream(
  fragmentos: string[],
  opcoes: { erroAposFragmentos?: boolean } = {},
): ModeloAgente {
  return new MockLanguageModelV4({
    doStream: async () => ({
      stream: new ReadableStream({
        start(controller) {
          controller.enqueue({ type: "stream-start" as const, warnings: [] });
          controller.enqueue({ type: "text-start" as const, id: "texto" });
          for (const delta of fragmentos) {
            controller.enqueue({ type: "text-delta" as const, id: "texto", delta });
          }
          if (opcoes.erroAposFragmentos) {
            controller.enqueue({
              type: "error" as const,
              error: new Error("falha simulada no meio do streaming"),
            });
            controller.close();
            return;
          }
          controller.enqueue({ type: "text-end" as const, id: "texto" });
          controller.enqueue({
            type: "finish" as const,
            finishReason: { unified: "stop" as const, raw: undefined },
            usage: uso,
          });
          controller.close();
        },
      }),
    }),
  });
}
