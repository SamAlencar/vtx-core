#!/usr/bin/env bash
# Portão de merge do vtx-core (VTX-214/VTX-227): só chama gh pr merge com CI
# verde e veredito do revisor na HEAD exata. Com VTX_REVISOR_LOGINS
# configurada (logins separados por vírgula), o veredito só vale se vier de
# uma dessas identidades e nunca do autor do PR; sem a variável, vale a fase
# atual registrada (mesma conta, sessão revisora distinta) com aviso explícito.
set -euo pipefail

uso() {
  echo "uso: $0 <numero-do-pr>" >&2
  exit 2
}

[[ $# -eq 1 && "$1" =~ ^[0-9]+$ ]] || uso
PR="$1"

precisa() {
  echo "mesclar_pr: $*" >&2
  exit 1
}

REPO="$(gh repo view --json nameWithOwner --jq '.nameWithOwner')"
meta="$(gh pr view "$PR" --json headRefOid,state,labels,url,author)"
estado="$(printf '%s' "$meta" | jq -r '.state')"
sha="$(printf '%s' "$meta" | jq -r '.headRefOid')"
url="$(printf '%s' "$meta" | jq -r '.url')"
sensivel="$(printf '%s' "$meta" | jq -r '[.labels[].name] | index("precisa do Samuel") | if . then "sim" else "nao" end')"
autor="$(printf '%s' "$meta" | jq -r '.author.login // empty')"
executor="$(gh api user --jq .login)"

[[ "$estado" == "OPEN" ]] || precisa "PR #$PR não está aberto (estado=$estado)."
[[ -n "$autor" && -n "$executor" ]] || precisa "não consegui identificar o autor do PR e o usuário GitHub autenticado."
[[ "$autor" != "$executor" ]] || precisa "o usuário autenticado ($executor) é o autor do PR #$PR; produtor não pode integrar o próprio PR. O verificador autorizado deve integrar pela API do GitHub."
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || precisa "não consegui ler a HEAD do PR #$PR."

curto="${sha:0:7}"

# VTX-227: identidade do revisor. A allowlist é configuração do ambiente,
# nunca inferida do comentário: login fora dela (ou o do autor, mesmo se
# listado) não produz veredito válido. Entrada inválida recusa o merge em
# vez de ser ignorada em silêncio.
revisores_json="[]"
if [[ -n "${VTX_REVISOR_LOGINS:-}" ]]; then
  revisores=()
  IFS=',' read -r -a entradas <<< "$VTX_REVISOR_LOGINS"
  for entrada in "${entradas[@]}"; do
    login="$(printf '%s' "$entrada" | tr '[:upper:]' '[:lower:]' | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
    [[ -n "$login" ]] || continue
    [[ "$login" =~ ^[a-z0-9]([a-z0-9-]{0,37}[a-z0-9])?(\[bot\])?$ ]] \
      || precisa "VTX_REVISOR_LOGINS contém login inválido: $entrada"
    revisores+=("$login")
  done
  [[ "${#revisores[@]}" -gt 0 ]] \
    || precisa "VTX_REVISOR_LOGINS configurada mas vazia; recuso o merge sem identidade de revisor."
  revisores_json="$(printf '%s\n' "${revisores[@]}" | jq -R . | jq -s 'unique')"
else
  echo "mesclar_pr: aviso: VTX_REVISOR_LOGINS não configurada; fase atual sem identidade GitHub distinta do revisor (VTX-227)." >&2
fi
autor_min="$(printf '%s' "$autor" | tr '[:upper:]' '[:lower:]')"

# Campos reais de `gh pr checks --json` (gh 2.103.0): bucket, completedAt,
# description, event, link, name, startedAt, state, workflow. Não existe
# `conclusion`. O próprio `gh` classifica `state` em bucket: pass/skipping = ok,
# pending = pendente, fail/cancel = vermelho. Sem `|| true` o comando sai 1
# (vermelho) ou 8 (pendente) e, com set -e, o script morreria antes de recusar.
checks_json="$(gh pr checks "$PR" --json name,state,bucket || true)"
printf '%s' "$checks_json" | jq -e 'type == "array"' >/dev/null \
  || precisa "falha ao ler os checks do PR #$PR."
total="$(printf '%s' "$checks_json" | jq 'length')"
[[ "$total" -gt 0 ]] || precisa "PR #$PR não tem checks."

falha=0
pend=0
ok=0
while IFS=$'\t' read -r bucket name; do
  b="$(printf '%s' "$bucket" | tr '[:upper:]' '[:lower:]')"
  case "$b" in
    pass|skipping) ok=$((ok + 1)) ;;
    pending) pend=$((pend + 1)) ;;
    fail|cancel) falha=$((falha + 1)) ;;
    *) falha=$((falha + 1)) ;;
  esac
