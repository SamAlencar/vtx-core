# VTX-062 — evidência do perfil de produto e simulações (2026-12-16)

Tarefa: ambiente dos agentes de nuvem (`environment.json`, segredos,
permissões). Base: `main` em `b7117ef2` (38 pendentes). O pacote do
núcleo já estava na main; esta rodada fecha tudo o que ainda dependia do
vtx-core e nomeia o bloqueio real restante, sem inventar prova.

## Lacuna encontrada e fechada

Conferência somente-leitura pela API em 2026-12-16: o repositório do
med-hub (`SamAlencar/4medco-med-hub`, main `63a61fff`, sem PR aberto)
**não tinha** `.cursor/environment.json` — o protocolo da prova real
pressupunha um arquivo de produto que não existia em lugar nenhum.
Fechamento nesta rodada, tudo no vtx-core:

| Item | Evidência |
|---|---|
| Template de produto | `templates/web-next/.cursor/environment.json` (template 2.1.0, inventário e changelog atualizados): Node 24 conferido fail-closed no `baseInstall`, `install` idempotente `npm ci && npm run typecheck && npm test`, `disableAllMcpServers: true`, egress `network_settings_only` só `registry.npmjs.org`, `enable_testing: false`, nenhum segredo |
| Validador por perfil | `scripts/validar_ambiente_nuvem.py` ganha perfis exatos `vtx-core` (padrão, comportamento anterior preservado) e `web-next` (`--perfil`); perfil trocado ou inventado falha fechado |
| Testes | `tests/test_ambiente_nuvem.py`: 10 testes locais OK (7 anteriores + 3 do perfil de produto: arquivo válido, mutações recusadas — `npm install`, e2e no install, registro externo, egress extra, nome trocado — e inventário/versão/changelog coerentes); ruff limpo nos arquivos alterados |
| Documento | `knowledge/processos/ambiente-agentes-nuvem.md`: seção do perfil de produto, pré-condição Node 24, e2e fora do install (Playwright baixa navegador fora da lista de egress; segue no CI) e protocolo atualizado |

## Simulações locais dos dois `install` (2026-12-16)

- Núcleo: `uv==0.10.0` instalado em venv isolada, `uv sync --locked
  --extra dev` resolveu 44 pacotes e o smoke test do `install` rodou
  verde (7 testes na simulação; pacote `core/` substituído por
  placeholder local, pois a árvore completa é provada pelo CI da main).
- Produto: `npm ci` sobre `package.json`/`package-lock.json` do template
  instalou 432 pacotes em 18s com Node v24.22.1 (npm local 10.9.4; o
  template declara `packageManager npm@11.21.1` — a versão do npm da
  imagem base é item a confirmar na prova real, o lockfile é v3).
- ROADMAP regenerado só pelo gerador oficial: paridade com a main
  (38 pendentes, sem diff; status não muda nesta rodada).

## Declaração de reuso

Reaproveitado sem duplicar: validador e testes da VTX-062 já na main
(estendidos por perfil, não copiados), padrão de comandos exatos
fail-closed, template web-next existente (só ganhou o arquivo de
ambiente + bump 2.1.0), gerador oficial de ROADMAP e registro de
frequência de acesso da VTX-076. Nada novo foi criado onde já havia
mecanismo.

## Bloqueio real nomeado (aceite ainda não fechado)

O aceite literal — agente de nuvem abrir PR verde no med-hub sem
intervenção — continua exigindo o que só Samuel fornece: (1) o
`environment.json` entrar no med-hub por PR revisado (cópia do template
com o `name` do produto); (2) Samuel criar o ambiente na conta Cursor
dele apontando para esse arquivo, com imagem base Node 24 confirmada e
qualquer segredo cadastrado por ele no cofre do provedor (A2, valor
nunca em chat/PR/arquivo); (3) despachar a tarefa pequena e registrar
PR/HEAD/CI/tempo/intervenções. Sem isso a VTX-062 permanece **em
andamento**, parcial nomeada honesta. Piloto no editor é a VTX-279.
Sem A2 executado, custo, conta, segredo, dado pessoal ou publicação
neste pacote. Produtor não mescla nem revisa o próprio PR.
