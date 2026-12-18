-- VTX-154: variantes restantes da inspeção de função SECURITY
-- DEFINER abortam (parcial nomeada, follow-up do PR #756).
-- Migração aditiva, posterior a 20261218011000; artefato
-- preparatório, aplicar somente após validação em ambiente dev
-- autorizado. Não foi aplicada, não cria conta/bucket/chave e
-- não toca dado real.
--
-- Sondagem só com sintético sobre a main do merge do PR #756
-- reproduziu escapes do mesmo mecanismo: função SECURITY DEFINER
-- executável pelo cliente com nome forjado vtx_storage_* fora
-- das cinco do contrato, ou em schema fora de public, nem
-- entrava nas candidatas; auxiliar chamado a partir de função
-- do contrato ou de trigger também não; executor dinâmico
-- restante (plpy.execute_plan/prepare/cursor, pg.spi.* do PL/R,
-- execute_plan) e executor citado como identificador entre
-- aspas ("spi_exec_query"(...)) escapavam, pois a varredura
-- apagava o identificador; barra antes da aspa em literal SQL
-- comum ('a\'; execute p_sql; y := 'b') e tag de dollar-quote
-- com letra não ASCII ($é$'$é$; execute p_sql; ...) escondiam o
-- execute parametrizado da varredura; comentário # e aspas
-- triplas de linguagem procedural e f-string com expressão
-- dinâmica idem; filiação concedida a PUBLIC alcançava todo
-- papel sem passar por anon/authenticated; e trigger SECURITY
-- DEFINER em storage.objects/buckets com função fora do schema
-- storage disparava sob o dono fora das políticas conferidas.
-- Revisão do PR #782 (sondagem limitada do revisor, só
-- sintético): overload com nome do contrato e assinatura
-- diversa era isento só pelo nome nesta migração, trigger em
-- tabela fora das conferidas com EXECUTE revogado não era
-- semente (trigger dispara sem EXECUTE do cliente), f-string
-- com aspas duplas/triplas ou prefixo rf/fr, comentário # do
-- PL/R, comentário // e template literal do PL/V8, long
-- string/comentário longo do Lua e executor por indireção
-- (getattr(plpy, nome partido/dinâmico), __import__,
-- loadstring/dofile, uplevel, crase de comando do PL/Perl)
-- escapavam; tudo fecha abaixo na mesma migração ainda não
-- aplicada, sem sobrebloquear f-string/template sem expressão
-- dinâmica, comentário comum, long string comum nem
-- getattr de objeto comum.
-- Tudo aborta abaixo fail-closed, sem sobrebloquear as cinco
-- funções do contrato, função SECURITY DEFINER limpa em
-- qualquer schema não sistema, literal SQL comum com barra sem
-- execute parametrizado, execute de literal estático, f-string
-- sem expressão dinâmica, comentário comum nem trigger interno
-- ou do schema storage.

-- Varredura lexical v2: como a do PR #756, mas a barra só
-- escapa aspa em literal E ou linguagem procedural (no literal
-- SQL comum a aspa fecha), a tag de dollar-quote aceita letra
-- não ASCII sem começar por dígito, identificador entre aspas
-- simples preserva o conteúdo (executor citado conta) e
-- comentário #/aspas triplas de linguagem procedural são
-- consumidos na ordem; a revisão do PR #782 acrescenta
-- comentário # do PL/R, // e template literal do PL/V8 e
-- long string/comentário longo do Lua. Função temporária,
-- removida ao fim.
create function pg_temp.vtx154_codigo2(
  p_corpo text, p_linguagem text
)
returns text
language plpgsql
immutable
set search_path = ''
as $vtx154$
declare
  corpo text := lower(coalesce(p_corpo, ''));
  linguagem text := lower(coalesce(p_linguagem, ''));
  procedural boolean :=
    linguagem not in ('sql', 'plpgsql', 'internal', 'c');
  n integer := length(lower(coalesce(p_corpo, '')));
  i integer := 1;
  saida text := '';
  c text;
  par text;
  fecha integer;
  profundidade integer;
  com_escape boolean;
  tag text;
  delimitador text;
  ident text;
begin
  while i <= n loop
    c := substring(corpo from i for 1);
    par := substring(corpo from i for 2);
    if linguagem like 'pllua%'
       and substring(corpo from i) ~ '^(--)?\[=*\[' then
      tag := substring(
        substring(corpo from i) from '^(?:--)?\[(=*)\['
      );
      delimitador := ']' || coalesce(tag, '') || ']';
      fecha := position(
        delimitador in substring(
          corpo from i + (case when par = '--' then 2 else 0 end)
            + 2 + length(coalesce(tag, ''))
        )
      );
      if fecha = 0 then
        i := n + 1;
      else
        i := i + (case when par = '--' then 2 else 0 end)
          + 2 + length(coalesce(tag, '')) + fecha - 1
          + length(delimitador);
      end if;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif par = '--'
       or (
         c = '#'
         and (
           linguagem like 'plpython%'
           or linguagem like 'plperl%'
           or linguagem = 'plr'
           or linguagem like 'plruby%'
         )
       )
       or (
         par = '//'
         and (
           linguagem like 'plv8%'
           or linguagem in ('javascript', 'pljs')
         )
       ) then
      fecha := position(E'\n' in substring(corpo from i));
      if fecha = 0 then
        i := n + 1;
      else
        i := i + fecha;
      end if;
      saida := saida || ' ';
    elsif par = '/*' then
      profundidade := 1;
      i := i + 2;
      while i <= n and profundidade > 0 loop
        if substring(corpo from i for 2) = '/*' then
          profundidade := profundidade + 1;
          i := i + 2;
        elsif substring(corpo from i for 2) = '*/' then
          profundidade := profundidade - 1;
          i := i + 2;
        else
          i := i + 1;
        end if;
      end loop;
      saida := saida || ' ';
    elsif linguagem like 'plpython%'
       and substring(corpo from i for 3) in ('''''', '"""') then
      delimitador := substring(corpo from i for 3);
      fecha := position(
        delimitador in substring(corpo from i + 3)
      );
      if fecha = 0 then
        i := n + 1;
      else
        i := i + 3 + fecha - 1 + 3;
      end if;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif c = '`'
       and (
         linguagem like 'plv8%'
         or linguagem in ('javascript', 'pljs')
       ) then
      i := i + 1;
      while i <= n loop
        c := substring(corpo from i for 1);
        if c = '\' then
          i := i + 2;
        elsif c = '`' then
          i := i + 1;
          exit;
        else
          i := i + 1;
        end if;
      end loop;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif c = '"' then
      ident := '';
      i := i + 1;
      while i <= n loop
        if substring(corpo from i for 1) = '"' then
          if substring(corpo from i + 1 for 1) = '"' then
            ident := ident || '"';
            i := i + 2;
          else
            i := i + 1;
            exit;
          end if;
        else
          ident := ident || substring(corpo from i for 1);
          i := i + 1;
        end if;
      end loop;
      if ident ~ '^[a-z0-9_]+$' then
        saida := saida || ' ' || ident || ' ';
      else
        saida := saida || ' ';
      end if;
    elsif c = ''''
       or (
         c in ('e', 'b', 'x')
         and substring(corpo from i + 1 for 1) = ''''
         and (
           i = 1
           or substring(corpo from i - 1 for 1) !~ '[a-z0-9_$]'
         )
       ) then
      com_escape := procedural or c = 'e';
      if c <> '''' then
        i := i + 1;
      end if;
      i := i + 1;
      while i <= n loop
        c := substring(corpo from i for 1);
        if com_escape and c = '\' then
          i := i + 2;
        elsif c = '''' then
          if substring(corpo from i + 1 for 1) = '''' then
            i := i + 2;
          else
            i := i + 1;
            exit;
          end if;
        else
          i := i + 1;
        end if;
      end loop;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif c = '$'
      and substring(corpo from i) ~ '^\$(\w+)?\$' then
      tag := (
        regexp_match(substring(corpo from i), '^\$(\w+)?\$')
      )[1];
      if tag ~ '^[0-9]' then
        saida := saida || c;
        i := i + 1;
      else
        delimitador := '$' || coalesce(tag, '') || '$';
        fecha := position(
          delimitador
          in substring(corpo from i + length(delimitador))
        );
        if fecha = 0 then
          i := n + 1;
        else
          i := i + length(delimitador) + fecha - 1
            + length(delimitador);
        end if;
        saida := saida || chr(1) || 'lit' || chr(2);
      end if;
    else
      saida := saida || c;
      i := i + 1;
    end if;
  end loop;
  return saida;
end;
$vtx154$;

do $$
begin
  -- Filiação concedida a PUBLIC (member = 0) alcança anon,
  -- authenticated e qualquer papel sem passar pelas filiações
  -- conferidas; fora do contrato, aborta fail-closed.
  if exists (
    select 1 from pg_catalog.pg_auth_members am
     where am.member = 0
  ) then
    raise exception 'filiação concedida a public fora do contrato';
  end if;

  -- Trigger SECURITY DEFINER nas tabelas do Storage com função
  -- fora do schema storage: escrita permitida dispara a função
  -- sob o dono, fora do RLS. Trigger interno ou do próprio
  -- schema storage (proteção do provedor) passa aqui.
  if exists (
    select 1
      from pg_catalog.pg_trigger t
      join pg_catalog.pg_class c on c.oid = t.tgrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_proc pr on pr.oid = t.tgfoid
      join pg_catalog.pg_namespace fn
        on fn.oid = pr.pronamespace
     where n.nspname = 'storage'
       and c.relname in ('objects', 'buckets')
       and not t.tgisinternal
       and pr.prosecdef
       and fn.nspname <> 'storage'
  ) then
    raise exception 'trigger security definer nas tabelas '
      || 'do storage fora do contrato';
  end if;

  -- Função SECURITY DEFINER fora do contrato executável pelo
  -- cliente, em qualquer schema não sistema e com qualquer
  -- nome (inclusive vtx_storage_* forjado fora das cinco do
  -- contrato), auxiliar alcançável por chamada a partir de
  -- função do contrato, de SECURITY DEFINER executável pelo
  -- cliente ou de trigger/event trigger das tabelas
  -- conferidas: mesma inspeção fail-closed do PR #756 com a
  -- varredura v2 e os executores dinâmicos restantes.
  if exists (
    with recursive alcanca(member, roleid) as (
      select member, roleid from pg_catalog.pg_auth_members
      union
      select a.member, am.roleid
        from alcanca a
        join pg_catalog.pg_auth_members am on am.member = a.roleid
    ), alcancaveis as (
      select oid from pg_catalog.pg_roles
       where rolname in ('anon', 'authenticated')
      union
      select a.roleid
        from alcanca a
        join pg_catalog.pg_roles membro on membro.oid = a.member
       where membro.rolname in ('anon', 'authenticated')
    ), candidatas as (
      select oid, esquema, proname, prosecdef, proacl, proconfig,
             linguagem,
             contrato, corpo, corpo_limpo, corpo_bruto,
             pg_temp.vtx154_codigo2(prosrc, linguagem) as codigo,
             regexp_replace(
               regexp_replace(corpo_limpo, '[^a-z0-9_.]+', ' ', 'g'),
               '\s*\.\s*', '.', 'g'
             ) as corpo_norm,
             regexp_replace(
               regexp_replace(
                 regexp_replace(
                   corpo_limpo, '''([^'']|'''')*''', ' ', 'g'
                 ),
                 '\$([a-z_][a-z0-9_]*)\$.*?\$\1\$', ' ', 'gs'
               ),
               '\$\$.*?\$\$', ' ', 'gs'
             ) as corpo_sem_literal
        from (
          select pr.oid, n.nspname as esquema,
                 lower(pr.proname) as proname,
                 pr.prosecdef, pr.proacl, pr.proconfig, pr.prosrc,
                 lg.lanname as linguagem,
                 (
                   n.nspname = 'public'
                   and pr.oid in (
                     'public.vtx_storage_reservar_upload(uuid,bigint,interval)'::pg_catalog.regprocedure,
                     'public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text)'::pg_catalog.regprocedure,
                     'public.vtx_storage_liberar_upload(uuid)'::pg_catalog.regprocedure,
                     'public.vtx_storage_expirar_reservas()'::pg_catalog.regprocedure,
                     'public.vtx_storage_expirar_reservas_lote(integer)'::pg_catalog.regprocedure
                   )
                 ) as contrato,
                 regexp_replace(
                   lower(pr.prosrc), '"', '', 'g'
                 ) as corpo,
                 lower(pr.prosrc) as corpo_bruto,
                 regexp_replace(
                   regexp_replace(
                     regexp_replace(
                       lower(pr.prosrc), '"', '', 'g'
                     ),
                     '/\*.*?\*/', ' ', 'gs'
                   ),
                   '--.*', ' ', 'g'
                 ) as corpo_limpo
            from pg_catalog.pg_proc pr
            join pg_catalog.pg_namespace n
              on n.oid = pr.pronamespace
            join pg_catalog.pg_language lg
              on lg.oid = pr.prolang
           where n.nspname not in (
             'pg_catalog', 'information_schema', 'pg_toast',
             'auth', 'storage', 'realtime', 'extensions',
             'graphql', 'graphql_public', 'vault', 'net',
             'cron', 'pgsodium', 'supabase_functions',
             'pgbouncer', '_realtime', '_analytics'
           )
        ) base
    ), executaveis as (
      select oid
        from candidatas f
       where f.prosecdef
         and not f.contrato
         and (
           f.proacl is null
           or exists (
             select 1
               from pg_catalog.aclexplode(f.proacl) acl
              where acl.privilege_type = 'EXECUTE'
                and (
                  acl.grantee = 0
                  or acl.grantee in (select oid from alcancaveis)
                )
           )
         )
    ), sementes as (
      select oid from executaveis
      union
      select oid from candidatas where contrato
      union
      -- Trigger dispara sem EXECUTE do cliente: função de
      -- qualquer trigger não interno é semente, não só das
      -- tabelas conferidas (revisão do PR #782).
      select t.tgfoid
        from pg_catalog.pg_trigger t
       where not t.tgisinternal
      union
      select et.evtfoid from pg_catalog.pg_event_trigger et
    ), funcoes_alcancaveis as (
      select oid from sementes
      union
      select c.oid
        from candidatas c
        join funcoes_alcancaveis a on true
        join candidatas chamadora on chamadora.oid = a.oid
       where chamadora.oid <> c.oid
         and chamadora.corpo_norm ~ (
           '\y'
           || regexp_replace(
                c.proname, '([^a-z0-9_])', '\\\1', 'g'
              )
           || '\s'
         )
    )
    select 1
      from candidatas f
     where f.oid in (select oid from funcoes_alcancaveis)
       and not f.contrato
       and (
         f.corpo ~ 'storage\s*\.\s*(objects|buckets)\y'
         or f.corpo ~ 'vtx_storage_'
         or f.corpo ~ '\y(from|join|into|update|table)\s+(only\s+)?(objects|buckets)\y'
         or f.corpo_norm ~ 'storage\.(objects|buckets)\y'
         or f.corpo_norm ~ 'vtx_\s*storage'
         or f.corpo_norm
              ~ '\y(from|join|into|update|table)\s+(only\s+)?(objects|buckets)\y'
         or f.codigo ~ 'storage\s*\.\s*(objects|buckets)\y'
         or f.codigo ~ 'vtx_storage_'
         or f.corpo_limpo ~ 'u&'
         or (
           f.corpo_limpo ~ '/\*|\*/'
           and f.corpo_limpo ~ '\y(storage|objects|buckets|vtx)'
         )
         or (
           f.corpo_norm ~ '\yexecute\y'
           and (
             f.corpo_norm
               ~ '\y(chr|encode|decode|convert_from)\s'
             or (
               f.corpo_norm ~ '\ystorage\y'
               and f.corpo_norm ~ '\y(objects|buckets)\y'
             )
             or f.corpo_limpo ~ '\ye'''
             or f.corpo_limpo ~ '\|\|'
             or f.corpo_norm
                  ~ '\y(concat|concat_ws|format|array_to_string|string_agg|reverse)\s'
           )
         )
         or regexp_replace(
              f.corpo_sem_literal || ';',
              '\yexecute\s*(\(\s*)*\s*(\)\s*)*'
              || '(::[a-z_.]+)?\s*'
              || '(;|,|into\y|using\y|loop\y|:=|\n)',
              ' ', 'g'
            ) ~ '\yexecute\y'
         or regexp_replace(
              f.codigo || ';',
              '\yexecute\s*(\(\s*)*'
              || chr(1) || 'lit' || chr(2)
              || '\s*(\)\s*)*(::[a-z_.]+)?\s*'
              || '(;|,|into\y|using\y|loop\y|:=|\n)',
              ' ', 'g'
            ) ~ '\yexecute\y'
         or f.codigo
              ~ '\y(spi_\w+|dblink\w*|eval|exec)\s*\('
         or f.codigo
              ~ '\y(plpy\s*\.\s*(execute_plan|prepare|cursor)'
              || '|execute_plan|exec_plan|spi\s*\.\s*\w+)\s*\('
         or f.corpo_bruto
              ~ '\y(f|rf|fr)[''"][^;]*\{[^}]*'
              || '\y(eval|exec|execute|spi_\w+|plpy|storage|objects|buckets)\y'
         or f.corpo_bruto
              ~ '`[^`]*\$\{[^}]*'
              || '\y(eval|exec|execute|spi_\w+|plpy|storage|objects|buckets)\y'
         or f.codigo
              ~ '\y(getattr\s*\(\s*(plpy|pg|spi)\y'
              || '|__import__|importlib'
              || '|(loadstring|dofile|loadfile)\s*\(|uplevel\y)'
         or (f.linguagem like 'plperl%' and f.corpo ~ '`')
         or f.corpo_bruto ~ '\$\{[^}]*`'
         or f.codigo ~ '\ycopy\y[^;]*\yprogram\y'
         or f.corpo_norm ~ '\ydblink(_exec)?\s'
         or (
           f.corpo ~ 'search_path'
           and f.corpo ~ '\y(objects|buckets)\y'
         )
         or (
           exists (
             select 1
               from pg_catalog.unnest(
                 coalesce(f.proconfig, array[]::text[])
               ) cfg
              where cfg like 'search_path=%storage%'
           )
           and f.corpo ~ '\y(objects|buckets)\y'
         )
         or exists (
           select 1
             from pg_catalog.pg_depend d
             join pg_catalog.pg_class alvo on alvo.oid = d.refobjid
             join pg_catalog.pg_namespace an
               on an.oid = alvo.relnamespace
            where d.classid = 'pg_catalog.pg_proc'::regclass
              and d.objid = f.oid
              and d.refclassid = 'pg_catalog.pg_class'::regclass
              and (
                (an.nspname = 'storage'
                 and alvo.relname in ('objects', 'buckets'))
                or (an.nspname = 'public'
                    and alvo.relname in (
                      'vtx_storage_projects',
                      'vtx_storage_project_members',
                      'vtx_storage_upload_reservations',
                      'vtx_storage_objects'
                    ))
              )
         )
       )
  ) then
    raise exception 'função security definer fora do contrato '
      || 'executável pelo cliente';
  end if;
end;
$$;

drop function pg_temp.vtx154_codigo2(text, text);
