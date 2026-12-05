// Repositório do exemplo. Em memória para o template; no projeto real,
// implemente a mesma interface com Supabase/Postgres (RLS) e mantenha os testes.
import { createHash, randomUUID } from "node:crypto";
import type { EntradaItem, Item, ListaItens } from "../contrato/schemas.ts";

export type ResultadoCriacao =
  | { tipo: "criado"; item: Item }
  | { tipo: "repetido"; item: Item }
  | { tipo: "conflito" };

export interface RepositorioItens {
  criar(entrada: EntradaItem, chaveIdempotencia?: string): Promise<ResultadoCriacao>;
  obter(id: string): Promise<Item | undefined>;
  listar(limite: number, cursor?: string): Promise<ListaItens>;
}

export class CursorInvalido extends Error {}

const resumo = (entrada: EntradaItem) => createHash("sha256").update(JSON.stringify(entrada)).digest("hex");

export class RepositorioItensMemoria implements RepositorioItens {
  private readonly itens: Item[] = [];
  private readonly porChave = new Map<string, { resumo: string; id: string }>();

  private readonly agora: () => Date;

  constructor(agora: () => Date = () => new Date()) {
    this.agora = agora;
  }

  async criar(entrada: EntradaItem, chave?: string): Promise<ResultadoCriacao> {
    if (chave) {
      const anterior = this.porChave.get(chave);
      if (anterior) {
        if (anterior.resumo !== resumo(entrada)) return { tipo: "conflito" };
        const item = this.itens.find((i) => i.id === anterior.id);
        if (item) return { tipo: "repetido", item };
      }
    }
    const item: Item = {
      id: randomUUID(),
      nome: entrada.nome,
      ...(entrada.descricao !== undefined && { descricao: entrada.descricao }),
      criadoEm: this.agora().toISOString(),
    };
    this.itens.push(item);
    if (chave) this.porChave.set(chave, { resumo: resumo(entrada), id: item.id });
    return { tipo: "criado", item };
  }

  async obter(id: string) {
    return this.itens.find((i) => i.id === id);
  }

  async listar(limite: number, cursor?: string): Promise<ListaItens> {
    let inicio = 0;
    if (cursor) {
      const id = Buffer.from(cursor, "base64url").toString("utf-8");
      const pos = this.itens.findIndex((i) => i.id === id);
      if (pos < 0) throw new CursorInvalido();
      inicio = pos + 1;
    }
    const itens = this.itens.slice(inicio, inicio + limite);
    const ultimo = itens.at(-1);
    const temMais = inicio + limite < this.itens.length;
    return { itens, proximoCursor: temMais && ultimo ? Buffer.from(ultimo.id).toString("base64url") : null };
  }
}
