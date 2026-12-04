#!/usr/bin/env bash
# Teste ao vivo de RLS, grants e retomada da migração memoria_sessao (VTX-216).
# Sobe um cluster Postgres temporário (não usa a porta 5432 nem o data
# dir da Evolution). Opcional no CI: rode à mão quando houver initdb.
#
# Variáveis opcionais:
#   PG_BIN  diretório com initdb e pg_ctl (senão: PATH, depois `pg_config --bindir`)
#   PSQL    cliente psql (senão: PATH, ou $PG_BIN/psql)
#   DADOS   data dir temporário (padrão: /workspace/pg-acoes-memoria-tmp, ou mktemp).
#          Só aceita /workspace/pg-acoes-* ou ${TMPDIR:-/tmp}/pg-acoes-*; recusa o resto.
#   PORTA   porta de escuta (padrão: 55433; recusa 5432)
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
MIGRACAO="$RAIZ/supabase/migrations/20261204000000_memoria_sessao.sql"

resolver_binario() {
  local nome="$1"
  if command -v "$nome" >/dev/null 2>&1; then
    command -v "$nome"
    return 0
  fi
  if [[ -n "${PG_BIN:-}" && -x "$PG_BIN/$nome" ]]; then
    echo "$PG_BIN/$nome"
    return 0
  fi
  return 1
}

if [[ -z "${PG_BIN:-}" ]]; then
  if command -v pg_config >/dev/null 2>&1; then
    PG_BIN="$(pg_config --bindir)"
  fi
fi
if [[ -n "${PG_BIN:-}" ]]; then
  export PATH="$PG_BIN:$PATH"
fi

INITDB="$(resolver_binario initdb || true)"
PGCTL="$(resolver_binario pg_ctl || true)"
if [[ -z "$INITDB" || -z "$PGCTL" ]]; then
  echo "teste-rls-memoria: initdb e pg_ctl não estão no PATH." >&2
  echo "  Defina PG_BIN para o diretório dos binários do Postgres (o que contém initdb e pg_ctl)," >&2
  echo "  ou instale o servidor e deixe initdb/pg_ctl no PATH, ou tenha pg_config --bindir acessível." >&2
  exit 2
fi
if [[ -z "${PSQL:-}" ]]; then
  if resolver_binario psql >/dev/null; then
    PSQL="$(resolver_binario psql)"
  else
    echo "teste-rls-memoria: psql não está no PATH. Defina PSQL ou PG_BIN." >&2
    exit 2
  fi
fi

NOME="teste-rls-acoes"
LIB_GUARDA="$(cd "$(dirname "$0")" && pwd)/lib/guarda_dados_pg.sh"
if [[ ! -f "$LIB_GUARDA" ]]; then
  echo "teste-rls-memoria: não achei $LIB_GUARDA" >&2
  exit 2
fi
# shellcheck source=lib/guarda_dados_pg.sh
source "$LIB_GUARDA"

if [[ -d /workspace ]]; then
  DADOS="${DADOS:-/workspace/pg-acoes-memoria-tmp}"
else
  DADOS="${DADOS:-$(mktemp -d "${TMPDIR:-/tmp}/pg-acoes-memoria.XXXXXX")}"
fi
PORTA="${PORTA:-55433}"
validar_dados "$DADOS"
LOG="$DADOS/postgres.log"
if [[ ! -f "$MIGRACAO" ]]; then
  echo "teste-rls-memoria: migração não encontrada: $MIGRACAO" >&2
  exit 2
fi
if [[ "$DADOS" == *evolution-pgdata* ]]; then
  echo "teste-rls-memoria: recuso usar o data dir da Evolution" >&2
  exit 2
fi
if [[ "$PORTA" == "5432" ]]; then
  echo "teste-rls-memoria: recuso a porta 5432 (Evolution)" >&2
  exit 2
fi

