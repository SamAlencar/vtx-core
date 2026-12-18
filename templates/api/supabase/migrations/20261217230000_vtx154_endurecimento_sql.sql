-- VTX-154: endurecimento fail-closed da camada SQL (parcial nomeada).
-- Migração aditiva, posterior a 20261215040000; artefato preparatório,
-- aplicar somente após validação em ambiente dev autorizado. Não foi
-- aplicada, não cria conta/bucket/chave e não toca dado real.
--
-- Lacunas fechadas (sondagem sintética sobre as migrações anteriores):
-- a RPC de reserva aceitava tamanho acima do teto de 50.000.000 bytes
-- do bucket quando chamada direto por authenticated, segurando cota
-- com reserva impossível de confirmar; a confirmação aceitava
-- content-type só pelo comprimento (CR/LF passava) e metadata.size
-- com dígitos sem teto antes da conversão para bigint; as funções
-- SECURITY DEFINER rodavam com public/auth/storage no search_path;
-- a conferência de vínculo não travava a linha do membro (remoção
-- concorrente do vínculo não era serializada com a autorização); e
-- as tabelas não tinham constraint de teto de tamanho, padrão de
-- chave, content-type MIME nem teto de validade da reserva, então
-- escrita direta do backend contornava as RPCs. Correção do revisor
-- independente (PR #735): constraint homônima com definição fraca ou
-- não validada era aceita pelo nome, a chave de objeto podia apontar
-- para outro projeto e RLS/políticas/grants de tabela divergentes
-- não eram reafirmados; tudo isso fecha abaixo sem aplicar a
-- migração nem tocar dado real.

-- Constraints de tabela: a última linha de defesa vale também para
-- escrita direta, não só para quem passa pelas RPCs. Adicionar a
-- constraint valida as linhas existentes; linha fora do padrão
-- aborta a migração em vez de ser aceita em silêncio.
-- Constraint homônima fraca/não validada não vale pelo nome: cada
-- constraint é removida se existir e recriada com a definição
-- exata, validando as linhas existentes na mesma transação.
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_size_teto;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_size_teto
  check (size_bytes between 1 and 50000000);
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_validade_teto;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_validade_teto
  check (expires_at <= created_at + interval '2 hours 15 minutes');
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_conclusao_cronologia;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_conclusao_cronologia
  check (completed_at is null or completed_at >= created_at);
alter table public.vtx_storage_objects
  drop constraint if exists vtx_storage_objects_size_teto;
alter table public.vtx_storage_objects
  add constraint vtx_storage_objects_size_teto
  check (size_bytes between 1 and 50000000);
alter table public.vtx_storage_objects
  drop constraint if exists vtx_storage_objects_content_type_mime;
alter table public.vtx_storage_objects
  add constraint vtx_storage_objects_content_type_mime
  check (
    char_length(content_type) between 1 and 160
    and content_type !~ '[[:cntrl:]]'
    and content_type ~ '^[A-Za-z0-9!#$&^_.+-]+/[A-Za-z0-9!#$&^_.+-]+(; ?[A-Za-z0-9!#$&^_.+-]+=(?:[A-Za-z0-9!#$&^_.+-]+|"[^"\\]{1,64}"))*$'
  );
alter table public.vtx_storage_objects
  drop constraint if exists vtx_storage_objects_object_key_padrao;
alter table public.vtx_storage_objects
  add constraint vtx_storage_objects_object_key_padrao
  check (
    object_key ~ ('^' || project_id::text || '/[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$')
  );

-- Bucket continua privado e com teto por arquivo; se o ambiente
-- divergir, a migração aborta em vez de seguir sobre bucket frouxo.
do $$
begin
 if not exists (
   select 1 from storage.buckets where id = 'vtx-project-files'
     and public = false and file_size_limit between 1 and 50000000
 ) then
   raise exception 'bucket vtx-project-files precisa ser privado e limitar cada arquivo a no máximo 50 MB';
 end if;
end;
$$;

-- RLS, grants e políticas reafirmados (mesmo contrato de
-- 20261215010000): ambiente divergente com RLS desligado, grant de
-- escrita para papel cliente ou política homônima enfraquecida não
-- passa; política inesperada nestas tabelas aborta a migração.
do $$
begin
 if exists (
   select 1 from pg_catalog.pg_policies
    where schemaname = 'public'
      and tablename in (
        'vtx_storage_projects', 'vtx_storage_project_members',
        'vtx_storage_upload_reservations', 'vtx_storage_objects'
      )
      and policyname not in (
        'vtx_storage_projects_member_select',
        'vtx_storage_members_self_select',
        'vtx_storage_reservations_requester_select',
        'vtx_storage_objects_member_select'
      )
 ) then
   raise exception 'política inesperada nas tabelas vtx_storage; revisar antes de aplicar';
 end if;
end;
$$;
alter table public.vtx_storage_projects enable row level security;
alter table public.vtx_storage_projects force row level security;
alter table public.vtx_storage_project_members enable row level security;
alter table public.vtx_storage_project_members force row level security;
alter table public.vtx_storage_upload_reservations enable row level security;
alter table public.vtx_storage_upload_reservations force row level security;
alter table public.vtx_storage_objects enable row level security;
alter table public.vtx_storage_objects force row level security;
revoke all on table public.vtx_storage_projects from public, anon, authenticated;
revoke all on table public.vtx_storage_project_members from public, anon, authenticated;
revoke all on table public.vtx_storage_upload_reservations from public, anon, authenticated;
revoke all on table public.vtx_storage_objects from public, anon, authenticated;
grant select on table public.vtx_storage_projects to authenticated;
grant select on table public.vtx_storage_project_members to authenticated;
grant select on table public.vtx_storage_upload_reservations to authenticated;
grant select on table public.vtx_storage_objects to authenticated;
drop policy if exists vtx_storage_projects_member_select on public.vtx_storage_projects;
create policy vtx_storage_projects_member_select on public.vtx_storage_projects
 for select to authenticated using (exists (
   select 1 from public.vtx_storage_project_members m
   where m.project_id = id and m.user_id = (select auth.uid())
 ));
drop policy if exists vtx_storage_members_self_select on public.vtx_storage_project_members;
create policy vtx_storage_members_self_select on public.vtx_storage_project_members
 for select to authenticated using (user_id = (select auth.uid()));
drop policy if exists vtx_storage_reservations_requester_select on public.vtx_storage_upload_reservations;
create policy vtx_storage_reservations_requester_select on public.vtx_storage_upload_reservations
 for select to authenticated using (
   requested_by = (select auth.uid()) and exists (
     select 1 from public.vtx_storage_project_members m
     where m.project_id = vtx_storage_upload_reservations.project_id and m.user_id = (select auth.uid())
   )
 );
drop policy if exists vtx_storage_objects_member_select on public.vtx_storage_objects;
create policy vtx_storage_objects_member_select on public.vtx_storage_objects
 for select to authenticated using (exists (
   select 1 from public.vtx_storage_project_members m
   where m.project_id = vtx_storage_objects.project_id and m.user_id = (select auth.uid())
 ));

-- Reserva: mesmo contrato de 20261215040000 (2h15, serialização por
-- projeto, soma das reservas vivas), mais teto de tamanho do bucket,
-- projeto obrigatório e trava compartilhada na linha do vínculo para
-- serializar com a remoção concorrente do membro. search_path só
-- pg_catalog: todo nome fora dele vai qualificado no corpo.
create or replace function public.vtx_storage_reservar_upload(
 p_project_id uuid, p_size_bytes bigint, p_ttl interval default interval '2 hours 15 minutes'
) returns uuid language plpgsql security definer
set search_path = pg_catalog as $$
declare
 v_user uuid := auth.uid(); v_quota bigint; v_used bigint; v_reserved bigint; v_id uuid;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 if p_project_id is null then raise exception 'projeto inválido' using errcode = '22023'; end if;
 if p_size_bytes is null or p_size_bytes <= 0 or p_size_bytes > 50000000 then
   raise exception 'tamanho inválido' using errcode = '22023';
 end if;
 if p_ttl is null or p_ttl <= interval '0' or p_ttl > interval '2 hours 15 minutes' then
   raise exception 'validade da reserva deve estar entre 0 e 2 horas e 15 minutos' using errcode = '22023';
 end if;
 perform 1 from public.vtx_storage_project_members m
   where m.project_id = p_project_id and m.user_id = v_user and m.role in ('owner','editor')
   for share;
 if not found then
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

-- Confirmação: mesmo contrato de 20261215010000 (só service_role,
-- hash/tamanho verificados pelo backend, existência no bucket,
-- duplicata por hash sem somar bytes), mais content-type MIME sem
-- controle, tamanho verificado dentro do teto do bucket, dígitos de
-- metadata.size limitados antes da conversão e trava compartilhada
-- no vínculo.
create or replace function public.vtx_storage_confirmar_upload(
 p_reservation_id uuid,
 p_requested_by uuid,
 p_object_key text,
 p_sha256 text,
 p_verified_size_bytes bigint,
 p_content_type text
) returns table (object_id uuid, duplicado boolean)
language plpgsql
security definer
set search_path = pg_catalog
as $$
declare
 v_user uuid := p_requested_by;
 v_project uuid;
 v_size bigint;
 v_status text;
 v_object uuid;
 v_existing_size bigint;
 v_storage_size bigint;
 v_storage_metadata_size text;
begin
 if coalesce(auth.role(), '') <> 'service_role' then
   raise exception 'confirmação exige backend confiável' using errcode = '42501';
 end if;
 if v_user is null then
   raise exception 'solicitante inválido' using errcode = '22023';
 end if;
 if p_sha256 is null or p_sha256 !~ '^[0-9a-f]{64}$' then
   raise exception 'SHA-256 calculado pelo backend inválido' using errcode = '22023';
 end if;
 if p_verified_size_bytes is null or p_verified_size_bytes <= 0
    or p_verified_size_bytes > 50000000 then
   raise exception 'tamanho verificado pelo backend inválido' using errcode = '22023';
 end if;
 if p_content_type is null
    or char_length(p_content_type) not between 1 and 160
    or p_content_type ~ '[[:cntrl:]]'
    or p_content_type !~ '^[A-Za-z0-9!#$&^_.+-]+/[A-Za-z0-9!#$&^_.+-]+(; ?[A-Za-z0-9!#$&^_.+-]+=(?:[A-Za-z0-9!#$&^_.+-]+|"[^"\\]{1,64}"))*$' then
   raise exception 'content-type inválido' using errcode = '22023';
 end if;

 select r.project_id, r.size_bytes, r.status
   into v_project, v_size, v_status
   from public.vtx_storage_upload_reservations r
   where r.id = p_reservation_id and r.requested_by = v_user
   for update;
 if not found then
   raise exception 'reserva inexistente ou não autorizada' using errcode = '42501';
 end if;
 perform 1 from public.vtx_storage_project_members m
   where m.project_id = v_project and m.user_id = v_user and m.role in ('owner','editor')
   for share;
 if not found then
   raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 perform 1 from public.vtx_storage_projects p where p.id = v_project for update;
 if not found then
   raise exception 'projeto inexistente' using errcode = 'P0002';
 end if;
 if v_status <> 'pending' or not exists (
   select 1 from public.vtx_storage_upload_reservations r
   where r.id = p_reservation_id and r.expires_at > now()
 ) then
   raise exception 'reserva não está ativa' using errcode = '55000';
 end if;
 if p_object_key is null
    or p_object_key !~ ('^' || v_project::text || '/[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$') then
   raise exception 'chave deve ser UUID aleatório limitado ao projeto' using errcode = '22023';
 end if;

 -- 50.000.000 tem 8 dígitos: teto de dígitos antes da conversão
 -- evita overflow de bigint com metadata plantado.
 select o.metadata->>'size'
   into v_storage_metadata_size
   from storage.objects o
   where o.bucket_id = 'vtx-project-files' and o.name = p_object_key;
 if not found or v_storage_metadata_size is null or v_storage_metadata_size !~ '^[0-9]{1,8}$' then
   raise exception 'objeto ausente ou tamanho indisponível no Storage' using errcode = 'P0002';
 end if;
 v_storage_size := v_storage_metadata_size::bigint;
 if v_storage_size <> v_size or p_verified_size_bytes <> v_size then
   raise exception 'tamanho do objeto diverge da reserva' using errcode = '23514';
 end if;

 insert into public.vtx_storage_objects(project_id,reservation_id,object_key,sha256,size_bytes,content_type)
 values (v_project,p_reservation_id,p_object_key,p_sha256,v_size,p_content_type)
 on conflict (project_id,sha256) do nothing returning id into v_object;
 if v_object is null then
   select o.id,o.size_bytes into v_object,v_existing_size
     from public.vtx_storage_objects o
     where o.project_id = v_project and o.sha256 = p_sha256;
   if v_existing_size is distinct from v_size then
     raise exception 'mesmo hash com tamanho divergente' using errcode = '23514';
   end if;
   duplicado := true;
 else
   update public.vtx_storage_projects
     set used_bytes = used_bytes + v_size
     where id = v_project;
   duplicado := false;
 end if;
 update public.vtx_storage_upload_reservations
   set status = 'committed', completed_at = now()
   where id = p_reservation_id;
 object_id := v_object;
 return next;
end;
$$;

-- Liberação: mesmo contrato, com trava compartilhada no vínculo.
create or replace function public.vtx_storage_liberar_upload(p_reservation_id uuid)
returns boolean
language plpgsql
security definer
set search_path = pg_catalog
as $$
declare
 v_user uuid := auth.uid();
 v_project uuid;
 v_status text;
begin
 if v_user is null then
   raise exception 'autenticação obrigatória' using errcode = '28000';
 end if;
 select project_id,status into v_project,v_status
   from public.vtx_storage_upload_reservations
   where id = p_reservation_id and requested_by = v_user
   for update;
 if not found then return false; end if;
 perform 1 from public.vtx_storage_project_members
   where project_id = v_project and user_id = v_user and role in ('owner','editor')
   for share;
 if not found then
   raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 if v_status <> 'pending' then return false; end if;
 update public.vtx_storage_upload_reservations
   set status = 'released'
   where id = p_reservation_id;
 return true;
end;
$$;

-- Expiração (integral e em lote): mesmo contrato, search_path só
-- pg_catalog. O lote limitado segue sendo o caminho preferido de
-- manutenção; a integral permanece só para o backend confiável.
create or replace function public.vtx_storage_expirar_reservas()
returns bigint
language plpgsql
security definer
set search_path = pg_catalog
as $$
declare
  v_expiradas bigint;
begin
  if coalesce(auth.role(), '') <> 'service_role' then
    raise exception 'expiração exige backend confiável' using errcode = '42501';
  end if;

  update public.vtx_storage_upload_reservations
     set status = 'released'
   where status = 'pending'
     and expires_at <= now();

  get diagnostics v_expiradas = row_count;
  return v_expiradas;
end;
$$;

create or replace function public.vtx_storage_expirar_reservas_lote(
  p_limite integer default 250
)
returns bigint
language plpgsql
security definer
set search_path = pg_catalog
as $$
declare
  v_expiradas bigint;
begin
  if coalesce(auth.role(), '') <> 'service_role' then
    raise exception 'expiração exige backend confiável' using errcode = '42501';
  end if;

  if p_limite is null or p_limite < 1 or p_limite > 1000 then
    raise exception 'limite do lote deve estar entre 1 e 1000' using errcode = '22023';
  end if;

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

-- Privilégios reafirmados: cliente só reserva/libera a própria
-- reserva; confirmação e expiração só do backend confiável.
revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
revoke all on function public.vtx_storage_liberar_upload(uuid) from public, anon;
grant execute on function public.vtx_storage_liberar_upload(uuid) to authenticated;
revoke all on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text)
  from public, anon, authenticated;
grant execute on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text)
  to service_role;
revoke all on function public.vtx_storage_expirar_reservas() from public, anon, authenticated;
grant execute on function public.vtx_storage_expirar_reservas() to service_role;
revoke all on function public.vtx_storage_expirar_reservas_lote(integer)
  from public, anon, authenticated;
grant execute on function public.vtx_storage_expirar_reservas_lote(integer)
  to service_role;
