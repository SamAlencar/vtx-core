# VTX-030 — cronologia fail-closed do calibrador (2026-12-17, rodada das 21:20)

Parcial nomeada, não concluída. O aceite da VTX-030 é estimativa calibrada
contra o prazo real do incremento 1 do med-hub, com erro de no máximo 30%.
Falta, com dono Samuel, o aceite registrado do incremento e a retrospectiva
com prazo real e erro; nenhum dos dois foi executado ou inferido neste
pacote. O que fecha aqui é o restante executável real encontrado na
conferência automatizada que medirá esse aceite quando ele existir.

## Reverificação na main atual (2026-12-17)

- Mestre: VTX-030 `aguardando`, entregável `knowledge/gestao/estimativas.md`,
  estimativa congelada de 16 dias corridos após o A2 da VTX-197 (respondido
  em 2026-12-11; data prevista 2026-12-27; janela calibrada de aceite entre
  2026-12-24 e 2027-01-02). Endurecimento anterior mesclado no PR #704.
- Diário de 2026-12-17: uma entrada VTX-030 `aguardando`; ROADMAP lista a
  tarefa; nenhuma decisão em `backlog/decisoes.yaml` libera o aceite.
- Histórias VTX-245, VTX-246 e VTX-247 concluídas em 2026-12-16 e relatório
  de QA mesclado, conforme o §3.2 do entregável. Nada disso infere aceite.

## Fail-open reproduzido só com sintético

Sondagem adversarial sobre `scripts/calibracao_estimativa.py` na main:

- Um único diário posterior (sem duplicar id no mesmo dia) com
  `aprovacao.respondido_em: "2026-12-20"` para a VTX-197 movia o relógio da
  calibração, porque o `carregar` mescla os diários e o mais recente
  prevalece: aceite em 2027-01-05 devolvia `calibrada` com erro 0,0, embora
  o A2 real seja de 2026-12-11 e esse aceite estivesse fora da faixa.
- Aceite em 2026-12-24 com as três histórias concluídas só no diário de
  2026-12-30 também devolvia `calibrada`: a conferência olhava o status
  final, não a cronologia registrada, então um aceite anterior à conclusão
  (ou com história reaberta na data do aceite e reconcluída depois)
  calibrava do mesmo jeito.

## Correção no mesmo script

- Início congelado em 2026-12-11 (`INICIO_A2_CONGELADO`), como o estimado de
  16 dias: divergência no mestre ou em qualquer diário é recusada, inclusive
  mover e restaurar em diário posterior, e `aprovacao` fora de mapa no
  diário recusa sem traceback.
- Com `--aceite`, a cronologia registrada das histórias é conferida: aceite
  anterior à primeira conclusão registrada, ou com a última entrada até a
  data do aceite fora de `concluído` (reabertura), é recusado. Aceite na
  data da conclusão registrada segue válido, e história sem registro em
  diário segue pelo status do mestre, como antes.
- §3.2 de `knowledge/gestao/estimativas.md` alinhado à nova conferência;
  mestre e diário mantêm uma entrada `aguardando` da VTX-030, sem apagar o
  histórico; ROADMAP só pelo gerador, sem mudança de status.

## Evidência

- Regressões sintéticas em `tests/test_calibracao_estimativa.py`:
  diário posterior movendo o início, mover e restaurar, início divergente no
  mestre, aceite anterior à conclusão registrada e aceite com história
  reaberta na data. Suíte do arquivo: 29/29 verdes localmente sobre o
  backlog real baixado da main; ruff indisponível local (declarado) e suíte
  completa só no CI.
- `python scripts/calibracao_estimativa.py --backlog backlog --hoje
  2026-12-17` sobre o backlog real devolve `status: pendente`,
  `inicio_a2: 2026-12-11`, 6 dias decorridos e `incremento_aceito: false`:
  sem aceite, nada é inferido da conclusão das histórias.

## Correção do revisor independente

Variantes do mesmo mecanismo ainda devolviam `calibrada` na HEAD do
produtor, reproduzidas só com sintético: id variante da história reaberta
(`vtx-245`, invisível ou outro separador) era ignorado pela cronologia;
diário com `data` divergente do nome do arquivo retrodatava a conclusão
registrada; e `respondido_em` divergente no mestre era mascarado por
diário posterior correto. Correção no mesmo script, antes da mescla:
conferência do registro bruto (mestre e diários) recusando id variante de
tarefa relevante, `data` divergente do arquivo e divergência no mestre, e
status conflitantes da mesma história no mesmo dia. Regressão sintética
`test_variantes_da_cronologia_recusadas_pelo_revisor`; caminho legítimo
(conclusão registrada, aceite depois) segue calibrando. Sincronização em
união sem reversão sobre a main do merge do PR #722 (VTX-062), preservando
mestre, diário e frequência das duas frentes.

## Declaração de reuso

Reaproveitados sem duplicar: o calibrador e o contrato de testes existentes
da VTX-030, `scripts/backlog_lib.py` (leitura e mescla mestre/diários), o
entregável `knowledge/gestao/estimativas.md`, o gerador de ROADMAP e o
registro de frequência de acesso. Nenhum mecanismo novo foi criado; a
correção endurece o mesmo contrato. Sem A2 executada, custo, publicação,
segredo ou dado real/pessoal; só dado sintético nas sondagens. Produtor não
revisa nem mescla o próprio PR.
