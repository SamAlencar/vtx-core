-- Só para Postgres puro local (scripts/teste-postgres.sh): imita os papéis do
-- Supabase. Não rode num projeto Supabase, que já tem tudo isto.
do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
  -- Dono das migrações sem superusuário, para a prova não depender de privilégio extra.
  if not exists (select 1 from pg_roles where rolname = 'migrador') then create role migrador login; end if;
end
$$;
grant usage on schema public to anon, authenticated, service_role;
grant create on schema public to migrador;
-- Imita as default privileges do Supabase: tabela nova do public nasce com ALL
-- para os três papéis; a migração precisa revogar.
alter default privileges for role migrador in schema public
  grant all on tables to anon, authenticated, service_role;
