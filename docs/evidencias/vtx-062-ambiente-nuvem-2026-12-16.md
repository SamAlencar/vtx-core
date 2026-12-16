# VTX-062 — evidência do ambiente de nuvem (2026-12-16)

Tarefa: ambiente dos agentes de nuvem (`environment.json`, segredos,
permissões). Entregável do mestre: `.cursor/environment.json`, que ainda
não existia. Base: `main` em `2d463b29` (70 pendentes).

## O que foi entregue neste pacote

| Item | Evidência |
|---|---|
| `environment.json` no schema oficial | Schema do Cursor conferido em 2026-12-16 (`cursor.com/schemas/environment.schema.json`): `baseInstall` fixa `uv==0.10.0` (mesma versão do CI), `install` idempotente com `uv sync --locked --extra dev` e smoke test do próprio ambiente |
| Segredos | Nenhum valor em arquivo ou comando; documento manda referenciar segredo futuro somente pelo nome no cofre do provedor, com cadastro como decisão A2 do Samuel |
| Permissões | `disableAllMcpServers: true` (MCP vazio, VTX-282), egress `network_settings_only` (domínios requeridos do provedor + só `pypi.org`/`files.pythonhosted.org` na lista), `enable_testing: false`, sem terminais/portas |
| Validador fail-closed | `scripts/validar_ambiente_nuvem.py`: recusa campo fora da política, MCP ligado, egress aberto/fora da lista/duplicado, segredo embutido e comando perigoso (`curl \| sh`, `sudo`, `git push`, `gh pr merge`, `--break-system-packages`), sem ecoar o valor recusado |
| Testes | `tests/test_ambiente_nuvem.py`: ambiente real válido, install travado, mutações de política recusadas, segredo/comando perigoso recusados sem eco, tipos inválidos e contrato do documento/INDEX/roteamento |
| Descoberta | INDEX linha 110 e `roteamento.json` com intenção; registro no `catalogo.yaml` fica na fila de curadoria da VTX-300 (`sem registro: 3` nomeado no teste do catálogo, junto da VTX-063 e da VTX-156) |

## Limite nomeado (aceite ainda não fechado)

O aceite literal da VTX-062 é um agente de nuvem abrir um PR verde no
repositório do med-hub sem intervenção. Isso exige a conta/ambiente
Cursor do Samuel e o repositório do produto, que este pacote não cria
nem acessa — sem A2, custo, conta, segredo, dado pessoal ou publicação.
Por isso a VTX-062 permanece **em andamento**: fechou-se tudo o que
depende do vtx-core e o protocolo da prova real está na seção 4 de
`knowledge/processos/ambiente-agentes-nuvem.md`. Pré-condição a
confirmar nessa prova: imagem base com Python 3.12 ou superior; sem
isso o `install` falha fechado, sem baixar interpretador fora da lista
de egress. O piloto no editor do Samuel é a VTX-279, tarefa separada.
