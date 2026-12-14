-- Exemplo VTX-200: tabela isolada por usuário autenticado.
-- Renomeie tabela/colunas e teste com dois usuários em ambiente local antes de usar.
create table public.registros_usuario (
  id uuid primary key default gen_random_uuid(),
  usuario_id uuid not null references auth.users (id) on delete cascade,
  dados jsonb not null default '{}'::jsonb,
  criado_em timestamptz not null default now()
);
create index registros_usuario_dono_idx on public.registros_usuario (usuario_id);
alter table public.registros_usuario enable row level security;
create policy registros_usuario_proprio on public.registros_usuario
  for all to authenticated
  using (usuario_id = (select auth.uid()))
  with check (usuario_id = (select auth.uid()));
revoke all on table public.registros_usuario from public, anon, authenticated;
grant select, insert, update, delete on table public.registros_usuario to authenticated;
