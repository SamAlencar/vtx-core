# Rotação e revogação de segredos

> VTX-290 · F3 — Segurança e operação. Procedimento operacional e ensaio sintético; não constitui autorização para alterar credenciais reais.

## 1. Objetivo, escopo e portões

Rotacionar substitui uma credencial por outra; revogar invalida a anterior na autoridade que a emitiu. A rotação só termina quando os consumidores usam a nova credencial e a antiga é comprovadamente rejeitada. Atualizar um arquivo ou Secret, isoladamente, não comprova revogação.

Este procedimento complementa o [cofre de segredos para agentes](cofre-de-segredos.md), o [runbook de incidentes](../operacao/incidentes.md), [contas e acessos](../operacao/contas-e-acessos.md) e [governança e aprovações](../processos/governanca-e-aprovacoes.md).

- **A2 obrigatória antes de qualquer rotação/revogação real:** Samuel deve aprovar explicitamente a credencial/identidade, projeto, ambiente, finalidade, janela, responsáveis, impacto e plano de retorno. Silêncio, CI verde, este ensaio ou aprovação deste PR não substituem A2.
- Ações reais só podem ser executadas por responsável competente e autorizado na plataforma de origem. O agente produtor não recebe nem solicita o valor secreto.
- Este pacote não cria, consulta, atualiza ou revoga conta, chave, token, GitHub Secret, Environment, permissão ou item Bitwarden; não executa deploy, publicação ou comunicação externa.
- O ensaio automatizado usa apenas valores aleatórios sintéticos em memória, sem arquivo, variável de ambiente, serviço externo ou credencial real.

## 2. Gatilhos

Iniciar avaliação quando ocorrer qualquer um destes eventos:

1. expiração programada ou proximidade do prazo de validade;
2. suspeita ou confirmação de exposição, uso indevido ou cópia não autorizada;
3. mudança de responsável, fornecedor, projeto, ambiente ou escopo;
4. encerramento de integração, conta de serviço ou vínculo com consumidor;
5. exigência de política, auditoria ou resposta a incidente.

Em suspeita de comprometimento, classificar e escalar imediatamente. A contenção pode exigir revogação urgente, mas não autoriza o agente a agir por conta própria: acionar o responsável autorizado e a governança de emergência aplicável. Não atrasar comunicação interna de incidente para concluir investigação.

## 3. Preparação e inventário sanitizado

Antes da janela, registrar somente metadados:

- referência opaca da credencial e sistema emissor;
- projeto, ambiente e finalidade;
- consumidores conhecidos (por exemplo, `.env` local autorizado, GitHub Actions Secret/Environment e processo consumidor);
- responsável técnico por cada consumidor e responsável pela credencial na origem;
- escopo/permissões atuais e desejados, validade, dependências e criticidade;
- janela, critérios de sucesso, sinais de falha e plano de retorno;
- aprovação A2 e referência não secreta, quando aplicável.

Não enumerar valores, prefixos/sufixos, hashes, conteúdo de `.env`, nomes privados de contas ou dados pessoais. Se não for possível identificar todos os consumidores ou o responsável pela origem, não iniciar a mudança: registrar a lacuna e escalar.

## 4. Ordem de rotação

A ordem abaixo é uma proposta de execução controlada; adaptar somente com justificativa registrada e sem ampliar escopo:

