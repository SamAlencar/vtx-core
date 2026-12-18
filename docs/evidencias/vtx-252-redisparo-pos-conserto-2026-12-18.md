# VTX-252 — redisparo pós-conserto do `bash -e` e achados sanitizados (2026-12-18)

Estado: **parcial nomeada, não concluída**. A VTX-252 segue
`em andamento`. O passo nomeado da coordenação foi executado: o
workflow somente-leitura foi redisparado após o merge do conserto
do `bash -e` (PR #807) e o resultado sanitizado do quarto
histórico, que faltava, agora existe. Três históricos revalidaram
com zero achados sem supressão controlada pelo alvo. O histórico
do `vtx-acompanhamento` registrou 14 achados sanitizados (regra,
commit e contagem, abaixo). Nenhum valor, arquivo ou linha de
achado foi lido, impresso ou registrado nesta rodada, e nenhum
achado é aqui classificado como segredo real nem como falso
positivo: triagem e eventual rotação/revogação são decisão A2 de
Samuel. Escopo de repositórios de clientes segue decisão dele.

## Redisparo executado

- Workflow `.github/workflows/vtx-252-varredura-historico.yml`
  disparado manualmente (`workflow_dispatch`) pela API, guardado
  pela HEAD exata da `main` do `vtx-core`:
  `8e130713a17ec08edcddadef4a5d382c2d54ba4d` (merge do PR #803,
  posterior ao merge do conserto no PR #807,
  `b4d695b33474c6898685b6250757d7a97db73f53`), com a supressão
  controlada pelo alvo desligada (configuração só padrão fora do
  alvo, ignore vazio, `gitleaks:allow` ignorado) e `--log-opts`
  forçando patch textual/de merge. Antes do disparo foi
  reconfirmado pela API que nenhum run novo existia após o run
  `50402821878` — sem duplicar o passo.
- Run `50412718309`, tentativa 1, criado em 2026-12-18T23:44:58Z,
  concluído em 2026-12-18T23:45:15Z, conclusão `failure` por um
  dos quatro jobs — o job com achados presentes sai com código 1
  pelo desenho do sanitizador, agora com a saída sanitizada
  completa, o que comprova o conserto do `bash -e` em execução
  real (no run anterior o mesmo job abortava sem nenhuma linha
  sanitizada).
- Gitleaks 8.30.1 com SHA-256 fixado e conferido em cada job
  (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`),
  `detect --no-banner --redact`, checkout de cada alvo com
  `fetch-depth: 0` e sem credencial persistida, permissões mínimas
  `contents: read`, sem escrita e sem artefato. Só as linhas
  sanitizadas do log foram lidas (repositório, HEAD, contagem de
  commits, achados, regra/commit/contagem e resultado).

## Resultado sanitizado por repositório

| Repositório | HEAD varrida | Commits no histórico | Achados | Job | Conclusão |
| --- | --- | ---: | ---: | --- | --- |
| `SamAlencar/plataforma-projetos` | `7fa44ca01fe1` | 61 | 0 | `155542965839` | `success` |
| `SamAlencar/4medco-med-hub` | `30b98e3a2231` | 20 | 0 | `155542966090` | `success` |
| `SamAlencar/painel-central` | `aeae7ccb10c5` | 114 | 0 | `155542965433` | `success` |
| `SamAlencar/vtx-acompanhamento` | `d8efd3c52417` | 221 | 14 | `155542966017` | `failure` |

Os três jobs verdes registraram `achados: 0` e
`resultado: nenhum vazamento encontrado`: para esses três
históricos, o zero achados está revalidado sem supressão
controlada pelo alvo, até as HEADs acima (as mesmas do redisparo
anterior). O job do `vtx-acompanhamento` registrou
`achados: 14` e `resultado: achados presentes; rotacao e decisao
A2`, com o histórico já em 221 commits (eram 84 no run de
2026-12-17 com supressão do alvo ainda possível e zero achados
registrados então).

## Achados sanitizados do `vtx-acompanhamento`

Só regra, commit e contagem, como o sanitizador emite. Nenhum
valor de segredo, arquivo ou linha foi acessado; a classificação
de cada achado (segredo real, fixture sintética ou falso
positivo) não foi feita nesta rodada e não deve ser inferida
desta tabela.

| Regra | Commit | Contagem |
| --- | --- | ---: |
| `generic-api-key` | `826c2268eaf2d5697dbb5753275243d7810b1fe5` | 2 |
| `generic-api-key` | `d7ae877e04127d72c11c25413043069e23f25cc9` | 4 |
| `generic-api-key` | `eeef486605efd52b30c434e4494ce195352294f8` | 2 |
| `private-key` | `40707a352581f2f6b85decc30b800faf0ca4d4cb` | 2 |
| `private-key` | `b28a481ed02ddf48425a98e52f72fa560985d7e8` | 2 |
| `private-key` | `d7ae877e04127d72c11c25413043069e23f25cc9` | 2 |

Total: 14 achados em 6 commits (`generic-api-key` 8,
`private-key` 6). A rodada parou aqui por desenho: sem abrir os
commits, sem reproduzir conteúdo e sem tentar classificar.

## Verificação local desta rodada

22/22 testes dos dois arquivos da VTX-252
(`tests/test_vtx252_varredura_historico.py` e
`tests/test_vtx252_relatorio_varredura.py`) em árvore simulada
sobre os arquivos da `main`, YAML do workflow já validado no
merge do PR #807; ruff indisponível localmente e suíte completa
não rodada localmente (declarado); CI integral na HEAD exata do
PR é a verificação completa. Nenhum código foi alterado neste
pacote: só o registro do resultado.

## Pendências nomeadas (parcial, não concluída)

- **Triagem e rotação dos 14 achados (dono: Samuel, A2)**:
  classificar os achados sanitizados acima e, havendo segredo
  real, rotacionar/revogar e registrar de forma sanitizada, sem
  expor valor; achado descartado precisa de motivo registrado
  para o aceite fechar. Nenhuma rotação foi executada.
- **Escopo de repositórios de clientes (dono: Samuel)**: definir
  se há repositórios de clientes além dos cinco conhecidos da
  operação e como varrê-los; sem isso o aceite não fecha.

O passo da coordenação (redisparo pós-merge do conserto) está
cumprido com esta evidência e sai das pendências. Sem A2
executada, custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa/de visibilidade nesta rodada. ROADMAP sem
mudança de status/contagem, só pelo gerador (paridade no gate de
CI). Produtor não mescla nem revisa o próprio PR; branch
congelada após abrir.

## Declaração de reuso

Reaproveitados sem duplicar: o workflow somente-leitura e o
sanitizador fail-closed já mesclados da VTX-252 (mesma versão e
checksum do Gitleaks, matriz dos quatro alvos, saída sanitizada,
conserto do `bash -e` do PR #807), as evidências anteriores da
tarefa
([vtx-252-redisparo-2026-12-18.md](vtx-252-redisparo-2026-12-18.md)
nomeava este redisparo e é o formato do resultado sanitizado;
[vtx-252-supressao-alvo-2026-12-17.md](vtx-252-supressao-alvo-2026-12-17.md)
explica por que o zero anterior não bastava) e o plano
`docs/planos/2026-12-13-vtx-252.md`, atualizado com este
resultado. Lacuna procurada e não encontrada: nenhum registro
anterior do resultado sanitizado do `vtx-acompanhamento` sem
supressão do alvo — é o que esta evidência passa a registrar. O
conteúdo novo é só este registro e a reconciliação de
índice/plano/mestre/diário/frequência.
