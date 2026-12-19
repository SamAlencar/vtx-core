# VTX-252 — inclusão automática de cliente na varredura (2026-12-19)

Estado: **parcial nomeada, não concluída** (`em andamento` preservado).

## Lacuna reproduzida

Samuel decidiu em 2026-12-19 às 06:37 (America/Sao_Paulo) que todo
repositório de cliente entra automaticamente na varredura de segredos
desde a criação (evidência
`vtx-252-escopo-clientes-2026-12-19.md`). O mecanismo não existia:
a matriz do workflow central é fixa nos quatro alvos atuais e um
repositório privado de cliente não é alcançado sem token entre
repositórios. Conferido na main `474f9ecf`: nenhum arquivo gerido era
workflow de varredura (51 geridos, nenhum em `.github/workflows/`),
o esqueleto `projeto` não tinha Gitleaks no CI e os esqueletos
`web-next`, `site`, `api` e `app-expo` varriam só a ponta, com
checkout sem histórico completo (`fetch-depth` ausente) e supressão
pelo alvo possível.

## Mecanismo entregue

Em vez de inventário central nomeando clientes (que não pode morar
neste repositório) ou token entre repositórios (acesso novo, A2), cada
repositório de cliente varre o próprio histórico com o acesso que o
próprio CI já tem, privado ou público:

- Novo workflow gerido
  `templates/projeto/.github/workflows/varredura-segredos.yml`,
  entregue em `.github/workflows/varredura-segredos.yml` pelo
  bootstrap de qualquer tipo e pela sincronização de regras a
  cliente já criado (a verificação de inventário alerta o defasado).
  Conjunto compartilhado sobe de 1.0.0 para 1.1.0, com changelog.
- Disparo em `push` (cobre a primeira subida do repositório novo) e
  manual; sem agendamento, para não consumir minutos por conta
  própria, e sem `pull_request` de fork.
- Somente leitura (`contents: read`), checkout com histórico
  completo e sem persistir credencial, Gitleaks 8.30.1 fixado pelo
  mesmo SHA-256 já usado no core, configuração só padrão gerada fora
  da árvore, ignore vazio, `gitleaks:allow` ignorado e `--log-opts`
  de histórico completo sem esconder typechange nem merge — o mesmo
  contrato endurecido do workflow central dos quatro alvos.
- Saída sanitizada (repositório, regra, commit e contagem), relatório
  e log brutos apagados no job, sem artefato e sem segredo
  configurado. Sanitizador fail-closed: repositório fora do formato
  estrito, origem divergente do declarado, clone shallow, relatório
  inválido ou código inconsistente saem como erro nomeado, nunca
  como histórico limpo. Achado presente reprova o job; rotação e
  descarte são decisão A2 de Samuel, nunca automáticos.

## Evidência local (só sintético)

- Suíte do arquivo `tests/test_vtx252_varredura_historico.py`: 22/22,
  incluindo a classe nova da inclusão automática (arquivo gerido e
  versão, disparo e permissões, histórico completo sem supressão,
  bootstrap e sincronização entregando o workflow, sanitizador do
  cliente com limpo/achado recusados e aceitos só com sintético).
- Bootstrap dos cinco tipos (`python`, `web`, `site`, `api`,
  `app-expo`) gerado localmente: todos nascem com
  `.github/workflows/varredura-segredos.yml` idêntico à fonte e
  marcador de versão 1.1.0.
- Ruff indisponível local, declarado; lint e CI integral ficam para a
  revisão independente na HEAD final exata. Nenhum valor de segredo
  foi lido, impresso ou registrado; nenhum repositório real foi
  varrido por este pacote.

## O que falta para fechar

Pendência nomeada, dono Samuel com a operação: o primeiro
repositório de cliente real nascer (ou um existente receber a
sincronização), a primeira varredura do histórico dele rodar no CI
dele e o resultado sanitizado ser registrado, com triagem e rotação
de eventual achado real decididas por Samuel (A2). Até lá a VTX-252
segue parcial nomeada: escopo decidido e mecanismo de inclusão
entregue, cobertura de cliente real ainda não demonstrada.

## Declaração de reuso

- Reaproveitado: o contrato inteiro do workflow central
  `.github/workflows/vtx-252-varredura-historico.yml` (Gitleaks
  fixado, supressão desligada, sanitizador fail-closed, capturas sob
  `bash -e`), adaptado do alvo externo para o próprio repositório;
  a lista única de arquivos geridos de
  `scripts/sincronizar_regras.py` e o bootstrap, que já entregam o
  conjunto a qualquer tipo e alertam cliente defasado; a evidência
  de escopo de 2026-12-19, que nomeava exatamente este mecanismo.
- Consultado: CI dos cinco esqueletos, para reproduzir a lacuna sem
  varrer repositório algum.
- Lacuna: não há como demonstrar a varredura de cliente real sem um
  cliente real e a decisão A2 dele; é a pendência nomeada acima, não
  uma afirmação de cobertura.
