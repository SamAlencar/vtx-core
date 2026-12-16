# Evidência do ensaio sintético VTX-290

- Base de trabalho: `46f75fa92ba1426849ff892ad8ba1513dbf98912` (main vigente no despacho).
- Data da execução registrada: 2026-12-15 22:52 America/Sao_Paulo.
- Escopo: simulador local Python (`scripts/ensaiar_rotacao_segredos.py`), valores aleatórios descartáveis somente em memória, autoridade emissora e três consumidores sintéticos (local, CI e serviço). Nenhuma credencial real, conta, Secret, Environment, permissão, arquivo, variável de ambiente, rede ou serviço foi acessado ou alterado.
- Comandos executados pelo produtor sobre os arquivos do pacote:

  ```bash
  python3 scripts/ensaiar_rotacao_segredos.py
  python3 -m unittest tests.test_rotacao_segredos
  ```

- Resultado do ensaio registrado: `resultado=sucesso`, `tempo_decorrido_ms=0.097` (relógio monotônico; o valor varia por execução e cobre só a máquina de estados em memória, não latência de serviço nem rotação real).
- Etapas e durações medidas nessa execução: `credencial_antiga` válida (0,021 ms); `rollback_pre_revogacao` sucesso (0,037 ms); `validacao_nova` sucesso (0,007 ms); `cutover` sucesso (0,013 ms); `revogacao_antiga` sucesso (0,003 ms); `teste_negativo_antiga` negada (0,005 ms); `teste_positivo_nova` aceita (0,001 ms); `rollback_pos_revogacao` recusado (0,004 ms).
- Indicadores observados: `consumidores_migrados=3` de `consumidores_total=3`; `candidata_sem_escopo_recusada=true`; `revogacao_prematura_recusada=true` (revogar com consumidor órfão é fail-closed); `escopo_minimo_respeitado=true`; `antiga_rejeitada=true`; `nova_validada=true`; `rollback_pre_revogacao=true`; `rollback_pos_revogacao_recusado=true` (revogada não volta); `valores_secretos_emitidos=false`; `credencial_real_utilizada=false`; `arquivos_gravados=false`; `servicos_externos_acessados=false`.
- Testes: 8 testes em `tests/test_rotacao_segredos.py`, todos verdes na execução local do produtor, cobrindo o ensaio completo, sanitização da saída (nenhum valor sintético aparece), geração descartável com tempo medido, recusa de valores repetidos/vazios e os controles fail-closed da autoridade (consumidor órfão, escopo insuficiente, irreversibilidade pós-revogação, registros duplicados e revogação dupla). Ruff local indisponível nesta máquina; o lint é conferido pelo CI na HEAD do PR.
- Histórico: a versão anterior deste ensaio (HEAD `cd499ac500e9c1188e9b6adcdfda664b10403035`, CI run `49664743140`, `tempo_decorrido_ms=0.008`) ficou registrada como parcial porque tratava rotação real como parte do aceite e o health check era fixo. Esta versão executa a validação de escopo de verdade, migra três consumidores, recusa revogação prematura e rollback pós-revogação.
- Limites: não comprova integração com Bitwarden, GitHub ou fornecedor, nem rotação de credencial real. Rotação/revogação real, quando necessária, exige A2 específica de Samuel e responsável competente, conforme `knowledge/seguranca/rotacao-de-segredos.md`; isso é portão operacional futuro, não pendência do aceite da VTX-290, cujo aceite é o ensaio registrado sem expor valor, com tempo medido.

**VTX-290 concluída com evidência** pelo ensaio sintético registrado acima. Nenhum segredo real foi utilizado.
