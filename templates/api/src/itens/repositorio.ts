// Repositório do exemplo. Em memória quando não há DATABASE_URL; com ela,
// entra RepositorioItensPostgres (repositorio-postgres.ts): Postgres/Supabase com RLS por dono_id = auth.uid().
// Mantenha os testes. Todo método recebe o dono: um usuário nunca vê o item de outro.
import { createHash, randomUUID } from "node:crypto";
import type { EntradaItem, Item, ListaItens } from "../contrato/schemas.ts";

export type ResultadoCriacao =
  | { tipo: "criado"; item: Item }
  | { tipo: "repetido"; item: Item }
  | { tipo: "conflito" };

export interface RepositorioItens {
  criar(donoId: string, entrada: EntradaItem, chaveIdempotencia?: string): Promise<ResultadoCriacao>;
  obter(donoId: string, id: string): Promise<Item | undefined>;
  listar(donoId: string, limite: number, cursor?: string): Promise<ListaItens>;
}

export class CursorInvalido extends Error {}

const resumo = (entrada: EntradaItem) => createHash("sha256").update(JSON.stringify(entrada)).digest("hex");

export class RepositorioItensMemoria implements RepositorioItens {
  private readonly itens: { donoId: string; item: Item }[] = [];
  private readonly porChave = new Map<string, { resumo: string; id: string }>();

  private readonly agora: () => Date;

  constructor(agora: () => Date = () => new Date()) {
    this.agora = agora;
  }

  private doDono(donoId: string): Item[] {
    return this.itens.filter((r) => r.donoId === donoId).map((r) => r.item);
  }

  async criar(donoId: string, entrada: EntradaItem, chaveCliente?: string): Promise<ResultadoCriacao> {
    // A chave de idempotência vale por usuário: a mesma chave de outro não colide.
    const chave = chaveCliente && `${donoId}:${chaveCliente}`;
    if (chave) {
      const anterior = this.porChave.get(chave);
      if (anterior) {
        if (anterior.resumo !== resumo(entrada)) return { tipo: "conflito" };
        const item = this.doDono(donoId).find((i) => i.id === anterior.id);
        if (item) return { tipo: "repetido", item };
      }
    }
    const item: Item = {
      id: randomUUID(),
      nome: entrada.nome,
      ...(entrada.descricao !== undefined && { descricao: entrada.descricao }),
      criadoEm: this.agora().toISOString(),
    };
    this.itens.push({ donoId, item });
    if (chave) this.porChave.set(chave, { resumo: resumo(entrada), id: item.id });
    return { tipo: "criado", item };
  }

  async obter(donoId: string, id: string) {
    return this.doDono(donoId).find((i) => i.id === id);
  }

  async listar(donoId: string, limite: number, cursor?: string): Promise<ListaItens> {
    const todos = this.doDono(donoId);
    let inicio = 0;
    if (cursor) {
      const id = Buffer.from(cursor, "base64url").toString("utf-8");
      const pos = todos.findIndex((i) => i.id === id);
      if (pos < 0) throw new CursorInvalido();
      inicio = pos + 1;
    }
    const itens = todos.slice(inicio, inicio + limite);
    const ultimo = itens.at(-1);
    const temMais = inicio + limite < todos.length;
    return { itens, proximoCursor: temMais && ultimo ? Buffer.from(ultimo.id).toString("base64url") : null };
  }
}
