// Schemas Zod da borda: validam a entrada e geram o OpenAPI (zod-openapi).
// `.meta({ id })` vira componente reutilizável em components.schemas.
import * as z from "zod";
import "zod-openapi";

export const LIMITE_PADRAO = 20;
export const LIMITE_MAXIMO = 100;

export const ItemId = z.uuid().meta({
  description: "Identificador do item (UUID).",
  example: "3f6c1a52-8a4e-4b7e-9d0a-2c1f5e7b9a10",
});

export const EntradaItem = z
  .object({
    nome: z.string().trim().min(3).max(120).meta({ example: "Pedido 1042" }),
    descricao: z.string().trim().max(2000).optional(),
  })
  .meta({ id: "EntradaItem", description: "Campos desconhecidos são ignorados." });

export const Item = z
  .object({
    id: ItemId,
    nome: z.string(),
    descricao: z.string().optional(),
    criadoEm: z.iso.datetime().meta({ description: "ISO 8601 em UTC." }),
  })
  .meta({ id: "Item" });

export const ListaItens = z
  .object({
    itens: z.array(Item),
    proximoCursor: z.string().nullable().meta({ description: "Envie em ?cursor= para a próxima página; null no fim." }),
  })
  .meta({ id: "ListaItens" });

export const ConsultaLista = z.object({
  limite: z.coerce.number().int().min(1).max(LIMITE_MAXIMO).default(LIMITE_PADRAO),
  cursor: z.string().min(1).max(200).optional(),
});

export const CabecalhoIdempotencia = z.object({
  "idempotency-key": z
    .string()
    .min(1)
    .max(200)
    .optional()
    .meta({ description: "Repetir a mesma chave com o mesmo corpo devolve o item já criado (200)." }),
});

export const ParamsItem = z.object({ id: ItemId });

export const Saude = z.object({ status: z.literal("ok") }).meta({ id: "Saude" });

export const ErroCampo = z.object({
  local: z.enum(["path", "query", "header", "corpo"]),
  campo: z.string(),
  mensagem: z.string(),
});

// RFC 9457 (Problem Details). Nunca leva stack trace nem SQL.
export const Problema = z
  .object({
    type: z.string(),
    title: z.string(),
    status: z.number().int(),
    detail: z.string().optional(),
    errors: z.array(ErroCampo).optional(),
    traceId: z.string().optional(),
  })
  .meta({ id: "Problema" });

export type EntradaItem = z.output<typeof EntradaItem>;
export type Item = z.output<typeof Item>;
export type ListaItens = z.output<typeof ListaItens>;
export type ErroCampo = z.output<typeof ErroCampo>;
