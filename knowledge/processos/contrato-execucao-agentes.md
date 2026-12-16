# Contrato de execução e ciclo de vida de tarefas entre agentes

> VTX-294 · F1 · Complementa o contrato estrutural de handoff da VTX-253.

## Objetivo e limites

Definir como uma tarefa muda de responsável e de estado durante sua execução por agentes. Este documento trata do ciclo de vida operacional: não altera o payload YAML descrito em `knowledge/processos/handoff.md` nem o JSON Schema `knowledge/processos/handoff.schema.json`, e não redefine retry, timeout ou política de retentativa do harness (VTX-177).

O handoff continua sendo a mensagem/artefato de transferência. O ciclo de vida descrito aqui é a máquina que governa a aceitação dessa transferência e a execução subsequente. Declarar `estado: pronto` no payload, isoladamente, não efetua uma transição.

## Estados

| Estado | Significado | Responsável operacional |
|---|---|---|
| `criada` | Tarefa registrada, ainda sem execução iniciada. | Orquestrador/responsável |
| `em_execucao` | Um executor assumiu a tarefa e pode trabalhar nela. | Executor atual |
| `aguardando_aceite` | Emissor enviou o handoff; o receptor ainda não aceitou nem rejeitou. | Receptor decide; emissor aguarda |
| `rejeitada` | Receptor recusou explicitamente a transferência, devolvendo-a ao emissor. | Emissor corrige ou encerra |
| `suspensa` | Execução interrompida de forma recuperável; contexto e evidências devem ser preservados. | Executor/responsável |
| `concluida` | Critério de saída verificado e entrega encerrada. | Executor declara; verificador valida conforme governança |
| `cancelada` | Execução encerrada por decisão do responsável autorizado. Estado terminal. | Responsável/orquestrador |

Os estados da máquina são independentes do campo `estado` do payload de handoff, que continua restrito aos valores definidos no schema existente.

## Tabela de transições

| Estado atual | Evento | Próximo estado | Quem pode solicitar |
|---|---|---|---|
| `criada` | `iniciar` | `em_execucao` | executor |
| `criada` | `cancelar` | `cancelada` | responsavel |
| `em_execucao` | `transferir` | `aguardando_aceite` | executor/emissor |
| `em_execucao` | `suspender` | `suspensa` | executor |
| `em_execucao` | `concluir` | `concluida` | executor |
| `em_execucao` | `cancelar` | `cancelada` | responsavel |
| `aguardando_aceite` | `aceitar` | `em_execucao` | receptor |
| `aguardando_aceite` | `rejeitar` | `rejeitada` | receptor |
| `aguardando_aceite` | `cancelar` | `cancelada` | responsavel |
| `rejeitada` | `corrigir` | `em_execucao` | emissor |
| `rejeitada` | `cancelar` | `cancelada` | responsavel |
| `suspensa` | `retomar` | `em_execucao` | executor/responsavel |
| `suspensa` | `cancelar` | `cancelada` | responsavel |

Qualquer par estado/evento não listado é inválido e deve falhar fechado, sem alterar estado, responsável ou evidências. `concluida` e `cancelada` são terminais; reabertura exige nova tarefa vinculada à anterior, não mutação silenciosa da tarefa encerrada.

## Regras operacionais

### Transferência, aceite e rejeição

1. O emissor mantém a responsabilidade até o receptor aceitar. Enviar o artefato apenas move a tarefa para `aguardando_aceite`.
2. O receptor verifica se é o destinatário, se dispõe de contexto/permissão e se o critério de saída é compreensível. Aceitar assume a execução; não significa aprovar a qualidade final.
3. Ao rejeitar, o receptor registra motivo objetivo e evidência. O emissor recupera a responsabilidade e pode corrigir e reenviar (`corrigir` seguido de `transferir`).
4. Silêncio, timeout ou falha de transporte não equivalem a aceite nem rejeição. O tratamento temporal pertence ao harness VTX-177.
5. A transferência não concede permissões, não autoriza A2/A3, merge, deploy ou gasto. A governança vigente continua prevalecendo; produtor não aprova o próprio trabalho.

### Suspensão, retomada e cancelamento

- Suspender preserva o checkpoint, artefatos, referências e pendências. Retomar reativa a mesma execução, com o mesmo identificador de correlação, após conferir que as precondições continuam válidas.
- Cancelar é encerramento terminal, não sinônimo de suspensão. O responsável registra motivo e deixa explícito o destino de artefatos parciais.
- Apenas o responsável/orquestrador cancela. O executor pode solicitar cancelamento, mas não o efetiva sem autorização.
- Retomada após cancelamento exige nova tarefa, com vínculo explícito à tarefa cancelada; não se reativa o registro terminal.

### Idempotência e concorrência

Cada comando deve carregar um `event_id` estável, único no escopo da execução. O consumidor registra atomicamente o identificador, o tipo de evento e o resultado da transição:

- Repetição do mesmo `event_id` com o mesmo evento e ator é replay idempotente: não executa efeitos novamente e não cria nova transição.
- Reutilização do mesmo `event_id` com evento ou ator diferente é conflito e deve falhar.
- Eventos distintos concorrentes são serializados por versão/controle otimista do registro. Apenas uma transição válida a partir da versão observada pode confirmar; a perdedora relê o estado e reavalia.
- A deduplicação precisa ser persistida junto da mudança de estado em uma única transação no adaptador de produção. A implementação de referência em memória abaixo não afirma durabilidade entre processos, exatamente-uma-vez distribuído ou integração com banco/fila.

A identidade do evento deve ser preservada em retries do transporte. Não gere um novo `event_id` para tentar novamente a mesma intenção lógica.

## Implementação de referência e verificação

A função de referência em `scripts/ciclo_vida_agentes.py` aplica a matriz de transições e valida o papel do solicitante. Ela é deliberadamente pura/local: não lê nem grava handoffs, não chama agentes, não implementa fila, timeout ou persistência.

Execute:

```bash
python -m unittest tests.test_ciclo_vida_agentes -v
```

A suíte cobre caminho normal, rejeição e correção, cancelamento, suspensão e retomada, replay idempotente, conflito de chave, ator não autorizado e transição inválida. A adoção em um executor persistente deve implementar a gravação atômica do estado e do ledger de eventos antes de alegar idempotência distribuída.

## Relação com contratos existentes

- **VTX-253:** fonte de verdade para estrutura e validação do artefato de handoff. Este contrato não muda seu schema.
- **VTX-177:** fonte de verdade para retry, timeout e limites temporais do harness. Esta máquina só define o efeito de eventos de negócio.
- **Governança:** decisões A2/A3 e separação entre produção e verificação continuam sob os documentos de governança e porta para produção.
