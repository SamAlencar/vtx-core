-- VTX-154: expressão de política do Storage invertida/concatenada,
-- filiação transitiva, RLS/dono do Storage e collation divergente
-- abortam (parcial nomeada, follow-up do PR #748). Migração aditiva,
-- posterior a 20261218004000; artefato preparatório, aplicar somente
-- após validação em ambiente dev autorizado. Não foi aplicada, não
-- cria conta/bucket/chave e não toca dado real.
--
-- Variantes do mesmo mecanismo do ambiente pré-criado divergente,
-- sondadas só com sintético sobre a HEAD mesclada do PR #748: a
-- conferência de política direta aceitava qualquer expressão que
-- contivesse `bucket_id = '<outro>'` sem `or`/`not`, então
-- `(bucket_id = 'outro') = false` (vale para todo bucket diferente
-- de 'outro', inclusive este) e
-- `bucket_id = 'vtx-' || 'project-files'` (o literal capturado era
-- só o primeiro pedaço) passavam como restritas a outro bucket, e
-- conjunção legítima com `is not null` era sobrebloqueada pelo
-- `not`. A filiação conferida era só direta: papel cliente membro
-- de papel intermediário que é membro de `service_role` (ou de papel
-- com política direta no Storage) escapava. As tabelas
-- `storage.objects`/`storage.buckets` nunca eram conferidas: RLS
-- desligado ou dono cliente nelas torna a política irrelevante. E
-- coluna de texto com collation divergente (não determinística)
-- muda igualdade de status/papel/SHA-256/chave sem mudar tipo.
-- Tudo fecha abaixo abortando, sem aplicar a migração nem tocar
-- dado real e sem sobrebloquear o ambiente do contrato: política
-- de outro bucket como igualdade exata ou primeira conjunção do
-- `AND` (inclusive com `is not null` depois), filiação comum,
-- RLS ligado no Storage e collation padrão seguem aceitos.
-- Revisão independente deste PR (2026-12-18) reproduziu variantes
-- do mesmo mecanismo ainda fora: política UPDATE/ALL sem qual
-- (qual ausente vale true) com with_check restrito passava;
-- collation default não determinística e collation não
-- determinística nas colunas do Storage (bucket_id/id) mudavam a
-- igualdade do bucket; e papel alcançável transitivamente com
-- atributo administrativo (superuser/bypassrls/createrole/
-- createdb/replication) ou dono das tabelas do Storage, das
-- tabelas vtx_storage ou das funções SECURITY DEFINER escapava
-- por não ter nome administrativo. Tudo aborta abaixo, sem
-- sobrebloquear UPDATE/ALL com qual restrito e with_check
-- ausente (o check herda o qual) nem filiação comum.
-- Segunda revisão independente deste PR (2026-12-18) reproduziu
-- ainda: bucket_id/id com tipo citext ou bpchar mudava a
-- igualdade do bucket sem collation não determinística
-- (citext ignora caixa, bpchar ignora espaços finais, então
-- literal capturado diferente casava este bucket); tabela do
-- Storage particionada ou com filha por herança escapava da
-- conferência de políticas (política/RLS da filha não eram
-- lidos); e papel alcançável dono do schema storage/public ou
-- do banco podia remover/substituir os objetos conferidos.
-- Tudo aborta abaixo, sem sobrebloquear o Storage do contrato
-- (tabela comum persistente, bucket_id/id text, dono de schema
-- e banco fora do cliente).
-- Terceira revisão independente deste PR (2026-12-18) reproduziu
-- ainda: tabela vtx_storage com filha por herança (ou ela própria
-- filha) e storage.objects/buckets como filha escapavam, pois a
-- política/RLS conferidas são as da tabela nomeada e a filha tem
-- as próprias; rule de escrita (DO INSTEAD) nas tabelas vtx_storage
-- ou do Storage reescrevia a escrita fora da política conferida;
-- view/materialized view dependente do Storage lia com o dono da
-- view, fora do RLS; e papel alcançável dono da função de trigger
-- do Storage ou de event trigger podia alterar linha/objeto fora
-- do contrato (trigger interno do Storage com dono fora do
-- cliente, como o de proteção, segue aceito). Tudo aborta abaixo.
-- Quarta revisão independente deste PR (2026-12-18) reproduziu
-- ainda: view/materialized view dependente das tabelas
-- vtx_storage (não só do Storage) lia com o dono da view; função
-- SECURITY DEFINER fora das vtx_storage_* em public, citando
-- storage.objects/buckets ou vtx_storage_* e executável pelo
-- cliente (inclusive proacl nulo, execute para public), lia fora
-- do RLS com o dono da função; tabela estrangeira em
-- public/storage lia fora das políticas conferidas; bucket_id/id
-- generated/identity derivava a igualdade do bucket; e papel
-- alcançável dono da função de trigger das tabelas vtx_storage
-- alterava linha fora do contrato. Tudo aborta abaixo, sem
-- sobrebloquear as funções vtx_storage_* do contrato nem função
-- SECURITY DEFINER sem citação ao Storage/vtx_storage ou sem
-- execute para o cliente. Bloqueio do revisor dedicado do
-- ChatGPT (comentário 7833463532, HEAD 42ba0b46) reconciliado
-- nesta revisão: trigger não interno nas tabelas vtx_storage
-- cuja função é SECURITY DEFINER, com nome arbitrário e dono
-- privilegiado ou não, dispara sob o dono fora das políticas
-- conferidas e aborta abaixo explicitamente (a migração
-- 20261218001000 já abortava qualquer trigger de usuário nessas
-- tabelas; trigger SECURITY INVOKER passa nesta conferência,
-- sem afrouxar aquela).
-- Quinta revisão independente deste PR (2026-12-18, bloqueio do
-- revisor dedicado do ChatGPT comentário 7834542578 na HEAD
-- d2d9710c) reproduziu ainda: função SECURITY DEFINER em public
-- executável pelo cliente escapava da busca textual contígua em
-- prosrc citando "storage"."objects" com identificador entre
-- aspas ou resolvendo objects/buckets sem qualificação pelo
-- search_path. A conferência abaixo normaliza o corpo (caixa e
-- aspas de identificador), aborta referência não qualificada a
-- objects/buckets e search_path apontando ao Storage, e lê a
-- dependência catalogada em pg_depend (função SQL), sem
-- sobrebloquear função legítima sem dependência do Storage nem
-- função sem execute para o cliente.
-- Sexta revisão independente deste PR (2026-12-18) reproduziu
-- ainda, só com sintético, variantes do mesmo mecanismo de
-- inspeção textual: comentário SQL entre os tokens
-- (`storage/**/.objects`, `from /*x*/ objects`), tabela entre
-- parênteses (`from (objects)`), concatenação dinâmica
-- (`'storage' || '.objects'`, `'vtx_' || 'storage_objects'`) e
-- identificador com escape Unicode (`U&"stor\0061ge"`) escapavam
-- da normalização anterior. A conferência abaixo também remove
-- comentários, colapsa pontuação em espaço (parênteses e
-- concatenação viram fronteira comum) e aborta fail-closed
-- escape Unicode, comentário aninhado/não fechado citando o
-- Storage e SQL dinâmico opaco (`execute` com `chr`/`encode`/
-- `decode`/`convert_from`, string `E'...'` ou `storage` e
-- `objects`/`buckets` separados, como em `format %I`), sem
-- sobrebloquear função legítima sem dependência do Storage,
-- comentário comum nem `execute` comum sem essas marcas.
-- Sétima revisão independente deste PR (2026-12-18, bloqueio do
-- revisor dedicado do ChatGPT comentário 7836384566 na HEAD
-- 3bc6c2d1) reproduziu ainda fragmentação do nome em SQL
-- dinâmico (`'stor' || 'age.objects'`): nenhum fragmento contém
-- a palavra completa e a normalização não recompõe a
-- concatenação. SQL dinâmico composto é opaco por construção,
-- então `execute` com concatenação `||` ou com
-- concat/concat_ws/format/array_to_string/string_agg/reverse
-- aborta fail-closed, sem sobrebloquear `execute` de literal
-- simples nem concatenação sem `execute`.
-- Oitava revisão independente deste PR (2026-12-18, bloqueio do
-- revisor dedicado do ChatGPT comentário 7837100244 na HEAD
-- 2020d1aa) reproduziu ainda SQL dinâmico parametrizado:
-- `EXECUTE p_sql` em função SECURITY DEFINER executável pelo
-- cliente não contém marcador enumerado e o chamador controla o
-- texto executado sob o dono. A conferência abaixo só aceita
-- `execute` de literal estático (aspas simples ou dollar-quote,
-- com into/using/loop); `execute` de variável, parâmetro ou
-- expressão, `dblink`/`dblink_exec` e função alcançável por
-- chamada a partir de SECURITY DEFINER executável pelo cliente
-- (auxiliar SECURITY DEFINER ou INVOKER, que roda sob o dono da
-- chamadora) abortam fail-closed, sem sobrebloquear literal
-- estático com `using`, citação de `execute` em literal nem
-- função comum sem chamada privilegiada.
-- Nona revisão independente deste PR (2026-12-18), sondagem
-- limitada de variantes do mesmo mecanismo só com sintético
-- sobre a HEAD b17da940 (oitava correção já aplicada, bloqueio
-- 7837100244 reconciliado sem duplicar): a remoção de literais
-- e comentários por regex em sequência confundia delimitador
-- dentro de outro literal/comentário e escondia o `execute`
-- parametrizado -- aspas simples dentro de dollar-quote
-- (`x := $$'$$; execute p_sql; y := $$'$$`), `/*`/`*/` ou
-- `--` dentro de literal simples na mesma linha -- e
-- executores dinâmicos equivalentes sem a palavra execute
-- (`spi_exec_query` do plperl, `eval`/`exec` de linguagem
-- procedural, `copy ... to program`) também escapavam.
-- Fechado na mesma migração aditiva ainda não
-- mesclada/aplicada com varredura lexical de verdade
-- (função temporária pg_temp, removida ao fim): comentário de
-- linha/bloco aninhado, literal simples/E/B/X, dollar-quote
-- com ou sem tag e identificador entre aspas são consumidos
-- na ordem em que aparecem, literal vira marcador e só
-- `execute` de literal estático passa no código restante;
-- `spi_*`, `dblink*`, `eval`/`exec` e `copy ... program`
-- abortam fail-closed. Sem sobrebloquear literal estático
-- com into/using/loop, citação de execute em literal,
-- comentário comum nem literal contendo delimitador sem
-- execute parametrizado.

-- Varredura lexical do corpo de função candidata: consome
-- comentário, literal e identificador entre aspas na ordem em
-- que aparecem, para delimitador dentro de literal/comentário
-- não esconder código seguinte. Literal vira marcador
-- chr(1)||'lit'||chr(2); comentário e identificador viram
-- espaço. Função temporária desta migração, removida ao fim;
-- não é SECURITY DEFINER nem fica no schema do contrato.
create function pg_temp.vtx154_codigo(p_corpo text)
returns text
language plpgsql
immutable
set search_path = ''
as $vtx154$
declare
  corpo text := lower(coalesce(p_corpo, ''));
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
begin
  while i <= n loop
    c := substring(corpo from i for 1);
    par := substring(corpo from i for 2);
    if par = '--' then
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
    elsif c = '"' then
      i := i + 1;
      while i <= n loop
        if substring(corpo from i for 1) = '"' then
          if substring(corpo from i + 1 for 1) = '"' then
            i := i + 2;
          else
            i := i + 1;
            exit;
          end if;
        else
          i := i + 1;
        end if;
      end loop;
      saida := saida || ' ';
    elsif c = ''''
       or (
         c in ('e', 'b', 'x')
         and substring(corpo from i + 1 for 1) = ''''
         and (
           i = 1
           or substring(corpo from i - 1 for 1) !~ '[a-z0-9_$]'
         )
       ) then
      -- Escape com barra sempre: literal E e linguagem
      -- procedural (Python) escapam aspas assim; no literal
      -- SQL comum a conferência corpo_sem_literal acima
      -- continua valendo para o execute seguinte.
      com_escape := true;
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
      and substring(corpo from i)
            ~ '^\$([a-z_][a-z0-9_]*)?\$' then
      tag := (
        regexp_match(
          substring(corpo from i),
          '^\$([a-z_][a-z0-9_]*)?\$'
        )
      )[1];
      delimitador := '$' || coalesce(tag, '') || '$';
      fecha := position(
        delimitador in substring(corpo from i + length(delimitador))
      );
      if fecha = 0 then
        i := n + 1;
      else
        i := i + length(delimitador) + fecha - 1
          + length(delimitador);
      end if;
      saida := saida || chr(1) || 'lit' || chr(2);
    else
      saida := saida || c;
      i := i + 1;
    end if;
  end loop;
  return saida;
