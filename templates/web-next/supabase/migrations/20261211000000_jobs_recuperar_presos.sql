-- VTX-235: recuperar jobs de agente presos em processando (follow-up da VTX-220).
-- Se o worker cai (deploy, crash, OOM), o job fica em processando para sempre.
-- jobs_reivindicar passa a:
--   1. marcar falhou (TIMEOUT: job abandonado) o job em processando com
--      iniciado_em anterior a p_abandonado_antes e tentativas >= p_max_tentativas;
--   2. pegar o mais antigo entre os pendentes e os abandonados com tentativas
--      abaixo do teto, com for update skip locked, e somar uma tentativa.
-- O app passa p_abandonado_antes = agora - 2 x AGENT_TIMEOUT_MS (60 s no padrão),
-- maior que o orçamento do worker (45 s) e o corte da Edge Function (55 s).
-- Sem p_abandonado_antes, o comportamento é o da VTX-220 (só pendentes).
-- jobs_concluir ganha p_tentativas: a conclusão de uma tentativa antiga (worker
-- atrasado cujo job foi retomado) é recusada e não sobrescreve a retomada.
-- RLS e grants da tabela não mudam; EXECUTE continua só para service_role.

drop function if exists public.jobs_reivindicar(timestamptz);

create function public.jobs_reivindicar(
  p_em timestamptz,
  p_abandonado_antes timestamptz default null,
  p_max_tentativas integer default 3
)
returns public.jobs_agente
language plpgsql
security definer
set search_path = pg_catalog, public
as $$
declare
  j public.jobs_agente;
begin
  if p_abandonado_antes is not null then
    update public.jobs_agente
      set status = 'falhou',
          resultado = null,
          erro = 'TIMEOUT: job abandonado',
          concluido_em = clock_timestamp()
      where status = 'processando'
        and iniciado_em < p_abandonado_antes
        and tentativas >= coalesce(p_max_tentativas, 3);
  end if;

  select * into j
  from public.jobs_agente
  where status = 'pendente'
     or (
       p_abandonado_antes is not null
       and status = 'processando'
       and iniciado_em < p_abandonado_antes
       and tentativas < coalesce(p_max_tentativas, 3)
     )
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

drop function if exists public.jobs_concluir(uuid, text, jsonb, text);

create function public.jobs_concluir(
  p_id uuid,
  p_status text,
  p_resultado jsonb default null,
  p_erro text default null,
  p_tentativas integer default null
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
    where id = p_id
      and status = 'processando'
      and (p_tentativas is null or tentativas = p_tentativas)
    returning * into j;
  if not found then
    raise exception 'job % não está em processando nesta tentativa', p_id;
  end if;
  return j;
end;
$$;

revoke all on function public.jobs_reivindicar(timestamptz, timestamptz, integer) from public, anon, authenticated;
revoke all on function public.jobs_concluir(uuid, text, jsonb, text, integer) from public, anon, authenticated;
grant execute on function public.jobs_reivindicar(timestamptz, timestamptz, integer) to service_role;
grant execute on function public.jobs_concluir(uuid, text, jsonb, text, integer) to service_role;
