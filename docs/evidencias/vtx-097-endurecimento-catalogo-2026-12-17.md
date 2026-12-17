# VTX-097 — endurecimento fail-closed do catálogo de projetos

Data: 2026-12-17
Base `vtx-core`: `7ac44e9a16153824e2693a81dba8fce3430ef2a5`
Base `vtx-acompanhamento`: `bcc4db8dda5e8ae053a09ab943808a403bb84d89`

## Reverificação

Na `main` atual, a VTX-097 está `em andamento`, entregável
`vtx-acompanhamento/gerador/`, depende da VTX-094, e o diário de
2026-12-17 tem uma entrada `em andamento`. O mecanismo sintético de
catálogo foi mesclado no `vtx-acompanhamento` PR #13; a inclusão
operacional de clientes segue bloqueada pela VTX-094 (semana de uso real
e decisão continuar/pivotar, dono Samuel), além da concepção da
plataforma de acompanhamento em aberto. Nenhuma decisão nova em
`backlog/decisoes.yaml` libera cliente ou repositório real. VTX-097 segue
parcial nomeada, não concluída; ROADMAP sem diff (status e dependência
não mudam, gerador oficial sem alteração de saída).

## Restante executável entregue

Sondagem adversarial sintética do gerador mesclado reproduziu fail-open:
apelido com caractere invisível/contato/documento e duplicidade
normalizada não detectada; `owner/name` fora das regras do GitHub;
caminho não canônico e duplicidade de pasta só por caixa; snapshot sem
mestre exportado vazio, estrutura malformada filtrada ou derrubando com
erro cru, id duplicado, status desconhecido coagido e hardlink para fora
do snapshot; campo allowlist sem tipo conferido com segredo/e-mail em
chave de mapa, prioridade não finita/booleana e valor não exportável
como JSON; JWT e atribuição de senha nas notas sem bloqueio.

Correção no mesmo módulo `gerador/gerar.py` do `vtx-acompanhamento`
(PR #24, branch `vtx097-catalogo`, HEAD
`7ac4c804062a66fb010dc67fea53c15155b35e21` ao preparar esta
reconciliação): apelido canônico e duplicidade normalizada,
`owner/name` nas regras do GitHub, caminho canônico, snapshot validado
antes da consolidação canônica, sanitização tipada com chave de mapa
validada/redigida e padrões de segredo ampliados. Regra espelhada em
`gerador/README.md` e evidência completa naquele repositório em
`docs/evidencias/vtx-097-endurecimento-catalogo-2026-12-17.md`.

## Testes

- Oito regressões sintéticas novas em `tests/test_gerador_projetos.py`.
- Local: `test_gerador_projetos` + `test_gerador` 26/26 verdes com a
  biblioteca canônica; backlog real atual (307 tarefas, 15 fases) passa
  na sanitização estrita e no catálogo com manifesto sintético, gerando
  JSON privado `0600` sem versionar dado real.
- Ruff indisponível local e suíte completa não rodada localmente
  (declarado); CI dos PRs é a evidência integral na HEAD exata.

## Frequência de acesso e reuso

Uma linha do produtor acrescentada a
`registro/frequencia-acesso/2026-12.jsonl` neste PR. **Reuso:**
biblioteca canônica `backlog_lib.carregar()`/`ler_yaml()`, allowlist e
sanitização existentes do gerador, esquema de saída privada v1, fixture
sintética `demo-org/*`, testes `unittest` e workflow existentes. Skills,
bibliotecas, dependências e serviços novos: nenhum.

## Parcial nomeada

**VTX-094 — uso real por uma semana e decisão continuar/pivotar.**
Dono: Samuel. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal de cliente, ou mudança administrativa. Produtor não revisa nem
mescla o próprio PR.
