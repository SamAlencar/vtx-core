-- VTX-220: padrão assíncrono de consumo de agente (fila de jobs).
-- A rota cria o job (service_role), o worker reivindica com
-- "for update skip locked" (dois workers nunca pegam o mesmo job) e conclui.
-- A UI consulta o status pela rota GET ou direto no Supabase: authenticated
-- só lê os próprios jobs (RLS); escrita só no servidor, como na VTX-213.

create table if not exists public.jobs_agente (
  id uuid primary key,
  usuario_id uuid not null references auth.users (id) on delete cascade,
  agente text not null check (length(agente) between 1 and 64),
  entrada jsonb not null,
  status text not null default 'pendente'
    check (status in ('pendente', 'processando', 'concluido', 'falhou')),
  resultado jsonb,
  erro text,
  tentativas integer not null default 0,
  criado_em timestamptz not null default now(),
  iniciado_em timestamptz,
  concluido_em timestamptz
);

create index if not exists jobs_agente_pendentes_idx
  on public.jobs_agente (criado_em) where status = 'pendente';
create index if not exists jobs_agente_usuario_idx on public.jobs_agente (usuario_id);

alter table public.jobs_agente enable row level security;

create policy jobs_agente_select on public.jobs_agente
  for select to authenticated
  using (usuario_id = (select auth.uid()));

revoke all on table public.jobs_agente from public, anon, authenticated;
grant select on table public.jobs_agente to authenticated;
grant all on table public.jobs_agente to service_role;

-- Pega o job pendente mais antigo e o marca processando. Devolve o composto
-- (linha toda nula se não houver; o cliente checa id, como em acaoDaRpc).
create or replace function public.jobs_reivindicar(p_em timestamptz)
returns public.jobs_agente
language plpgsql
security definer
set search_path = pg_catalog, public
as $$
declare
  j public.jobs_agente;
begin
  select * into j
  from public.jobs_agente
  where status = 'pendente'
  order by criado_em, id
  limit 1
  for update skip locked;
  if not found then
    return null;
  end if;
  update public.jobs_agente
    set status = 'processando', iniciado_em = p_em, tentativas = tentativas + 1
    where id = j.id
    returning * into j;
  return j;
end;
$$;

create or replace function public.jobs_concluir(
  p_id uuid,
  p_status text,
  p_resultado jsonb default null,
  p_erro text default null
)
returns public.jobs_agente
language plpgsql
security definer
set search_path = pg_catalog, public
as $$
declare
  j public.jobs_agente;
begin
  if p_status not in ('concluido', 'falhou') then
    raise exception 'desfecho inválido: %', p_status;
  end if;
  update public.jobs_agente
    set status = p_status,
        resultado = case when p_status = 'concluido' then p_resultado else null end,
        erro = case when p_status = 'falhou' then p_erro else null end,
        concluido_em = clock_timestamp()
    where id = p_id and status = 'processando'
    returning * into j;
  if not found then
    raise exception 'job % não está em processando', p_id;
  end if;
  return j;
end;
$$;

revoke all on function public.jobs_reivindicar(timestamptz) from public, anon, authenticated;
revoke all on function public.jobs_concluir(uuid, text, jsonb, text) from public, anon, authenticated;
grant execute on function public.jobs_reivindicar(timestamptz) to service_role;
grant execute on function public.jobs_concluir(uuid, text, jsonb, text) to service_role;
