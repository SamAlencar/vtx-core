# Concorrência, filas e bloqueios entre tarefas

> VTX-297 · Fase F1 · Política operacional do núcleo. Define como coordenar tarefas concorrentes sem confundir contenção de recursos com isolamento de clientes.

## 1. Objetivo e limites

A política permite que tarefas independentes avancem em paralelo, mas serializa operações que disputam o mesmo recurso exclusivo. A unidade de coordenação é a **tarefa**, e a unidade de exclusão é o **recurso nomeado** (por exemplo, um arquivo compartilhado, uma migração ou um artefato gerado).

Esta política **não altera** a separação entre clientes da [ADR VTX-175](../seguranca/isolamento-clientes.md): cada cliente/produto continua em repositório próprio; código, dados, arquivos e credenciais não são compartilhados pelo núcleo. Uma chave de recurso identifica somente contenção dentro do escopo autorizado da tarefa. Nunca use um lock como substituto de autorização, controle de acesso ou isolamento de dados.

Não há implantação de broker, banco, serviço pago ou worker remoto nesta tarefa. As regras abaixo são o contrato operacional para coordenação local/CI e para futuras implementações.

## 2. Filas e ordenação

1. Toda tarefa enfileirada recebe task_id estável, instante de entrada UTC, classe de prioridade, conjunto explícito de recursos e limite de tentativas.
2. A prioridade é ordenada por classe configurada (menor valor numérico = maior prioridade); tarefas da mesma classe seguem FIFO pelo instante de entrada. Empates de timestamp usam sequência monotônica ou task_id como desempate estável.
3. A fila não pode prometer ordem global entre repositórios ou sistemas independentes. A ordenação é válida somente dentro do coordenador/escopo que mantém a fila.
4. Uma tarefa bloqueada por recurso ocupado não deve impedir a seleção de outra tarefa elegível que use recursos diferentes (sem head-of-line blocking).
5. Limites de WIP e concorrência são explícitos por executor e por recurso. O padrão de processo continua sendo no máximo uma tarefa ativa por agente; paralelismo entre agentes não autoriza duplicar trabalho no mesmo recurso.
6. Para evitar starvation, prioridades não podem ser alteradas silenciosamente. Se houver envelhecimento (aging), a regra, o intervalo e a prioridade efetiva devem ser configurados e observáveis; caso contrário, usar FIFO dentro da classe.

## 3. Locks e aquisição de recursos

- Cada recurso exclusivo tem uma chave canônica, estável e com escopo explícito. Não inclua nome de cliente, caminho privado, credencial ou dado pessoal em logs/telemetria.
- Recursos independentes não se bloqueiam mutuamente. Recursos compartilhados devem ser declarados antes da execução; lock implícito descoberto no meio da tarefa é exceção a registrar.
- Uma tarefa que precisa de vários recursos deve adquiri-los **atomicamente** ou em ordem total canônica (ordem lexicográfica da chave). Nunca manter um lock enquanto espera por outro fora dessa ordem.
- Aquisição usa timeout finito, configurado por tipo de operação. Timeout significa não iniciar/continuar a seção crítica: a tarefa aguarda/reagenda ou falha de forma explícita; não deve ignorar o lock.
- O lock tem dono identificável por task_id e tentativa. Apenas o dono pode concluir/liberar a reserva. Não remover lock de tarefa aparentemente lenta sem verificar o estado do executor; expiração exige mecanismo de lease com fencing token para impedir que um executor antigo continue escrevendo.
- Locks protegem concorrência, não substituem transação, escrita atômica, idempotência, autorização ou backup.

## 4. Prevenção de deadlock

Aplicar conjuntamente:

1. ordem total e consistente para aquisição de múltiplos recursos;
2. aquisição atômica quando suportada; caso contrário, timeout global e liberação reversa de todos os locks já obtidos em caso de falha;
3. proibição de espera circular/reentrância implícita entre tarefas;
4. seção crítica curta: não aguardar usuário, rede ou aprovação enquanto mantém recurso bloqueado;
5. nenhuma tarefa deve adquirir lock adicional em ordem diferente da convenção.

Se o timeout vencer, registrar a causa sanitizada, liberar tudo que foi adquirido naquela tentativa e recolocar a tarefa na fila com backoff limitado ou encerrá-la como bloqueada após o limite de tentativas.

## 5. Falhas, liberação e retomada

