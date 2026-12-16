# VTX-295 — testes de integração ponta a ponta da operação reproduzível

Base: `main` `d2fd752b` em 2026-12-15. Aceite mestre: harness de integração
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
- Registro do documento no INDEX (105), no catálogo como completo
  experimental (113 registros, 104 pendentes, 9 completos) e em
  `fora_roteamento`, com as contagens dos testes de catálogo atualizadas.

## Limites e parcial formal nomeada

- Dependências do mestre seguem abertas e não são fechadas aqui:
  VTX-277 (partida plug and play, parcial), VTX-279 (piloto real no
  Cursor/VS Code do Samuel) e VTX-285 (exemplo nos dois editores,
  parcial). O cenário é sintético e não simula carregamento real de
  editor nem merge real.
- Produtor trabalhou só pela API, sem executar código do clone local:
  testes e ruff são evidenciados pelo CI na HEAD exata do PR, não por
  execução local. O fechamento formal (diário `concluído` e ROADMAP só
  pelo gerador oficial `scripts/gerar_roadmap.py` no mesmo diff) fica
  para o revisor independente antes do merge, como nas VTX-254/VTX-288.
- Sem A2, custo, publicação, deploy, segredo, dado pessoal ou alteração
  administrativa. Produtor não mescla o próprio PR.
