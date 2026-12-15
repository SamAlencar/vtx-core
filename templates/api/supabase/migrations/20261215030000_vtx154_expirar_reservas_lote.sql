-- VTX-154: expiração de reservas pendentes em lotes limitados.
-- Artefato preparatório; aplicar somente após validação em ambiente dev autorizado.
-- Não remove objetos físicos nem altera metadados de arquivos confirmados.

create or replace function public.vtx_storage_expirar_reservas_lote(
  p_limite integer default 250
)
returns bigint
language plpgsql
security definer
set search_path = pg_catalog, public, auth
as $$
declare
  v_expiradas bigint;
begin
  -- Rotina de manutenção exclusivamente servidor-servidor.
  if coalesce(auth.role(), '') <> 'service_role' then
    raise exception 'expiração exige backend confiável' using errcode = '42501';
  end if;

  if p_limite is null or p_limite < 1 or p_limite > 1000 then
    raise exception 'limite do lote deve estar entre 1 e 1000' using errcode = '22023';
  end if;

  -- SKIP LOCKED permite workers concorrentes sem disputar as mesmas reservas.
  -- O limite mantém cada transação de manutenção previsível e repetível.
  with candidatas as (
    select r.id
      from public.vtx_storage_upload_reservations r
     where r.status = 'pending'
       and r.expires_at <= now()
     order by r.expires_at, r.id
     limit p_limite
     for update skip locked
  )
  update public.vtx_storage_upload_reservations r
     set status = 'released'
    from candidatas c
   where r.id = c.id
     and r.status = 'pending';

  get diagnostics v_expiradas = row_count;
  return v_expiradas;
end;
$$;

revoke all on function public.vtx_storage_expirar_reservas_lote(integer)
  from public, anon, authenticated;
grant execute on function public.vtx_storage_expirar_reservas_lote(integer)
  to service_role;
