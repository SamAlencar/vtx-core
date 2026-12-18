# VTX-187 — falsos positivos cross-branch do Gitleaks (17:35)

Diagnóstico e conserto do vermelho do gate `qualidade`
(`ci-required` em consequência) nos PRs #803, #800 e #788 do
`vtx-core` na rodada watchdog das 17:35 de 2026-12-18, sob o
teto de trabalho em andamento de Samuel (mais de 4 PRs abertos:
6 no `vtx-core`, nenhum follow-up parcial novo; tarefa nova só
fechando integral com evidência). A `main` estava em
`e56e18d7`. Nenhum valor suspeito é reproduzido neste
documento: só commit curto, arquivo, linha e regra.

## Origem isolada

O job `qualidade` varre o histórico de todas as refs com o
Gitleaks 8.30.1, então um achado numa branch derruba o gate de
todos os PRs. Os logs do job nas HEADs dos PRs #803
(`f751ca6a`) e #788 (`acf2a922`) registraram
`leaks found: 10`, com o `--redact` sem nomear commit nem
arquivo; os PRs #796, #804 e #763 estavam 22/22 verdes,
com o #796 já carregando estes fingerprints na branch dele.

Método, o mesmo do conserto mesclado no PR #805: Gitleaks
8.30.1 local, com `--redact`, sobre as linhas adicionadas do
commit de sincronização `edd5c60a` do PR #803, buscadas pela
API do helper (`commit-patch`), com a numeração de linha do
arquivo novo preservada. Resultado: exatamente 10 achados,
batendo com o log do gate, todos na regra
`sourcegraph-access-token`:

- `docs/auditorias/exposicao-publica-classificacao.md`,
  linhas 460, 498 e 500;
- `docs/evidencias/vtx-302-followup-plural-rotacao-2026-12-18.md`,
  linhas 6, 83, 86, 122, 124, 298 e 299.

Cada linha contém um hex de 40 que é o SHA de um commit
público deste repositório citado na evidência/auditoria da
VTX-302 (7 SHAs distintos nas 10 ocorrências; existência de
cada um confirmada pela API). Hash de commit público não é
segredo; nenhum segredo real, nada a revogar ou rotacionar.
As linhas adicionadas das HEADs atuais dos 6 PRs abertos
também foram varridas: sem achado novo fora de commits de
sincronização/merge já cobertos pela contagem do gate. A
regra dispara em qualquer hex de 40 citado por extenso, por
isso a fonte deve citar só o SHA curto.

## Conserto

Dez fingerprints exatos acrescentados ao `.gitleaksignore`,
sem afrouxar regra alguma e sem `gitleaks:allow`, todos do
commit `edd5c60a` na regra `sourcegraph-access-token`, nas
linhas listadas acima. Nenhum fingerprint já presente na
`main` foi tocado.

## Reconciliação na revisão (rodada das 18:20)

Antes da revisão deste PR, o PR #796 foi mesclado e trouxe
os mesmos dez fingerprints à `main` (`38f59bf0`). O revisor
conferiu pela API que o conjunto de fingerprints do
`.gitleaksignore` desta branch e o da `main` são idênticos
(31 no total, nenhum a mais de nenhum lado; só o comentário
de justificativa difere) e que nenhum segredo real está
envolvido. Para não duplicar nem perder registro, a branch
foi sincronizada em união sem reversão sobre essa `main`,
com o `.gitleaksignore` da `main` como está, preservando
esta evidência, a entrada no `knowledge/INDEX.md` e os
registros de frequência do produtor e do revisor. Cada
revisor dos PRs restantes sincroniza a sua branch em união,
pois o checkout do gate lê o `.gitleaksignore` da branch do
PR. A VTX-187 segue parcial nomeada como estava; este
conserto não fecha nem avança o aceite dela, cuja pendência
segue com Samuel (destino privado ou autorização expressa
para migrar os documentos internos).

## Declaração de reuso

Reaproveitados: `.gitleaksignore` (padrão de fingerprint
exato com justificativa), a evidência do conserto anterior
`docs/evidencias/vtx-187-gitleaks-cross-branch-2026-12-18.md`
(método de isolamento e formato do pacote, PR #805), os
fingerprints já isolados pelo revisor do PR #796 na branch
dele (conferidos de forma independente nesta rodada),
`knowledge/INDEX.md` (entrada da evidência) e o esquema de
`registro/frequencia-acesso/esquema.json`. Lacuna: o log do
gate com `--redact` não nomeia commit/arquivo do achado, o
que obrigou a varredura local das linhas adicionadas;
nenhuma ferramenta do repositório faz esse isolamento hoje.
