-- VTX-154: referência catalogada restante e executor por
-- indireção abortam (parcial nomeada, follow-up do PR #794).
-- Migração aditiva, posterior a 20261218103000; artefato
-- preparatório, aplicar somente após validação em ambiente dev
-- autorizado. Não foi aplicada, não cria conta/bucket/chave e
-- não toca dado real.
--
-- Sondagem só com sintético sobre a main do merge do PR #794
-- reproduziu escapes restantes do mesmo mecanismo: função
-- fora do contrato referenciada só por aggregate, método de
-- acesso, collation, event trigger, servidor estrangeiro,
-- linguagem, opfamily, tipo range, estatística comum,
-- trigger, configuração ou mapa de busca textual não era
-- semente da inspeção; e executor por indireção escapava da
-- varredura v3 -- instance_eval/class_eval/module_eval,
-- spawn, IO.popen e load/require sem parênteses do PL/Ruby,
-- open com pipe, do e require de arquivo do PL/Perl,
-- getattr(os/subprocess/pty, ...) do PL/Python, import(...)
-- dinâmico e apply(eval, ...) do PL/V8, interp/namespace
-- eval e apply em posição de comando do PL/Tcl, source,
-- pipe e .Call/.External do PL/R e require/loadlib do Lua.
-- Tudo aborta abaixo fail-closed, sem sobrebloquear função
-- limpa referenciada pelas novas classes, bloco do { } do
-- PL/Perl, open de leitura comum, getattr de objeto comum,
-- import estático, Reflect.apply de função comum, namespace
-- current do PL/Tcl nem literal comum com o nome do
-- executor. As conferências do PR #794 (referência
-- catalogada, varredura v3 das demais linguagens, filiação a
-- PUBLIC, trigger do Storage, assinatura exata do contrato,
-- trigger de qualquer tabela como semente) seguem repetidas
-- abaixo com a varredura v4, para a migração valer sozinha.
-- Terceira revisão do PR #800 (rodada watchdog das 14:20,
-- drenagem pós-gitleaks): variantes restantes do mesmo
-- mecanismo só com sintético também abortam --
-- instance_exec/class_exec/module_exec, load/require com
-- literal, require_relative e autoload do PL/Ruby; use de
-- módulo minúsculo fora dos pragmas do PL/Perl; os.fork e
-- __dict__/__getattribute__ de módulo executor do
-- PL/Python; WebAssembly.compile/instantiate do PL/V8;
-- getFunction/library.dynam do PL/R; getfenv/setfenv e
-- debug.getregistry e afins do Lua -- sem sobrebloquear
-- instance_variable_get, attr_accessor, use strict/
-- warnings/feature, __dict__ de objeto comum,
-- WebAssembly.validate, get comum nem debug.traceback.
-- Quinta revisão do PR #800 (rodada watchdog das 16:35,
-- drenagem sob teto WIP): variantes restantes do mesmo
-- mecanismo só com sintético também abortam --
-- RubyVM/ERB.new/Fiddle do PL/Ruby; coderef opaco
-- &$p/$p->() do PL/Perl; vars()[...], sys.modules,
-- operator.attrgetter/methodcaller e pickle/marshal.loads
-- do PL/Python; globalThis[...]/Reflect.get(globalThis,
-- ...), __proto__.constructor e .constructor(...) do
-- PL/V8; time/catch/try/if com script em variável e
-- {*}$p em posição de comando do PL/Tcl;
-- requireNamespace/attachNamespace/getExportedValue/
-- .Primitive do PL/R; rawget(_G/_ENV, ...) e
-- _G[...]/_ENV[...] do Lua -- sem sobrebloquear
-- sub nomeada/método comum do PL/Perl, vars(obj),
-- sys.version, itemgetter, json.loads, globalThis.nome,
-- Reflect.get de objeto comum, constructor.name, script
-- entre chaves do PL/Tcl, expansão de lista fora de
-- posição de comando, get comum do PL/R, rawget de
-- objeto comum nem literal comum.
-- Sexta revisão do PR #800 (rodada watchdog das 17:05,
-- drenagem sob teto WIP; vermelho despachado só de
-- checkout/rede do runner em api/npm audit, sem
-- vulnerabilidade): variantes restantes do mesmo
-- mecanismo só com sintético também abortam --
-- Kernel/Object.const_get e send/method com nome opaco
-- do PL/Ruby; &{$p}, $$p() e fork do PL/Perl;
-- __subclasses__/__globals__, FunctionType,
-- multiprocessing e create_subprocess do PL/Python;
-- this[...], getOwnPropertyDescriptor(globalThis/this)
-- e Reflect.get(this, ...) do PL/V8; after/foreach/
-- while/for/proc/tailcall/dict for com corpo em
-- variável do PL/Tcl; get/get0 com literal executor do
-- PL/R; getmetatable(_G/_ENV), package.loaded/preload
-- [...] e debug.getmetatable/setmetatable do Lua --
-- sem sobrebloquear const_get de objeto comum,
-- send(:upcase), variável $fork, __class__.__name__,
-- asyncio.sleep, this.nome, descritor de objeto comum,
-- corpo entre chaves do PL/Tcl, get(nome)/get0('nome'),
-- getmetatable de objeto comum nem literal comum.

