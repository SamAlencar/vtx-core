#!/usr/bin/env bash
# VTX-202 recorte 3: prova ao vivo do repositório Postgres com RLS, num Postgres
# local (não roda no CI, que não tem Postgres). Cria um banco descartável,
# imita os papéis do Supabase, aplica as migrações e roda tests/postgres.live.test.ts.
# Uso: PGHOST=127.0.0.1 PGPORT=55446 PGUSER=postgres bash scripts/teste-postgres.sh
set -euo pipefail
cd "$(dirname "$0")/.."

PGHOST="${PGHOST:-127.0.0.1}"
PGPORT="${PGPORT:-5432}"
PGUSER="${PGUSER:-postgres}"
BANCO="api_rls_teste_$$"
PSQL=(psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -v ON_ERROR_STOP=1 -q --no-psqlrc)

"${PSQL[@]}" -d postgres -c "create database $BANCO"
trap '"${PSQL[@]}" -d postgres -c "drop database if exists $BANCO" >/dev/null' EXIT

"${PSQL[@]}" -d "$BANCO" -f scripts/supabase-local.sql
for m in supabase/migrations/*.sql; do
  "${PSQL[@]}" -d "$BANCO" -f "$m"
done

API_PG_LIVE=1 \
  DATABASE_URL="postgresql://api_app@$PGHOST:$PGPORT/$BANCO" \
  DATABASE_URL_ADMIN="postgresql://$PGUSER@$PGHOST:$PGPORT/$BANCO" \
  npx vitest run tests/postgres.live.test.ts