end;
$vtx154$;

do $$
declare
  pol record;
  expr text;
  coluna text;
  capturado text;
  restrita boolean;
  i integer;
  profundidade integer;
  em_literal boolean;
  fecha integer;
begin
  -- Collation padrão nas colunas de texto do contrato: collation
  -- não determinística iguala caixa/acento em status, papel,
  -- SHA-256, chave e content-type por fora das constraints.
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
       and a.attcollation <> 0
       and (
         a.attcollation <> (
           select oid from pg_catalog.pg_collation
            where collname = 'default'
              and collnamespace = 'pg_catalog'::regnamespace
         )
         or exists (
           select 1 from pg_catalog.pg_collation col
            where col.oid = a.attcollation
              and not col.collisdeterministic
         )
       )
  ) then
    raise exception 'collation divergente nas tabelas vtx_storage';
  end if;

  -- Tabelas do Storage com RLS ligado e dono fora do cliente:
  -- sem RLS, ou com dono anon/authenticated (que ignora política
  -- sem force), a conferência de políticas não protege nada.
  if (
    select count(*)
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'storage'
       and c.relname in ('objects', 'buckets')
  ) <> 2 or exists (
    select 1
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_roles dono on dono.oid = c.relowner
     where n.nspname = 'storage'
       and c.relname in ('objects', 'buckets')
       and (
         not c.relrowsecurity
         or c.relkind <> 'r'
         or c.relpersistence <> 'p'
         or dono.rolname in ('anon', 'authenticated', 'public')
         or exists (
           select 1 from pg_catalog.pg_inherits inh
            where inh.inhparent = c.oid or inh.inhrelid = c.oid
         )
       )
  ) or exists (
    select 1
      from pg_catalog.pg_attribute a
      join pg_catalog.pg_class c on c.oid = a.attrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where n.nspname = 'storage'
       and ((c.relname = 'objects' and a.attname = 'bucket_id')
            or (c.relname = 'buckets' and a.attname = 'id'))
       and (
         pg_catalog.format_type(a.atttypid, a.atttypmod) <> 'text'
         or a.attgenerated <> ''
         or a.attidentity <> ''
       )
  ) then
    raise exception 'storage.objects/buckets sem RLS ou com dono cliente fora do contrato';
  end if;

  -- Collation não determinística nas colunas do Storage muda a
  -- igualdade de bucket_id/id: política restrita a outro bucket
  -- em caixa/acento diferente passaria a casar este bucket.
  if exists (
    select 1
      from pg_catalog.pg_attribute a
      join pg_catalog.pg_class c on c.oid = a.attrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_collation col on col.oid = a.attcollation
     where n.nspname = 'storage'
       and c.relname in ('objects', 'buckets')
       and a.attnum > 0 and not a.attisdropped
       and a.attcollation <> 0
       and not col.collisdeterministic
  ) then
    raise exception 'collation não determinística nas tabelas do Storage fora do contrato';
  end if;


  -- Herança, rule e view fora do contrato: filha por herança tem
  -- política/RLS próprios não conferidos e a linha dela aparece
  -- pela tabela mãe; rule DO INSTEAD reescreve escrita fora da
  -- política; view dependente do Storage lê com o dono da view.
  if exists (
    select 1
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_inherits inh
        on inh.inhparent = c.oid or inh.inhrelid = c.oid
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
  ) or exists (
    select 1
      from pg_catalog.pg_rewrite r
      join pg_catalog.pg_class c on c.oid = r.ev_class
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where r.rulename <> '_RETURN'
       and (
         (n.nspname = 'public' and c.relname in (
           'vtx_storage_projects', 'vtx_storage_project_members',
           'vtx_storage_upload_reservations', 'vtx_storage_objects'
         ))
         or (n.nspname = 'storage'
             and c.relname in ('objects', 'buckets'))
       )
  ) or exists (
    select 1
      from pg_catalog.pg_depend d
      join pg_catalog.pg_rewrite r on r.oid = d.objid
      join pg_catalog.pg_class v on v.oid = r.ev_class
      join pg_catalog.pg_namespace vn on vn.oid = v.relnamespace
      join pg_catalog.pg_class c on c.oid = d.refobjid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where (
         (n.nspname = 'storage'
          and c.relname in ('objects', 'buckets'))
         or (n.nspname = 'public' and c.relname in (
           'vtx_storage_projects', 'vtx_storage_project_members',
           'vtx_storage_upload_reservations', 'vtx_storage_objects'
         ))
       )
       and v.relkind in ('v', 'm')
       and vn.nspname not in ('pg_catalog', 'information_schema')
  ) or exists (
    select 1
      from pg_catalog.pg_class c
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
     where c.relkind = 'f'
       and n.nspname in ('public', 'storage')
  ) then
    raise exception 'herança, rule, view ou tabela estrangeira '
      || 'fora do contrato nas tabelas do Storage/vtx_storage';
  end if;

  -- Papel alcançável transitivamente com atributo administrativo
  -- ou dono do Storage, das tabelas vtx_storage ou das funções
  -- SECURITY DEFINER: dono ignora política sem force e pode
  -- trocar o corpo da função, atributo administrativo ignora RLS.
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
    )
    select 1
      from pg_catalog.pg_roles papel
     where papel.oid in (select oid from alcancaveis)
       and (
         papel.rolsuper or papel.rolbypassrls or papel.rolcreaterole
         or papel.rolcreatedb or papel.rolreplication
         or papel.oid in (
           select c.relowner
             from pg_catalog.pg_class c
             join pg_catalog.pg_namespace n on n.oid = c.relnamespace
            where (n.nspname = 'storage'
                   and c.relname in ('objects', 'buckets'))
               or (n.nspname = 'public'
                   and c.relname in (
                     'vtx_storage_projects',
                     'vtx_storage_project_members',
                     'vtx_storage_upload_reservations',
                     'vtx_storage_objects'
                   ))
         )
         or papel.oid in (
           select ns.nspowner
             from pg_catalog.pg_namespace ns
            where ns.nspname in ('storage', 'public')
         )
         or papel.oid in (
           select db.datdba
             from pg_catalog.pg_database db
            where db.datname = pg_catalog.current_database()
         )
         or papel.oid in (
           select pr.proowner
             from pg_catalog.pg_proc pr
             join pg_catalog.pg_namespace n on n.oid = pr.pronamespace
            where n.nspname = 'public'
              and pr.proname like 'vtx\_storage\_%'
         )
         or papel.oid in (
           select pr.proowner
             from pg_catalog.pg_trigger t
             join pg_catalog.pg_class c on c.oid = t.tgrelid
             join pg_catalog.pg_namespace n on n.oid = c.relnamespace
             join pg_catalog.pg_proc pr on pr.oid = t.tgfoid
            where (
                (n.nspname = 'storage'
                 and c.relname in ('objects', 'buckets'))
                or (n.nspname = 'public' and c.relname in (
                  'vtx_storage_projects',
                  'vtx_storage_project_members',
                  'vtx_storage_upload_reservations',
                  'vtx_storage_objects'
                ))
              )
              and not t.tgisinternal
         )
         or papel.oid in (
           select et.evtowner from pg_catalog.pg_event_trigger et
         )
       )
  ) then
    raise exception 'papel alcançável administrativo ou dono fora do contrato';
  end if;

  -- Trigger SECURITY DEFINER nas tabelas vtx_storage: escrita
  -- permitida dispara a função sob o dono, fora do RLS, com
  -- qualquer nome de função. SECURITY INVOKER passa aqui.
  if exists (
    select 1
      from pg_catalog.pg_trigger t
      join pg_catalog.pg_class c on c.oid = t.tgrelid
      join pg_catalog.pg_namespace n on n.oid = c.relnamespace
      join pg_catalog.pg_proc pr on pr.oid = t.tgfoid
     where n.nspname = 'public'
       and c.relname in (
         'vtx_storage_projects', 'vtx_storage_project_members',
         'vtx_storage_upload_reservations', 'vtx_storage_objects'
       )
       and not t.tgisinternal
       and pr.prosecdef
  ) then
    raise exception 'trigger security definer nas tabelas '
      || 'vtx_storage fora do contrato';
  end if;

  -- Função SECURITY DEFINER fora do contrato executável pelo
  -- cliente: roda com o dono e ignora o RLS das tabelas citadas.
  -- A dependência não é só a grafia contígua: o corpo é
  -- normalizado (caixa e aspas de identificador removidas, então
  -- "storage"."objects" e storage . objects contam), referência
  -- não qualificada a objects/buckets conta (resolve pelo
  -- search_path do chamador ou da função), search_path da função
  -- apontando ao Storage com objects/buckets no corpo conta, e a
  -- dependência catalogada em pg_depend conta. Comentário entre
  -- tokens, tabela entre parênteses e concatenação dinâmica
  -- contam pela forma sem comentários e com pontuação colapsada
  -- em espaço; escape Unicode, comentário aninhado/não fechado
  -- citando o Storage e SQL dinâmico opaco abortam fail-closed.
  -- As vtx_storage_* do contrato, função legítima sem
  -- dependência do Storage/vtx_storage, comentário comum,
  -- execute de literal estático e função sem execute para o
  -- cliente nem chamada a partir de função privilegiada
  -- executável pelo cliente passam. Execute de variável,
  -- parâmetro ou expressão é opaco: só literal estático passa.
  -- A varredura lexical (pg_temp.vtx154_codigo) consome
  -- comentário/literal/identificador na ordem, então
  -- delimitador dentro de literal ou comentário não esconde
  -- o execute seguinte; spi_*, dblink*, eval/exec e
  -- copy ... program também abortam fail-closed.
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
      select oid, proname, prosecdef, proacl, proconfig, corpo,
             corpo_limpo, pg_temp.vtx154_codigo(prosrc) as codigo,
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
          select pr.oid, lower(pr.proname) as proname,
                 pr.prosecdef, pr.proacl, pr.proconfig, pr.prosrc,
                 regexp_replace(
                   lower(pr.prosrc), '"', '', 'g'
                 ) as corpo,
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
           where n.nspname = 'public'
             and pr.proname not like 'vtx\_storage\_%'
        ) base
    ), executaveis as (
      select oid
        from candidatas f
       where f.prosecdef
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
    ), funcoes_alcancaveis as (
      select oid from executaveis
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
       and (
         f.corpo ~ 'storage\s*\.\s*(objects|buckets)\y'
         or f.corpo ~ 'vtx_storage_'
         or f.corpo ~ '\y(from|join|into|update|table)\s+(only\s+)?(objects|buckets)\y'
         or f.corpo_norm ~ 'storage\.(objects|buckets)\y'
         or f.corpo_norm ~ 'vtx_\s*storage'
         or f.corpo_norm
              ~ '\y(from|join|into|update|table)\s+(only\s+)?(objects|buckets)\y'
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

  -- Filiação transitiva a papel administrativo ou ao backend:
  -- membro de papel intermediário herda os privilégios dele.
  if exists (
    with recursive alcanca(member, roleid) as (
      select member, roleid from pg_catalog.pg_auth_members
      union
      select a.member, am.roleid
        from alcanca a
        join pg_catalog.pg_auth_members am on am.member = a.roleid
    )
    select 1
      from alcanca a
      join pg_catalog.pg_roles membro on membro.oid = a.member
      join pg_catalog.pg_roles papel on papel.oid = a.roleid
     where membro.rolname in ('anon', 'authenticated')
       and papel.rolname in ('postgres', 'supabase_admin', 'service_role')
  ) then
    raise exception 'papel cliente com filiação transitiva administrativa fora do contrato';
  end if;

  -- Política permissiva direta no Storage só passa se cada
  -- expressão for, na forma deparseada, a igualdade exata com
  -- outro bucket ou essa igualdade como primeira conjunção do
  -- AND de topo. Inversão (`= false`, `<> true`), concatenação
  -- do literal e qualquer outra forma abortam; conjunção
  -- legítima depois do AND (inclusive `is not null`) passa.
  for pol in
    with recursive alcanca(member, roleid) as (
      select member, roleid from pg_catalog.pg_auth_members
      union
      select a.member, am.roleid
        from alcanca a
        join pg_catalog.pg_auth_members am on am.member = a.roleid
    )
    select p.schemaname, p.tablename, p.policyname, p.cmd,
           p.qual, p.with_check
      from pg_catalog.pg_policies p
     where p.schemaname = 'storage'
       and p.permissive = 'PERMISSIVE'
       and (
         p.tablename = 'objects'
         or (p.tablename = 'buckets'
             and p.cmd in ('INSERT', 'UPDATE', 'DELETE', 'ALL'))
       )
       and p.roles::text[] && (
         array['public', 'anon', 'authenticated']
         || coalesce(
           (
             select pg_catalog.array_agg(distinct papel.rolname)
               from alcanca a
               join pg_catalog.pg_roles membro on membro.oid = a.member
               join pg_catalog.pg_roles papel on papel.oid = a.roleid
              where membro.rolname in ('anon', 'authenticated')
           ),
           array[]::text[]
         )
       )
  loop
    coluna := case
      when pol.tablename = 'objects' then 'bucket_id'
      else 'id'
    end;
    -- Expressão ausente por comando: qual ausente em
    -- SELECT/UPDATE/DELETE/ALL vale true para toda linha, mesmo
    -- com with_check restrito; with_check ausente em INSERT vale
    -- true. Em UPDATE/ALL, with_check ausente herda o qual
    -- restrito e passa; em SELECT/DELETE não há with_check.
    restrita := case
      when pol.cmd = 'INSERT' then pol.with_check is not null
      else pol.qual is not null
    end;
    foreach expr in array array[pol.qual, pol.with_check]
    loop
      if expr is not null then
        capturado := coalesce(
          substring(expr from
            '^\(?' || coluna || ' = ''([^'']+)''(::text)?\)?$'),
          substring(expr from
            '^\(\(?' || coluna || ' = ''([^'']+)''(::text)?\) AND '),
          substring(expr from
            '^\(?''([^'']+)''(::text)? = ' || coluna || '\)?$'),
          substring(expr from
            '^\(\(?''([^'']+)''(::text)? = ' || coluna || '\) AND ')
        );
        -- O grupo de topo precisa fechar no fim da expressão:
        -- `((bucket_id = 'outro') AND (...)) = false` começa
        -- igual à conjunção legítima, mas inverte o todo.
        profundidade := 0;
        em_literal := false;
        fecha := null;
        for i in 1 .. length(expr) loop
          if em_literal then
            if substring(expr from i for 1) = '''' then
              if substring(expr from i + 1 for 1) = '''' then
                i := i + 1;
              else
                em_literal := false;
              end if;
            end if;
          elsif substring(expr from i for 1) = '''' then
            em_literal := true;
          elsif substring(expr from i for 1) = '(' then
            profundidade := profundidade + 1;
          elsif substring(expr from i for 1) = ')' then
            profundidade := profundidade - 1;
            if profundidade = 0 and fecha is null then
              fecha := i;
            end if;
          end if;
        end loop;
        restrita := restrita
          and capturado is not null
          and capturado <> 'vtx-project-files'
          and (fecha is null or fecha = length(expr));
      end if;
    end loop;
    if not restrita then
      raise exception 'política permissiva de acesso direto do cliente em storage.% fora do contrato: %',
        pol.tablename, pol.policyname;
    end if;
  end loop;
end;
$$;

drop function pg_temp.vtx154_codigo(text);
