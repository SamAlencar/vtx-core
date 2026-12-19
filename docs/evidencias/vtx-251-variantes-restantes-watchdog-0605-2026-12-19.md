# VTX-251 — variantes restantes do manifesto/monitoramento (parcial nomeada, 2026-12-19)

## Estado reverificado

Produtor Devi, rodada watchdog das 06:05 de 2026-12-19, sobre a `main`
`c342cb4dc60fa814567ccabeac8ac96068027545` do `vtx-core`, fila
reconfirmada pela API antes de produzir: 3 PRs abertos (#825 VTX-162,
#821 VTX-292, #819 VTX-160, com revisores em curso), abaixo do teto de
trabalho em andamento de 4 de Samuel (2026-12-18 14:49), 0 nos demais
repositórios da operação, área disjunta. Nenhuma das 38 pendentes do
ROADMAP fecha integral agora sem decisão/evidência de Samuel, coleta
VTX-076, validação comercial ou concepção aprovada; a VTX-251 segue
`em andamento` (parcial nomeada, não concluída). Pendências com dono
Samuel inalteradas: manifesto real, destino externo independente
(criar repositório/conta ou mudar visibilidade é dele), metas de
RPO/RTO por classe, ativação das classes B–E com evidência própria e
restauração operacional completa documentada com desvios. Nenhuma A2
executada, custo, conta, publicação, segredo, dado real/pessoal ou
mudança administrativa; sondagem só com sintético.

## Declaração de reuso

- Reaproveitado: `scripts/backup.py` já mesclado (manifesto, espelho,
  bundle, retenção GFS, `--verificar` fail-closed), a fixture de
  destino saudável/bundle Git real sintético de `tests/test_backup.py`
  e o documento operacional `knowledge/operacao/backup-e-restauracao.md`.
  Nenhum mecanismo novo de outra tarefa; a correção estende as mesmas
  validações existentes (`validar_url`, `_metrica_valida`, carimbo de
  nome de snapshot/relatório).
- Novo: recusa de percent-encoding em usuário/host e de usuário SSH
  vazio no manifesto, teto e comparação sem conversão nas métricas do
  relatório e na idade máxima, e carimbo de nome de arquivo só no
  formato gravado. Só stdlib já usada pelo script.
- Lacuna: nenhum validador existente cobria a decodificação posterior
  do Git nem métrica fora de escala; registrado na frequência de
  acesso do produtor.

## Sondagem adversarial sintética (antes da correção)

1. Manifesto com percent-encoding em usuário/host era aceito e o Git
   decodifica depois da validação: `ssh://git@%2doProxyCommand%3d...`
   chega ao SSH com host `-oProxyCommand=...`, `ssh://git%3asenha@host`
   injeta senha no userinfo passado ao SSH (`git:senha@host`),
   `ssh://git@host%40evil` confunde o host e `ssh://@host` (usuário
   vazio) também passava. A forma SCP com `%` em usuário/host idem. O
   contrato já recusava usuário/host/caminho começando com `-` e senha
   SSH justamente como opção/credencial disfarçada; a grafia codificada
   escapava.
2. Relatório forjado com métrica gigante derrubava o monitoramento com
   exceção em vez de alerta: `duracao_total_segundos` inteiro de 400
   dígitos estourava `math.isfinite` (`OverflowError`) e float `1e308`
   estourava o `timedelta` da conferência de cronologia. Idade máxima
   gigante idem.
3. Carimbo de nome fora do formato gravado era reconhecido: snapshot
   com microssegundo de um dígito e mês de um dígito passavam no
   `strptime`, grafia que o script nunca produz.

## Correção (mesmo contrato)

- `validar_url`: `%` em usuário ou host (URL e forma SCP) recusa, bem
  como usuário vazio; `%` no caminho segue legítimo (controle na
  regressão).
- `_metrica_valida`: teto de 10^12 segundos e comparação sem converter
  para float; idade máxima com teto e sem conversão. Métrica fora de
  escala alerta `relatorio_ilegivel`/`metricas_inconsistentes`, nunca
  exceção nem saúde.
- Carimbo de nome de snapshot/relatório só no formato
  `%Y%m%dT%H%M%S.%fZ` com seis dígitos de microssegundo; fora disso,
  não reconhecido (preservado/alertado, como já ocorria).
- Documento operacional espelhado nas regras do manifesto e do
  monitoramento; INDEX atualizado.

## Evidência

- Regressão nova `test_produtor_watchdog_0605_variantes_restantes`:
  8 grafias de manifesto recusadas, 4 controles aceitos, 3 mutações de
  métrica gigante alertando sem exceção, 4 idades máximas inválidas
  como `ValueError` e carimbo curto de snapshot/relatório não
  reconhecido.
- Suíte do arquivo local em árvore simulada e `py_compile`/YAML/JSONL
  conferidos antes do push; `ruff` indisponível local declarado (lint
  pelo CI).
- ROADMAP fora do diff: status inalterado, paridade pelo gerador no CI.

## Pendência nomeada

Dono Samuel, inalterada: manifesto real, destino externo independente,
metas de RPO/RTO por classe, classes B–E com evidência própria e
restauração operacional completa com desvios. Etiqueta
`precisa do Samuel`. Produtor não revisa nem mescla o próprio PR;
branch congelada após abrir, aguardando revisor independente corretor.
