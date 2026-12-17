#!/usr/bin/env bash
# Cria um repositório de cliente a partir do template.
# Uso: scripts/bootstrap_projeto.sh [--tipo python|web|site|api|app-expo] <nome> <destino>
set -euo pipefail

uso() {
  echo "Uso: $0 [--tipo python|web|site|api|app-expo] <nome> <destino>" >&2
  echo "Exemplo: $0 demo /tmp/demo" >&2
  echo "         $0 --tipo web demo /tmp/demo" >&2
  echo "         $0 --tipo site demo /tmp/demo" >&2
  echo "         $0 --tipo api demo /tmp/demo" >&2
  echo "         $0 --tipo app-expo demo /tmp/demo" >&2
  echo "O padrão é --tipo python (templates/projeto/)." >&2
  exit 2
}

TIPO="python"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tipo)
      [[ $# -ge 2 ]] || uso
      TIPO="$2"
      shift 2
      ;;
    --tipo=*)
      TIPO="${1#--tipo=}"
      shift
      ;;
    -h|--help)
      uso
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "Opção desconhecida: $1" >&2
      uso
      ;;
    *)
      break
      ;;
  esac
done

[[ $# -eq 2 ]] || uso
NOME="$1"
DEST="$2"

case "$TIPO" in
  python) SRC_REL="templates/projeto" ;;
  web) SRC_REL="templates/web-next" ;;
  site) SRC_REL="templates/site" ;;
  api) SRC_REL="templates/api" ;;
  app-expo) SRC_REL="templates/app-expo" ;;
  *)
    echo "Tipo inválido: $TIPO (use python, web, site, api ou app-expo)" >&2
    exit 2
    ;;
esac

