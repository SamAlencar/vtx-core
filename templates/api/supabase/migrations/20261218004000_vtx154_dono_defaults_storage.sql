-- VTX-154: dono, defaults, FK e política direta do Storage fora do
-- contrato abortam (parcial nomeada, follow-up do PR #743). Migração
-- aditiva, posterior a 20261218001000; artefato preparatório, aplicar
-- somente após validação em ambiente dev autorizado. Não foi
-- aplicada, não cria conta/bucket/chave e não toca dado real.
--
-- Variantes do mesmo mecanismo do ambiente pré-criado divergente,
-- sondadas só com sintético sobre as migrações mescladas: a
-- conferência de grants de 20261218001000 isenta o dono da tabela e
-- da função sem conferir quem ele é — tabela ou função pertencente a
-- papel cliente (anon/authenticated ou papel que eles alcançam) pode
-- ser alterada por esse papel (desligar RLS, trocar o corpo da
-- função SECURITY DEFINER, conceder execute a anon) por fora de
-- todas as reafirmações. Coluna fora do contrato era exposta pelo
-- grant de select de authenticated e coluna identity/generated
-- mudava a escrita; default divergente nascia com a reserva já
-- committed, uso pré-carregado ou id fixo/previsível, porque a RPC
-- confia nos defaults de status/id/created_at; FK existente podia
-- divergir na ação de delete/update, na coluna referenciada ou ser
-- deferrable, adiando a integridade para o fim da transação; papel
-- cliente com bypassrls/superuser ou membro de
-- postgres/supabase_admin/service_role escapava das políticas; e
-- política permissiva direta em storage.objects para papel cliente
-- (upload/download/delete sem reserva, cota nem URL assinada) nunca
-- era conferida, embora o contrato seja acesso só pelo backend.
-- Tudo fecha abaixo abortando, sem aplicar a migração nem tocar
-- dado real e sem sobrebloquear o ambiente do contrato: dono
-- postgres/supabase_admin, defaults e colunas exatos de
-- 20261215010000, FK com a ação original e política do Storage
-- provadamente restrita a outro bucket seguem aceitos.

do $$
declare
  pol record;
  expr text;
  padrao text;
  restrita boolean;
begin
  -- Tabelas ordinárias, persistentes e de dono administrativo:
  -- particionada/estrangeira/view, temporária/unlogged ou dono
  -- cliente abortam. O dono é isento na conferência de grants da
  -- migração anterior, por isso ele precisa ser conferido aqui.
  if exists (
    select 1
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_roles dono on dono.oid = c.relowner
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and (
         c.relkind <> 'r' or c.relpersistence <> 'p'
         or dono.rolname not in ('postgres', 'supabase_admin')
       )
  ) or exists (
    select 1
      from pg_catalog.pg_proc p
      join pg_catalog.pg_namespace n on n.oid = p.pronamespace
      join pg_catalog.pg_roles dono on dono.oid = p.proowner
     where n.nspname = 'public'
       and p.proname in (
         'vtx_storage_reservar_upload', 'vtx_storage_confirmar_upload',
         'vtx_storage_liberar_upload', 'vtx_storage_expirar_reservas',
         'vtx_storage_expirar_reservas_lote'
       )
       and dono.rolname not in ('postgres', 'supabase_admin')
  ) then
    raise exception 'tabela ou função vtx_storage com tipo, persistência ou dono fora do contrato';
  end if;

  -- Nenhuma coluna fora do contrato (o select de authenticated a
  -- exporia) e nenhuma coluna identity/generated mudando a escrita
  -- que as RPCs fazem.
  if exists (
    select 1
      from pg_catalog.pg_attribute a
      join pg_catalog.pg_class c on c.oid = a.attrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and a.attnum > 0 and not a.attisdropped
       and (
         (c.relname, a.attname) not in (
           ('vtx_storage_projects', 'id'),
           ('vtx_storage_projects', 'quota_bytes'),
           ('vtx_storage_projects', 'used_bytes'),
           ('vtx_storage_projects', 'created_at'),
           ('vtx_storage_project_members', 'project_id'),
           ('vtx_storage_project_members', 'user_id'),
           ('vtx_storage_project_members', 'role'),
           ('vtx_storage_project_members', 'created_at'),
           ('vtx_storage_upload_reservations', 'id'),
           ('vtx_storage_upload_reservations', 'project_id'),
           ('vtx_storage_upload_reservations', 'requested_by'),
           ('vtx_storage_upload_reservations', 'size_bytes'),
           ('vtx_storage_upload_reservations', 'status'),
           ('vtx_storage_upload_reservations', 'created_at'),
           ('vtx_storage_upload_reservations', 'expires_at'),
           ('vtx_storage_upload_reservations', 'completed_at'),
           ('vtx_storage_objects', 'id'),
           ('vtx_storage_objects', 'project_id'),
           ('vtx_storage_objects', 'reservation_id'),
           ('vtx_storage_objects', 'object_key'),
           ('vtx_storage_objects', 'sha256'),
           ('vtx_storage_objects', 'size_bytes'),
           ('vtx_storage_objects', 'content_type'),
           ('vtx_storage_objects', 'created_at')
         )
         or a.attidentity <> '' or a.attgenerated <> ''
       )
  ) then
    raise exception 'coluna fora do contrato ou identity/generated nas tabelas vtx_storage';
  end if;

  -- Defaults exatos de 20261215010000 (grafias equivalentes do
  -- deparse aceitas): reserva nascendo committed, uso pré-carregado,
  -- id fixo ou created_at plantado abortam; coluna sem default no
  -- contrato não pode ganhar um.
  if exists (
    select 1
      from (values
        ('vtx_storage_projects', 'id', null::text[]),
        ('vtx_storage_projects', 'quota_bytes', null::text[]),
        ('vtx_storage_projects', 'used_bytes', array['0', '(0)::bigint']),
        ('vtx_storage_projects', 'created_at', array['now()']),
        ('vtx_storage_project_members', 'project_id', null::text[]),
        ('vtx_storage_project_members', 'user_id', null::text[]),
        ('vtx_storage_project_members', 'role', null::text[]),
        ('vtx_storage_project_members', 'created_at', array['now()']),
        ('vtx_storage_upload_reservations', 'id',
          array['gen_random_uuid()', 'extensions.gen_random_uuid()']),
        ('vtx_storage_upload_reservations', 'project_id', null::text[]),
        ('vtx_storage_upload_reservations', 'requested_by', null::text[]),
        ('vtx_storage_upload_reservations', 'size_bytes', null::text[]),
        ('vtx_storage_upload_reservations', 'status',
          array['''pending''::text', '''pending''']),
        ('vtx_storage_upload_reservations', 'created_at', array['now()']),
        ('vtx_storage_upload_reservations', 'expires_at', null::text[]),
        ('vtx_storage_upload_reservations', 'completed_at', null::text[]),
        ('vtx_storage_objects', 'id',
          array['gen_random_uuid()', 'extensions.gen_random_uuid()']),
        ('vtx_storage_objects', 'project_id', null::text[]),
        ('vtx_storage_objects', 'reservation_id', null::text[]),
        ('vtx_storage_objects', 'object_key', null::text[]),
        ('vtx_storage_objects', 'sha256', null::text[]),
        ('vtx_storage_objects', 'size_bytes', null::text[]),
        ('vtx_storage_objects', 'content_type', null::text[]),
        ('vtx_storage_objects', 'created_at', array['now()'])
      ) as e(tabela, coluna, padroes)
      join pg_catalog.pg_class c on c.relname = e.tabela
      join pg_catalog.pg_namespace n
        on n.oid = c.relnamespace and n.nspname = 'public'
      join pg_catalog.pg_attribute a
        on a.attrelid = c.oid and a.attname = e.coluna
       and a.attnum > 0 and not a.attisdropped
      left join pg_catalog.pg_attrdef d
        on d.adrelid = c.oid and d.adnum = a.attnum
     where (e.padroes is null and d.adbin is not null)
        or (
          e.padroes is not null
          and (
            d.adbin is null
            or pg_catalog.pg_get_expr(d.adbin, d.adrelid) <> all (e.padroes)
          )
        )
  ) then
    raise exception 'default divergente nas tabelas vtx_storage';
  end if;

  -- FK do contrato com coluna, referência, ação de delete/update e
  -- imediatez exatas: FK deferrable ou com ação divergente aborta.
  if exists (
    select 1
      from (values
        ('vtx_storage_project_members', 'project_id',
          'public', 'vtx_storage_projects', 'c'),
        ('vtx_storage_project_members', 'user_id',
          'auth', 'users', 'c'),
        ('vtx_storage_upload_reservations', 'project_id',
          'public', 'vtx_storage_projects', 'c'),
        ('vtx_storage_upload_reservations', 'requested_by',
          'auth', 'users', 'r'),
        ('vtx_storage_objects', 'project_id',
          'public', 'vtx_storage_projects', 'c'),
        ('vtx_storage_objects', 'reservation_id',
          'public', 'vtx_storage_upload_reservations', 'r')
      ) as e(tabela, coluna, ref_schema, ref_tabela, acao_delete)
     where not exists (
       select 1
         from pg_catalog.pg_constraint k
         join pg_catalog.pg_class c on c.oid = k.conrelid
         join pg_catalog.pg_namespace n on n.oid = c.relnamespace
        where n.nspname = 'public' and c.relname = e.tabela
          and k.contype = 'f' and k.convalidated
          and not k.condeferrable and not k.condeferred
          and k.confdeltype = e.acao_delete and k.confupdtype = 'a'
          and (
            select pg_catalog.string_agg(a.attname, ',' order by pos.ord)
              from pg_catalog.unnest(k.conkey)
                with ordinality as pos(attnum, ord)
              join pg_catalog.pg_attribute a
                on a.attrelid = k.conrelid and a.attnum = pos.attnum
          ) = e.coluna
          and exists (
            select 1
              from pg_catalog.pg_class rc
              join pg_catalog.pg_namespace rn on rn.oid = rc.relnamespace
             where rc.oid = k.confrelid
               and rn.nspname = e.ref_schema and rc.relname = e.ref_tabela
          )
          and (
            select pg_catalog.string_agg(a.attname, ',' order by pos.ord)
              from pg_catalog.unnest(k.confkey)
                with ordinality as pos(attnum, ord)
              join pg_catalog.pg_attribute a
                on a.attrelid = k.confrelid and a.attnum = pos.attnum
          ) = 'id'
     )
  ) then
    raise exception 'FK do contrato com ação, referência ou deferrable divergente nas tabelas vtx_storage';
  end if;

  -- Papel cliente sem atributo administrativo e sem filiação a
  -- papel administrativo ou ao backend confiável.
  if exists (
    select 1
      from pg_catalog.pg_roles
     where rolname in ('anon', 'authenticated')
       and (
         rolsuper or rolbypassrls or rolcreaterole
         or rolcreatedb or rolreplication
       )
  ) or exists (
    select 1
      from pg_catalog.pg_auth_members am
      join pg_catalog.pg_roles membro on membro.oid = am.member
      join pg_catalog.pg_roles papel on papel.oid = am.roleid
     where membro.rolname in ('anon', 'authenticated')
       and papel.rolname in ('postgres', 'supabase_admin', 'service_role')
  ) then
    raise exception 'papel cliente com atributo ou filiação administrativa fora do contrato';
  end if;

  -- Acesso direto do cliente ao Storage não faz parte do contrato:
  -- política permissiva em storage.objects para public/anon/
  -- authenticated (ou papel que eles herdam) só passa se cada
  -- expressão for provadamente restrita a outro bucket
  -- (bucket_id = '<outro>' sem or/not e sem citar este bucket);
  -- em storage.buckets, update/delete/all idem com id = '<outro>'.
  -- Política restritiva não concede acesso e não é conferida.
  for pol in
    select p.schemaname, p.tablename, p.policyname, p.cmd,
           p.qual, p.with_check
      from pg_catalog.pg_policies p
     where p.schemaname = 'storage'
       and p.permissive = 'PERMISSIVE'
       and (
         p.tablename = 'objects'
         or (p.tablename = 'buckets' and p.cmd in ('UPDATE', 'DELETE', 'ALL'))
       )
       and p.roles::text[] && (
         array['public', 'anon', 'authenticated']
         || coalesce(
           (
             select pg_catalog.array_agg(papel.rolname)
               from pg_catalog.pg_auth_members am
               join pg_catalog.pg_roles membro on membro.oid = am.member
               join pg_catalog.pg_roles papel on papel.oid = am.roleid
              where membro.rolname in ('anon', 'authenticated')
           ),
           array[]::text[]
         )
       )
  loop
    padrao := case
      when pol.tablename = 'objects'
        then 'bucket_id = ''([^'']+)'''
      else 'id = ''([^'']+)'''
    end;
    restrita := (pol.qual is not null or pol.with_check is not null);
    foreach expr in array array[pol.qual, pol.with_check]
    loop
      if expr is not null then
        restrita := restrita
          and substring(expr from padrao) is not null
          and substring(expr from padrao) <> 'vtx-project-files'
          and expr !~* '\m(or|not)\M'
          and expr not like '%vtx-project-files%';
      end if;
    end loop;
    if not restrita then
      raise exception 'política permissiva de acesso direto do cliente em storage.% fora do contrato: %',
        pol.tablename, pol.policyname;
    end if;
  end loop;
end;
$$;
