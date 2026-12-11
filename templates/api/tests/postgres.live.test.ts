// VTX-202 recorte 3: prova ao vivo do repositório Postgres com RLS.
// Rodado por scripts/teste-postgres.sh com API_PG_LIVE=1; sem ela (npm test) é ignorado.
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import pg from "pg";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { RepositorioItensPostgres } from "../src/itens/repositorio-postgres.ts";
import { autenticado, criarEmissor, USUARIO_A, USUARIO_B } from "./apoio-auth.ts";

const vivo = process.env.API_PG_LIVE === "1";
const BASE = "http://api.teste";

describe.skipIf(!vivo)("Postgres com RLS (ao vivo)", () => {
  let repo: RepositorioItensPostgres;
  let admin: pg.Client;
  let emissor: Awaited<ReturnType<typeof criarEmissor>>;
  let appA: ReturnType<typeof autenticado>;
  let appB: ReturnType<typeof autenticado>;

  beforeAll(async () => {
    repo = RepositorioItensPostgres.conectar(process.env.DATABASE_URL ?? "");
    admin = new pg.Client({ connectionString: process.env.DATABASE_URL_ADMIN ?? process.env.DATABASE_URL });
    await admin.connect();
    emissor = await criarEmissor();
    const app = criarAppPadrao({ autenticar: emissor.autenticar, repositorio: repo, log: () => undefined });
    appA = autenticado(app, await emissor.bearer(USUARIO_A));
    appB = autenticado(app, await emissor.bearer(USUARIO_B));
  });

  afterAll(async () => {
    await repo?.fechar();
    await admin?.end();
  });

  const post = (app: ReturnType<typeof autenticado>, corpo: unknown, headers: Record<string, string> = {}) =>
    app.fetch(new Request(`${BASE}/v1/itens`, { method: "POST", headers: { "content-type": "application/json", ...headers }, body: JSON.stringify(corpo) }));

  it("cria, lê e persiste; descrição opcional preservada", async () => {
    const r = await post(appA, { nome: "Item A1", descricao: "com descrição" });
    expect(r.status).toBe(201);
    const item = await r.json();
    expect(item).toMatchObject({ nome: "Item A1", descricao: "com descrição" });
    const lido = await appA.fetch(new Request(`${BASE}/v1/itens/${item.id}`));
    expect(await lido.json()).toEqual(item);
    const noBanco = await admin.query("select dono_id from public.itens where id = $1", [item.id]);
    expect(noBanco.rows[0].dono_id).toBe(USUARIO_A);
  });

  it("A×B: B não lista nem lê item de A (404)", async () => {
    const item = await (await post(appA, { nome: "Só do A" })).json();
    expect((await appB.fetch(new Request(`${BASE}/v1/itens/${item.id}`))).status).toBe(404);
    const listaB = await (await appB.fetch(new Request(`${BASE}/v1/itens?limite=100`))).json();
    expect(listaB.itens.map((i: { id: string }) => i.id)).not.toContain(item.id);
  });

  it("idempotência por usuário: repetição devolve o mesmo; outro corpo 409; mesma chave de B cria outro", async () => {
    const chave = { "idempotency-key": "k-1" };
    const a = await post(appA, { nome: "Idem A" }, chave);
    const b = await post(appA, { nome: "Idem A" }, chave);
    expect([a.status, b.status]).toEqual([201, 200]);
    expect((await b.json()).id).toBe((await a.json()).id);
    expect((await post(appA, { nome: "Outro corpo" }, chave)).status).toBe(409);
    expect((await post(appB, { nome: "Idem B" }, chave)).status).toBe(201);
  });

  it("idempotência com requisições simultâneas cria um item só", async () => {
    const chave = { "idempotency-key": "k-simultanea" };
    const rs = await Promise.all([1, 2, 3, 4].map(() => post(appA, { nome: "Simultâneo" }, chave)));
    const ids = new Set(await Promise.all(rs.map(async (r) => (await r.json()).id)));
    expect(ids.size).toBe(1);
    expect(rs.map((r) => r.status).sort()).toEqual([200, 200, 200, 201]);
  });

  it("lista por cursor na ordem de criação, só do dono; cursor inválido ou de outro usuário → 422", async () => {
    const novo = await criarEmissor();
    const C = "33333333-3333-4333-8333-333333333333";
    const appC = autenticado(criarAppPadrao({ autenticar: novo.autenticar, repositorio: repo, log: () => undefined }), await novo.bearer(C));
    for (const n of ["C um", "C dois", "C três"]) await post(appC, { nome: n });
    const p1 = await (await appC.fetch(new Request(`${BASE}/v1/itens?limite=2`))).json();
    expect(p1.itens.map((i: { nome: string }) => i.nome)).toEqual(["C um", "C dois"]);
    const p2 = await (await appC.fetch(new Request(`${BASE}/v1/itens?limite=2&cursor=${p1.proximoCursor}`))).json();
    expect(p2.itens.map((i: { nome: string }) => i.nome)).toEqual(["C três"]);
    expect(p2.proximoCursor).toBeNull();
    expect((await appC.fetch(new Request(`${BASE}/v1/itens?cursor=lixo`))).status).toBe(422);
    // Cursor de A usado por C: a linha não é de C → inválido.
    const a1 = await (await appA.fetch(new Request(`${BASE}/v1/itens?limite=1`))).json();
    if (a1.proximoCursor) expect((await appC.fetch(new Request(`${BASE}/v1/itens?cursor=${a1.proximoCursor}`))).status).toBe(422);
  });

  it("RLS no banco: B não enxerga linhas de A; inserir com dono_id de A é recusado; anon sem acesso", async () => {
    const c = new pg.Client({ connectionString: process.env.DATABASE_URL });
    await c.connect();
    try {
      await c.query("begin");
      await c.query("set local role authenticated");
      await c.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify({ sub: USUARIO_B, role: "authenticated" })]);
      const deA = await c.query("select 1 from public.itens where dono_id = $1", [USUARIO_A]);
      expect(deA.rowCount).toBe(0);
      await expect(c.query("insert into public.itens (dono_id, nome) values ($1, 'forjado')", [USUARIO_A])).rejects.toThrow(/row-level security/);
      await c.query("rollback");
      // Sem set role: o papel de login não herda authenticated.
      await expect(c.query("select 1 from public.itens")).rejects.toThrow(/permission denied/);
      // anon não tem acesso (conferido pela conexão de administração, que pode assumir o papel).
      await admin.query("set role anon");
      await expect(admin.query("select 1 from public.itens")).rejects.toThrow(/permission denied/);
      await admin.query("reset role");
    } finally {
      await c.end();
    }
  });

  it("conexão ociosa derrubada pelo banco não derruba o processo; a próxima consulta reconecta", async () => {
    const registros: Record<string, unknown>[] = [];
    const r = RepositorioItensPostgres.conectar(process.env.DATABASE_URL ?? "", (reg) => registros.push(reg));
    try {
      const item = await r.criar(USUARIO_A, { nome: "Antes da queda" });
      expect(item.tipo).toBe("criado");
      // Espera o erro chegar ao pool (o evento é assíncrono).
      const caiu = new Promise<void>((ok) => {
        const t = setInterval(() => {
          if (registros.length > 0) {
            clearInterval(t);
            ok();
          }
        }, 50);
      });
      await admin.query("select pg_terminate_backend(pid) from pg_stat_activity where datname = current_database() and usename = 'api_app' and pid <> pg_backend_pid()");
      await Promise.race([caiu, new Promise((ok) => setTimeout(ok, 5000))]);
      expect(registros).toContainEqual(expect.objectContaining({ nivel: "erro", msg: "conexao ociosa com o banco caiu" }));
      expect(JSON.stringify(registros)).not.toContain("api_app@");
      const depois = await r.listar(USUARIO_A, 100);
      expect(depois.itens.map((i) => i.nome)).toContain("Antes da queda");
    } finally {
      await r.fechar();
    }
  });

  it("sem o filtro da aplicação a RLS ainda isola (consulta direta como A)", async () => {
    const c = new pg.Client({ connectionString: process.env.DATABASE_URL });
    await c.connect();
    try {
      await c.query("begin");
      await c.query("set local role authenticated");
      await c.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify({ sub: USUARIO_A, role: "authenticated" })]);
      const outros = await c.query("select 1 from public.itens where dono_id <> $1", [USUARIO_A]);
      expect(outros.rowCount).toBe(0);
      const todos = await c.query("select count(*)::int as n from public.itens");
      expect(todos.rows[0].n).toBeGreaterThan(0);
      await c.query("rollback");
    } finally {
      await c.end();
    }
  });
});