1. **Autorizar e congelar escopo.** Conferir A2, identidade, projeto/ambiente, consumidores, janela e contatos. Suspender mudanças concorrentes na mesma credencial.
2. **Preparar retorno.** Confirmar acesso administrativo autorizado à origem e procedimento de retorno antes da revogação. Não copiar a credencial antiga para evidência ou backup.
3. **Emitir substituta na origem.** O responsável competente cria uma credencial nova com escopo mínimo e validade definida, mantendo a anterior temporariamente válida. O agente não participa da visualização/cópia do valor.
4. **Atualizar o registro administrativo.** O responsável atualiza o item correspondente no Bitwarden, sem exportar o cofre, compartilhar senha mestra ou inserir valor no repositório/chat. Registrar apenas a referência lógica e metadados.
5. **Atualizar consumidores, um por vez.** Distribuir a substituta por canal autorizado. No desenvolvimento local, atualizar o `.env` fora do Git/contexto; no CI, atualizar o GitHub Actions Secret no escopo mínimo (preferencialmente Environment apropriado). Nunca usar argumento de processo, URL, log, artefato, cache ou output.
6. **Validar antes do corte.** Executar uma operação de saúde não destrutiva e específica por consumidor, confirmando identidade/escopo esperado e resultado funcional. Não imprimir valor, ambiente, cabeçalho ou resposta bruta.
7. **Fazer o cutover.** Direcionar todos os consumidores previstos à substituta; acompanhar erros de autenticação/autorização e operação pelo período definido na A2. Não ampliar permissões para contornar falha.
8. **Revogar a antiga na origem.** Somente após consumidores confirmados e janela de observação aprovada, o responsável autorizado revoga a antiga na autoridade emissora.
9. **Comprovar a revogação.** Fazer uma verificação negativa controlada por responsável autorizado: a antiga deve falhar; a nova deve continuar funcionando no escopo esperado. Registrar apenas `antiga_rejeitada=true` e `nova_validada=true`, nunca a credencial ou resposta bruta.
10. **Encerrar e limpar.** Remover cópias temporárias e referências obsoletas conforme política de retenção; encerrar processos/sessões que possam reter o valor. Remoção local não substitui revogação na origem.

Não revogar a antiga antes de validar os consumidores, exceto contenção emergencial aprovada pelo responsável competente. Nesse caso, registrar indisponibilidade/risco e priorizar emissão de nova credencial.

## 5. Validação e critérios de sucesso

A rotação é considerada operacionalmente comprovada somente quando todos os itens aplicáveis forem observados:

- substituta aceita pelo consumidor correto e apenas no escopo autorizado;
- operação funcional não destrutiva concluída;
- todos os consumidores inventariados migrados, sem consumidor órfão;
- credencial antiga rejeitada na origem após revogação;
- ausência de valor secreto em logs, artefatos, diffs, evidência e comunicação;
- responsáveis e horário UTC registrados;
- nenhuma permissão foi ampliada como atalho.

Falha de qualquer verificação mantém a rotação aberta. Registrar resultado `falha` ou `não verificável`, não inferir sucesso a partir de atualização de configuração.

## 6. Rollback e recuperação

**Antes da revogação da antiga:** se a substituta falhar, interromper o cutover, restaurar os consumidores ao identificador anterior por canal autorizado, confirmar operação e revogar a substituta defeituosa na origem. O retorno só é permitido enquanto a antiga continuar válida e a A2/plano aprovado o contemplar.

**Depois da revogação da antiga:** não reativar nem reutilizar a credencial revogada. Emitir uma nova substituta por procedimento autorizado, atualizar consumidores e validar novamente. Se não houver caminho seguro, manter serviço bloqueado/isolado e escalar; não relaxar permissões nem compartilhar credenciais.

Em qualquer rollback, registrar início/fim, etapa, resultado e referência opaca; nunca registrar valores. A revogação é ponto sem retorno para a credencial antiga.

## 7. Comunicação

- **Antes:** avisar internamente os responsáveis técnicos e consumidores sobre escopo, janela, impacto esperado, critério de sucesso e contato de escalonamento. Comunicação externa exige aprovação própria.
- **Durante:** comunicar início, avanço por etapa, falha/rollback e eventual indisponibilidade usando apenas identificadores opacos.
- **Depois:** comunicar conclusão ou bloqueio, consumidores validados, resultado da revogação, duração, pendências e responsável pelo acompanhamento.
- **Incidente/exposição:** seguir o runbook de incidentes e preservar evidências na fonte autorizada; não reproduzir o segredo em mensagem, ticket ou relatório.

Modelo sanitizado: `credencial_ref=<opaca>; ambiente=<dev|staging|prod>; etapa=<...>; resultado=<sucesso|falha|não verificável>; timestamp_utc=<...>; duração_s=<...>; aprovação_ref=<...>`.

