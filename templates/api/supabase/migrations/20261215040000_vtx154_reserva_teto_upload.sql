-- VTX-154: teto da reserva alinhado ao upload assinado de 2 horas.
-- Decisão de Samuel em 2026-12-15 22:53: teto de upload de 2 horas, que é a
-- validade fixa do createSignedUploadUrl do Supabase, sem revogação individual.
-- A reserva passa a viver no máximo 2h15: as 2h da URL mais 15 minutos de
-- margem para a confirmação confiável (download, SHA-256 e RPC) depois que o
-- upload termina. Antes o teto era 24h, o que segurava cota sem necessidade e
-- desalinhava reserva, expiração e limpeza.
-- Artefato preparatório: aplicar somente após validação em ambiente dev
-- autorizado. Não remove objetos físicos nem altera reservas já confirmadas.

create or replace function public.vtx_storage_reservar_upload(
 p_project_id uuid, p_size_bytes bigint, p_ttl interval default interval '2 hours 15 minutes'
) returns uuid language plpgsql security definer
set search_path = pg_catalog, public, auth as $$
declare
 v_user uuid := auth.uid(); v_quota bigint; v_used bigint; v_reserved bigint; v_id uuid;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 if p_size_bytes is null or p_size_bytes <= 0 then raise exception 'tamanho inválido' using errcode = '22023'; end if;
 if p_ttl is null or p_ttl <= interval '0' or p_ttl > interval '2 hours 15 minutes' then
   raise exception 'validade da reserva deve estar entre 0 e 2 horas e 15 minutos' using errcode = '22023';
 end if;
 if not exists (select 1 from public.vtx_storage_project_members m
   where m.project_id = p_project_id and m.user_id = v_user and m.role in ('owner','editor')) then
   raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 select quota_bytes, used_bytes into v_quota, v_used
   from public.vtx_storage_projects where id = p_project_id for update;
 if not found then raise exception 'projeto inexistente' using errcode = 'P0002'; end if;
 select coalesce(sum(size_bytes),0) into v_reserved
   from public.vtx_storage_upload_reservations
   where project_id = p_project_id and status = 'pending' and expires_at > now();
 if v_used + v_reserved + p_size_bytes > v_quota then
   raise exception 'cota de armazenamento excedida' using errcode = '23514';
 end if;
 insert into public.vtx_storage_upload_reservations(project_id, requested_by, size_bytes, expires_at)
 values (p_project_id, v_user, p_size_bytes, now() + p_ttl) returning id into v_id;
 return v_id;
end;
$$;

revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
