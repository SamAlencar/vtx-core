// Repositório do exemplo em Postgres/Supabase com RLS (VTX-202 recorte 3).
// Cada operação roda numa transação que assume o papel `authenticated` e grava o
// id do usuário em request.jwt.claims, então as políticas `dono_id = auth.uid()`
// da migração valem no banco. As consultas também filtram por dono_id (defesa em
// profundidade). Migração: supabase/migrations/20261211010000_itens.sql.
import { createHash } from "node:crypto";
import pg from "pg";
import type { EntradaItem, Item, ListaItens } from "../contrato/schemas.ts";
import { CursorInvalido, type RepositorioItens, type ResultadoCriacao } from "./repositorio.ts";
import type { Log } from "../log.ts";

/** Só o código do erro do Postgres/rede (ex.: 57P01, ECONNREFUSED); nunca a mensagem, que pode trazer host ou usuário. */
function codigoDoErro(err: unknown): string {
  const c = (err as { code?: unknown } | null)?.code;
  return typeof c === "string" ? c : "desconhecido";
}

const resumo = (entrada: EntradaItem) => createHash("sha256").update(JSON.stringify(entrada)).digest("hex");

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

type Linha = { id: string; ordem: string; nome: string; descricao: string | null; criado_em: Date };

function paraItem(l: Linha): Item {
  return {
    id: l.id,
    nome: l.nome,
    ...(l.descricao !== null && { descricao: l.descricao }),
    criadoEm: l.criado_em.toISOString(),
  };
}

const COLUNAS = "id, ordem, nome, descricao, criado_em";

/** Cursor opaco: a `ordem` da última linha da página. */
function codificarCursor(ordem: string): string {
  return Buffer.from(`o:${ordem}`).toString("base64url");
}

function decodificarCursor(cursor: string): string {
  const texto = Buffer.from(cursor, "base64url").toString("utf-8");
  const m = /^o:(\d{1,19})$/.exec(texto);
  if (!m?.[1]) throw new CursorInvalido();
  return m[1];
}

export class RepositorioItensPostgres implements RepositorioItens {
  private readonly pool: pg.Pool;

  constructor(pool: pg.Pool) {
    this.pool = pool;
  }

  static conectar(databaseUrl: string, log: Log = () => undefined): RepositorioItensPostgres {
    const pool = new pg.Pool({ connectionString: databaseUrl, max: 10 });
    // Sem este listener, o erro de uma conexão ociosa (reinício do banco, failover,
    // corte do pooler) vira "Unhandled 'error' event" e derruba o processo.
    pool.on("error", (err) => {
      log({ nivel: "erro", msg: "conexao ociosa com o banco caiu", codigo: codigoDoErro(err) });
    });
    return new RepositorioItensPostgres(pool);
  }

  async fechar(): Promise<void> {
    await this.pool.end();
  }

  /** Transação como o usuário: papel authenticated + claims com o sub. */
  private async comoUsuario<T>(donoId: string, fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    if (!UUID.test(donoId)) throw new Error("id de usuário não é UUID");
    const c = await this.pool.connect();
    try {
      await c.query("begin");
      await c.query("set local role authenticated");
      await c.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify({ sub: donoId, role: "authenticated" })]);
      const r = await fn(c);
      await c.query("commit");
      return r;
    } catch (err) {
      await c.query("rollback").catch(() => undefined);
      throw err;
    } finally {
      c.release();
    }
  }

  private async buscar(c: pg.PoolClient, donoId: string, id: string): Promise<Item | undefined> {
    const r = await c.query<Linha>(`select ${COLUNAS} from public.itens where dono_id = $1 and id = $2`, [donoId, id]);
    return r.rows[0] && paraItem(r.rows[0]);
  }

  async criar(donoId: string, entrada: EntradaItem, chaveCliente?: string): Promise<ResultadoCriacao> {
    return this.comoUsuario(donoId, async (c) => {
      if (chaveCliente) {
        // Serializa criações com a mesma chave do mesmo usuário: a segunda espera
        // a primeira terminar e então encontra a chave gravada.
        await c.query("select pg_advisory_xact_lock(hashtextextended($1, 0))", [`${donoId}:${chaveCliente}`]);
        const anterior = await c.query<{ resumo: string; item_id: string }>(
          "select resumo, item_id from public.itens_idempotencia where dono_id = $1 and chave = $2",
          [donoId, chaveCliente],
        );
        const a = anterior.rows[0];
        if (a) {
          if (a.resumo !== resumo(entrada)) return { tipo: "conflito" };
          const item = await this.buscar(c, donoId, a.item_id);
          if (item) return { tipo: "repetido", item };
        }
      }
      const inserido = await c.query<Linha>(
        `insert into public.itens (dono_id, nome, descricao) values ($1, $2, $3) returning ${COLUNAS}`,
        [donoId, entrada.nome, entrada.descricao ?? null],
      );
      const linha = inserido.rows[0];
      if (!linha) throw new Error("insert sem retorno");
      if (chaveCliente) {
        await c.query(
          "insert into public.itens_idempotencia (dono_id, chave, resumo, item_id) values ($1, $2, $3, $4)",
          [donoId, chaveCliente, resumo(entrada), linha.id],
        );
      }
      return { tipo: "criado", item: paraItem(linha) };
    });
  }

  async obter(donoId: string, id: string): Promise<Item | undefined> {
    return this.comoUsuario(donoId, (c) => this.buscar(c, donoId, id));
  }

  async listar(donoId: string, limite: number, cursor?: string): Promise<ListaItens> {
    const depois = cursor ? decodificarCursor(cursor) : null;
    return this.comoUsuario(donoId, async (c) => {
      if (depois !== null) {
        const existe = await c.query("select 1 from public.itens where dono_id = $1 and ordem = $2", [donoId, depois]);
        if (existe.rowCount === 0) throw new CursorInvalido();
      }
      const r = await c.query<Linha>(
        `select ${COLUNAS} from public.itens
         where dono_id = $1 and ($2::bigint is null or ordem > $2::bigint)
         order by ordem limit $3`,
        [donoId, depois, limite + 1],
      );
      const pagina = r.rows.slice(0, limite);
      const ultima = pagina.at(-1);
      const temMais = r.rows.length > limite;
      return { itens: pagina.map(paraItem), proximoCursor: temMais && ultima ? codificarCursor(ultima.ordem) : null };
    });
  }
}