derrubar() {
  if [[ -d "$DADOS" && -f "$DADOS/postmaster.pid" ]]; then
    "$PGCTL" -D "$DADOS" -w stop -m fast >/dev/null 2>&1 || true
  fi
  remover_dados
}
trap derrubar EXIT

remover_dados
"$INITDB" -D "$DADOS" -E UTF8 --locale=C --no-sync --auth=trust --username=postgres >/dev/null
cat >> "$DADOS/postgresql.conf" << EOF
listen_addresses = '127.0.0.1'
port = $PORTA
unix_socket_directories = '$DADOS'
logging_collector = off
EOF

"$PGCTL" -D "$DADOS" -w start -l "$LOG" >/dev/null

psqlq() {
  "$PSQL" -h 127.0.0.1 -p "$PORTA" -U postgres -d postgres -v ON_ERROR_STOP=1 --no-psqlrc "$@"
}
psql_setup() {
  psqlq -q "$@"
}

# Papéis e auth.uid() no estilo Supabase, sem tocar em nenhum outro cluster.
psql_setup << 'SQL'
create schema if not exists auth;

create table auth.users (
  id uuid primary key
);

create or replace function auth.uid()
returns uuid
language sql
stable
as $$
  select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid
$$;

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then
    create role anon nologin;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then
    create role authenticated nologin;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then
    create role service_role nologin bypassrls;
  else
    alter role service_role bypassrls;
  end if;
end
$$;

grant usage on schema public to anon, authenticated, service_role;
grant usage on schema auth to authenticated, service_role;
grant execute on function auth.uid() to anon, authenticated, service_role;
SQL


psql_setup -f "$MIGRACAO" >/dev/null

USUARIO_A='11111111-1111-4111-8111-111111111111'
USUARIO_B='22222222-2222-4222-8222-222222222222'
SESSAO='55555555-5555-4555-8555-555555555555'

psql_setup << SQL
insert into auth.users (id) values ('$USUARIO_A'), ('$USUARIO_B');
SQL

falhas=0
ok() { echo "  ok: $1"; }
falhou() { echo "  FALHOU: $1" >&2; falhas=$((falhas + 1)); }

# Uma sessão: setup quieto (role + uid) + um comando. ON_ERROR_STOP no psqlq.
sessao() {
  local uid="$1"
  local corpo="$2"
  psqlq -tA << SQL
\\set QUIET on
set role $3;
do \$\$ begin perform set_config('request.jwt.claim.sub', '$uid', false); end \$\$;
\\set QUIET off
$corpo
SQL
}

como_autenticado() { sessao "$1" "$2" authenticated; }
como_service() {
  psqlq -tA << SQL
\\set QUIET on
set role service_role;
\\set QUIET off
$1
SQL
}

como_anon() {
  psqlq -tA << SQL
\\set QUIET on
set role anon;
\\set QUIET off
$1
SQL
}

nega() {
  # $1 descrição, $2 saída, $3 rc
  if [[ $3 -ne 0 ]] && echo "$2" | grep -qi "$4"; then
    ok "$1"
  else
    falhou "$1 (rc=$3): $2"
  fi
}

