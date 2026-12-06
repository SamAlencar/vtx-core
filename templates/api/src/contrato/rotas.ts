// Contrato da API: troque o exemplo `itens` pelo domínio do cliente.
// Toda rota nova entra aqui; o OpenAPI e o roteador saem desta lista.
import * as z from "zod";
import { problema } from "../http/problema.ts";
import { CursorInvalido } from "../itens/repositorio.ts";
import { definirRota, donoDe, type Rota } from "./rota.ts";
import {
  CabecalhoIdempotencia,
  ConsultaLista,
  EntradaItem,
  Item,
  ListaItens,
  ParamsItem,
  Problema,
  Saude,
} from "./schemas.ts";

const local = (id: string) => `/v1/itens/${id}`;

export const rotas: Rota[] = [
  definirRota({
    metodo: "get",
    caminho: "/v1/saude",
    operationId: "saude",
    resumo: "Health check (sem autenticação).",
    publica: true,
    respostas: { "200": { descricao: "API no ar.", schema: Saude } },
    executar: () => ({ status: 200, corpo: { status: "ok" } }),
  }),
  definirRota({
    metodo: "post",
    caminho: "/v1/itens",
    operationId: "criarItem",
    resumo: "Cria um item (idempotente com Idempotency-Key).",
    entrada: { header: CabecalhoIdempotencia, corpo: EntradaItem },
    respostas: {
      "201": { descricao: "Criado.", schema: Item, headers: z.object({ location: z.string() }) },
      "200": { descricao: "Já criado com a mesma Idempotency-Key.", schema: Item, headers: z.object({ location: z.string() }) },
      "409": { descricao: "Idempotency-Key repetida com outro corpo.", schema: Problema, tipo: "application/problem+json" },
    },
    executar: async ({ header, corpo }, ctx) => {
      const r = await ctx.repositorio.criar(donoDe(ctx), corpo, header["idempotency-key"]);
      if (r.tipo === "conflito") return problema(409, "Idempotency-Key já usada com outro corpo");
      return { status: r.tipo === "criado" ? 201 : 200, corpo: r.item, headers: { location: local(r.item.id) } };
    },
  }),
  definirRota({
    metodo: "get",
    caminho: "/v1/itens",
    operationId: "listarItens",
    resumo: "Lista itens por cursor.",
    entrada: { query: ConsultaLista },
    respostas: { "200": { descricao: "Página de itens.", schema: ListaItens } },
    executar: async ({ query }, ctx) => {
      try {
        return { status: 200, corpo: await ctx.repositorio.listar(donoDe(ctx), query.limite, query.cursor) };
      } catch (e) {
        if (e instanceof CursorInvalido) {
          return problema(422, "Dados inválidos", { errors: [{ local: "query", campo: "cursor", mensagem: "cursor inválido" }] });
        }
        throw e;
      }
    },
  }),
  definirRota({
    metodo: "get",
    caminho: "/v1/itens/{id}",
    operationId: "obterItem",
    resumo: "Lê um item.",
    entrada: { path: ParamsItem },
    respostas: {
      "200": { descricao: "Item.", schema: Item },
      "404": { descricao: "Não existe ou é de outro usuário (como a RLS: não revela o id).", schema: Problema, tipo: "application/problem+json" },
    },
    executar: async ({ path }, ctx) => {
      const item = await ctx.repositorio.obter(donoDe(ctx), path.id);
      return item ? { status: 200, corpo: item } : problema(404, "Item não encontrado");
    },
  }),
];
