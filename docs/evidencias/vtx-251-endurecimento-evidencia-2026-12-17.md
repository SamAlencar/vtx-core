# VTX-251 — segundo endurecimento fail-closed: evidência forjada e retenção (parcial nomeada, 2026-12-17)

## Estado reverificado

Sobre a `main` `be5eecb5` do `vtx-core`, com os PRs #689 (VTX-117) e #691
(VTX-149) abertos em áreas disjuntas: mestre `em andamento`, entregável
`knowledge/operacao/backup-e-restauracao.md + script de espelho + registro
de ensaio`, sem dependências, diário de 2026-12-17 com uma entrada
`em andamento`, ROADMAP lista a tarefa e a decisão A2-2026-002 já fixou
espelho privado gratuito. Pendências com dono Samuel inalteradas:
manifesto real, destino externo independente (criar repositório/conta ou
mudar visibilidade é dele), metas de RPO/RTO por classe, ativação das
classes B–E com evidência própria e restauração operacional completa
documentada com desvios. Nenhuma A2 executada, custo, conta, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Declaração de reuso

- Reaproveitado: `scripts/backup.py` já mesclado (espelho, bundle,
  retenção GFS, `--verificar` com `bundle_sha256`, JSON estrito,
  consistência carimbo × campos), a fixture sintética de
  `tests/test_backup.py` e o documento operacional. Nenhuma cópia de
  mecanismo de outra tarefa; o padrão de nome/carimbo e o hash existentes
  foram estendidos no mesmo módulo.
- Novo: guarda de bundle datado no futuro na retenção, gravação do
  relatório por temporário imprevisível `O_EXCL` com link final sem
  sobrescrita, recusa de `HEAD`/`config` do espelho como link simbólico e
  validação de formato Git do bundle, refs/métricas, duplicidade por
  caixa e relatório não reconhecido no `--verificar`. Só stdlib
  (`os`/`tempfile`/`re` já usados pelo script).

## Sondagem adversarial sintética (antes da correção)

1. Retenção aplicada com um bundle datado 10 anos no futuro ao lado de
   bundles reais de 1/40/80 dias: o futuro virou a referência da janela
   GFS e **todos** os bundles reais foram apagados, restando só o futuro.
2. Relatório gravado com temporário de nome previsível: link simbólico
   plantado nesse nome fez a escrita sobrescrever arquivo fora do
   destino e o relatório final nasceu como link simbólico.
3. Bundle de zeros com tamanho e SHA-256 certos gravados no relatório,
   `refs: 0` e métricas ausentes/negativas: `--verificar` declarou
   `saudavel=true` — evidência forjada em conjunto passava.
4. Relatório `relatorio-backup-lixo.json` ao lado de evidência saudável
   era ignorado, e nome duplicado só por caixa (`Teste`/`teste`) não
   alertava duplicidade.
5. `config` do espelho como link simbólico para fora do destino era
   seguido sem recusa na execução seguinte.

## Correção

- `aplicar_retencao`: bundle com carimbo no futuro é preservado e
  listado em `nao_reconhecidos_preservados`, sem contar como mais
  recente nem ser apagado — como o link simbólico já era tratado.
- `gravar_relatorio`: temporário com nome imprevisível criado por
  `mkstemp` (`O_EXCL`, modo restrito), `fsync` e `os.link` para o nome
  final, que falha sem sobrescrever relatório existente; temporário
  removido ao fim, inclusive em erro.
- `espelhar`: `HEAD`/`config` do espelho como link simbólico recusam a
  execução antes de qualquer operação Git no espelho.
- `verificar_saude`: bundle precisa de cabeçalho `# v2/# v3 git bundle`
  com ao menos uma ref válida e packfile íntegro restaurável (correção
  do revisor abaixo), senão `bundle_formato_invalido`; `refs` inteiro positivo e métricas
  RPO/RTO/duração/`ultimo_dado_recuperavel_em` no formato gravado, senão
  `metricas_inconsistentes` (relatório antigo sem os campos alerta até a
  próxima execução, como já ocorria com o hash); duplicidade só por
  caixa alerta `repositorio_duplicado`; relatório com nome fora do
  padrão alerta `relatorio_nao_reconhecido`.
- Documento operacional e INDEX atualizados com as regras acima.

## Evidência

- Regressões sintéticas novas em `tests/test_backup.py` (retenção com
  bundle no futuro, gravação sem seguir link nem sobrescrever,
  evidência forjada em conjunto, `config` do espelho como link) e
  fixture saudável agora com bundle em formato Git e métricas completas:
  28/28 testes do arquivo verdes localmente.