done < <(printf '%s' "$checks_json" | jq -r '.[] | [.bucket, .name] | @tsv')

[[ "$falha" -eq 0 ]] || precisa "PR #$PR tem check vermelho ($falha). Recuso o merge."
[[ "$pend" -eq 0 ]] || precisa "PR #$PR tem check pendente ($pend). Recuso o merge."
[[ "$ok" -gt 0 ]] || precisa "PR #$PR não tem check verde."

# Sem --paginate o gh só devolve os 30 comentários mais antigos; jq -s add
# junta as páginas (cada uma é um array) numa lista só.
comentarios="$(gh api --paginate "repos/${REPO}/issues/${PR}/comments" | jq -s 'add')"

# Formato do revisor daqui em diante (primeira linha):
#   **Veredito: <texto>** (HEAD `<sha>`)
# <sha> é prefixo de 7+ hex da HEAD atual (curto ou completo). Na HEAD de
# merge só passa **Aprovado** (ou o aval delegado em PR sensível).
# Com allowlist, só comentários de identidade revisora configurada e
# distinta do autor contam; veredito de outra identidade é ignorado aqui e
# recusado abaixo quando é o único na HEAD. Sem allowlist (fase atual), o
# filtro de identidade não se aplica e o aviso acima já registrou isso.
veredito_e_revisor="$(printf '%s' "$comentarios" | jq -r --arg sha "$sha" \
  --argjson revisores "$revisores_json" --arg autor "$autor_min" '
  [ .[]
    | select(.body and .user.login)
    | (.user.login | ascii_downcase) as $login
    | select(($revisores | length) == 0
             or (($revisores | index($login)) != null and $login != $autor))
    | {login: $login,
       captura: ((.body | split("\n")[0])
         | capture("^\\*\\*Veredito:\\s*(?<v>[^*]+)\\*\\*[^\\n]*HEAD[ `]*`(?<h>[0-9a-f]{7,40})`")?)}
    | select(.captura and (.captura.h as $h | $sha | startswith($h)))
    | [(.captura.v | gsub("^\\s+|\\s+$";"")), .login]
  ] | last // empty | @tsv
')"
veredito="$(printf '%s' "$veredito_e_revisor" | cut -f1)"
revisor="$(printf '%s' "$veredito_e_revisor" | cut -f2)"

if [[ -z "$veredito" && "$revisores_json" != "[]" ]]; then
  veredito_outra_identidade="$(printf '%s' "$comentarios" | jq -r --arg sha "$sha" '
    [ .[]
      | select(.body)
      | (.body | split("\n")[0])
      | capture("^\\*\\*Veredito:\\s*(?<v>[^*]+)\\*\\*[^\\n]*HEAD[ `]*`(?<h>[0-9a-f]{7,40})`")?
      | select(. and (.h as $h | $sha | startswith($h)))
    ] | length
  ')"
  if [[ "$veredito_outra_identidade" -gt 0 ]]; then
    precisa "PR #$PR ($curto) tem veredito nesta HEAD, mas de identidade fora de VTX_REVISOR_LOGINS ou do próprio autor; só a identidade do revisor libera o merge (VTX-227). Recuso o merge."
  fi
fi

[[ -n "$veredito" ]] || precisa "PR #$PR ($curto) não tem veredito do revisor nesta HEAD no formato «**Veredito: …** (HEAD \`sha\`)». Recuso o merge."

if [[ "$veredito" == "Aprovado com ressalvas"* ]]; then
  precisa "PR #$PR tem «Aprovado com ressalvas» nesta HEAD; as ressalvas precisam ser aplicadas e pede-se veredito novo (Aprovado) na HEAD final."
fi

if [[ "$sensivel" == "sim" ]]; then
  [[ "$veredito" == "Aprovado (aval do Samuel delegado ao Tzu)" ]] \
    || precisa "PR #$PR é sensível e o veredito nesta HEAD não é «Aprovado (aval do Samuel delegado ao Tzu)» (obtido: $veredito)."
else
  [[ "$veredito" == "Aprovado" ]] \
    || precisa "PR #$PR não está Aprovado nesta HEAD (obtido: $veredito)."
fi

echo "mesclar_pr: #$PR $url HEAD $curto checks ok, veredito: $veredito (revisor: ${revisor:-fase atual sem identidade distinta})"
exec gh pr merge "$PR" --squash --match-head-commit "$sha"
