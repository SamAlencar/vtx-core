# Evidência do ensaio sintético VTX-290

- Base de trabalho: `fce8619329578839e02f4f6127fb5f44c534cf0c`.
- HEAD do PR revisada: `cd499ac500e9c1188e9b6adcdfda664b10403035`.
- Escopo: simulador local Python, valores aleatórios descartáveis em memória.
- Execução CI observada nesta revisão: workflow `testes.yml`, run `49664743140` (run #2415, tentativa 1), job `unittest`; o job executou `uv run --locked python scripts/ensaiar_rotacao_segredos.py` com sucesso. O checkout do runner foi o merge ref `37182a60e818bf5a85ebdd765c90c5be9ec02dff`, correspondente à HEAD do PR acima integrada à base indicada.
- Resultado funcional observado: rollback antes da revogação; cutover para substituta; credencial antiga rejeitada; nova aceita. Os testes do job também passaram: 821 testes executados, 2 ignorados.
- Sanitização: a saída do ensaio contém somente estados, booleanos e duração; nenhum valor sintético foi impresso ou persistido.
- Medição observada nesta revisão: `tempo_decorrido_ms=0.008` (0,008 ms), relógio monotônico, saída sanitizada do job em `2026-12-15T22:37:05.946Z` (timestamp do runner). A medição cobre somente a máquina de estados em memória; não representa latência de serviço nem rotação real.
- Identidade do simulador: `scripts/ensaiar_rotacao_segredos.py` possui blob SHA `29c46895ed6eb0e5648363b85eff4e216dccb516` na HEAD revisada. O valor de tempo é específico desta execução e pode variar em cada runner.
- Limites: não acessa rede, arquivos, ambiente, Bitwarden, GitHub Secrets/Environments, contas ou permissões; não comprova rotação real.

**Parcial nomeado:** rotação/revogação real depende de A2 específica de Samuel e execução por responsável autorizado. VTX-290 permanece em andamento. Nenhum segredo real foi utilizado.
