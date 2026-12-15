# Evidência do ensaio sintético VTX-290

- Base de trabalho: `fce8619329578839e02f4f6127fb5f44c534cf0c`.
- Escopo: simulador local Python, valores aleatórios descartáveis em memória.
- Execução de referência: workflow `testes.yml`, job `unittest`, comando `uv run --locked python scripts/ensaiar_rotacao_segredos.py`, na HEAD do PR indicada no registro do CI.
- Resultado funcional esperado e testado: rollback antes da revogação; cutover para substituta; credencial antiga rejeitada; nova aceita.
- Sanitização: o script emite somente estados, booleanos e duração; nenhum valor sintético é impresso ou persistido.
- Medição observada: `tempo_decorrido_ms=0.008` (0,008 ms), relógio monotônico, saída sanitizada do ensaio em `2026-12-15T22:25:40.635Z`. Execução: workflow `testes.yml`, run `49662548494` (run #2410, tentativa 1), HEAD `608915391ae9c5ba745a0d8436c813bee53dd7c8`. Essa medição é histórica, não foi produzida na HEAD revisada. A identidade do artefato executável foi conferida: `scripts/ensaiar_rotacao_segredos.py` tem o mesmo blob SHA `29c46895ed6eb0e5648363b85eff4e216dccb516` na HEAD da medição e na HEAD revisada `81d5d5e9e595bbf6e461d65e80d2ec630b4ab07e`. Na HEAD revisada, o workflow `testes.yml` run `49663421866` (18/18 checks verdes) executou novamente o simulador e os testes; a duração desse run não foi preservada nesta evidência. A duração cobre somente a máquina de estados em memória; não representa latência de serviço nem rotação real.
- Limites: não acessa rede, arquivos, ambiente, Bitwarden, GitHub Secrets/Environments, contas ou permissões; não comprova rotação real.

**Parcial nomeado:** rotação/revogação real depende de A2 específica de Samuel e execução por responsável autorizado. VTX-290 permanece em andamento. Nenhum segredo real foi utilizado.
