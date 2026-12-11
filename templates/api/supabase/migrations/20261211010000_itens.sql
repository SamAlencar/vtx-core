-- VTX-202 recorte 3: persistência do exemplo `itens` em Postgres/Supabase com RLS.
-- Cada linha pertence a um usuário (dono_id = auth.uid()). A API conecta com um
-- papel de login membro de `authenticated`, sem BYPASSRLS, e em cada transação faz
-- `set local role authenticated` e grava o `sub` do usuário em request.jwt.claims.
-- Não use service_role nem superusuário: eles ignoram a RLS.

create table if not exists public.itens (
  id uuid primary key default gen_random_uuid(),
  -- Ordem de criação estável para a paginação por cursor.
  ordem bigint generated always as identity,
  dono_id uuid not null default auth.uid(),
  nome text not null check (char_length(nome) between 3 and 120),
  descricao text check (descricao is null or char_length(descricao) <= 2000),
  criado_em timestamptz not null default now(),
  unique (dono_id, ordem)
);

create table if not exists public.itens_idempotencia (
  dono_id uuid not null default auth.uid(),
  chave text not null check (char_length(chave) between 1 and 200),
  resumo text not null,
  item_id uuid not null references public.itens (id) on delete cascade,
  criado_em timestamptz not null default now(),
  primary key (dono_id, chave)
);

alter table public.itens enable row level security;
alter table public.itens force row level security;
alter table public.itens_idempotencia enable row level security;
alter table public.itens_idempotencia force row level security;

-- Sem acesso anônimo. O dono lê e cria as próprias linhas; não altera nem apaga
-- (a API não tem essas rotas).
revoke all on table public.itens from public, anon, authenticated;
revoke all on table public.itens_idempotencia from public, anon, authenticated;
grant select, insert on table public.itens to authenticated;
grant select, insert on table public.itens_idempotencia to authenticated;

drop policy if exists itens_select_dono on public.itens;
create policy itens_select_dono on public.itens
  for select to authenticated
  using (dono_id = (select auth.uid()));

drop policy if exists itens_insert_dono on public.itens;
create policy itens_insert_dono on public.itens
  for insert to authenticated
  with check (dono_id = (select auth.uid()));

drop policy if exists itens_idempotencia_select_dono on public.itens_idempotencia;
create policy itens_idempotencia_select_dono on public.itens_idempotencia
  for select to authenticated
  using (dono_id = (select auth.uid()));

drop policy if exists itens_idempotencia_insert_dono on public.itens_idempotencia;
create policy itens_idempotencia_insert_dono on public.itens_idempotencia
  for insert to authenticated
  with check (
    dono_id = (select auth.uid())
    and exists (select 1 from public.itens i where i.id = item_id and i.dono_id = (select auth.uid()))
  );
