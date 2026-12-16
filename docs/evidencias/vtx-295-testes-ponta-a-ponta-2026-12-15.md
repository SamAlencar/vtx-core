# VTX-295 — testes de integração ponta a ponta da operação reproduzível

Base do produtor: `main` `d2fd752b`; revisão independente sincronizou
com a `main` `993a36a2` e ressincronizou com as mains `29cbfa93`
(pós-#489/VTX-276) e `46f75fa9` (pós-#493/VTX-299, ROADMAP pelo
gerador com 89 pendentes) em 2026-12-15. Aceite mestre: harness de integração
compondo bootstrap, carregamento de instruções/contexto, execução de
tarefa, verificações, revisão e preparação de merge, reutilizando scripts
e golden paths existentes; `tests/integration` descoberta pelo comando de
testes oficial e pelo CI; cenário limpo reproduzível em CI, falhas
injetadas com diagnóstico esperado e evidências por etapa; sem duplicar
testes unitários ou os artefatos dos golden paths.

## Entrega

- `tests/integration/harness.py`: compõe as seis etapas chamando as peças
  reais (`bootstrap_projeto.sh`, `pacote_contexto.py`,
  `ciclo_vida_agentes.py`, unittest/ruff no projeto gerado,
  `validar_handoff.py` e o formato de veredito de `mesclar_pr.sh`), com
  evidência por etapa e `FalhaEtapa` localizada.
- `tests/integration/test_operacao_ponta_a_ponta.py`: cenário limpo com
  evidência por etapa, descoberta pelo `unittest discover -s tests` do CI
  e cinco falhas injetadas (bootstrap, contexto, verificação, revisão e
  merge), mais as recusas do portão de merge por CI vermelho, formato e
  veredito não aprovado.
- `knowledge/engenharia/testes-ponta-a-ponta.md`: como rodar, tabela de
  etapas/peças/evidências, falhas injetadas e limites nomeados.
- Registro do documento no INDEX (106; 105 ficou com os evals de
  ambiente da VTX-275 na sincronização), no catálogo como completo
  experimental (114 registros, 104 pendentes, 10 completos) e em
  `fora_roteamento`, com as contagens dos testes de catálogo atualizadas.

## Limites e parcial formal nomeada

- Dependências do mestre seguem abertas e não são fechadas aqui:
  VTX-277 (partida plug and play, parcial), VTX-279 (piloto real no
  Cursor/VS Code do Samuel) e VTX-285 (exemplo nos dois editores,
  parcial). O cenário é sintético e não simula carregamento real de
  editor nem merge real.
- Produtor trabalhou só pela API, sem executar código do clone local.
  Na revisão independente: sincronização com a `main` `993a36a2`
  (conflito só no INDEX), ruff passou a ser exigido em CI — sem o
  binário a etapa `verificacoes` falha localizada em vez de ficar
  `parcial` verde, com teste negativo —, 9 testes de integração verdes
  localmente (ruff local ausente, etapa parcial nomeada; lint coberto
  pelo `lint-python` do CI na HEAD final exata) e fechamento formal
  neste PR (diário `concluído` e ROADMAP só pelo gerador oficial
  `scripts/gerar_roadmap.py` no mesmo diff).
- Sem A2, custo, publicação, deploy, segredo, dado pessoal ou alteração
  administrativa. Produtor não mescla o próprio PR.