## 8. Ensaio sintético reprodutível

Executar localmente, sem argumentos e sem configuração externa:

```bash
python scripts/ensaiar_rotacao_segredos.py
python -m unittest tests.test_rotacao_segredos -v
```

O script gera credenciais aleatórias descartáveis em memória e simula uma autoridade emissora com três consumidores sintéticos (local, CI e serviço) e escopo mínimo exigido: credencial antiga válida nos três; candidata com escopo insuficiente recusada no health check, rollback antes da revogação e revogação da candidata defeituosa; substituta com o escopo mínimo exato validada; cutover consumidor a consumidor com sobreposição controlada, recusando fail-closed a revogação da antiga enquanto houver consumidor órfão; revogação da antiga na origem; autenticação nova aceita e antiga negada; e tentativa de rollback depois da revogação recusada, porque credencial revogada não volta. Mede o tempo de cada etapa e o total com relógio monotônico e imprime somente JSON sanitizado com etapas, durações em milissegundos, contagens de consumidores e indicadores booleanos.

O ensaio não grava arquivos, não lê `.env`/ambiente, não chama rede, não cria contas/Secrets/Environments/permissões e não altera serviço. Não é teste de Bitwarden, GitHub, fornecedor ou rotação real. Reproduzir com `python scripts/ensaiar_rotacao_segredos.py`; a saída contém a medição daquela execução, que deve ser registrada na evidência sem qualquer valor sintético.

## 9. Evidência e checklist sanitizado

Para cada execução real autorizada, guardar: referência opaca, projeto/ambiente, aprovação A2, responsável técnico (papel), instante UTC, duração medida, consumidores verificados, resultado funcional, confirmação de rejeição da antiga, resultado de rollback (se acionado) e limitações. Não guardar valores, fragmentos, hashes, logs brutos, dados pessoais ou cópias de arquivos.

Checklist:

- [ ] Gatilho, escopo, consumidores e responsáveis identificados.
- [ ] A2 específica registrada antes de qualquer alteração real.
- [ ] Janela, comunicação interna, critérios de sucesso e rollback aprovados.
- [ ] Nova credencial emitida por responsável autorizado, com menor privilégio.
- [ ] Bitwarden atualizado por responsável humano; nenhum valor exportado/compartilhado.
- [ ] `.env` local e GitHub Actions Secret atualizados somente nos escopos necessários.
- [ ] Cada consumidor validado sem saída de valor secreto.
- [ ] Cutover concluído e período de observação registrado.
- [ ] Credencial antiga revogada na origem e rejeição confirmada.
- [ ] Cópias temporárias/sessões obsoletas tratadas.
- [ ] Comunicação de conclusão/bloqueio sanitizada.
- [ ] Evidência contém tempo medido e não contém segredo nem dado pessoal.

## 10. Resultado desta entrega e limites

O ensaio sintético automatizado e sua duração medida são evidência de comportamento local do simulador, não de integração ou operação em fornecedor. A evidência versionada em `docs/evidencias/vtx-290-ensaio-rotacao-2026-12-15.md` registra base, comandos, resultado por etapa e tempo medido, sem nenhum valor. Nenhuma credencial real, conta, Secret, Environment, permissão ou serviço foi acessado ou alterado.

O aceite da VTX-290 é o ensaio registrado de rotação e revogação sem expor valor, com tempo medido — cumprido pelo ensaio sintético acima, com testes fail-closed de escopo, consumidor órfão e irreversibilidade. **VTX-290 concluída com evidência.** Rotacionar ou revogar uma credencial real não faz parte deste aceite e continua exigindo, quando houver necessidade concreta, autorização A2 específica de Samuel, com escopo, projeto, ambiente, finalidade, janela, responsáveis e plano de retorno, executada por responsável competente; este documento não autoriza essa operação.

## Referências

- [Cofre de segredos para agentes](cofre-de-segredos.md).
- [Auditoria de uso de acessos](auditoria-de-acessos.md).
- [Runbook de incidentes](../operacao/incidentes.md).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