- Toda aquisição deve ficar protegida por try/finally ou contexto equivalente. Sucesso, exceção, cancelamento e timeout liberam os recursos pertencentes à tentativa.
- Falha não equivale a conclusão. Marcar tentativa como falha, preservar diagnóstico sanitizado e decidir retry conforme política idempotente.
- Retry mantém task_id, incrementa attempt, respeita limite e backoff exponencial limitado com jitter quando houver múltiplos workers. Tarefas não idempotentes exigem verificação/compensação antes de retry.
- Após esgotar tentativas, mover para estado terminal/quarentena (dead-letter) com motivo e ação humana definida; não fazer loop infinito.
- Retomada deve ser explícita: verificar pré-condições e efeitos parciais, reconstruir checkpoint válido e só então reenfileirar. Nunca presumir que a seção crítica falhou antes de produzir efeitos.
- Liberação é idempotente. Uma tentativa antiga não pode liberar o lock de uma tentativa nova; use token/geração de posse quando houver leases distribuídos.

## 6. Capacidade e observabilidade

Registrar somente metadados operacionais mínimos: task_id opaco, classe de prioridade, estado, tentativa, tempos de fila/execução, timeout, quantidade de recursos e resultado. Não registrar payloads, conteúdo de arquivos, caminhos de clientes, tokens ou credenciais.

Indicadores mínimos: profundidade por fila/prioridade, idade da tarefa mais antiga, tempo de espera por recurso, locks ativos/expirados, retries, timeouts, falhas e tarefas em quarentena. Alertar por limiar definido no runbook, não por cada espera transitória.

Aumentar workers ou cotas é mudança de capacidade, não autorização para compartilhar repositórios, dados ou credenciais. Cotas devem ter limite global e limite por escopo operacional; excedente permanece enfileirado ou recebe rejeição explícita, nunca é descartado silenciosamente.

## 7. Procedimento operacional

1. Declarar tarefa, prioridade, recursos exclusivos e se a operação é idempotente.
2. Enfileirar com sequência estável; não iniciar fora da fila quando houver contenção.
3. Selecionar tarefa elegível respeitando prioridade/FIFO e limite de WIP.
4. Adquirir o conjunto de recursos em ordem canônica, com timeout.
5. Executar seção crítica curta e registrar checkpoint/resultado.
6. Liberar recursos em todos os caminhos; em falha, classificar retry/retomada/quarentena.
7. Conferir ausência de lock órfão, tarefa duplicada e starvation na revisão operacional.

## 8. Checklist

- [ ] task_id, prioridade, sequência, recursos e limite de tentativas definidos.
- [ ] FIFO determinístico dentro da mesma prioridade; tarefa bloqueada não causa head-of-line blocking.
- [ ] Limites de WIP/concorrência explícitos; recurso exclusivo nunca é usado simultaneamente.
- [ ] Aquisição múltipla segue ordem canônica/atômica e timeout global.
- [ ] Timeout/falha libera todos os locks adquiridos; retry é limitado e idempotente.
- [ ] Retomada verifica efeitos parciais; lock antigo não libera posse nova.
- [ ] Logs/telemetria não contêm segredo, PII, conteúdo ou identificadores privados de clientes.
- [ ] Isolamento VTX-175 continua independente da coordenação de concorrência.

## 9. Validação e limite da evidência

tests/test_concorrencia_tarefas.py contém ensaios concorrentes sintéticos e testes de contrato desta política: ordenação estável, exclusão mútua, timeout, aquisição em ordem canônica para evitar deadlock e liberação/retry após exceção. Os ensaios usam somente threads, locks e filas em memória; **não** comprovam integração com broker, persistência distribuída, execução multi-processo/multi-host ou operação real com clientes. Essas capacidades exigem implementação e validação próprias antes de serem declaradas disponíveis.

## Fontes

- Python, [threading — Thread-based parallelism](https://docs.python.org/3/library/threading.html).
- Python, [queue — A synchronized queue class](https://docs.python.org/3/library/queue.html).
- Python, [time.monotonic](https://docs.python.org/3/library/time.html#time.monotonic).
- [VTX-175 — Isolamento por cliente](../seguranca/isolamento-clientes.md).
- [VTX-010 — Fluxo de trabalho entre agentes](fluxo-entre-agentes.md).
- [VTX-271 — Matriz de capacidade e escalação](capacidade-e-escalacao.md).