# 1. service_role abre a sessão e anexa em duas chamadas (retomada).
if saida=$(como_service "select public.memoria_anexar('$SESSAO'::uuid, '$USUARIO_A'::uuid, 'exemplo', '[{\"papel\":\"usuario\",\"texto\":\"oi\"},{\"papel\":\"assistente\",\"texto\":\"olá\"}]'::jsonb);
select public.memoria_anexar('$SESSAO'::uuid, '$USUARIO_A'::uuid, 'exemplo', '[{\"papel\":\"usuario\",\"texto\":\"e agora?\"}]'::jsonb);"); then
  if [[ "$(echo "$saida" | tr '\n' ' ')" == "2 3 " ]]; then
    ok "service_role anexa em ordem (2, depois 3)"
  else
    falhou "memoria_anexar devolveu: $saida"
  fi
else
  falhou "service_role deveria anexar: $saida"
fi

# 2. Retomar: o dono lê as mensagens anteriores em ordem.
if saida=$(como_autenticado "$USUARIO_A" "select string_agg(papel || ':' || texto, ',' order by ordem) from public.mensagens_agente where execucao_id = '$SESSAO';"); then
  if [[ "$saida" == "usuario:oi,assistente:olá,usuario:e agora?" ]]; then
    ok "dono retoma a sessão com as mensagens anteriores em ordem"
  else
    falhou "retomada veio: $saida"
  fi
else
  falhou "select do dono em mensagens_agente"
fi

# 3. Outro usuário não vê sessão nem mensagens (RLS).
if saida=$(como_autenticado "$USUARIO_B" "select (select count(*) from public.execucoes_agente) || '|' || (select count(*) from public.mensagens_agente);"); then
  if [[ "$saida" == "0|0" ]]; then
    ok "usuário B não lê a sessão do A"
  else
    falhou "usuário B viu $saida (deveria ser 0|0)"
  fi
else
  falhou "select do usuário B falhou: $saida"
fi

# 4. authenticated não insere, atualiza nem apaga; não chama a RPC.
set +e
saida=$(como_autenticado "$USUARIO_A" "insert into public.mensagens_agente (execucao_id, usuario_id, ordem, papel, texto) values ('$SESSAO', '$USUARIO_A', 9, 'assistente', 'forjada');" 2>&1); rc=$?
nega "authenticated não insere mensagem" "$saida" $rc 'permission denied'
saida=$(como_autenticado "$USUARIO_A" "update public.mensagens_agente set texto = 'x' where execucao_id = '$SESSAO';" 2>&1); rc=$?
nega "authenticated não atualiza mensagem" "$saida" $rc 'permission denied'
saida=$(como_autenticado "$USUARIO_A" "delete from public.execucoes_agente where id = '$SESSAO';" 2>&1); rc=$?
nega "authenticated não apaga sessão" "$saida" $rc 'permission denied'
saida=$(como_autenticado "$USUARIO_A" "select public.memoria_anexar('$SESSAO'::uuid, '$USUARIO_A'::uuid, 'exemplo', '[]'::jsonb);" 2>&1); rc=$?
nega "authenticated não chama memoria_anexar" "$saida" $rc 'permission denied'

# 5. A RPC recusa anexar na sessão de outro usuário; nada é gravado.
saida=$(como_service "select public.memoria_anexar('$SESSAO'::uuid, '$USUARIO_B'::uuid, 'exemplo', '[{\"papel\":\"usuario\",\"texto\":\"intruso\"}]'::jsonb);" 2>&1); rc=$?
nega "memoria_anexar recusa a sessão de outro usuário" "$saida" $rc 'não pertence'

# 6. FK composta: mensagem com usuario_id diferente do dono é recusada.
saida=$(como_service "insert into public.mensagens_agente (execucao_id, usuario_id, ordem, papel, texto) values ('$SESSAO', '$USUARIO_B', 9, 'usuario', 'x');" 2>&1); rc=$?
nega "FK composta recusa mensagem de outro usuário na sessão" "$saida" $rc 'foreign key'
set -e

if saida=$(como_service "select count(*) from public.mensagens_agente where execucao_id = '$SESSAO';"); then
  if [[ "$saida" == "3" ]]; then
    ok "as recusas não gravaram nada (3 mensagens)"
  else
    falhou "esperava 3 mensagens, veio $saida"
  fi
else
  falhou "contagem final como service_role"
fi

# 7. anon não lê nada.
for alvo in public.execucoes_agente public.mensagens_agente; do
  set +e
  saida=$(como_anon "select count(*) from $alvo;" 2>&1); rc=$?
  set -e
  nega "anon não lê $alvo" "$saida" $rc 'permission denied'
done

if [[ "$falhas" -ne 0 ]]; then
  echo "teste-rls-memoria: $falhas falha(s)" >&2
  exit 1
fi
echo "teste-rls-memoria: todas as provas passaram (cluster temporário na porta $PORTA)."
