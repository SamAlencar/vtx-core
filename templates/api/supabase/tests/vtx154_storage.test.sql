begin;
select plan(18);

select ok(to_regclass('public.vtx_storage_projects') is not null, 'projects table exists');
select ok(to_regclass('public.vtx_storage_project_members') is not null, 'project members table exists');
select ok(to_regclass('public.vtx_storage_upload_reservations') is not null, 'upload reservations table exists');
select ok(to_regclass('public.vtx_storage_objects') is not null, 'objects table exists');

select ok((select c.relrowsecurity and c.relforcerowsecurity from pg_class c where c.oid = 'public.vtx_storage_projects'::regclass), 'projects enforce RLS');
select ok((select c.relrowsecurity and c.relforcerowsecurity from pg_class c where c.oid = 'public.vtx_storage_project_members'::regclass), 'members enforce RLS');
select ok((select c.relrowsecurity and c.relforcerowsecurity from pg_class c where c.oid = 'public.vtx_storage_upload_reservations'::regclass), 'reservations enforce RLS');
select ok((select c.relrowsecurity and c.relforcerowsecurity from pg_class c where c.oid = 'public.vtx_storage_objects'::regclass), 'objects enforce RLS');

select ok(exists (select 1 from storage.buckets where id = 'vtx-project-files' and public = false and file_size_limit <= 50000000), 'storage bucket is private and capped at 50 MB');
select ok(exists (select 1 from pg_policies where schemaname='public' and tablename='vtx_storage_projects' and policyname='vtx_storage_projects_member_select'), 'project membership read policy exists');
select ok(exists (select 1 from pg_policies where schemaname='public' and tablename='vtx_storage_project_members' and policyname='vtx_storage_members_self_select'), 'self membership read policy exists');
select ok(exists (select 1 from pg_policies where schemaname='public' and tablename='vtx_storage_upload_reservations' and policyname='vtx_storage_reservations_requester_select'), 'reservation requester policy exists');
select ok(exists (select 1 from pg_policies where schemaname='public' and tablename='vtx_storage_objects' and policyname='vtx_storage_objects_member_select'), 'object membership read policy exists');

select ok(not has_function_privilege('authenticated', 'public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text)', 'EXECUTE'), 'authenticated cannot confirm uploads');
select ok(has_function_privilege('service_role', 'public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text)', 'EXECUTE'), 'service_role can confirm verified uploads');
select ok(has_function_privilege('authenticated', 'public.vtx_storage_reservar_upload(uuid,bigint,interval)', 'EXECUTE'), 'authenticated can request quota reservation');
select ok(has_function_privilege('service_role', 'public.vtx_storage_expirar_reservas_lote(integer)', 'EXECUTE'), 'service_role can expire reservations in batches');
select ok(not has_function_privilege('anon', 'public.vtx_storage_reservar_upload(uuid,bigint,interval)', 'EXECUTE'), 'anonymous role cannot reserve quota');

select * from finish();
rollback;