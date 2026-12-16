# Suporte, manutenção e encerramento — template de projeto

Documento do ciclo de vida pós-entrega do projeto. Preencher na entrega e
revisar a cada mudança de canal, nível contratado ou responsável. Sem os
campos da seção 1 preenchidos, nenhum compromisso de suporte está assumido.
Nunca registrar aqui dado pessoal, credencial, token ou segredo.

## 1. Combinado de suporte

| Campo | Valor registrado na entrega |
|---|---|
| Canal oficial único de suporte | _preencher: e-mail dedicado ou formulário do projeto_ |
| Horário de atendimento | _preencher: dias e horas, com fuso_ |
| Nível contratado | _preencher: Essencial, Evolução ou outro registrado em contrato_ |
| Tempo de primeira resposta por severidade | _preencher conforme o contrato; não presumir cobertura 24×7_ |
| Horas de manutenção incluídas por período | _preencher conforme o contrato_ |
| Responsável pela triagem | _preencher: papel, não dado pessoal_ |
| Serviços incluídos e excluídos | _preencher conforme o contrato_ |

- Um canal por projeto: pedido fora do canal oficial é redirecionado para
  ele, para não misturar clientes nem perder histórico.
- Primeira resposta confirma recebimento, severidade e próximo passo; ela
  não é o prazo de resolução, que depende do diagnóstico.
- Mudança fora do escopo, custo novo, publicação em produção, acesso a dado
  pessoal e compromisso comercial novo dependem de aprovação aplicável
  (A2) antes da execução.

## 2. Severidade e triagem

| Severidade | Exemplo | Primeiro passo |
|---|---|---|
| SEV1 | Produção fora do ar, perda de dados ou vazamento | Conter e escalar na hora; rollback quando aplicável |
| SEV2 | Função crítica degradada, sem alternativa razoável | Diagnosticar no mesmo dia útil |
| SEV3 | Bug menor, dúvida operacional ou pedido de melhoria | Registrar no backlog ou responder pelo canal |

1. Receber pelo canal oficial e registrar o chamado sem segredo nem dado
   pessoal desnecessário.
2. Classificar severidade e tipo: incidente, bug, dúvida ou evolução.
3. Responder no mesmo canal dentro do tempo de primeira resposta da
   seção 1, com severidade e próximo passo.
4. Encaminhar ao papel dono ou ao backlog do projeto; SEV1 não espera fila.
5. Fechar com resumo do que foi feito e, se houve release, referência ao
   changelog. Incidente SEV1/SEV2 gera registro curto de pós-morte no
   repositório do projeto, sem culpados e com ações no backlog.

## 3. Manutenção técnica

Tipos de manutenção (ISO/IEC/IEEE 14764) e como entram no combinado:

- **Corretiva:** correção de bug e regressão; consome as horas incluídas.
- **Adaptativa:** mudança de ambiente, biblioteca, API externa ou regra
  legal; estimar antes e registrar a decisão quando trocar fornecedor.
- **Perfectiva:** melhoria pequena de função, desempenho ou experiência;
  só dentro do nível e das horas contratadas.
- **Preventiva:** atualização de dependências em lotes pequenos, revisão de
  alertas de segurança, limpeza de dívida e ensaio de restauração.

Rotina preventiva mínima, com cadência registrada no plano do projeto:

- [ ] Dependências revisadas e atualizadas em lotes pequenos, com testes
- [ ] Monitor de disponibilidade ativo e alerta chegando ao canal oficial
- [ ] Backup existente e restauração ensaiada, com data do último ensaio
- [ ] Logs e alertas revisados; erro recorrente vira item de backlog
- [ ] Changelog e documentação atualizados a cada release
- [ ] Horas consumidas registradas; estouro para o trabalho não-SEV1 até
  autorização de hora extra ou do próximo ciclo

Nova funcionalidade grande, redesign, migração de stack ou troca de
provedor pago não são manutenção: viram proposta e incremento próprios.

## 4. Encerramento (offboarding)

Ao encerrar a relação, executar o
[checklist de encerramento](checklist-encerramento.md) inteiro. Ele cobre
acessos, dados e código, nesta ordem de segurança: primeiro exportar e
confirmar o recebimento pelo cliente, depois transferir o código e só
então revogar acessos e rotacionar segredos. Nada é apagado sem confirmação
registrada, e nenhum segredo é anotado no checklist.

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
responsavel: "Produto"
evidencia: "Perfil interno e PRD identificam escopo sem atendimento contratado a cliente."
gate: "Reavaliar o canal e o SLA antes de qualquer entrega ou compromisso de suporte."
justificativa: "O perfil interno não prevê entrega a cliente nem canal de suporte contratado; reavaliar se o escopo mudar."
-->
