-- VTX-216: estado e memória de sessão do agente.
-- execucoes_agente = a sessão (uma conversa com um agente); mensagens_agente =
-- o histórico em ordem. Mesmo padrão da VTX-213: escrita só no servidor
-- (service_role ou RPC security definer com search_path fixo e EXECUTE só
-- para service_role); authenticated só lê as próprias linhas (RLS).

create table if not exists public.execucoes_agente (
  id uuid primary key,
  usuario_id uuid not null references auth.users (id) on delete cascade,
  agente text not null check (length(agente) between 1 and 64),
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now(),
  -- alvo da FK composta: a mensagem só pertence ao dono da sessão.
  unique (id, usuario_id)
);

create index if not exists execucoes_agente_usuario_idx on public.execucoes_agente (usuario_id);

create table if not exists public.mensagens_agente (
  id bigint generated always as identity primary key,
  execucao_id uuid not null,
  usuario_id uuid not null,
  ordem integer not null check (ordem >= 1),
  papel text not null check (papel in ('usuario', 'assistente')),
  texto text not null check (length(texto) <= 32000),
  criado_em timestamptz not null default now(),
  unique (execucao_id, ordem),
  foreign key (execucao_id, usuario_id)
    references public.execucoes_agente (id, usuario_id) on delete cascade
);

alter table public.execucoes_agente enable row level security;
alter table public.mensagens_agente enable row level security;

create policy execucoes_agente_select on public.execucoes_agente
  for select to authenticated
  using (usuario_id = (select auth.uid()));

create policy mensagens_agente_select on public.mensagens_agente
  for select to authenticated
  using (usuario_id = (select auth.uid()));

revoke all on table public.execucoes_agente from public, anon, authenticated;
revoke all on table public.mensagens_agente from public, anon, authenticated;
grant select on table public.execucoes_agente to authenticated;
grant select on table public.mensagens_agente to authenticated;
grant all on table public.execucoes_agente to service_role;
grant all on table public.mensagens_agente to service_role;
grant usage, select on sequence public.mensagens_agente_id_seq to service_role;

-- Abre a sessão se não existir e anexa as mensagens em ordem. Recusa sessão
-- de outro usuário. O "for update" serializa anexos concorrentes na mesma
-- sessão. p_mensagens: [{"papel": "usuario"|"assistente", "texto": "..."}].
-- Devolve a última ordem gravada. O servidor autentica o usuário e passa o
-- id (o service_role não carrega o JWT, então não usa auth.uid()).
create or replace function public.memoria_anexar(
  p_execucao_id uuid,
  p_usuario_id uuid,
  p_agente text,
  p_mensagens jsonb
)
returns integer
language plpgsql
security definer
set search_path = pg_catalog, public
as $$
declare
  dono uuid;
  ultima integer;
  m jsonb;
begin
  if jsonb_typeof(p_mensagens) is distinct from 'array' then
    raise exception 'p_mensagens deve ser um array';
  end if;

  insert into public.execucoes_agente (id, usuario_id, agente)
  values (p_execucao_id, p_usuario_id, p_agente)
  on conflict (id) do nothing;

  select usuario_id into dono
  from public.execucoes_agente
  where id = p_execucao_id
  for update;
  if dono is distinct from p_usuario_id then
    raise exception 'sessão % não pertence ao usuário', p_execucao_id;
  end if;

  select coalesce(max(ordem), 0) into ultima
  from public.mensagens_agente
  where execucao_id = p_execucao_id;

  for m in select * from jsonb_array_elements(p_mensagens) loop
    ultima := ultima + 1;
    insert into public.mensagens_agente (execucao_id, usuario_id, ordem, papel, texto)
    values (p_execucao_id, p_usuario_id, ultima, m ->> 'papel', m ->> 'texto');
  end loop;

  update public.execucoes_agente set atualizado_em = now() where id = p_execucao_id;
  return ultima;
end;
$$;

revoke all on function public.memoria_anexar(uuid, uuid, text, jsonb) from public, anon, authenticated;
grant execute on function public.memoria_anexar(uuid, uuid, text, jsonb) to service_role;
