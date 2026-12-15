-- VTX-154: persistência de metadados e reservas de upload no Supabase Free.
-- Migração versionada; não aplicar automaticamente em produção.
-- Memberships são provisionados apenas pelo backend confiável.

create table if not exists public.vtx_storage_projects (
  id uuid primary key,
  quota_bytes bigint not null check (quota_bytes > 0),
  used_bytes bigint not null default 0 check (used_bytes >= 0 and used_bytes <= quota_bytes),
  created_at timestamptz not null default now()
);
create table if not exists public.vtx_storage_project_members (
  project_id uuid not null references public.vtx_storage_projects(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('owner', 'editor', 'viewer')),
  created_at timestamptz not null default now(),
  primary key (project_id, user_id)
);
create table if not exists public.vtx_storage_upload_reservations (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.vtx_storage_projects(id) on delete cascade,
  requested_by uuid not null references auth.users(id) on delete restrict,
  size_bytes bigint not null check (size_bytes > 0),
  status text not null default 'pending' check (status in ('pending', 'committed', 'released')),
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  completed_at timestamptz,
  check (expires_at > created_at),
  check ((status = 'committed') = (completed_at is not null))
);
create index if not exists vtx_storage_reservations_active_idx
  on public.vtx_storage_upload_reservations (project_id, expires_at) where status = 'pending';
create table if not exists public.vtx_storage_objects (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.vtx_storage_projects(id) on delete cascade,
  reservation_id uuid not null unique references public.vtx_storage_upload_reservations(id) on delete restrict,
  object_key text not null unique,
  sha256 text not null check (sha256 ~ '^[0-9a-f]{64}$'),
  size_bytes bigint not null check (size_bytes > 0),
  content_type text not null check (char_length(content_type) between 1 and 160),
  created_at timestamptz not null default now(),
  unique (project_id, sha256)
);
create index if not exists vtx_storage_objects_project_created_idx
  on public.vtx_storage_objects (project_id, created_at desc);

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

create policy vtx_storage_projects_member_select on public.vtx_storage_projects
 for select to authenticated using (exists (
   select 1 from public.vtx_storage_project_members m
   where m.project_id = id and m.user_id = (select auth.uid())
 ));
create policy vtx_storage_members_self_select on public.vtx_storage_project_members
 for select to authenticated using (user_id = (select auth.uid()));
create policy vtx_storage_reservations_requester_select on public.vtx_storage_upload_reservations
 for select to authenticated using (
   requested_by = (select auth.uid()) and exists (
     select 1 from public.vtx_storage_project_members m
     where m.project_id = vtx_storage_upload_reservations.project_id and m.user_id = (select auth.uid())
   )
 );
create policy vtx_storage_objects_member_select on public.vtx_storage_objects
 for select to authenticated using (exists (
   select 1 from public.vtx_storage_project_members m
   where m.project_id = vtx_storage_objects.project_id and m.user_id = (select auth.uid())
 ));

-- Bucket privado. Upload direto por authenticated não é concedido: a API reserva
-- a cota e só então emite URL assinada após autorizar o usuário.
insert into storage.buckets (id, name, public, file_size_limit)
values ('vtx-project-files', 'vtx-project-files', false, 50000000)
on conflict (id) do nothing;
do $$
begin
 if not exists (
   select 1 from storage.buckets where id = 'vtx-project-files'
     and public = false and file_size_limit is not null and file_size_limit <= 50000000
 ) then
   raise exception 'bucket vtx-project-files precisa ser privado e limitar cada arquivo a no máximo 50 MB';
 end if;
end
$$;

create or replace function public.vtx_storage_reservar_upload(
 p_project_id uuid, p_size_bytes bigint, p_ttl interval default interval '2 hours'
) returns uuid language plpgsql security definer
set search_path = pg_catalog, public, auth as $$
declare
 v_user uuid := auth.uid(); v_quota bigint; v_used bigint; v_reserved bigint; v_id uuid;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 if p_size_bytes is null or p_size_bytes <= 0 then raise exception 'tamanho inválido' using errcode = '22023'; end if;
 if p_ttl is null or p_ttl <= interval '0' or p_ttl > interval '24 hours' then
   raise exception 'validade da reserva deve estar entre 0 e 24 horas' using errcode = '22023';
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

