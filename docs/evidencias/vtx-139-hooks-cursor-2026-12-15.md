# VTX-139 — Hooks do Cursor como guardrails locais (evidência)

Data: 2026-12-15. Antecipação autorizada por Samuel em 2026-12-14
(F10/F11 sem aguardar 3 clientes pagantes).

## Aceite e evidência

- `.cursor/hooks.json`: `beforeShellExecution` e `beforeReadFile`
  com `failClosed: true`; `afterFileEdit` com formatador local
  opcional (Ruff/Prettier somente se já instalados; nada é baixado).
- `scripts/hooks/guardrails.py` (executável, só biblioteca padrão,
  sem rede/telemetria): bloqueia `--no-verify`; push forçado
  (`--force`, `-f`, `--force-with-lease`, `--mirror`, refspec `+`,
  inclusive com `git -C`); possível segredo literal em argumento;
  `rm -rf` fora da raiz Git, da própria raiz ou do `.git`, inclusive
  segundo alvo, flags após o alvo, `--` e prefixos
  `sudo`/`env`/`xargs`/atribuição; leitura de `.env*`, chaves
  privadas e arquivos de credencial (`.envrc`, `.npmrc`, `.netrc`,
  `credentials` etc.), com allowlist de exemplos
  (`.env.example`/`.sample`/`.template`/`.test.example`).
- `tests/test_cursor_hooks.py`: contratos da configuração, comandos
  perigosos e bypasses acima, caminhos sensíveis, allowlist e
  protocolo `main()` fail-closed. Valores sintéticos de teste são
  montados em tempo de execução.
- Guia `knowledge/templates/cursor/hooks.md` registrado no
  `knowledge/INDEX.md` (107), no catálogo (experimental, carga sob
  demanda) e no roteamento (exclusão justificada).

## Limites nomeados

Guardrail local de conveniência, não sandbox nem fronteira de
segurança: parser de shell conservador (não interpreta toda a
gramática, aliases, funções ou scripts codificados), leitura
decidida pelo caminho sem varredura de conteúdo, formatador ausente
não é instalado. Uso real no editor do Samuel segue no piloto
VTX-279; sem essa evidência não se declara carregamento real.
