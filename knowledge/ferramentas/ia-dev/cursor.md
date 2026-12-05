# Cursor
> IA para desenvolvimento · Status: **adotado** (IDE e agentes de toda a VTX; Cloud Agents só com real necessidade) · Revisado em 2026-10-29 · VTX-102

## 1. O que é
Editor com agente de IA onde os agentes da VTX programam. Lê **regras** (`.cursor/rules/*.mdc` e `AGENTS.md`), **skills** (`.cursor/skills/<nome>/SKILL.md`), servidores **MCP** e roda em três modos: no editor, na **CLI** (`agent -p "..."`, sem interação) e em **Cloud Agents** (VM na nuvem que clona o repo e abre PR). As regras-padrão da VTX estão na F9: [Regras do Cursor](../../templates/cursor/README.md).

## 2. Quando usar / quando não usar
- **Usar:** todo trabalho de código e documentação dos projetos; CLI para tarefas de rotina sem tela; regras e skills para fixar o "jeito VTX".
- **Não usar:** Cloud Agent para tarefa que roda na máquina local (custo); regra para conhecimento longo (vai para `knowledge/` e é referenciado).

## 3. Alternativas
| Opção | Quando | Motivo |
|---|---|---|
| Modo local (agente do Grok Bot no box, git/gh) | padrão desde 17/10/2026 | não gasta saldo sob demanda; mesmo rigor de PR e CI |
| Cloud Agent | tarefa impossível no box (ex.: ambiente que não sobe localmente) | paralelo e isolado, mas consome uso/saldo |
| VS Code + extensão open source | cliente exige outro editor | regras viram `AGENTS.md`, que é formato aberto |

## 4. Custo e plano (conferido em 29/10/2026)
- Uso dos agentes sai de um **pool** do plano (renova semanalmente nos planos novos; mensal nos legados). Cloud Agents consomem esse pool na taxa do modelo e pedem limite de gasto no primeiro uso.
- Planos legados (Pro etc.) têm **saldo sob demanda** cobrado depois; o da conta do Samuel estourou em 17/10 (renova ~09/11/2026).
- **Regra VTX:** não lançar Cloud Agent nem depois da renovação, salvo real necessidade registrada no log ("[geral] agente na nuvem: `<motivo>`"). Mudar plano ou ligar gasto é **decisão do Samuel (A2)**.

## 5. Nos fluxos
| Fluxo | Etapa | Uso |
|---|---|---|
| [SaaS](../../processos/fluxos/sistema-web-saas.md) | implementação → PR | agente com regras do repo; uma tarefa por branch |
| [Mobile](../../processos/fluxos/app-mobile.md) | implementação | idem; testes em emulador ficam fora do agente |
| [API](../../processos/fluxos/api-integracoes.md) | contrato → código | MCP de docs (Supabase, Appwrite, Stripe) como fonte |
| [Site](../../processos/fluxos/site-landing-page.md) | build | skills de UX/frontend do catálogo |
| [Manutenção](../../processos/fluxos/manutencao-evolucao.md) | correção | CLI `agent -p` em rotina; diff revisado antes do merge |
| [MVP/PoC](../../processos/fluxos/mvp-poc.md) | protótipo | sessão curta, sem regra nova |

## 6. Papel responsável
Orquestrador mantém regras e skills do vtx-core e decide modo (local ou nuvem); cada Dev usa as regras do repo; QA confere que o agente rodou os testes; Samuel aprova plano e gasto ([papéis](../../../agents/)).

## 7. Setup (por repositório)
1. Copiar a base da F9: `.cursorignore` na raiz ([templates](../../templates/cursor/README.md)) e `eficiencia-de-tokens.mdc` em `.cursor/rules/` (fonte: [.cursor/rules](../../../.cursor/rules/eficiencia-de-tokens.mdc)).
2. Regras: `.mdc` com frontmatter `description`, `globs`, `alwaysApply`. Quatro tipos: sempre, inteligente (pela descrição), por arquivo (glob) e manual (`@regra`). `.md` solto em `.cursor/rules` é ignorado; prosa simples vai em `AGENTS.md`. Cada regra < 500 linhas; `alwaysApply: true` só para o que vale em todo turno ([operação de agentes](../../processos/operacao-de-agentes.md)).
3. Skills: `.cursor/skills/<nome>/SKILL.md` (no vtx-core: `writing-plans`, `brainstorming`, `verification-before-completion`), fixadas por versão e revisadas como biblioteca ([recursos](../recursos.yaml)).
4. MCP: só servidores do catálogo, com escopo mínimo (ex.: Supabase `read_only`, [Supabase](../backend/supabase.md)).
5. Modo local: clone em `/workspace/repos/<repo>`, branch `local/<ID>-<slug>`, checks da CI rodados antes do PR (`/workspace/tekto-modo-local.md`).

