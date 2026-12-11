import { NextResponse } from "next/server";
import { z } from "zod";
import { usuarioDaRequisicao, type Usuario } from "@/lib/auth";
import { criarLimitador, type Limitador, type OpcoesLimite } from "@/lib/http/limite";
import { problema } from "@/lib/http/problema";
import { entradaAssistente, saidaAssistente } from "@/src/agentes/contrato";
import { ErroAgente, type CodigoErro } from "@/src/agentes/harness";
import { executarExemplo, type PedidoExemplo } from "@/src/agentes/servicos/exemplo";

const AGENTES = new Set(["exemplo"]);

type ContextoRota = { params: Promise<{ agente: string }> };

export type DepsRotaAgente = {
  executar?: (pedido: PedidoExemplo) => ReturnType<typeof executarExemplo>;
  /** Usuário do Bearer (padrão: JWT do Supabase, `usuarioDaRequisicao`). */
  autenticar?: (req: Request) => Promise<Usuario | null>;
  /** Limitador pronto (testes) ou opções do limite por usuário. */
  limitar?: Limitador;
  limite?: OpcoesLimite;
};

/** VTX-226: 20 chamadas por usuário por minuto, por instância. */
export const LIMITE_ROTA_AGENTE: OpcoesLimite = { maximo: 20, janelaMs: 60_000 };

/** Chave do modo demo local (tela /assistente sem login, só com modelo falso). */
export const USUARIO_DEMO_LOCAL = "demo-local";

const limitarPadrao = criarLimitador(LIMITE_ROTA_AGENTE);

function temBearer(req: Request): boolean {
  return /^Bearer\s+.+$/i.test(req.headers.get("authorization") ?? "");
}

/**
 * Sem login na tela /assistente: sem token, só segue no modo demo local, onde
 * nenhum modelo pago roda (modelo falso ligado e fora de produção).
 */
function modoDemoLocal(): boolean {
  return (
    process.env.AGENT_MODELO_FALSO === "1" &&
    process.env.NODE_ENV !== "production"
  );
}

function statusDe(codigo: CodigoErro): number {
  if (codigo === "PARAMETRO_INVALIDO" || codigo === "REGRA_VIOLADA") {
    return 422;
  }
  if (codigo === "ELEMENTO_NAO_ENCONTRADO" || codigo === "FUNCAO_DESCONHECIDA") {
    return 404;
  }
  if (codigo === "TIMEOUT") {
    return 504;
  }
  return 500;
}

function tituloDe(codigo: CodigoErro): string {
  if (codigo === "PARAMETRO_INVALIDO") {
    return "Entrada inválida";
  }
  if (codigo === "TIMEOUT") {
    return "Tempo esgotado";
  }
  return "Falha no agente";
}

function detalheCliente(erro: ErroAgente, status: number): string {
  const trace = erro.trace_id ?? "indisponível";
  if (status >= 500) {
    return `Falha interna. Informe o trace_id ${trace} se precisar de suporte.`;
  }
  return erro.message;
}

function registrarErro(erro: unknown, trace_id?: string) {
  const mensagem = erro instanceof Error ? erro.message : String(erro);
  const codigo = erro instanceof ErroAgente ? erro.codigo : undefined;
  console.error(
    JSON.stringify({
      nivel: "error",
      origem: "rota-agente",
      trace_id,
      codigo,
      mensagem,
    }),
  );
}

function respostaErro(erro: ErroAgente): Response {
  const comTrace = erro.trace_id ? erro : erro.comTrace(crypto.randomUUID());
  const status = statusDe(comTrace.codigo);
  if (status >= 500) {
    registrarErro(comTrace, comTrace.trace_id);
  }
  return NextResponse.json(
    problema(
      status,
      tituloDe(comTrace.codigo),
      detalheCliente(comTrace, status),
      "about:blank",
      { codigo: comTrace.codigo, trace_id: comTrace.trace_id },
    ),
    { status },
  );
}

export function criarPost(deps: DepsRotaAgente = {}) {
  const executar = deps.executar ?? executarExemplo;
  const autenticar = deps.autenticar ?? usuarioDaRequisicao;
  const limitar =
    deps.limitar ??
    (deps.limite ? criarLimitador(deps.limite) : limitarPadrao);
  return async function POST(req: Request, ctx: ContextoRota): Promise<Response> {
    const { agente } = await ctx.params;
    if (!AGENTES.has(agente)) {
      return NextResponse.json(
        problema(404, "Agente desconhecido", `Não há agente "${agente}".`),
        { status: 404 },
      );
    }

    // VTX-226: autenticação e limite antes de ler o corpo e de usar o modelo.
    const usuario = await autenticar(req);
    let chave: string;
    if (usuario) {
      chave = usuario.id;
    } else if (!temBearer(req) && modoDemoLocal()) {
      chave = USUARIO_DEMO_LOCAL;
    } else {
      return NextResponse.json(
        problema(
          401,
          "Não autenticado",
          "Envie Authorization: Bearer com a sessão do usuário.",
        ),
        { status: 401 },
      );
    }
    const esperar = limitar(chave);
    if (esperar > 0) {
      return NextResponse.json(
        problema(
          429,
          "Muitas requisições",
          `Limite de chamadas ao agente atingido. Tente de novo em ${esperar} s.`,
          "about:blank",
          { codigo: "LIMITE_EXCEDIDO" },
        ),
        { status: 429, headers: { "retry-after": String(esperar) } },
      );
    }

    let bruto: unknown;
    try {
      bruto = await req.json();
    } catch {
      return NextResponse.json(
        problema(400, "JSON inválido", "O corpo precisa ser um JSON válido."),
        { status: 400 },
      );
    }

    const lido = entradaAssistente.safeParse(bruto);
    if (!lido.success) {
      return NextResponse.json(
        problema(422, "Entrada inválida", z.prettifyError(lido.error)),
        { status: 422 },
      );
    }

    try {
      const resultado = await executar({ objetivo: lido.data.objetivo });
      const corpo = saidaAssistente.parse({
        texto: resultado.texto,
        trace_id: resultado.trace_id,
        passos: resultado.passos,
        toolsChamadas: resultado.toolsChamadas,
        dados: resultado.dados,
      });
      return NextResponse.json(corpo);
    } catch (erro) {
      if (erro instanceof ErroAgente) {
        return respostaErro(erro);
      }
      const trace_id = crypto.randomUUID();
      registrarErro(erro, trace_id);
      return NextResponse.json(
        problema(
          500,
          "Falha no agente",
          `Falha interna. Informe o trace_id ${trace_id} se precisar de suporte.`,
          "about:blank",
          { codigo: "ERRO_INTERNO", trace_id },
        ),
        { status: 500 },
      );
    }
  };
}
