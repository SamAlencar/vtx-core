-- VTX-154: expiração idempotente de reservas pendentes.
-- Artefato preparatório: aplicar somente após validação em ambiente dev autorizado.
-- Não remove objetos físicos nem altera metadados de arquivos confirmados.

create or replace function public.vtx_storage_expirar_reservas()
returns bigint
language plpgsql
security definer
set search_path = pg_catalog, public, auth
as $$
declare
  v_expiradas bigint;
begin
  -- Rotina de manutenção executada exclusivamente pelo backend confiável.
  if coalesce(auth.role(), '') <> 'service_role' then
    raise exception 'expiração exige backend confiável' using errcode = '42501';
  end if;

  -- UPDATE é atômico e idempotente: chamadas concorrentes só contam linhas
  -- ainda pendentes cujo prazo já venceu. Reservas confirmadas/liberadas ficam intactas.
  update public.vtx_storage_upload_reservations
     set status = 'released'
   where status = 'pending'
     and expires_at <= now();

  get diagnostics v_expiradas = row_count;
  return v_expiradas;
end;
$$;

revoke all on function public.vtx_storage_expirar_reservas() from public, anon, authenticated;
grant execute on function public.vtx_storage_expirar_reservas() to service_role;