if [[ ! "$NOME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
  echo "Nome inválido para --tipo $TIPO: $NOME (comece com letra ou número; depois letras, números, ponto, _ ou -)" >&2
  exit 2
fi

# Nos tipos web, site, api e app-expo o nome vira nome de pacote npm, que não pode começar com . ou _.
PKG_NOME="$(printf '%s' "$NOME" | tr '[:upper:]' '[:lower:]')"
if [[ ( "$TIPO" == "web" || "$TIPO" == "site" || "$TIPO" == "api" || "$TIPO" == "app-expo" ) && ! "$PKG_NOME" =~ ^[a-z0-9] ]]; then
  echo "Nome inválido para --tipo $TIPO: $NOME (precisa começar com letra ou número)" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd -P)"
SRC="$ROOT/$SRC_REL"
if [[ ! -d "$SRC" ]]; then
  echo "Template não encontrado: $SRC" >&2
  exit 1
fi

# Destino dentro do vtx-core é recusado antes de criar ou copiar qualquer
# coisa (VTX-061): a sincronização de regras já recusava esse destino, mas
# só depois da cópia, deixando o template despejado numa subpasta do
# vtx-core. O caminho canônico resolve links simbólicos do trecho
# existente, então link para dentro do vtx-core também recusa.
DEST_CANON="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$DEST")"
case "$DEST_CANON" in
  "$ROOT"|"$ROOT"/*)
    echo "Destino dentro do vtx-core recusado: $DEST (crie o projeto fora do vtx-core)" >&2
    exit 1
    ;;
esac

if [[ -e "$DEST" ]]; then
  if [[ ! -d "$DEST" ]]; then
    echo "Destino existe e não é diretório: $DEST" >&2
    exit 1
  fi
  if [[ -n "$(ls -A "$DEST" 2>/dev/null)" ]]; then
    echo "Destino não está vazio: $DEST" >&2
    exit 1
  fi
else
  mkdir -p "$DEST"
fi

DEST="$(cd "$DEST" && pwd)"

# Copia incluindo arquivos ocultos, sem sobrepor o destino por engano.
# Não leva node_modules/, .next/, out/, dist/ nem relatórios se alguém gerou o template localmente.
shopt -s dotglob
cp -a "$SRC"/. "$DEST"/
shopt -u dotglob
# A cópia é da árvore de trabalho do template, não do Git: artefato só
# local não pode vazar para o cliente (VTX-061). Sai o .git aninhado
# (histórico/remotos do template; o cliente ganha git init próprio no
# fim), .env e variantes com valor local (só *.example fica), .venv e
# arquivo especial (FIFO/socket/dispositivo). Link simbólico que aponta
# para fora do destino ou está quebrado também sai, com aviso: o cliente
# não pode nascer apontando para a máquina de quem gerou. Link interno
# válido fica.
find "$DEST" -type d \( -name .git -o -name .venv \) -prune -exec rm -rf -- {} +
find "$DEST" -type f -name .git -delete
find "$DEST" \( -name '.env' -o -name '.env.*' \) ! -name '*.example' -prune -exec rm -rf -- {} +
find "$DEST" ! -type f ! -type d ! -type l -delete
python3 - "$DEST" <<'PY'
import os
import sys
from pathlib import Path

dest = Path(sys.argv[1]).resolve()
for raiz, dirs, arquivos in os.walk(dest):
    for nome in list(dirs) + arquivos:
        caminho = Path(raiz) / nome
        if not caminho.is_symlink():
            continue
        alvo = Path(os.path.realpath(caminho))
        if not caminho.exists() or not alvo.is_relative_to(dest):
            caminho.unlink()
            print(f"aviso: link simbólico removido do projeto gerado: {caminho.relative_to(dest)}", file=sys.stderr)
PY
# Remove somente caches e saídas reproduzíveis do projeto recém-copiado.
# A busca é recursiva (inclusive em workspaces) e não segue symlinks.
find "$DEST" -type d \( \
  -name node_modules -o -name .expo -o -name .next -o -name out -o -name dist -o -name build \
  -o -name coverage -o -name .lighthouseci -o -name .pytest_cache \
  -o -name .mypy_cache -o -name .ruff_cache -o -name .cache \
  -o -name __pycache__ -o -name .turbo -o -name .parcel-cache \
  -o -name .svelte-kit -o -name .astro -o -name .nyc_output \
  -o -name playwright-report -o -name test-results \
\) -prune -exec rm -rf -- {} +
find "$DEST" -type f \( -name '*.pyc' -o -name '*.pyo' -o -name '*.tsbuildinfo' -o -name '.DS_Store' \) -delete

# Arquivos geridos pelo vtx-core (VTX-061): regras de tokens/contexto, regras
# de assuntos/stacks na versão do cliente (VTX-236) e hook de segredos
# (VTX-190), da lista única em scripts/sincronizar_regras.py. O mesmo script
# ressincroniza repositórios já criados. As regras por papel ficam as do
# template (caminhos válidos no cliente).
python3 "$ROOT/scripts/sincronizar_regras.py" "$DEST" >/dev/null

# Memory bank (VTX-189): modelos da fonte única knowledge/templates/memoria-projeto/,
# sem sobrescrever o que o template já trouxer. O README do catálogo cita
# caminhos do vtx-core; o cliente recebe um README curto próprio.
MEMORIA="$DEST/docs/memoria"
mkdir -p "$MEMORIA"
for modelo in padroes.md decisions.md troubleshooting.md contexto-ativo.md observacoes.md; do
  [[ -e "$MEMORIA/$modelo" ]] || cp "$ROOT/knowledge/templates/memoria-projeto/$modelo" "$MEMORIA/"
done
if [[ ! -e "$MEMORIA/README.md" ]]; then
  cat > "$MEMORIA/README.md" <<'MD'
# Memory bank

Memória entre sessões dos agentes, em Markdown versionado. Leia só o arquivo que a tarefa pedir; nunca carregue a pasta inteira.

| Arquivo | Quando ler | Quando escrever |
|---|---|---|
| [padroes.md](padroes.md) | Ao implementar no assunto citado | Jeito local que se repete e não está num ADR |
| [decisions.md](decisions.md) | Antes de reabrir um desvio | Decisão leve, ou ponteiro para o ADR em `docs/adr/` |
| [troubleshooting.md](troubleshooting.md) | Ao bater no mesmo sintoma | Conserto não óbvio: `[Problema] -> [Falhou] -> [Solução]` |
| [contexto-ativo.md](contexto-ativo.md) | No início de um incremento aberto | O que está aberto; enxugar ao fechar |
| [observacoes.md](observacoes.md) | Busca por tipo ou data | Nota datada: `decision`, `bugfix` ou `security_alert` |

Apague os exemplos `<...>` no primeiro uso. Quem muda o comportamento atualiza o arquivo no mesmo commit. Nunca entram segredos, tokens nem dados pessoais.

Modelo e regras completas: [memória do projeto no vtx-core](https://github.com/SamAlencar/vtx-core/tree/main/knowledge/templates/memoria-projeto).
MD
fi


# Materializa o controle de validade: os modelos-fonte mantêm placeholders,
# enquanto o projeto gerado recebe responsável e data concretos.
if ! grep -q '^- Responsável:' "$MEMORIA/README.md"; then
  cat >> "$MEMORIA/README.md" <<EOF
## Controle de validade

- Responsável: responsável técnico do projeto
- Revisado em: $(date +%F)
- Validade (dias): 180
EOF
fi
for arquivo in "$MEMORIA"/*.md; do
  sed -i -e 's/- Responsável: <papel responsável>/- Responsável: responsável técnico do projeto/' -e "s/- Revisado em: AAAA-MM-DD/- Revisado em: $(date +%F)/" -e "s/- Atualizado em: AAAA-MM-DD/- Atualizado em: $(date +%F)/" -e "s/- Data: AAAA-MM-DD/- Data: $(date +%F)/" -e "s/- Desde: AAAA-MM-DD/- Desde: $(date +%F)/" "$arquivo"
done
python3 "$ROOT/scripts/validar_memoria.py" "$MEMORIA"

# Troca o placeholder em arquivos de texto.
while IFS= read -r -d '' arquivo; do
  if grep -q '__NOME_DO_PROJETO__' "$arquivo" 2>/dev/null; then
    sed -i "s/__NOME_DO_PROJETO__/${NOME}/g" "$arquivo"
  fi
done < <(find "$DEST" -type f ! -path '*/.git/*' ! -path '*/node_modules/*' -print0)

# Nome do pacote npm: minúsculo, para não sair todo cliente como "projeto-cliente".
# Vale para package.json e para o package-lock.json (name e packages[""].name),
# senão o lockfile fica incoerente até o primeiro npm install.
if [[ -f "$DEST/package.json" ]]; then
  python3 - "$DEST" "$PKG_NOME" "$NOME" <<'PY'
import json
import re
import sys
from pathlib import Path

dest, nome = Path(sys.argv[1]), sys.argv[2]
nome_exibicao = sys.argv[3]
pkg = dest / "package.json"
dados = json.loads(pkg.read_text(encoding="utf-8"))
dados["name"] = nome
pkg.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
lock = dest / "package-lock.json"
if lock.is_file():
    dados = json.loads(lock.read_text(encoding="utf-8"))
    dados["name"] = nome
    if "" in dados.get("packages", {}):
        dados["packages"][""]["name"] = nome
    lock.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
app_json = dest / "app.json"
if app_json.is_file():
    dados = json.loads(app_json.read_text(encoding="utf-8"))
    expo = dados.get("expo", {})
    expo["name"] = nome_exibicao
    # Slug/scheme do Expo: só minúsculas, números e hífen; o nome do
    # pacote npm aceita "_" e ".", que aqui viram hífen.
    slug = re.sub(r"[^a-z0-9-]+", "-", nome).strip("-")
    expo["slug"] = slug
    expo["scheme"] = slug
    dados["expo"] = expo
    app_json.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PY
fi

# O bootstrap só declara sucesso depois de validar os contratos do esqueleto
# efetivamente gerado (perfil, aplicabilidade, justificativas e gates).
python3 "$ROOT/scripts/validar_templates.py" --root "$DEST"

if [[ ! -d "$DEST/.git" ]]; then
  git -C "$DEST" init -q
fi

echo "Projeto '$NOME' ($TIPO) criado em $DEST"
