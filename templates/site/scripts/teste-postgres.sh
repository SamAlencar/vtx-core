#!/usr/bin/env bash
# VTX-201: prova ao vivo da migração do contato num Postgres local (não roda
# no CI, que não tem Postgres). Cria um banco descartável, imita os papéis do
# Supabase, aplica as migrações como dono sem superusuário e roda
# tests/postgres/contato.sql.
# Uso: PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres bash scripts/teste-postgres.sh
set -euo pipefail
cd "$(dirname "$0")/.."

PGHOST="${PGHOST:-127.0.0.1}"
PGPORT="${PGPORT:-5432}"
PGUSER="${PGUSER:-postgres}"
BANCO="site_contato_teste_$$"
export PGOPTIONS="-c client_min_messages=warning"
PSQL=(psql -h "$PGHOST" -p "$PGPORT" -v ON_ERROR_STOP=1 -q --no-psqlrc)

"${PSQL[@]}" -U "$PGUSER" -d postgres -c "create database $BANCO"
trap '"${PSQL[@]}" -U "$PGUSER" -d postgres -c "drop database if exists $BANCO" >/dev/null' EXIT

"${PSQL[@]}" -U "$PGUSER" -d "$BANCO" -f scripts/supabase-local.sql
"${PSQL[@]}" -U "$PGUSER" -d "$BANCO" -c "grant create on database $BANCO to migrador"
for m in supabase/migrations/*.sql; do
  "${PSQL[@]}" -U migrador -d "$BANCO" -f "$m"
done
"${PSQL[@]}" -U "$PGUSER" -d "$BANCO" -o /dev/null -f tests/postgres/contato.sql
echo "contato: prova ao vivo ok"