drop function if exists public.vtx_storage_confirmar_upload(uuid,text,text,text);

create or replace function public.vtx_storage_confirmar_upload(
 p_reservation_id uuid, p_requested_by uuid, p_object_key text,
 p_sha256 text, p_verified_size_bytes bigint, p_content_type text
) returns table (object_id uuid, duplicado boolean)
language plpgsql security definer set search_path = pg_catalog, public, auth, storage as $
declare
 v_user uuid := p_requested_by; v_project uuid; v_size bigint; v_status text;
 v_object uuid; v_existing_size bigint; v_storage_size bigint;
begin
 -- Único chamador permitido: backend com service_role. O cliente authenticated
 -- nunca recebe EXECUTE; o backend baixa o objeto e calcula SHA-256 sobre os bytes.
 if coalesce(auth.role(), '') <> 'service_role' then
   raise exception 'confirmação exige backend confiável' using errcode = '42501';
 end if;
 if v_user is null then raise exception 'solicitante inválido' using errcode = '22023'; end if;
 if p_sha256 is null or p_sha256 !~ '^[0-9a-f]{64}$' then raise exception 'SHA-256 inválido' using errcode = '22023'; end if;
 if p_content_type is null or char_length(p_content_type) not between 1 and 160 then
   raise exception 'content-type inválido' using errcode = '22023';
 end if;
 select project_id into v_project from public.vtx_storage_upload_reservations
   where id = p_reservation_id and requested_by = v_user;
 if not found then raise exception 'reserva inexistente ou não autorizada' using errcode = '42501'; end if;
 if not exists (select 1 from public.vtx_storage_project_members
   where project_id = v_project and user_id = v_user and role in ('owner','editor')) then
   raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 perform 1 from public.vtx_storage_projects where id = v_project for update;
 select size_bytes, status into v_size, v_status
   from public.vtx_storage_upload_reservations where id = p_reservation_id for update;
 if v_status <> 'pending' or not exists (
   select 1 from public.vtx_storage_upload_reservations where id = p_reservation_id and expires_at > now()
 ) then raise exception 'reserva não está ativa' using errcode = '55000'; end if;
 if p_object_key is null or p_object_key !~ ('^' || v_project::text || '/[0-9a-f-]{36}
 insert into public.vtx_storage_objects(project_id,reservation_id,object_key,sha256,size_bytes,content_type)
 values (v_project,p_reservation_id,p_object_key,p_sha256,v_size,p_content_type)
 on conflict (project_id,sha256) do nothing returning id into v_object;
 if v_object is null then
   select id,size_bytes into v_object,v_existing_size from public.vtx_storage_objects
    where project_id = v_project and sha256 = p_sha256;
   if v_existing_size <> v_size then raise exception 'mesmo hash com tamanho divergente' using errcode = '23514'; end if;
   duplicado := true;
 else
   update public.vtx_storage_projects set used_bytes = used_bytes + v_size where id = v_project;
   duplicado := false;
 end if;
 update public.vtx_storage_upload_reservations set status = 'committed', completed_at = now()
  where id = p_reservation_id;
 object_id := v_object;
 return next;
end;
$$;

create or replace function public.vtx_storage_liberar_upload(p_reservation_id uuid)
returns boolean language plpgsql security definer set search_path = pg_catalog, public, auth as $$
declare v_user uuid := auth.uid(); v_project uuid; v_status text;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 select project_id,status into v_project,v_status from public.vtx_storage_upload_reservations
  where id = p_reservation_id and requested_by = v_user for update;
 if not found then return false; end if;
 if not exists (select 1 from public.vtx_storage_project_members
  where project_id = v_project and user_id = v_user and role in ('owner','editor')) then
  raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 if v_status <> 'pending' then return false; end if;
 update public.vtx_storage_upload_reservations set status = 'released' where id = p_reservation_id;
 return true;
end;
$$;

revoke all on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) from public, anon, authenticated;
revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
revoke all on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) from public, anon, authenticated;
revoke all on function public.vtx_storage_liberar_upload(uuid) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
grant execute on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) to service_role;
-- Confirmação exclusivamente servidor-servidor: service_role nunca vai ao cliente.
grant execute on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) to service_role;
grant execute on function public.vtx_storage_liberar_upload(uuid) to authenticated;
revoke all on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) from public, anon, authenticated;
grant execute on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) to service_role;
) then
   raise exception 'chave deve ser aleatória e limitada ao projeto' using errcode = '22023';
 end if;
 -- A linha em storage.objects comprova existência no bucket esperado e o tamanho
 -- persistido pelo Storage. O hash é calculado pelo backend sobre o corpo baixado.
 select (o.metadata->>'size')::bigint into v_storage_size
   from storage.objects o
   where o.bucket_id = 'vtx-project-files' and o.name = p_object_key
     and coalesce(o.metadata->>'size', '') ~ '^[0-9]+
 insert into public.vtx_storage_objects(project_id,reservation_id,object_key,sha256,size_bytes,content_type)
 values (v_project,p_reservation_id,p_object_key,p_sha256,v_size,p_content_type)
 on conflict (project_id,sha256) do nothing returning id into v_object;
 if v_object is null then
   select id,size_bytes into v_object,v_existing_size from public.vtx_storage_objects
    where project_id = v_project and sha256 = p_sha256;
   if v_existing_size <> v_size then raise exception 'mesmo hash com tamanho divergente' using errcode = '23514'; end if;
   duplicado := true;
 else
   update public.vtx_storage_projects set used_bytes = used_bytes + v_size where id = v_project;
   duplicado := false;
 end if;
 update public.vtx_storage_upload_reservations set status = 'committed', completed_at = now()
  where id = p_reservation_id;
 object_id := v_object;
 return next;
