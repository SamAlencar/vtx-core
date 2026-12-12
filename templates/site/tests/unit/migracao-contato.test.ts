// VTX-201: a migração do contato liga a RLS, deixa o anon só inserir
// (com checagem de tamanho e formato) e não dá leitura a ninguém além do
// service_role. Parse do SQL; a prova ao vivo é scripts/teste-postgres.sh.
import { readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const dir = new URL("../../supabase/migrations/", import.meta.url);
const arquivos = readdirSync(dir).filter((a) => a.endsWith(".sql"));
const sql = arquivos
  .map((a) => readFileSync(new URL(a, dir), "utf-8"))
  .join("\n")
  .replace(/--.*$/gm, "")
  .replace(/\s+/g, " ")
  .toLowerCase();
const tabela = "public.contato_mensagens";
const politicas = sql.match(/create policy [^;]*;/g) ?? [];

describe("migração do contato", () => {
  it("arquivo versionado com timestamp", () => {
    expect(arquivos).toContain("20261212010000_contato.sql");
    for (const a of arquivos) expect(a).toMatch(/^\d{14}_[a-z0-9_]+\.sql$/);
  });

  it("RLS ligada (sem force: o gatilho de limite conta como dono)", () => {
    expect(sql).toContain(`alter table ${tabela} enable row level security`);
    expect(sql).not.toMatch(/disable row level security/);
  });

  it("anon só insere colunas do formulário; leitura só service_role", () => {
    expect(sql).toContain(`revoke all on table ${tabela} from public, anon, authenticated, service_role`);
    expect(sql).toMatch(
      new RegExp(`grant insert \\(nome, email, mensagem, aceite_privacidade\\) on table ${tabela.replace(".", "\\.")} to anon;`),
    );
    expect(sql).toContain(`grant select, delete on table ${tabela} to service_role`);
    const grants = sql.match(/grant [^;]* to [^;]*;/g) ?? [];
    for (const g of grants) {
      if (/\bto (anon|authenticated|public)\b/.test(g)) {
        expect(g).not.toMatch(/grant (all|select|update|delete)/);
      }
    }
  });

  it("uma única policy, de insert para anon, com checagens", () => {
    expect(politicas).toHaveLength(1);
    const p = politicas[0];
    expect(p).toContain(`on ${tabela}`);
    expect(p).toContain("for insert");
    expect(p).toContain("to anon");
    expect(p).not.toMatch(/with check \(true\)|using/);
    for (const trecho of [
      "char_length(btrim(nome)) between 2 and 100",
      "char_length(email) <= 254",
      "email ~",
      "char_length(btrim(mensagem)) between 10 and 2000",
      "aceite_privacidade",
    ]) {
      expect(p).toContain(trecho);
    }
  });

  it("sem policy de select, update, delete ou for all", () => {
    expect(sql).not.toMatch(/create policy [^;]* for (select|update|delete|all)\b/);
  });

  it("gatilho de limite com security definer, search_path fixo e fora do schema exposto", () => {
    expect(sql).toMatch(/create or replace function privado\.[a-z_]+\(\) returns trigger/);
    expect(sql).toContain("security definer");
    expect(sql).toContain("set search_path = ''");
    expect(sql).toContain("revoke all on schema privado from public, anon, authenticated");
    expect(sql).not.toMatch(/create (or replace )?function public\./);
  });

  it("três tetos: 30 por minuto, 200 por 24 horas e 3 por e-mail por hora", () => {
    expect(sql).toMatch(/interval '1 minute' \) >= 30 then/);
    expect(sql).toMatch(/interval '24 hours' \) >= 200 then/);
    expect(sql).toMatch(/interval '1 hour' \) >= 3 then/);
  });

  it("limite levanta PT429 (HTTP 429 no PostgREST), não o P0001 genérico", () => {
    expect(sql.match(/errcode = 'pt429'/g)).toHaveLength(3);
    expect(sql).not.toContain("errcode = 'p0001'");
  });
});