- Ensaio sintético pela CLI com repositório descartável: backup saída 0
  e `--verificar` saudável saída 0 com o bundle real gerado pelo script.
- Variantes conferidas na sondagem do produtor: sem packfile, sem refs
  ou ref com caractere de controle alertam; `refs` booleano, RPO
  textual e instante sem fuso alertam `metricas_inconsistentes`.
- Ruff indisponível no ambiente do produtor e suíte completa não
  executada localmente (declarado; CI integral na HEAD exata do PR).
  ROADMAP sem diff esperado (status, título e entregável inalterados),
  paridade do gerador a conferir no gate de qualidade.

## Correção do revisor independente (mesma data, HEAD do produtor)

Achado bloqueante do revisor dedicado na HEAD exata do produtor: a
validação de formato só conferia o prefixo `PACK` do packfile — a
própria fixture saudável dos testes (`PACKbundle-sintetico`, com
tamanho e SHA-256 certos no relatório) era declarada saudável, sem
prova alguma de integridade do pack. Reproduzido só com sintético
antes de corrigir (`saudavel=true`, zero alertas). Conferido também
que `git bundle verify` não basta: ele só checa cabeçalho e
pré-requisitos e aceita o pack forjado/truncado/corrompido.

Correção no mesmo `scripts/backup.py`, sem ampliar escopo: com tamanho
e hash conferindo, `--verificar` restaura o bundle em diretório
temporário descartável (clone espelho + `git fsck --full --strict`,
reusando o mecanismo de `verificar_restauracao`) e exige as refs
restauradas idênticas às do cabeçalho e à contagem `refs` do relatório
(`bundle_refs_divergentes`); o destino não é tocado e o custo é
proporcional ao snapshot. Cabeçalho endurecido no mesmo mecanismo:
pré-requisito (história incompleta), capability fora de
`object-format` (ex.: `filter`, bundle parcial), ref duplicada e SHA
zerado recusam. Fixture saudável dos testes agora é bundle Git real
mínimo (commit+tree+blob) montado só com sintético. Regressão
adversarial nova com evidência forjada em conjunto (tamanho/SHA-256
certos): prefixo `PACK` sem pack, pack truncado, pack corrompido,
lixo após o pack, ref sem objeto, pré-requisito, capability `filter`,
ref duplicada — todos `bundle_formato_invalido` — e contagem de refs
forjada. 29/29 testes do arquivo verdes localmente; ruff indisponível
local (declarado; CI integral na HEAD final exata).

## Continuação da revisão independente (rodada seguinte, mesma data)

O revisor anterior foi interrompido por timeout após a correção acima,
sem veredito; a HEAD `821f0443` foi reconferida (CI 22/22 verde, 0
comentários) e a main havia avançado com o merge do #691/VTX-149:
sincronização em união sem reversão (diário/mestre/frequência
preservando VTX-149 e VTX-251; segunda união sem reversão com a
main pós-#694/VTX-300, que avançou durante a revisão, frequência 172
registros, ids únicos).
Sondagem de variantes do mesmo mecanismo, só com sintético, achou dois
resíduos: (1) o cabeçalho do bundle era decodificado em ASCII, então
bundle legítimo com branch não-ASCII (ex.: `correção`, comum em pt-BR)
era recusado como `bundle_formato_invalido` — falso alerta permanente,
embora o próprio `espelhar` restaure esse bundle; (2) só `HEAD`/`config`
do espelho eram recusados como link simbólico, mas `objects`/`refs`/
`packed-refs`/`hooks`/`info` como link seriam seguidos pelo Git
(hooks executam; objects/refs escrevem fora do destino). Correção no
mesmo `scripts/backup.py`: cabeçalho em UTF-8 estrito (byte inválido e
controle/DEL na ref continuam recusando) e qualquer entrada conhecida
do espelho como link recusa antes de qualquer operação Git. Duas
regressões sintéticas novas (ref não-ASCII saudável; hooks/objects/refs
como link recusados): 31/31 testes do arquivo. Sem ampliar escopo;
pendências de Samuel inalteradas.

## Limites

O monitoramento continua provando só o destino informado: não prova
destino externo/independente. A restauração em temporário do
`--verificar` prova o bundle citado, mas não substitui o ensaio
operacional de restauração completa documentada com desvios.
Manifesto real, destino externo, metas RPO/RTO por classe, classes B–E e
restauração operacional completa seguem com Samuel. VTX-251 permanece
parcial nomeada, não concluída. Produtor não revisa nem mescla o próprio
PR.
