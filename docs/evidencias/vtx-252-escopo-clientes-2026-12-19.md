# VTX-252 — escopo de repositórios de clientes decidido (2026-12-19)

Estado: **parcial nomeada, não concluída**.

## Decisão

Samuel decidiu em 2026-12-19 às 06:37 (America/Sao_Paulo), no chat,
que **todo repositório de cliente entra automaticamente na varredura
de segredos desde a criação**, sem depender de indicação caso a caso.

Contexto apresentado a ele: a varredura lê só metadados sanitizados
(repositório, regra, commit e contagem), sem expor valor; a
alternativa era ele indicar cada repositório, o que depende de
lembrar — justamente o que o fluxo padrão quer evitar. Recomendação
registrada: inclusão automática desde a criação, porque é no começo,
com pressa, que uma credencial vaza.

## O que já estava cumprido do aceite

Aceite da VTX-252: históricos abrangidos varridos, escopo dos
repositórios definido e achados tratados ou descartados com motivo.

- `vtx-core`: histórico completo varrido no CI, sem vazamentos
  (run `49115919251`).
- `vtx-acompanhamento`, `plataforma-projetos`, `4medco-med-hub` e
  `painel-central`: varridos pelo workflow somente-leitura
  `.github/workflows/vtx-252-varredura-historico.yml`, com supressão
  controlada pelo alvo desligada; redisparo pós-conserto
  (run `50412718309`) revalidou três alvos com zero achados e
  registrou 14 achados sanitizados no `vtx-acompanhamento`.
- Os 14 achados foram triados sem ler valores e descartados como
  sintéticos de teste por decisão de Samuel em 2026-12-18 às 21:34,
  sem rotação (evidência
  `docs/evidencias/vtx-252-triagem-achados-2026-12-18.md`).
- Escopo definido nesta decisão: core, pilotos e todo repositório
  de cliente desde a criação.

## O que falta para fechar

O mecanismo de inclusão automática ainda não existe: a matriz do
workflow é fixa nos quatro alvos atuais e um repositório privado de
cliente não é alcançado pelo checkout sem token. Fechar a VTX-252
exige, quando o primeiro repositório de cliente nascer (ou antes,
como preparação):

1. incluir o repositório novo na matriz da varredura na criação,
   pelo template/bootstrap de projeto, sem depender de memória;
2. acesso de leitura autorizado por Samuel (A2) para repositório
   privado, com escopo mínimo e nenhum valor de credencial em log,
   resumo ou artefato;
3. primeira varredura do histórico registrada de forma sanitizada,
   com triagem e rotação de eventual achado real decididas por
   Samuel (A2).

Até lá a VTX-252 segue parcial nomeada, com a decisão de escopo
cumprida e o mecanismo pendente nomeado. Nenhum valor de segredo foi
lido, impresso ou registrado neste pacote.

## Declaração de reuso

- Reaproveitado: evidência de triagem de 2026-12-18 e notas do
  mestre da VTX-252 (histórico de runs e decisões), úteis para
  reconciliar o aceite sem revarrer nada.
- Consultado: workflow `vtx-252-varredura-historico.yml` (matriz fixa
  dos quatro alvos) para nomear o mecanismo que falta.
- Lacuna: não há inventário versionado de repositórios de clientes
  nem automação de inclusão na matriz; é exatamente a pendência
  nomeada acima, não uma afirmação de cobertura futura.