end;
$$;

create or replace function public.vtx_storage_liberar_upload(p_reservation_id uuid)
returns boolean language plpgsql security definer set search_path = pg_catalog, public, auth as $$
declare v_user uuid := auth.uid(); v_project uuid; v_status text;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 select project_id,status into v_project,v_status from public.vtx_storage_upload_reservations
  where id = p_reservation_id and requested_by = v_user for update;
 if not found then return false; end if;
 if not exists (select 1 from public.vtx_storage_project_members
  where project_id = v_project and user_id = v_user and role in ('owner','editor')) then
  raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 if v_status <> 'pending' then return false; end if;
 update public.vtx_storage_upload_reservations set status = 'released' where id = p_reservation_id;
 return true;
end;
$$;

revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
revoke all on function public.vtx_storage_confirmar_upload(uuid,text,text,text) from public, anon;
revoke all on function public.vtx_storage_liberar_upload(uuid) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
grant execute on function public.vtx_storage_liberar_upload(uuid) to authenticated;
;
 if not found then raise exception 'objeto ausente ou tamanho indisponível no Storage' using errcode = 'P0002'; end if;
 if v_storage_size <> v_size or p_verified_size_bytes <> v_size then
   raise exception 'tamanho do objeto diverge da reserva' using errcode = '23514';
 end if;
 if p_sha256 is null or p_sha256 !~ '^[0-9a-f]{64}
 insert into public.vtx_storage_objects(project_id,reservation_id,object_key,sha256,size_bytes,content_type)
 values (v_project,p_reservation_id,p_object_key,p_sha256,v_size,p_content_type)
 on conflict (project_id,sha256) do nothing returning id into v_object;
 if v_object is null then
   select id,size_bytes into v_object,v_existing_size from public.vtx_storage_objects
    where project_id = v_project and sha256 = p_sha256;
   if v_existing_size <> v_size then raise exception 'mesmo hash com tamanho divergente' using errcode = '23514'; end if;
   duplicado := true;
 else
   update public.vtx_storage_projects set used_bytes = used_bytes + v_size where id = v_project;
   duplicado := false;
 end if;
 update public.vtx_storage_upload_reservations set status = 'committed', completed_at = now()
  where id = p_reservation_id;
 object_id := v_object;
 return next;
