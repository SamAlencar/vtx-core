# VTX-302 — primeiro run da cobertura contínua e revalidação dos nove (2026-12-17)

Rodada somente-leitura pela API do GitHub (helper `custom.github-vtx`),
em 2026-12-17 00:02 America/Sao_Paulo, sobre a `main` do `vtx-core` em
`be431a0d93ad6d719b3bff34fe411cf99af21a80`. Nenhuma visibilidade,
permissão, proteção de branch, publicação, billing ou conteúdo de
repositório foi alterado. A única escrita fora deste pacote foi o
disparo (`workflow_dispatch`, HTTP 204) do workflow somente-leitura já
existente `vtx-302-auditar-superficies.yml`, com permissões apenas de
leitura e sem segredo configurado. Valores de segredo nunca foram
impressos nem gravados: só contagens, tipos e localização. Complementa
o [inventário do owner](vtx-302-inventario-owner-2026-12-16.md), a
[cobertura contínua](vtx-302-cobertura-continua-2026-12-16.md) e o
[relatório de exposição pública](../auditorias/exposicao-publica-classificacao.md).

## 1. Primeiro run comprovado da cobertura contínua

O workflow `vtx-302-auditar-superficies.yml` tinha **zero runs** até
esta rodada (conferido pela API antes do disparo). O primeiro run foi
disparado manualmente na `main` conferida e concluiu com sucesso:

| Campo | Valor |
|---|---|
| Run | `49964271472` (`workflow_dispatch`, tentativa 1) |
| HEAD | `be431a0d93ad6d719b3bff34fe411cf99af21a80` |
| Job | `auditar` (`154006749809`), `completed`/`success` |
| Janela | 2026-12-17T03:02:38Z a 2026-12-17T03:03:21Z |
| achados do auditor | `[]` (nenhum) nos nove repositórios |
| Lacunas nomeadas pelo auditor | `[]` nos nove repositórios |

Amostra do run (1 artefato e 1 log por repositório, quando existiam):
3 artefatos escaneados (`vtx-core` SBOM `17075620864`,
`painel-central` `github-pages` `17061096623`, `acestep-runpod`
`.dockerbuild` gzip `14001524135`) e 7 logs, todos com
token/chave/CPF/bearer = 0 e atribuição não mascarada = 0; e-mails só
como contagem (2 no SBOM, 7 no artefato e no log do `acestep-runpod`,
4 no log do `pub-policy`), compatíveis com metadados públicos, sem
reproduzir valores. `percept-drive` e `tek-token` não têm artefato nem
run para amostrar. ausência absoluta não é afirmada: a amostra segue
sendo amostra.

Limite provado pelo próprio run: com o token do job, os endpoints de
alertas retornaram **403** (secret scanning, code scanning e Dependabot
nos nove; code scanning 404 no `vtx-core`) e `abertos: null` — ou seja,
o agendamento **não enxerga alertas abertos** de nenhum repositório,
nem do `vtx-core`. Cobertura plena dos alertas pelo agendamento segue
exigindo token de leitura próprio: decisão e segredo de Samuel (A2),
não criado aqui. O run verde prova o mecanismo (inventário, amostra e
reprovação por achado confirmado), não a ausência de alertas.

## 2. Revalidação somente-leitura dos nove repositórios

Inventário do owner reconferido: **nove repositórios, todos públicos**,
nenhum fork, nenhum arquivado; Pages só em `painel-central` e
`pub-policy`; nenhum declara homepage.

| Repositório | Branch padrão | Protegida | Secret scanning | Push protection |
|---|---|---|---|---|
| `SamAlencar/vtx-core` | `main` | sim | enabled | enabled |
| `SamAlencar/painel-central` | `main` | **não** | enabled | enabled |
| `SamAlencar/vtx-acompanhamento` | `main` | **não** | enabled | enabled |
| `SamAlencar/plataforma-projetos` | `master` | **não** | enabled | enabled |
| `SamAlencar/4medco-med-hub` | `main` | **não** | enabled | enabled |
| `SamAlencar/acestep-runpod` | `main` | **não** | enabled | enabled |
| `SamAlencar/percept-drive` | `main` | **não** | enabled | enabled |
| `SamAlencar/pub-policy` | `main` | **não** | enabled | enabled |
| `SamAlencar/tek-token` | `main` | **não** | enabled | enabled |

Secret scanning e push protection seguem habilitados em nove de nove
(A2-2026-006 e A2-2026-007), sem custo e sem mudança nesta rodada.
Dependabot security updates seguem `disabled` nos nove; habilitar é
mudança administrativa (A2), não executada.

## 3. Pendências nomeadas (sem execução nesta rodada)

- **B-09 — proteção de branch (dono: Samuel, A2)**: oito branches
  padrão sem proteção (todas menos a `main` do `vtx-core`), reconferidas
  uma a uma pela API nesta rodada. Risco: push direto ou force-push sem
  revisão/CI nos repositórios públicos, incluindo pilotos
  (`4medco-med-hub`, `plataforma-projetos`, `vtx-acompanhamento`) e o
  `painel-central` que publica Pages. Encaminhamento: decisão A2 de
  Samuel por repositório (ruleset equivalente ao do `vtx-core` onde
  fizer sentido); nenhuma proteção foi criada ou alterada aqui.
- **Intenção dos não referenciados (dono: Samuel, A2)**: só registrada,
  sem alteração — `acestep-runpod`, `percept-drive`, `pub-policy` (com
  Pages) e `tek-token` seguem públicos com intenção não registrada no
  `vtx-core`. Confirmar se a exposição é intencional, arquivar ou
  privatizar é decisão individual de Samuel.
- **Token de leitura (dono: Samuel, A2)**: o primeiro run provou que o
  token do job não lê alertas (403 nos nove). Cobertura plena dos
  alertas pelo agendamento exige token de leitura próprio configurado
  como segredo do workflow; nenhum segredo foi criado ou configurado
  aqui.

## 4. Estado da VTX-302

O primeiro run comprovado da cobertura contínua fecha o último item
executável sem A2. A VTX-302 permanece **parcial nomeada** somente até
as decisões A2 de Samuel: proteção de branch B-09 nos oito
repositórios, intenção dos quatro não referenciados e token de leitura
para alertas no agendamento. Sem A2 executada, custo, segredo, dado
pessoal, publicação ou mudança administrativa nesta rodada; ROADMAP
inalterado (status efetivo segue pendente; regenerar só pelo gerador
oficial se o revisor exigir). Produtor não mescla nem revisa o próprio
PR.

## Declaração de reuso

Reaproveitados sem alteração de comportamento:
`scripts/auditar_superficies_publicas.py` e
`.github/workflows/vtx-302-auditar-superficies.yml` (executados como
estão na `main`), o helper `custom.github-vtx` da coordenação
(estendido localmente com `workflow-dispatch` guardado pela HEAD
esperada, fora do repositório) e as evidências anteriores da VTX-302
como base de comparação. Nenhum código novo de auditoria foi criado;
o pacote adiciona evidência, seção no relatório, testes de contrato e
reconciliação de backlog.
