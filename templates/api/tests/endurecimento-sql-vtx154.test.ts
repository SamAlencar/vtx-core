// VTX-154: contrato estrutural do endurecimento SQL; não executa PostgreSQL.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(
  new URL(
    "../supabase/migrations/20261217230000_vtx154_endurecimento_sql.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const ambiente = readFileSync(
  new URL(
    "../supabase/migrations/20261218001000_vtx154_ambiente_divergente.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const dono = readFileSync(
  new URL(
    "../supabase/migrations/20261218004000_vtx154_dono_defaults_storage.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const storage = readFileSync(
  new URL(
    "../supabase/migrations/20261218011000_vtx154_storage_expr_transitiva.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const restante = readFileSync(
  new URL(
    "../supabase/migrations/20261218084000_vtx154_secdef_restante.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const referencia = readFileSync(
  new URL(
    "../supabase/migrations/20261218103000_vtx154_referencia_restante.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const indirecao = readFileSync(
  new URL(
    "../supabase/migrations/20261218120000_vtx154_indirecao_restante.sql",
    import.meta.url,
  ),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

const funcoes = [
  "vtx_storage_reservar_upload",
  "vtx_storage_confirmar_upload",
  "vtx_storage_liberar_upload",
  "vtx_storage_expirar_reservas",
  "vtx_storage_expirar_reservas_lote",
];

describe("endurecimento SQL VTX-154", () => {
  it("constraints de tabela fecham tamanho, validade, chave e content-type", () => {
    for (const trecho of [
      "vtx_storage_reservations_size_teto",
      "vtx_storage_reservations_validade_teto",
      "vtx_storage_reservations_conclusao_cronologia",
      "vtx_storage_objects_size_teto",
      "vtx_storage_objects_content_type_mime",
      "vtx_storage_objects_object_key_padrao",
      "size_bytes between 1 and 50000000",
      "expires_at <= created_at + interval '2 hours 15 minutes'",
      "content_type !~ '[[:cntrl:]]'",
      "add constraint",
      "drop constraint if exists vtx_storage_reservations_size_teto",
      "drop constraint if exists vtx_storage_objects_object_key_padrao",
      "object_key ~ ('^' || project_id::text || '/",
      "file_size_limit between 1 and 50000000",
    ]) {
      expect(sql).toContain(trecho);
    }
  });

  it("todas as funções SECURITY DEFINER usam search_path só pg_catalog", () => {
    expect(sql.match(/security definer/g)).toHaveLength(funcoes.length);
    expect(sql.match(/set search_path = pg_catalog/g)).toHaveLength(
      funcoes.length,
    );
    expect(sql).not.toContain("set search_path = pg_catalog, public");
    expect(sql).not.toContain("set search_path = pg_catalog, public, auth");
  });

  it("reserva recusa tamanho acima do teto do bucket e projeto nulo", () => {
    expect(sql).toContain("p_project_id is null");
    expect(sql).toContain("p_size_bytes > 50000000");
    expect(sql).toContain("p_ttl > interval '2 hours 15 minutes'");
    expect(sql).toContain("status = 'pending' and expires_at > now()");
    expect(sql).toContain("v_used + v_reserved + p_size_bytes > v_quota");
  });

  it("confirmação exige MIME sem controle e dígitos limitados do metadata", () => {
    expect(sql).toContain("p_verified_size_bytes > 50000000");
    expect(sql).toContain("p_content_type ~ '[[:cntrl:]]'");
    expect(sql).toContain("v_storage_metadata_size !~ '^[0-9]{1,8}$'");
    expect(sql).not.toContain("v_storage_metadata_size !~ '^[0-9]+$'");
    expect(sql).toContain("coalesce(auth.role(), '') <> 'service_role'");
    expect(sql).toContain("on conflict (project_id,sha256) do nothing");
  });

  it("vínculo é travado em modo compartilhado antes de autorizar", () => {
    // reserva, confirmação e liberação serializam com a remoção do membro
    expect(sql.match(/for share;/g)).toHaveLength(3);
    expect(sql).toContain("role in ('owner','editor')");
  });

  it("privilégios reafirmados sem abrir papel cliente", () => {
    for (const funcao of funcoes) {
      expect(sql).toContain(`revoke all on function public.${funcao}(`);
      expect(sql).toContain(`grant execute on function public.${funcao}(`);
    }
    expect(sql).not.toMatch(/grant execute[^;]*to (public|anon);/);
    expect(sql).toContain("bucket vtx-project-files precisa ser privado");
    expect(sql).not.toContain("delete from");
    expect(sql).not.toContain("drop table");
    // Correção do revisor: sem confiar em constraint homônima e com
    // RLS/grants/políticas reafirmados sem escrita para o cliente.
    expect(sql).not.toContain("pg_catalog.pg_constraint");
    expect(sql.match(/drop constraint if exists/g)).toHaveLength(6);
    expect(sql.match(/force row level security/g)).toHaveLength(4);
    expect(sql.match(/drop policy if exists/g)).toHaveLength(4);
    expect(sql).toContain("revoke all on table public.vtx_storage_objects");
    expect(sql).toContain("política inesperada nas tabelas vtx_storage");
    expect(sql).not.toMatch(/grant (insert|update|delete|all)[^;]*to authenticated/);
  });
  it("ambiente pré-criado divergente aborta (follow-up do PR #735)", () => {
    for (const trecho of [
      "vtx_storage_projects_quota_positiva",
      "vtx_storage_members_papel",
      "vtx_storage_reservations_status",
      "vtx_storage_objects_sha256_formato",
      "coluna do contrato ausente ou divergente",
      "pk/fk/unique do contrato ausente",
      "grant de tabela/coluna fora do contrato",
      "trigger ou view inesperados",
      "overload inesperado",
      "p.proacl is null",
      "grant de execução fora do contrato",
      "aclexplode(a.attacl)",
    ]) {
      expect(ambiente).toContain(trecho);
    }
    expect(ambiente.match(/drop constraint if exists/g)).toHaveLength(7);
    expect(ambiente).not.toContain("drop table");
    expect(ambiente).not.toContain("delete from");
    expect(ambiente).not.toMatch(/grant [^;]*to (public|anon)/);
  });
  it("dono, defaults, FK e Storage direto abortam (follow-up do PR #743)", () => {
    for (const trecho of [
      "dono fora do contrato",
      "c.relkind <> 'r'",
      "coluna fora do contrato ou identity/generated",
      "default divergente nas tabelas vtx_storage",
      "pg_get_expr(d.adbin, d.adrelid) <> all (e.padroes)",
      "fk do contrato com ação, referência ou deferrable divergente",
      "not k.condeferrable and not k.condeferred",
      "papel cliente com atributo ou filiação administrativa",
      "rolbypassrls",
      "política permissiva de acesso direto do cliente em storage.",
      "bucket_id = ''([^'']+)''",
      "p.permissive = 'permissive'",
    ]) {
      expect(dono).toContain(trecho);
    }
    expect(dono).not.toContain("drop table");
    expect(dono).not.toContain("delete from");
    expect(dono).not.toMatch(/grant [^;]*to (public|anon)/);
  });
  it("expressão invertida, filiação transitiva e collation abortam (follow-up do PR #748)", () => {
    for (const trecho of [
      "collation divergente nas tabelas vtx_storage",
      "a.attcollation <> 0",
      "storage.objects/buckets sem rls ou com dono cliente",
      "not c.relrowsecurity",
      "filiação transitiva administrativa",
      "with recursive alcanca(member, roleid)",
      "política permissiva de acesso direto do cliente em storage.",
      "capturado <> 'vtx-project-files'",
      "fecha = length(expr)",
      "not col.collisdeterministic",
      "collation não determinística nas tabelas do storage",
      "papel alcançável administrativo ou dono",
      "papel.rolbypassrls",
      "when pol.cmd = 'insert' then pol.with_check is not null",
      "c.relkind <> 'r'",
      "pg_catalog.pg_inherits",
      "format_type(a.atttypid, a.atttypmod) <> 'text'",
      "ns.nspowner",
      "db.datdba",
      "else pol.qual is not null",
      "herança, rule, view ou tabela estrangeira",
      "inh.inhparent = c.oid or inh.inhrelid = c.oid",
      "r.rulename <> '_return'",
      "pg_catalog.pg_event_trigger",
      "et.evtowner",
      "t.tgfoid",
      "a.attgenerated <> ''",
      "a.attidentity <> ''",
      "c.relkind = 'f'",
      "função security definer fora do contrato",
      "pr.prosecdef",
      "lower(pr.prosrc)",
      "storage\\s*\\.\\s*(objects|buckets)\\y",
      "(from|join|into|update|table)",
      "search_path=%storage%",
      "corpo_limpo",
      "corpo_norm",
      "corpo_limpo ~ 'u&'",
      "corpo_limpo ~ '\\|\\|'",
      "pg_catalog.pg_depend",
      "d.objid = f.oid",
      "acl.privilege_type = 'execute'",
      "corpo_sem_literal",
      "funcoes_alcancaveis",
      "dblink(_exec)?",
      "f.proacl is null",
      "trigger security definer nas tabelas",
      "not t.tgisinternal",
      "create function pg_temp.vtx154_codigo",
      "drop function pg_temp.vtx154_codigo(text)",
      "pg_temp.vtx154_codigo(prosrc) as codigo",
      "chr(1) || 'lit' || chr(2)",
      "spi_\\w+|dblink\\w*|eval|exec",
      "copy\\y[^;]*\\yprogram\\y",
    ]) {
      expect(storage).toContain(trecho);
    }
    expect(storage).not.toContain("drop table");
    expect(storage).not.toContain("delete from");
    expect(storage).not.toMatch(/grant [^;]*to (public|anon)/);
  });
  it("nome forjado, schema fora de public e executor restante abortam (follow-up do PR #756)", () => {
    for (const trecho of [
      "create function pg_temp.vtx154_codigo2(",
      "drop function pg_temp.vtx154_codigo2(text, text)",
      "pg_temp.vtx154_codigo2(prosrc, linguagem) as codigo",
      "com_escape := procedural or c = 'e'",
      "tag ~ '^[0-9]'",
      "ident ~ '^[a-z0-9_]+$'",
      "am.member = 0",
      "fn.nspname <> 'storage'",
      "not f.contrato",
      "select oid from candidatas where contrato",
      "et.evtfoid",
      "plpy\\s*\\.\\s*(execute_plan|prepare|cursor)",
      "execute_plan|exec_plan|spi\\s*\\.\\s*\\w+",
      "'pg_catalog', 'information_schema', 'pg_toast'",
      "join pg_catalog.pg_language lg",
      "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
      "::pg_catalog.regprocedure",
      "select t.tgfoid",
      "linguagem = 'plr'",
      "linguagem like 'plv8%'",
      "linguagem like 'pllua%'",
      "getattr\\s*\\(\\s*(plpy|pg|spi)",
    ]) {
      expect(restante).toContain(trecho);
    }
    expect(restante).not.toContain("drop table");
    expect(restante).not.toContain("delete from");
    expect(restante).not.toMatch(/grant [^;]*to (public|anon)/);
  });
  it("referência catalogada e demais linguagens abortam (follow-up do PR #782)", () => {
    for (const trecho of [
      "create function pg_temp.vtx154_codigo3(",
      "drop function pg_temp.vtx154_codigo3(text, text)",
      "pg_temp.vtx154_codigo3(prosrc, linguagem) as codigo",
      "'pg_catalog.pg_policy'::pg_catalog.regclass",
      "'pg_catalog.pg_rewrite'::pg_catalog.regclass",
      "'pg_catalog.pg_attrdef'::pg_catalog.regclass",
      "'pg_catalog.pg_constraint'::pg_catalog.regclass",
      "'pg_catalog.pg_class'::pg_catalog.regclass",
      "'pg_catalog.pg_type'::pg_catalog.regclass",
      "'pg_catalog.pg_statistic_ext'::pg_catalog.regclass",
      "'pg_catalog.pg_publication_rel'::pg_catalog.regclass",
      "'pg_catalog.pg_amproc'::pg_catalog.regclass",
      "'pg_catalog.pg_transform'::pg_catalog.regclass",
      "'pg_catalog.pg_ts_dict'::pg_catalog.regclass",
      "'pg_catalog.pg_proc'::pg_catalog.regclass",
      "corpo_original",
      "d.refclassid = 'pg_catalog.pg_proc'::pg_catalog.regclass",
      "pendente text := ''",
      "linguagem not like 'pltcl%'",
      "(eval|exec|system)",
      "(eval|exec|subst|uplevel|spi_",
      "(system|system2|shell)",
      "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
      "select t.tgfoid",
      "am.member = 0",
    ]) {
      expect(referencia).toContain(trecho);
    }
    expect(referencia).not.toContain("drop table");
    expect(referencia).not.toContain("delete from");
    expect(referencia).not.toMatch(/grant [^;]*to (public|anon)/);
  });
  it("referência restante e indireção abortam (follow-up do PR #794)", () => {
    for (const trecho of [
      "create function pg_temp.vtx154_codigo4(",
      "drop function pg_temp.vtx154_codigo4(text, text)",
      "'pg_catalog.pg_aggregate'::pg_catalog.regclass",
      "'pg_catalog.pg_collation'::pg_catalog.regclass",
      "'pg_catalog.pg_language'::pg_catalog.regclass",
      "'pg_catalog.pg_opfamily'::pg_catalog.regclass",
      "'pg_catalog.pg_range'::pg_catalog.regclass",
      "'pg_catalog.pg_ts_config'::pg_catalog.regclass",
      "(instance_eval|class_eval|module_eval",
      "(interp|namespace)",
      "(source|pipe|library|require",
      "(require|loadlib)",
      "'pg_catalog.pg_ts_template'::pg_catalog.regclass",
      "(send|public_send|__send__)",
      "constructor\\s*\\.\\s*constructor",
      "namespace\\s+(inscope|code)",
      "package\\s+require",
      "ctypes",
      "instance_exec|class_exec|module_exec",
      "require_relative",
      "webassembly",
      "(getfenv|setfenv)",
      "(io|file)",
      "pty\\s*\\.\\s*fork|runpy",
      "(after|coroutine)",
      "(call|external)",
      "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
      "am.member = 0",
    ]) {
      expect(indirecao).toContain(trecho);
    }
    expect(indirecao).not.toContain("drop table");
    expect(indirecao).not.toContain("delete from");
    expect(indirecao).not.toMatch(/grant [^;]*to (public|anon)/);
  });
});
