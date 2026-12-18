-- VTX-154: ambiente pré-criado divergente não passa (parcial nomeada,
-- follow-up do PR #735). Migração aditiva, posterior a
-- 20261217230000; artefato preparatório, aplicar somente após
-- validação em ambiente dev autorizado. Não foi aplicada, não cria
-- conta/bucket/chave e não toca dado real.
--
-- Variantes do mesmo mecanismo da correção do revisor no PR #735,
-- sondadas só com sintético sobre as migrações mescladas: as tabelas
-- nascem com `create table if not exists` (20261215010000), então um
-- ambiente onde elas já existiam divergentes mantinha as constraints
-- inline fracas ou ausentes (cota/uso, papel do membro, status da
-- reserva, cronologia, SHA-256), FK/unique/PK ausentes (a confirmação
-- usa `on conflict (project_id,sha256)`), grant de coluna ou para
-- papel fora do contrato (o `revoke` de tabela da migração anterior
-- não alcança grant de coluna nem papel nomeado), trigger ou view
-- inesperados sobre as tabelas e overload das funções
-- `vtx_storage_*` com outra assinatura escapando dos privilégios
-- reafirmados. Tudo fecha abaixo abortando ou recriando a definição
-- exata, sem aplicar a migração nem tocar dado real.

-- Constraints inline restantes recriadas com nome e definição exata:
-- check fraco homônimo ou sem nome não afrouxa, porque a definição
-- exata vale junto e valida as linhas existentes na transação.
alter table public.vtx_storage_projects
  drop constraint if exists vtx_storage_projects_quota_positiva;
alter table public.vtx_storage_projects
  add constraint vtx_storage_projects_quota_positiva
  check (quota_bytes > 0);
alter table public.vtx_storage_projects
  drop constraint if exists vtx_storage_projects_uso_na_cota;
alter table public.vtx_storage_projects
  add constraint vtx_storage_projects_uso_na_cota
  check (used_bytes >= 0 and used_bytes <= quota_bytes);
alter table public.vtx_storage_project_members
  drop constraint if exists vtx_storage_members_papel;
alter table public.vtx_storage_project_members
  add constraint vtx_storage_members_papel
  check (role in ('owner', 'editor', 'viewer'));
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_status;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_status
  check (status in ('pending', 'committed', 'released'));
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_validade_cronologia;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_validade_cronologia
  check (expires_at > created_at);
alter table public.vtx_storage_upload_reservations
  drop constraint if exists vtx_storage_reservations_conclusao_status;
alter table public.vtx_storage_upload_reservations
  add constraint vtx_storage_reservations_conclusao_status
  check ((status = 'committed') = (completed_at is not null));
alter table public.vtx_storage_objects
  drop constraint if exists vtx_storage_objects_sha256_formato;
alter table public.vtx_storage_objects
  add constraint vtx_storage_objects_sha256_formato
  check (sha256 ~ '^[0-9a-f]{64}$');

-- Estrutura que não se recria pelo nome (PK, FK, unique, tipo e
-- nulidade das colunas do contrato): divergência aborta a migração
-- em vez de seguir sobre tabela pré-criada frouxa.
do $$
declare
  v_esperado text;
begin
  -- Colunas do contrato com tipo exato e not null (completed_at é a
  -- única anulável); coluna ausente ou divergente aborta.
  for v_esperado in
    select format('%s.%s %s', tabela, coluna, tipo)
      from (values
        ('vtx_storage_projects', 'id', 'uuid'),
        ('vtx_storage_projects', 'quota_bytes', 'bigint'),
        ('vtx_storage_projects', 'used_bytes', 'bigint'),
        ('vtx_storage_projects', 'created_at', 'timestamp with time zone'),
        ('vtx_storage_project_members', 'project_id', 'uuid'),
        ('vtx_storage_project_members', 'user_id', 'uuid'),
        ('vtx_storage_project_members', 'role', 'text'),
        ('vtx_storage_project_members', 'created_at', 'timestamp with time zone'),
        ('vtx_storage_upload_reservations', 'id', 'uuid'),
        ('vtx_storage_upload_reservations', 'project_id', 'uuid'),
        ('vtx_storage_upload_reservations', 'requested_by', 'uuid'),
        ('vtx_storage_upload_reservations', 'size_bytes', 'bigint'),
        ('vtx_storage_upload_reservations', 'status', 'text'),
        ('vtx_storage_upload_reservations', 'created_at', 'timestamp with time zone'),
        ('vtx_storage_upload_reservations', 'expires_at', 'timestamp with time zone'),
        ('vtx_storage_objects', 'id', 'uuid'),
        ('vtx_storage_objects', 'project_id', 'uuid'),
        ('vtx_storage_objects', 'reservation_id', 'uuid'),
        ('vtx_storage_objects', 'object_key', 'text'),
        ('vtx_storage_objects', 'sha256', 'text'),
        ('vtx_storage_objects', 'size_bytes', 'bigint'),
        ('vtx_storage_objects', 'content_type', 'text'),
        ('vtx_storage_objects', 'created_at', 'timestamp with time zone')
      ) as e(tabela, coluna, tipo)
     where not exists (
       select 1
         from pg_catalog.pg_attribute a
         join pg_catalog.pg_class c on c.oid = a.attrelid
         join pg_catalog.pg_namespace n on n.oid = c.relnamespace
        where n.nspname = 'public' and c.relname = e.tabela
          and a.attname = e.coluna and a.attnum > 0
          and not a.attisdropped and a.attnotnull
          and pg_catalog.format_type(a.atttypid, a.atttypmod) = e.tipo
     )
  loop
    raise exception 'coluna do contrato ausente ou divergente: %', v_esperado;
  end loop;

  -- PK, FK e unique do contrato, validadas; ausência aborta.
  if exists (
    select 1
      from (values
        ('vtx_storage_projects', 'p', 'id', null, null),
        ('vtx_storage_project_members', 'p', 'project_id,user_id', null, null),
        ('vtx_storage_upload_reservations', 'p', 'id', null, null),
        ('vtx_storage_objects', 'p', 'id', null, null),
        ('vtx_storage_project_members', 'f', 'project_id', 'public', 'vtx_storage_projects'),
        ('vtx_storage_project_members', 'f', 'user_id', 'auth', 'users'),
        ('vtx_storage_upload_reservations', 'f', 'project_id', 'public', 'vtx_storage_projects'),
        ('vtx_storage_upload_reservations', 'f', 'requested_by', 'auth', 'users'),
        ('vtx_storage_objects', 'f', 'project_id', 'public', 'vtx_storage_projects'),
        ('vtx_storage_objects', 'f', 'reservation_id', 'public', 'vtx_storage_upload_reservations'),
        ('vtx_storage_objects', 'u', 'reservation_id', null, null),
        ('vtx_storage_objects', 'u', 'object_key', null, null),
        ('vtx_storage_objects', 'u', 'project_id,sha256', null, null)
      ) as e(tabela, tipo, colunas, ref_schema, ref_tabela)
     where not exists (
       select 1
         from pg_catalog.pg_constraint k
         join pg_catalog.pg_class c on c.oid = k.conrelid
         join pg_catalog.pg_namespace n on n.oid = c.relnamespace
        where n.nspname = 'public' and c.relname = e.tabela
          and k.contype = e.tipo and k.convalidated
          and (
            select pg_catalog.string_agg(a.attname, ',' order by pos.ord)
              from pg_catalog.unnest(k.conkey) with ordinality as pos(attnum, ord)
              join pg_catalog.pg_attribute a
                on a.attrelid = k.conrelid and a.attnum = pos.attnum
          ) = e.colunas
          and (e.ref_tabela is null or exists (
            select 1
              from pg_catalog.pg_class rc
              join pg_catalog.pg_namespace rn on rn.oid = rc.relnamespace
             where rc.oid = k.confrelid
               and rn.nspname = e.ref_schema and rc.relname = e.ref_tabela
          ))
     )
  ) then
    raise exception 'PK/FK/unique do contrato ausente ou não validada nas tabelas vtx_storage';
  end if;

  -- Grant de tabela ou de coluna fora do contrato aborta: só o dono,
  -- papéis administrativos da plataforma e service_role (backend
  -- confiável) têm acesso amplo; authenticated só select; public e
  -- anon, nada. Grant de coluna não é alcançado pelo revoke de
  -- tabela da migração anterior, por isso a conferência é explícita.
  if exists (
    select 1
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      cross join lateral pg_catalog.aclexplode(c.relacl) as acl
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and acl.grantee <> c.relowner
       and not (
         acl.grantee in (
           select oid from pg_catalog.pg_roles
            where rolname in ('postgres', 'supabase_admin', 'service_role')
         )
         or (
           acl.grantee in (
             select oid from pg_catalog.pg_roles where rolname = 'authenticated'
           )
           and acl.privilege_type = 'SELECT'
         )
       )
  ) or exists (
    select 1
      from pg_catalog.pg_attribute a
      join pg_catalog.pg_class c on c.oid = a.attrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      cross join lateral pg_catalog.aclexplode(a.attacl) as acl
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and a.attnum > 0 and not a.attisdropped
       and acl.grantee <> c.relowner
       and not (
         acl.grantee in (
           select oid from pg_catalog.pg_roles
            where rolname in ('postgres', 'supabase_admin', 'service_role')
         )
         or (
           acl.grantee in (
             select oid from pg_catalog.pg_roles where rolname = 'authenticated'
           )
           and acl.privilege_type = 'SELECT'
         )
       )
  ) then
    raise exception 'grant de tabela/coluna fora do contrato nas tabelas vtx_storage';
  end if;

  -- Trigger de usuário ou view sobre as tabelas aborta: nenhum dos
  -- dois faz parte do contrato e ambos podem vazar ou alterar linha
  -- fora das políticas reafirmadas.
  if exists (
    select 1
      from pg_catalog.pg_trigger t
      join pg_catalog.pg_class c on c.oid = t.tgrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'public' and not t.tgisinternal
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
  ) or exists (
    select 1
      from pg_catalog.pg_depend d
      join pg_catalog.pg_rewrite r on r.oid = d.objid
      join pg_catalog.pg_class v on v.oid = r.ev_class
      join pg_catalog.pg_namespace vn on vn.oid = v.relnamespace
      join pg_catalog.pg_class c on c.oid = d.refobjid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and v.relkind in ('v', 'm')
       and vn.nspname not in ('pg_catalog', 'information_schema')
  ) then
    raise exception 'trigger ou view inesperados sobre as tabelas vtx_storage';
  end if;

  -- Overload das funções do contrato com outra assinatura aborta:
  -- os privilégios reafirmados valem só para as cinco assinaturas
  -- exatas; uma sexta função homônima escaparia deles.
  if exists (
    select 1
      from pg_catalog.pg_proc p
      join pg_catalog.pg_namespace n on n.oid = p.pronamespace
     where n.nspname = 'public'
       and p.proname like 'vtx\_storage\_%'
       and (p.proname, pg_catalog.pg_get_function_identity_arguments(p.oid)) not in (
         ('vtx_storage_reservar_upload', 'p_project_id uuid, p_size_bytes bigint, p_ttl interval'),
         ('vtx_storage_confirmar_upload', 'p_reservation_id uuid, p_requested_by uuid, p_object_key text, p_sha256 text, p_verified_size_bytes bigint, p_content_type text'),
         ('vtx_storage_liberar_upload', 'p_reservation_id uuid'),
         ('vtx_storage_expirar_reservas', ''),
         ('vtx_storage_expirar_reservas_lote', 'p_limite integer')
       )
  ) or exists (
    select 1
      from pg_catalog.pg_proc p
      join pg_catalog.pg_namespace n on n.oid = p.pronamespace
     where n.nspname = 'public'
       and p.proname in (
         'vtx_storage_reservar_upload', 'vtx_storage_confirmar_upload',
         'vtx_storage_liberar_upload', 'vtx_storage_expirar_reservas',
         'vtx_storage_expirar_reservas_lote'
       )
       and (
         not p.prosecdef
         or coalesce(p.proconfig, '{}'::text[]) <> array['search_path=pg_catalog']
       )
  ) then
    raise exception 'função vtx_storage divergente ou overload inesperado';
  end if;

  -- Grant de execução fora do contrato aborta, inclusive para
  -- public/anon e para authenticated nas funções do backend.
  -- proacl nulo é o padrão do PostgreSQL (execute para public), por
  -- isso ele também aborta em vez de passar sem linha no aclexplode.
  if exists (
    select 1
      from pg_catalog.pg_proc p
      join pg_catalog.pg_namespace n on n.oid = p.pronamespace
     where n.nspname = 'public' and p.proacl is null
       and p.proname in (
         'vtx_storage_reservar_upload', 'vtx_storage_confirmar_upload',
         'vtx_storage_liberar_upload', 'vtx_storage_expirar_reservas',
         'vtx_storage_expirar_reservas_lote'
       )
  ) or exists (
    select 1
      from pg_catalog.pg_proc p
      join pg_catalog.pg_namespace n on n.oid = p.pronamespace
      cross join lateral pg_catalog.aclexplode(p.proacl) as acl
     where n.nspname = 'public'
       and p.proname in (
         'vtx_storage_reservar_upload', 'vtx_storage_confirmar_upload',
         'vtx_storage_liberar_upload', 'vtx_storage_expirar_reservas',
         'vtx_storage_expirar_reservas_lote'
       )
       and acl.grantee <> p.proowner
       and not (
         acl.grantee in (
           select oid from pg_catalog.pg_roles
            where rolname in ('postgres', 'supabase_admin', 'service_role')
         )
         or (
           acl.grantee in (
             select oid from pg_catalog.pg_roles where rolname = 'authenticated'
           )
           and p.proname in (
             'vtx_storage_reservar_upload', 'vtx_storage_liberar_upload'
           )
         )
       )
  ) then
    raise exception 'grant de execução fora do contrato nas funções vtx_storage';
  end if;
end;
$$;