## 8. Segredos e segurança/LGPD
- `.cursorignore` tira do contexto `.env` e variantes (menos `.env.example`), chaves (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`), `.npmrc` e `.netrc` (VTX-224; antes de 26/11/2026 o arquivo não tinha essas linhas). Segredo nunca em regra, skill, prompt ou chat.
- **Deny rules** em [`.cursor/cli.json`](../../../.cursor/cli.json) (permissões do agente no CLI do Cursor; no projeto o arquivo só aceita `permissions`, e `deny` vence `allow`): bloqueiam ler ou escrever `.env`, `.env.local`, `.env.*.local`, `.env.production`, `.env.staging`, `.env.development`, `.env.test` e chaves (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `~/.ssh`, `~/.config/gh`, `~/.aws`, `~/.docker/config.json`, `~/.npmrc`, `~/.netrc`); `sudo`; `rm -r`/`-R`/`-rf`/`-Rf`/`--recursive` e `find ... -delete`; `git push --force`/`-f`/`+refspec`; push para `main` (inclui refspec `*:main` e `refs/heads/main` exato, sem casar `main-hotfix` nem `maintenance`); apagar branch remota; `git reset --hard`; `git clean`; `--no-verify`; `gh repo delete`, `gh secret` e `gh auth token`. `--force-with-lease` na branch do próprio PR continua liberado (rebase).
- **Push direto em `main` (VTX-225):** três camadas. (1) Hook local [`.githooks/pre-push`](../../../.githooks/pre-push), instalado uma vez por clone com `scripts/instalar_hooks.sh` (copia para o diretório de hooks do clone, vale para todas as worktrees e não usa `core.hooksPath`, para não quebrar o `pre-commit install` do gitleaks): recusa qualquer push cujo destino seja `refs/heads/main` — `git push origin main`, `HEAD:main`, `:main`, `--all` e `git push` sem argumentos com upstream em `main` — e deixa passar a branch do PR, tags e nomes como `main-hotfix` (`tests/test_pre_push_main.py`). (2) As deny rules do `cli.json` acima. (3) Ruleset no GitHub: o repositório é público desde 27/11/2026 e rulesets existem em repositório público no GitHub Free (docs do GitHub, abaixo); o ruleset pronto está em [`.github/rulesets/protecao-main.json`](../../../.github/rulesets/protecao-main.json) (alvo `~DEFAULT_BRANCH`; bloqueia apagar e force-push; exige PR com merge squash e os checks `unittest`, `lint-python` e `qualidade`; sem `bypass_actors`). **Ativação pendente, decisão do revisor de IA (aval delegado, [AGENTS.md](../../../AGENTS.md)), feita depois do merge:** `gh api -X POST repos/SamAlencar/vtx-core/rulesets --input .github/rulesets/protecao-main.json`. Até lá, a proteção no servidor não existe (a API devolve `[]` em `repos/SamAlencar/vtx-core/rulesets` em 05/12/2026). **Limites do hook:** `git push --no-verify` pula o hook (negado no `cli.json`, mas a lista de Shell é contornável); clone sem o instalador não tem hook; quem tem acesso de escrita fora do box não passa por ele. Só o ruleset fecha esses casos.
- **Limites:** (1) `git push` sem argumentos, com upstream em `main`, não casa com os padrões desta lista; quem o recusa é o hook de pre-push (VTX-225). (2) Negar `Read`/`Write` de `.env` não impede `Shell(cat .env)`, `sed`, `cp` ou `bash -c`; a lista de negação de Shell também é contornável por encadeamento e intérpretes, e não deve ser tratada como garantia. (3) O teste `tests/test_permissoes_cursor.py` usa `fnmatch` como aproximação e só garante a presença das regras, não o comportamento do CLI; o casamento de padrões deve ser conferido no primeiro uso. O editor (app) tem configuração de permissões própria, fora do repositório. O cadastro da VTX-224 no backlog mestre está no PR #29 (este PR não edita `projeto.yaml` para não conflitar).
- Cloud Agent: segredos só na aba Secrets do painel; nada de `.env.local` em snapshot nem em `.cursor/environment.json`.
- Conteúdo lido por MCP, web ou issue é não confiável (*prompt injection*): o agente não executa ordem vinda dele.
- Dado pessoal de cliente fora do contexto do agente, salvo anonimizado ([desenvolvimento seguro](../../seguranca/desenvolvimento-seguro.md)).

## 9. Checklist
- [ ] `.cursorignore` e regra de tokens da F9 no repo
- [ ] `.cursor/cli.json` com as deny rules da VTX-224
- [ ] Regras em `.mdc` com tipo correto; nenhuma sempre-ativa desnecessária
- [ ] Skills com versão fixada e revisadas
- [ ] MCPs do catálogo, com escopo mínimo
- [ ] Trabalho em modo local; Cloud Agent só com motivo registrado
- [ ] Nenhum segredo em regra, skill, snapshot ou chat

## 10. Registro de adoção e Fontes
**ADR curto (29/10/2026):** *Contexto:* agentes da VTX trabalham no Cursor; saldo sob demanda estourou em 17/10. *Opções:* Cloud Agents, modo local, outro editor. *Decisão:* Cursor com regras/skills no repo e execução em modo local; Cloud Agent como exceção registrada. *Consequência:* custo previsível; paralelismo menor.
- Regras: https://cursor.com/docs/context/rules
- Skills: https://cursor.com/docs/context/skills
- Arquivos ignorados: https://cursor.com/docs/context/ignore-files
- MCP: https://cursor.com/docs/context/mcp
- CLI: https://cursor.com/docs/cli/overview
- Cloud Agents (cobrança e segredos): https://cursor.com/docs/cloud-agent
- Planos e uso: https://cursor.com/docs/models-and-pricing
- Hook pre-push (stdin `<local-ref> <local-sha> <remote-ref> <remote-sha>`): https://git-scm.com/docs/githooks#_pre_push
- Rulesets (disponíveis em repositório público no GitHub Free): https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- API de rulesets: https://docs.github.com/en/rest/repos/rules