-- Oitava revisão do PR #800 (rodada watchdog das 18:50,
-- drenagem sob teto WIP; HEAD despachada dirty atrás da
-- main pós-#806, 0 checks): variantes restantes do mesmo
-- mecanismo só com sintético também abortam --
-- ObjectSpace.each_object, TracePoint.new e
-- define_method com nome opaco do PL/Ruby; tie com
-- classe opaca do PL/Perl; breakpoint,
-- code.InteractiveInterpreter/InteractiveConsole,
-- CodeType, ProcessPoolExecutor e subprocess_exec do
-- PL/Python; setTimeout/setInterval com string do
-- PL/V8; bind com script em variável do PL/Tcl;
-- mget com executor literal ou nome opaco e
-- getS3method opaco do PL/R; string.dump do Lua -- sem
-- sobrebloquear define_method(:nome), contagem do
-- ObjectSpace, referência a TracePoint, tie com classe
-- literal, breakpoint de objeto sem chamada, referência
-- ao InteractiveInterpreter, SimpleNamespace,
-- ThreadPoolExecutor, create_task, setTimeout com
-- função, bind com corpo entre chaves, mget('nome'),
-- getS3method literal nem string.format.
--
-- Varredura lexical v4: como a v2 do PR #782, mais
-- q/qq/qw/qx/qr/m/s/tr/y do PL/Perl com delimitador pareado
-- aninhado, POD/__END__/__DATA__ e heredoc do PL/Perl e do
-- PL/Ruby (corpo após a quebra de linha, código da mesma
-- linha continua visível), %q/%Q/%w/%r e =begin/=end do
-- PL/Ruby, raw string e crase do PL/R, aspa simples comum e
-- comentário # em posição de comando do PL/Tcl e regex
-- literal do PL/V8 só onde divisão não cabe. Função
-- temporária, removida ao fim.
create function pg_temp.vtx154_codigo4(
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
  abertura text;
  fechamento text;
  pendente text := '';
  partes integer;
  aspas text;
begin
  while i <= n loop
    c := substring(corpo from i for 1);
    par := substring(corpo from i for 2);
    if c = chr(10) and pendente <> '' then
      -- Corpo do heredoc: consome linhas até a linha do
      -- terminador; o código da linha do <<TAG já foi lido.
      i := i + 1;
      while i <= n loop
        fecha := position(chr(10) in substring(corpo from i));
        if fecha = 0 then
          i := n + 1;
          exit;
        end if;
        if trim(
             both E' \t\r'
             from substring(corpo from i for fecha - 1)
           ) = pendente then
          i := i + fecha;
          exit;
        end if;
        i := i + fecha;
      end loop;
      pendente := '';
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif (linguagem like 'plperl%' or linguagem like 'plruby%')
       and (i = 1 or substring(corpo from i - 1 for 1) = chr(10))
       and substring(corpo from i) ~ '^(__end__|__data__)\y' then
      i := n + 1;
      saida := saida || ' ';
    elsif (linguagem like 'plperl%' or linguagem like 'plruby%')
       and (i = 1 or substring(corpo from i - 1 for 1) = chr(10))
       and substring(corpo from i)
             ~ '^=(pod|begin|head[0-9]|over|item|for|encoding)\y'
    then
      fecha := position(chr(10) || '=cut' in substring(corpo from i));
      if fecha = 0
         or (
           position(chr(10) || '=end' in substring(corpo from i)) > 0
           and position(chr(10) || '=end' in substring(corpo from i))
               < fecha
         ) then
        fecha := position(
          chr(10) || '=end' in substring(corpo from i)
        );
      end if;
      if fecha = 0 then
        i := n + 1;
      else
        i := i + fecha;
        fecha := position(chr(10) in substring(corpo from i));
        if fecha = 0 then
          i := n + 1;
        else
          i := i + fecha;
        end if;
      end if;
      saida := saida || ' ';
    elsif (linguagem like 'plperl%' or linguagem like 'plruby%')
       and substring(corpo from i)
             ~ '^<<(~|-)?([''"`]?)([a-z_][a-z0-9_]*)\2'
       and (
         substring(corpo from i for 3) in ('<<~', '<<-')
         or substring(corpo from i + 2 for 1) in ('''', '"', '`')
         or substring(corpo from i + 3 for 1) in ('''', '"', '`')
         or rtrim(substring(corpo from 1 for i - 1)) = ''
         or right(rtrim(substring(corpo from 1 for i - 1)), 1)
              in ('=', '(', ',', ';', '!', '&', '|', '?', '{', ':',
                  '.', '>', '<')
         or rtrim(substring(corpo from 1 for i - 1))
              ~ ('\y(return|print|say|printf|puts|p|raise|warn'
                 || '|push|append|concat)$')
       ) then
      tag := (
        regexp_match(
          substring(corpo from i),
          '^<<(~|-)?([''"`]?)([a-z_][a-z0-9_]*)\2'
        )
      )[3];
      aspas := (
        regexp_match(
          substring(corpo from i),
          '^<<(~|-)?([''"`]?)([a-z_][a-z0-9_]*)\2'
        )
      )[2];
      pendente := tag;
      i := i + 2
        + (case when substring(corpo from i + 2 for 1) in ('~', '-')
                then 1 else 0 end)
        + 2 * length(coalesce(aspas, '')) + length(tag);
      if aspas = '`' then
        saida := saida || ' exec ( ';
      else
        saida := saida || chr(1) || 'lit' || chr(2);
      end if;
    elsif linguagem = 'plr'
       and (i = 1 or substring(corpo from i - 1 for 1) !~ '[a-z0-9_.$]')
       and substring(corpo from i) ~ '^r([''"])(-*)([\(\[\{])' then
      aspas := (
        regexp_match(substring(corpo from i), '^r([''"])(-*)([\(\[\{])')
      )[1];
      tag := (
        regexp_match(substring(corpo from i), '^r([''"])(-*)([\(\[\{])')
      )[2];
      abertura := (
        regexp_match(substring(corpo from i), '^r([''"])(-*)([\(\[\{])')
      )[3];
      fechamento := case abertura
        when '(' then ')' when '[' then ']' else '}' end;
      delimitador := fechamento || coalesce(tag, '') || aspas;
      fecha := position(
        delimitador in substring(
          corpo from i + 3 + length(coalesce(tag, ''))
        )
      );
      if fecha = 0 then
        i := n + 1;
      else
        i := i + 3 + length(coalesce(tag, '')) + fecha - 1
          + length(delimitador);
      end if;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif linguagem = 'plr' and c = '`' then
      fecha := position('`' in substring(corpo from i + 1));
      if fecha = 0 then
        i := n + 1;
      else
        i := i + 1 + fecha;
      end if;
      saida := saida || ' ';
    elsif linguagem like 'plperl%'
       and (i = 1 or substring(corpo from i - 1 for 1) !~ '[a-z0-9_$@%{]')
       and substring(corpo from i)
             ~ ('^(qq|qw|qx|qr|q|m|s|tr|y)[[:space:]]*'
                || '[^a-z0-9_[:space:]=;,.?:]')
    then
      tag := (
        regexp_match(
          substring(corpo from i), '^(qq|qw|qx|qr|q|m|s|tr|y)'
        )
      )[1];
      i := i + length(tag);
      while substring(corpo from i for 1) ~ '[[:space:]]' loop
        i := i + 1;
      end loop;
      partes := case when tag in ('s', 'tr', 'y') then 2 else 1 end;
      while partes > 0 and i <= n loop
        abertura := substring(corpo from i for 1);
        if partes = 1 and tag in ('s', 'tr', 'y')
           and abertura not in ('{', '(', '[', '<')
           and abertura !~ '[^a-z0-9_[:space:]]' then
          -- Segunda parte de s/a/b/: sem delimitador inicial,
          -- fecha no mesmo delimitador da primeira parte.
          abertura := fechamento;
          profundidade := 1;
        else
          fechamento := case abertura
            when '{' then '}' when '(' then ')'
            when '[' then ']' when '<' then '>'
            else abertura end;
          profundidade := 1;
          i := i + 1;
        end if;
        while i <= n and profundidade > 0 loop
          c := substring(corpo from i for 1);
          if c = '\' then
            i := i + 2;
          elsif abertura in ('{', '(', '[', '<')
                and c = abertura then
            profundidade := profundidade + 1;
            i := i + 1;
          elsif c = fechamento then
            profundidade := profundidade - 1;
            i := i + 1;
          else
            i := i + 1;
          end if;
        end loop;
        partes := partes - 1;
      end loop;
      if tag = 'qx' then
        saida := saida || ' exec ( ';
      else
        saida := saida || chr(1) || 'lit' || chr(2);
      end if;
    elsif linguagem like 'plruby%'
       and (i = 1 or substring(corpo from i - 1 for 1) !~ '[]a-z0-9_)]')
       and substring(corpo from i)
             ~ '^%[qQwWiIrsx]?[^a-z0-9_[:space:]=]' then
      i := i + 1;
      tag := '';
      if substring(corpo from i for 1) ~ '[qQwWiIrsx]' then
        tag := substring(corpo from i for 1);
        i := i + 1;
      end if;
      abertura := substring(corpo from i for 1);
      fechamento := case abertura
        when '{' then '}' when '(' then ')'
        when '[' then ']' when '<' then '>'
        else abertura end;
      profundidade := 1;
      i := i + 1;
      while i <= n and profundidade > 0 loop
        c := substring(corpo from i for 1);
        if c = '\' then
          i := i + 2;
        elsif abertura in ('{', '(', '[', '<')
              and c = abertura then
          profundidade := profundidade + 1;
          i := i + 1;
        elsif c = fechamento then
          profundidade := profundidade - 1;
          i := i + 1;
        else
          i := i + 1;
        end if;
      end loop;
      if tag = 'x' then
        saida := saida || ' exec ( ';
      else
        saida := saida || chr(1) || 'lit' || chr(2);
      end if;
    elsif c = '/'
       and (
         linguagem like 'plv8%'
         or linguagem in ('javascript', 'pljs')
       )
       and par not in ('//', '/*')
       and (
         rtrim(substring(corpo from 1 for i - 1)) = ''
         or right(rtrim(substring(corpo from 1 for i - 1)), 1)
              in ('=', '(', ',', ';', '!', '&', '|', '?', '{', '[',
                  ':', '+', '-', '*', '%', '<', '>', '~', '^')
         or rtrim(substring(corpo from 1 for i - 1))
              ~ '\y(return|typeof|case|delete|void|in|of|new|yield|await)$'
       ) then
      i := i + 1;
      partes := 0;
      while i <= n loop
        c := substring(corpo from i for 1);
        if c = '\' then
          i := i + 2;
        elsif c = '[' then
          partes := 1;
          i := i + 1;
        elsif c = ']' then
          partes := 0;
          i := i + 1;
        elsif c = '/' and partes = 0 then
          i := i + 1;
          exit;
        elsif c = chr(10) then
          exit;
        else
          i := i + 1;
        end if;
      end loop;
      while i <= n
            and substring(corpo from i for 1) ~ '[a-z]' loop
        i := i + 1;
      end loop;
      saida := saida || chr(1) || 'lit' || chr(2);
    elsif linguagem like 'pllua%'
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
           or linguagem like 'plsh%'
           or (
             linguagem like 'pltcl%'
             and (
               rtrim(substring(corpo from 1 for i - 1)) = ''
               or substring(corpo from i - 1 for 1) = chr(10)
               or right(
                    rtrim(substring(corpo from 1 for i - 1)), 1
                  ) in (';', '{')
             )
           )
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
         or linguagem like 'plruby%'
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
      if linguagem like 'plruby%' then
        saida := saida || ' exec ( ';
      else
        saida := saida || chr(1) || 'lit' || chr(2);
      end if;
    elsif c = '"' and linguagem not like 'pltcl%' then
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
      if procedural then
        saida := saida || chr(1) || 'lit' || chr(2);
      elsif ident ~ '^[a-z0-9_]+$' then
        saida := saida || ' ' || ident || ' ';
      else
        saida := saida || ' ';
      end if;
    elsif (
         c = ''''
         and linguagem not like 'pltcl%'
       )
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
    elsif c = '$' and not procedural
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
             corpo_original,
             pg_temp.vtx154_codigo4(prosrc, linguagem) as codigo,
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
                 pr.prosrc as corpo_original,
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
      union
      -- Referência catalogada sem EXECUTE do cliente nem
      -- trigger (follow-up do PR #782): expressão de policy,
      -- view/rule, default de coluna, constraint, índice,
      -- cast ou operador chama a função na operação da
      -- tabela/view, então ela é semente da mesma inspeção.
      select d.refobjid
        from pg_catalog.pg_depend d
       where d.refclassid = 'pg_catalog.pg_proc'::pg_catalog.regclass
         and d.classid in (
           'pg_catalog.pg_policy'::pg_catalog.regclass,
           'pg_catalog.pg_rewrite'::pg_catalog.regclass,
           'pg_catalog.pg_attrdef'::pg_catalog.regclass,
           'pg_catalog.pg_constraint'::pg_catalog.regclass,
           'pg_catalog.pg_class'::pg_catalog.regclass,
           'pg_catalog.pg_cast'::pg_catalog.regclass,
           'pg_catalog.pg_operator'::pg_catalog.regclass,
           'pg_catalog.pg_type'::pg_catalog.regclass,
           'pg_catalog.pg_statistic_ext'::pg_catalog.regclass,
           'pg_catalog.pg_publication_rel'::pg_catalog.regclass,
           'pg_catalog.pg_amproc'::pg_catalog.regclass,
           'pg_catalog.pg_opclass'::pg_catalog.regclass,
           'pg_catalog.pg_transform'::pg_catalog.regclass,
           'pg_catalog.pg_conversion'::pg_catalog.regclass,
           'pg_catalog.pg_ts_dict'::pg_catalog.regclass,
           'pg_catalog.pg_ts_parser'::pg_catalog.regclass,
           'pg_catalog.pg_proc'::pg_catalog.regclass,
           'pg_catalog.pg_foreign_data_wrapper'
             ::pg_catalog.regclass,
           'pg_catalog.pg_aggregate'::pg_catalog.regclass,
           'pg_catalog.pg_am'::pg_catalog.regclass,
           'pg_catalog.pg_collation'::pg_catalog.regclass,
           'pg_catalog.pg_event_trigger'
             ::pg_catalog.regclass,
           'pg_catalog.pg_foreign_server'
             ::pg_catalog.regclass,
           'pg_catalog.pg_language'::pg_catalog.regclass,
           'pg_catalog.pg_opfamily'::pg_catalog.regclass,
           'pg_catalog.pg_range'::pg_catalog.regclass,
           'pg_catalog.pg_statistic'::pg_catalog.regclass,
           'pg_catalog.pg_trigger'::pg_catalog.regclass,
           'pg_catalog.pg_ts_config'::pg_catalog.regclass,
           'pg_catalog.pg_ts_config_map'
             ::pg_catalog.regclass,
           'pg_catalog.pg_ts_template'::pg_catalog.regclass
         )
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
              || ('\y(eval|exec|execute|require|spi_\w+|plpy'
                  || '|storage|objects|buckets)\y')
         or f.codigo
              ~ '\y(getattr\s*\(\s*(plpy|pg|spi)\y'
              || '|__import__|importlib'
              || '|(loadstring|dofile|loadfile|load)\s*\('
              || '|uplevel\y)'
         or (f.linguagem like 'plperl%' and f.corpo ~ '`')
         or (
           f.linguagem like 'plperl%'
           and f.corpo_bruto ~ '@\{\s*\['
         )
        or (
           f.linguagem like 'plperl%'
           and f.corpo_bruto
                 ~ '\$\{\\?\s*(eval|exec|system)\y'
         )
        or (
           f.linguagem like 'plruby%'
           and f.corpo_bruto
                 ~ ('#\{[^}]*\y(eval|exec|system|spawn|popen'
                    || '|storage|objects|buckets|send'
                    || '|method|const_get|load|require'
                    || '|fork)\y')
         )
         or (
           f.linguagem like 'plperl%'
           and f.codigo
                 ~ ('\y(eval|exec|system)\s*(\(|'
                    || chr(1) || '|\$|@|\{)')
         )
         or (
           f.linguagem like 'plruby%'
           and f.codigo
                 ~ ('\y(eval|exec|system)\s*(\(|'
                    || chr(1) || '|[a-z_])')
         )
         or (
           f.linguagem like 'pltcl%'
           and (
             f.codigo
               ~ '(^|[;\[' || chr(10)
                 || '{])\s*(::)?(eval|exec|subst|uplevel|spi_\w+)\y'
             or f.corpo_bruto
                  ~ '\[\s*(::)?(spi_\w+|eval|exec|uplevel|subst)\y'
           )
         )
         or (
           f.linguagem = 'plr'
           and f.codigo ~ '\y(system|system2|shell)\s*\('
         )
         or (
           f.linguagem like 'pllua%'
           and f.codigo
                 ~ '\y(os\s*\.\s*execute|io\s*\.\s*popen)\s*\('
         )
         or (
           f.linguagem like 'plpython%'
           and f.codigo
                 ~ ('\y(os\s*\.\s*(system|popen|exec\w*'
                    || '|spawn\w*|fork|posix_spawn\w*)'
                    || '|subprocess|pty\s*\.\s*spawn)\y')
         )
         or (
           (
             f.linguagem like 'plv8%'
             or f.linguagem in ('javascript', 'pljs')
           )
           and (
             f.codigo ~ '\y(new\s+function|require)\s*\('
             or f.corpo_original ~ '\yFunction\s*\('
           )
         )
         or (
           f.linguagem like 'plruby%'
           and (
             f.codigo
               ~ ('\y(instance_eval|class_eval|module_eval'
                  || '|instance_exec|class_exec|module_exec'
                  || '|spawn|popen)\s*(\(|[a-z_]|{'
                  || chr(1) || ')')
             or f.codigo
                  ~ ('\y(load|require|require_relative)'
                     || '(\s*\(|\s+[a-z_]|\s*' || chr(1) || ')')
             or f.codigo ~ '\yautoload\s*\(?\s*:'
             or f.codigo
                  ~ ('\y(send|public_send|__send__)'
                     || '\s*\(?\s*:(eval|exec|system|spawn'
                     || '|load|require)\y')
             or f.codigo ~ '\yopen3\s*\.\s*\w+\s*\('
             or f.codigo ~ '\yfork\s*(\(|{)'
             or f.codigo
                  ~ ('\y(send|public_send|__send__)'
                     || '\s*\(?\s*:(instance_eval|class_eval'
                     || '|module_eval|popen|fork)\y')
             or f.codigo
                  ~ ('\ymethod\s*\(?\s*:(eval|exec|system'
                     || '|spawn|load|require|instance_eval'
                     || '|class_eval|module_eval|popen|fork)\y')
             or f.corpo_bruto
                  ~ ('\y(send|public_send|__send__|method)'
                     || '\s*\(?\s*[''"](eval|exec|system'
                     || '|spawn|load|require|instance_eval'
                     || '|class_eval|module_eval|popen|fork)'
                     || '[''"]')
             or f.corpo_bruto ~ '\yopen\s*\(?\s*[''"]\s*\|'
             or f.corpo_bruto
                  ~ ('\y(io|file)\s*\.\s*'
                     || '(read|open|foreach|readlines|binread)'
                     || '\s*\(?\s*[''"]\s*\|')
             or f.codigo ~ '\y(rubyvm|fiddle)\y'
             or f.codigo ~ '\yerb\s*\.\s*new\s*\('
             or f.codigo
                  ~ ('\y(kernel|object|module|class)'
                     || '\s*\.\s*const_get\s*\(')
             or f.codigo
                  ~ ('\y(send|public_send|__send__'
                     || '|method)\s*\(?\s*(?!['
                     || chr(1) || ':])[a-z_]')
             or f.codigo
                  ~ '\yobjectspace\s*\.\s*each_object\s*\('
             or f.codigo ~ '\ytracepoint\s*\.\s*new\s*\('
             or f.codigo
                  ~ ('\ydefine_method\s*\(?\s*(?!'
                     || chr(1) || '|:)[a-z_]')
           )
         )
         or (
           f.linguagem like 'plperl%'
           and (
             f.corpo_bruto
               ~ '\yopen\s*\(?\s*[^;]*[''"]\s*-?\||\|\s*[''"]'
             or f.codigo ~ '\y(do|require)\s*(\$|@|\()'
             or f.codigo ~ ('\yrequire\s+' || chr(1))
             or f.codigo ~ ('\ydo\s+' || chr(1))
             or f.codigo ~ '\yrequire\s+[a-z_]'
             or f.corpo_original
                  ~ '\yuse\s+([A-Z][A-Za-z0-9_]*'
                    || '|[a-z][a-z0-9_]*::)'
             or f.codigo
                  ~ '\yopen\s*\(?[^;,]*,\s*\$[a-z_]\w*'
                    || '\s*[,);]'
             or f.codigo
                  ~ ('\yuse\s+(?!(strict|warnings|feature'
                     || '|utf8|constant|lib|base|parent|vars'
                     || '|subs|fields|attributes|autodie'
                     || '|experimental|open|integer|bytes|re'
                     || '|overload|locale|sigtrap|encoding'
                     || '|mro|if|less|sort|diagnostics'
                     || '|charnames|filetest|ops|blib'
                     || '|vmsish)\y)[a-z_]')
             or f.codigo ~ '&\s*\$[a-z_]'
             or f.codigo ~ '\$[a-z_]\w*\s*->\s*\('
             or f.codigo ~ '&\s*\{\s*\$[a-z_]'
             or f.codigo ~ '\$\$[a-z_]\w*\s*\('
             or f.codigo
                  ~ ('(^|[^$a-z0-9_])fork\s*(;|\(|\)|'
                     || chr(10) || '|$|\s+(or|and)\y)')
             or f.codigo
                  ~ ('\ytie\s+(my\s+)?[%@$][a-z_]\w*'
                     || '\s*,\s*\$[a-z_]')
           )
         )
         or (
           f.linguagem like 'plpython%'
           and (
             f.codigo
               ~ ('\ygetattr\s*\(\s*(os|subprocess|pty'
                  || '|__builtins__|builtins|sys)\y')
             or f.codigo
                  ~ '\yvars\s*\(\s*(os|subprocess|pty|sys)\y'
             or f.codigo ~ '\yglobals\s*\(\s*\)\s*\['
             or f.codigo ~ '(^|[^.a-z0-9_])compile\s*\('
             or f.codigo ~ '\y(__builtins__|builtins)\s*\['
             or f.codigo ~ '\ylocals\s*\(\s*\)\s*\['
             or f.codigo
                  ~ '\yvars\s*\(\s*(__builtins__|builtins)\y'
             or f.codigo ~ '\yctypes\y'
             or f.codigo
                  ~ ('\y(os|subprocess|pty|__builtins__'
                     || '|builtins|sys)\s*\.\s*(__dict__\s*\['
                     || '|__getattribute__\s*\()')
             or f.codigo
                  ~ ('\y(pty\s*\.\s*fork|runpy'
                     || '|code\s*\.\s*'
                     || '(interact|compile_command))\y')
             or f.codigo ~ '\yvars\s*\(\s*\)\s*\['
             or f.codigo ~ '\ysys\s*\.\s*modules\y'
             or f.codigo
                  ~ '\yoperator\s*\.\s*'
                    || '(attrgetter|methodcaller|call)\s*\('
             or f.codigo
                  ~ ('\y(globals|locals|vars)\s*\(\s*\)'
                     || '\s*\.\s*get\s*\(')
             or f.codigo ~ '\yexec_module\s*\('
             or f.codigo
                  ~ '\y(pickle|marshal)\s*\.\s*loads\s*\('
             or f.codigo
                  ~ '\y(__subclasses__|__globals__)\y'
             or f.codigo ~ '\yfunctiontype\s*\('
             or f.codigo ~ '\ymultiprocessing\y'
             or f.codigo
                  ~ '\ycreate_subprocess\w*\s*\('
             or f.codigo ~ '\ybreakpoint\s*\('
             or f.codigo
                  ~ ('\ycode\s*\.\s*'
                     || '(interactiveinterpreter'
                     || '|interactiveconsole)\s*\(')
             or f.codigo ~ '\ycodetype\s*\('
             or f.codigo ~ '\yprocesspoolexecutor\s*\('
             or f.codigo ~ '\ysubprocess_exec\s*\('
           )
         )
         or (
           (
             f.linguagem like 'plv8%'
             or f.linguagem in ('javascript', 'pljs')
           )
           and (
             f.codigo ~ '\yimport\s*\('
             or f.codigo
                  ~ '\y(apply|call)\s*\(\s*(eval|function)\y'
             or f.codigo
                  ~ ('\yplv8\s*\.\s*(execute|find_function'
                     || '|prepare)\s*\(')
             or f.codigo
                  ~ '\yconstructor\s*\.\s*constructor\y'
             or f.codigo
                  ~ '\y(eval|function)\s*\.\s*'
                    || '(call|apply|bind)\s*\('
             or f.codigo
                  ~ '\yconstruct\s*\(\s*(eval|function)\y'
             or f.codigo
                  ~ ('\ywebassembly\s*\.\s*'
                     || '(compile|instantiate|module|instance)\y')
             or f.codigo
                  ~ ('\(\s*([a-z0-9_.$]+\s*,\s*)?'
                     || '(eval|function)\s*\)\s*\(')
             or f.codigo ~ '\yglobalthis\s*\['
             or f.codigo
                  ~ ('\yreflect\s*\.\s*get\s*\(\s*'
                     || 'globalthis\y')
             or f.codigo
                  ~ '\y__proto__\s*\.\s*constructor\y'
             or f.codigo ~ '\.\s*constructor\s*\('
             or f.codigo ~ '\ythis\s*\['
             or f.codigo
                  ~ ('\ygetownpropertydescriptors?'
                     || '\s*\(\s*(globalthis|this)\y')
             or f.codigo
                  ~ ('\yreflect\s*\.\s*get\s*\(\s*'
                     || 'this\y')
             or f.codigo ~ '\[\s*(eval|function)\s*\]'
             or f.codigo
                  ~ '\{\s*[a-z_]\w*\s*:\s*eval\y'
             or f.corpo_bruto
                  ~ '\[\s*[''"]constructor[''"]\s*\]\s*\('
             or f.codigo
                  ~ ('\y(object\s*\.\s*(values|entries|keys)'
                     || '|reflect\s*\.\s*ownkeys)'
                     || '\s*\(\s*(globalthis|this)\y')
             or f.codigo
                  ~ ('\y(settimeout|setinterval)\s*\(\s*'
                     || chr(1))
           )
         )
         or (
           f.linguagem like 'pltcl%'
           and (
             f.codigo ~ '\y(interp|namespace)\s+eval\y'
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*(::)?(apply|load|source)\y')
             or f.codigo ~ '\$\w+\s+eval\y'
             or f.codigo ~ '\yopen\s+\|'
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*[a-z_][a-z0-9_]*\s+eval\y')
             or f.codigo ~ '\ynamespace\s+(inscope|code)\y'
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*(::)?package\s+require\y')
             or f.codigo
                  ~ ('\y(after|coroutine)\y[^;' || chr(10)
                     || ']*\yeval\y')
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*(::)?(time|catch|try)'
                     || '\s+\$[a-z_]')
             or f.codigo
                  ~ ('\yif\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*\{\*\}\s*\$[a-z_]')
             or f.codigo
                  ~ ('\yafter\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('(^|[;\[' || chr(10)
                     || '{])\s*(::)?(foreach|while|for'
                     || '|proc|tailcall)\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('\ydict\s+for\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('(^|[;[' || chr(10)
                     || '{])\s*(::)?(coroutine|fileevent|lmap)'
                     || '\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('\ytry\y[^;' || chr(10)
                     || ']*\y(finally|on\s+[a-z_]+)'
                     || '\s+\$[a-z_]')
             or f.codigo
                  ~ ('\ytrace\s+add\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ '\yinterp\s+(invokehidden|alias)\y'
             or f.codigo ~ '\$\w+\s+invokehidden\y'
             or f.codigo
                  ~ ('\ydict\s+(map|filter|with|update)'
                     || '\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
             or f.codigo
                  ~ ('\ybind\y[^;' || chr(10)
                     || ']*\s\$[a-z_]\w*\s*(;|'
                     || chr(10) || '|$)')
           )
         )
         or (
           f.linguagem = 'plr'
           and (
             f.codigo
               ~ ('\y(source|pipe|library|require'
                  || '|dyn\.load|sys\.source)\s*\(')
             or f.codigo
                  ~ ('\.\s*(call|external)'
                     || '(\w*|\s*\.\s*\w+)?\s*\(')
             or f.codigo ~ '\ymatch\.fun\s*\('
             or f.codigo
                  ~ ('\y(loadnamespace|getfromnamespace'
                     || '|attach|evalq|requirenamespace'
                     || '|attachnamespace|getexportedvalue)'
                     || '\s*\(')
             or f.codigo ~ '\.(internal|primitive)\s*\('
             or f.codigo
                  ~ '\y(getfunction|library\.dynam)\s*\('
             or f.corpo_bruto
                  ~ ('\y(get|get0|mget)\s*\(\s*[''"]'
                     || '(system|system2|shell|pipe'
                     || '|source|library|require'
                     || '|dyn\.load|sys\.source|eval'
                     || '|parse)[''"]')
             or f.codigo ~ '\.\s*(c|fortran)\s*\('
             or f.codigo
                  ~ '\yeval\s*\.\s*(parent|global)\s*\('
             or f.codigo
                  ~ '\y(unserialize|readrds|getanywhere)\s*\('
             or f.codigo
                  ~ ('\ymget\s*\(\s*(?!' || chr(1)
                     || ')[a-z_]')
             or f.codigo
                  ~ ('\ygets3method\s*\(\s*(?!' || chr(1)
                     || ')[a-z_]')
           )
         )
         or (
           f.linguagem like 'pllua%'
           and (
             f.codigo ~ '\y(require|loadlib)\s*\('
             or f.codigo
                  ~ ('\y(require|dofile|loadfile|loadstring'
                     || '|load)\s*' || chr(1))
             or f.codigo
                  ~ '\y(require|load|loadstring|dofile'
                    || '|loadfile)\s*[,)]'
             or f.codigo ~ '\y(getfenv|setfenv)\s*\('
             or f.codigo
                  ~ ('\ydebug\s*\.\s*(getregistry'
                     || '|getinfo|getupvalue|setupvalue'
                     || '|sethook|getmetatable'
                     || '|setmetatable|getlocal|setlocal)'
                     || '\s*\(')
             or f.codigo
                  ~ '\yrawget\s*\(\s*(_g|_env)\y'
             or f.codigo ~ '\y(_g|_env)\s*\['
             or f.codigo
                  ~ ('\ygetmetatable\s*\(\s*'
                     || '(_g|_env)\y')
             or f.codigo
                  ~ ('\ypackage\s*\.\s*'
                     || '(loaded|preload|searchers|loaders)'
                     || '\s*\[')
             or f.codigo
                  ~ ('\yrawget\s*\(\s*package\s*\.\s*'
                     || '(loaded|preload|searchers|loaders)\y')
             or f.codigo ~ '\ystring\s*\.\s*dump\s*\('
           )
         )
         or (
           f.linguagem like 'plsh%'
           and f.codigo ~ '\$\(|`'
         )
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

drop function pg_temp.vtx154_codigo4(text, text);
