# Evidência do ensaio sintético VTX-290

- Base de trabalho: `fce8619329578839e02f4f6127fb5f44c534cf0c`.
- Escopo: simulador local Python, valores aleatórios descartáveis em memória.
- Execução de referência: workflow `testes.yml`, job `unittest`, comando `uv run --locked python scripts/ensaiar_rotacao_segredos.py`, na HEAD do PR indicada no registro do CI.
- Resultado funcional esperado e testado: rollback antes da revogação; cutover para substituta; credencial antiga rejeitada; nova aceita.
- Sanitização: o script emite somente estados, booleanos e duração; nenhum valor sintético é impresso ou persistido.
- Medição: `tempo_decorrido_ms` é calculado por relógio monotônico dentro do ensaio. O valor observado da execução CI será registrado nesta evidência após a execução na HEAD final; não se usa estimativa nem duração do job como substituto.
- Limites: não acessa rede, arquivos, ambiente, Bitwarden, GitHub Secrets/Environments, contas ou permissões; não comprova rotação real.

**Parcial nomeado:** rotação/revogação real depende de A2 específica de Samuel e execução por responsável autorizado. VTX-290 permanece em andamento. Nenhum segredo real foi utilizado.
