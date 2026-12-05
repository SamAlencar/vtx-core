#!/usr/bin/env bash
# VTX-225: instala o hook de pre-push que recusa push para main.
# Copia .githooks/pre-push para o diretório de hooks do clone (vale para todas as
# worktrees). Não usa core.hooksPath, para não quebrar o `pre-commit install`
# do gitleaks (VTX-173). Rode de novo depois de atualizar o hook.
set -euo pipefail

# Origem: o hook ao lado deste script; destino: o clone do diretório atual.
origem="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.githooks/pre-push"
marca="vtx-core VTX-225"

[[ -f "$origem" ]] || { echo "instalar_hooks: $origem não existe." >&2; exit 1; }
if [[ -n "$(git config --get core.hooksPath || true)" ]]; then
  echo "instalar_hooks: core.hooksPath está definido; instale o hook à mão nesse diretório." >&2
  exit 1
fi

dir_hooks="$(git rev-parse --path-format=absolute --git-path hooks)"
destino="$dir_hooks/pre-push"
mkdir -p "$dir_hooks"
if [[ -e "$destino" ]] && ! grep -q "$marca" "$destino"; then
  echo "instalar_hooks: já existe um pre-push que não é o do vtx-core em $destino; não sobrescrevo." >&2
  exit 1
fi
cp "$origem" "$destino"
chmod +x "$destino"
echo "instalar_hooks: pre-push instalado em $destino"
