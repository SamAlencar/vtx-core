# VTX-251 — URL invisível no manifesto e na config do espelho (parcial nomeada, 2026-12-19)

## Estado reverificado

Produtor Devi nos bastidores, rodada watchdog das 17:21 de
2026-12-19 (America/Sao_Paulo), regra da vaga do orquestrador de
Samuel (produção em paralelo sem abrir PR), sobre a `main`
`29cb31f161a2fdd40af945c6cb38e877e4368f1b` do `vtx-core`, fila
reconfirmada pela API helper antes de produzir: único PR aberto
#846 VTX-076 HEAD `ab8a6adc912bc54a23e8dd0b61b8ba545f41aa05` em
revisão, intocado; pacotes prontos atrás da vaga VTX-154, VTX-252,
VTX-287 concluída, VTX-030, VTX-152, VTX-147, VTX-051 e VTX-310 não
duplicados; plataforma de acompanhamento intocada. A VTX-251 segue
`em andamento` (parcial nomeada, não concluída). Nenhuma A2
executada, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa; sondagem só com sintético. Samuel autorizou
expressamente trabalhar da árvore baixada e enviar o pacote pela
API helper, sem card e sem browser para GitHub.

## Declaração de reuso

- Reaproveitado: `scripts/backup.py` já mesclado (manifesto, espelho,
  bundle, retenção GFS, `--verificar` fail-closed), a fixture de
  origem Git real sintética de `tests/test_backup.py`, o documento
  operacional `knowledge/operacao/backup-e-restauracao.md` e o mesmo
  contrato de invisíveis do roteador de papel
  (`scripts/roteador_papel.py`: categorias Cc/Cf/Cn/Co/Cs/Zl/Zp mais
  preenchedores Hangul, braille em branco, substituto de objeto e
  CGJ, sem sobrebloquear seletor de variação nem marca combinante).
- Novo: recusa de controle/invisível na URL do manifesto em todas as
  formas (HTTPS, SSH, SCP e caminho local) e na `remote.origin.url`
  da config do espelho, pela mesma função `_tem_disfarce`. Só stdlib
  (`unicodedata`).
- Lacuna: nenhum validador existente cobria invisível na origem do
  backup; registrado na frequência de acesso do produtor.

## Sondagem adversarial sintética (antes da correção)

`validar_url` só recusava controle C0/DEL, espaço e barra invertida
fora de caminho local. Passavam verdes, só com sintético: bidi
U+202E no caminho HTTPS e no caminho local, largura zero U+200B no
host, word joiner U+2060 no caminho SCP, BOM U+FEFF no caminho SSH,
uso privado U+E000 e não atribuído U+0378 no caminho. A origem lida
no manifesto/relatório divergiria da origem real sem sinal visível,
e a mesma grafia plantada na config do espelho só era conferida
contra controle C0/DEL. O contrato já recusava opção disfarçada
(usuário/host/caminho com `-`, percent-encoding decodificado pelo
Git) justamente contra origem disfarçada; a grafia invisível
escapava.

## Correção (mesmo contrato)

- `_tem_disfarce` recusa Cc/Cf/Cn/Co/Cs/Zl/Zp e os invisíveis
  nomeados (U+034F, U+115F, U+1160, U+2800, U+3164, U+FFA0,
  U+FFFC) em qualquer posição da URL, antes do retorno de caminho
  local.
- A `remote.origin.url` da config do espelho usa a mesma recusa,
  antes de qualquer operação do Git no espelho.
- Sem sobrebloquear: percent-encoding no caminho, forma SCP comum,
  acento precomposto e acento combinante em caminho local seguem
  aceitos (controles na regressão).
- Documento operacional espelhado; INDEX, mestre só nota VTX-251 e
  diário (uma entrada `em andamento`) reconciliados; frequência em
  união de ids únicos; ROADMAP só pelo gerador.

## Evidência

- Regressão nova `test_produtor_watchdog_1721_url_invisivel`: 9
  grafias de manifesto recusadas, 4 controles aceitos e config do
  espelho com largura zero plantada recusada com `RuntimeError`
  antes do Git.
- Suíte do arquivo local 42/42, `py_compile` ok; `ruff`
  indisponível local declarado (lint pelo CI integral na revisão
  independente da HEAD exata).
- ROADMAP regenerado pelo gerador oficial e idêntico ao da `main`
  (39 pendentes), fora do diff.

## Pendência nomeada

Dono Samuel, inalterada: manifesto real, destino externo
independente em operação (espelho privado gratuito, metas RPO/RTO
de 24 h decididas em A2-2026-014), classes B–E com evidência
própria e restauração operacional completa com desvios. Pacote
pronto para a vaga; orquestrador abre após o #846 e os pacotes à
frente, sincronizando em união sem reversão se a `main` avançar.
Produtor não revisa nem mescla o próprio pacote.