end;
$$;

create or replace function public.vtx_storage_liberar_upload(p_reservation_id uuid)
returns boolean language plpgsql security definer set search_path = pg_catalog, public, auth as $$
declare v_user uuid := auth.uid(); v_project uuid; v_status text;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 select project_id,status into v_project,v_status from public.vtx_storage_upload_reservations
  where id = p_reservation_id and requested_by = v_user for update;
 if not found then return false; end if;
 if not exists (select 1 from public.vtx_storage_project_members
  where project_id = v_project and user_id = v_user and role in ('owner','editor')) then
  raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 if v_status <> 'pending' then return false; end if;
 update public.vtx_storage_upload_reservations set status = 'released' where id = p_reservation_id;
 return true;
end;
$$;

revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
revoke all on function public.vtx_storage_confirmar_upload(uuid,text,text,text) from public, anon;
revoke all on function public.vtx_storage_liberar_upload(uuid) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
grant execute on function public.vtx_storage_liberar_upload(uuid) to authenticated;
 then
   raise exception 'SHA-256 calculado pelo backend inválido' using errcode = '22023';
 end if;
 insert into public.vtx_storage_objects(project_id,reservation_id,object_key,sha256,size_bytes,content_type)
 values (v_project,p_reservation_id,p_object_key,p_sha256,v_size,p_content_type)
 on conflict (project_id,sha256) do nothing returning id into v_object;
 if v_object is null then
   select id,size_bytes into v_object,v_existing_size from public.vtx_storage_objects
    where project_id = v_project and sha256 = p_sha256;
   if v_existing_size <> v_size then raise exception 'mesmo hash com tamanho divergente' using errcode = '23514'; end if;
   duplicado := true;
 else
   update public.vtx_storage_projects set used_bytes = used_bytes + v_size where id = v_project;
   duplicado := false;
 end if;
 update public.vtx_storage_upload_reservations set status = 'committed', completed_at = now()
  where id = p_reservation_id;
 object_id := v_object;
 return next;
end;
$$;

create or replace function public.vtx_storage_liberar_upload(p_reservation_id uuid)
returns boolean language plpgsql security definer set search_path = pg_catalog, public, auth as $$
declare v_user uuid := auth.uid(); v_project uuid; v_status text;
begin
 if v_user is null then raise exception 'autenticação obrigatória' using errcode = '28000'; end if;
 select project_id,status into v_project,v_status from public.vtx_storage_upload_reservations
  where id = p_reservation_id and requested_by = v_user for update;
 if not found then return false; end if;
 if not exists (select 1 from public.vtx_storage_project_members
  where project_id = v_project and user_id = v_user and role in ('owner','editor')) then
  raise exception 'projeto não autorizado' using errcode = '42501';
 end if;
 if v_status <> 'pending' then return false; end if;
 update public.vtx_storage_upload_reservations set status = 'released' where id = p_reservation_id;
 return true;
end;
$$;

revoke all on function public.vtx_storage_reservar_upload(uuid,bigint,interval) from public, anon;
revoke all on function public.vtx_storage_confirmar_upload(uuid,text,text,text) from public, anon;
revoke all on function public.vtx_storage_liberar_upload(uuid) from public, anon;
grant execute on function public.vtx_storage_reservar_upload(uuid,bigint,interval) to authenticated;
grant execute on function public.vtx_storage_liberar_upload(uuid) to authenticated;
