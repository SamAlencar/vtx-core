# Concorrência, filas e bloqueios entre tarefas

> VTX-297 · Processo e qualidade operacional.

## Objetivo e limites

Coordenar tarefas que disputam recursos do próprio processo, com ordem previsível,
exclusão mútua e liberação segura após falha. Esta política não altera a governança
A0–A3, a regra de revisão independente ou os portões de integração.

A fila e os locks implementados em `scripts/concorrencia_tarefas.py` são locais
à memória de uma única instância Python. Não são locks distribuídos, não persistem
entre reinícios e não coordenam processos, máquinas, repositórios ou agentes
independentes. Não usar como mecanismo de isolamento de clientes.

A ADR VTX-175 continua sendo a autoridade para separação entre clientes,
repositórios, arquivos e credenciais. As primitivas deste documento não ampliam
permissões nem autorizam carregar contexto de outro projeto.

## Ordenação da fila

- Menor número de prioridade é atendido primeiro.
- Tarefas com a mesma prioridade seguem a ordem de inserção (FIFO estável).
- Um ID não pode aparecer duas vezes simultaneamente na fila.
- A retirada é atômica entre threads; fila vazia retorna `None`.
- Não há preempção: uma tarefa já retirada não é interrompida por outra de
  prioridade maior.
- A fila em memória não substitui o backlog versionado, que continua sendo a
  fonte de verdade do estado das tarefas.

## Recursos exclusivos

- Nomear o recurso por identificador técnico estável e não sensível.
- A seção crítica deve ser curta; executar trabalho demorado fora do lock.
- Um bloco `ocupar(recurso)` permite somente um titular por vez, dentro da
  mesma instância do gerenciador.
- Definir timeout finito quando a espera não puder ser ilimitada. Timeout
  esgotado gera `TimeoutError`; o chamador deve registrar/encaminhar a falha
  e tentar novamente segundo a política da tarefa, sem loop agressivo.
- O lock é liberado automaticamente ao sair do bloco, inclusive quando ocorre
  exceção. Não manter lock após falha nem depender de limpeza manual.
- Para prevenir deadlock, não aninhar locks e não aguardar outro recurso
  enquanto mantém um lock. Se uma operação exigir vários recursos, dividi-la
  em etapas independentes ou projetar uma ordem global explícita antes de
  implementar essa operação.

## Falha, retomada e encerramento

1. Ao obter o recurso, executar somente a seção crítica necessária.
2. Em sucesso, sair do contexto para liberar o lock.
3. Em exceção, propagar a falha; o contexto libera o lock no bloco `finally`.
4. A retomada é uma nova tentativa explícita, depois de avaliar a causa; não
   presumir que a operação anterior foi revertida.
5. Não repetir automaticamente operações externas ou não idempotentes. A
   recuperação dessas operações exige mecanismo próprio de idempotência e
   evidência.

## Verificações e critérios

Os testes em `tests/test_concorrencia_tarefas.py` verificam:

- ordenação por prioridade e FIFO em empates;
- rejeição de IDs duplicados enquanto enfileirados;
- exclusão mútua sob threads concorrentes;
- timeout sem concessão de recurso ocupado;
- liberação após exceção e retomada subsequente;
- independência de recursos distintos e validação de entradas.

A aprovação desses testes comprova apenas o comportamento em memória e dentro
de um processo Python. Não comprova coordenação distribuída, persistência,
justiça entre processos, isolamento de clientes ou execução de agentes reais.

## Checklist de uso

- [ ] A fila representa apenas trabalho elegível, com dependências resolvidas.
- [ ] A prioridade e o critério de desempate estão definidos.
- [ ] O recurso é técnico, não contém segredo nem dado pessoal.
- [ ] A seção crítica é curta e usa timeout adequado.
- [ ] Nenhum lock é aninhado ou aguardado enquanto outro está retido.
- [ ] Falhas propagam diagnóstico sem reter lock; retomadas são explícitas.
- [ ] Backlog, A2, revisão independente e integração continuam seguindo seus
  próprios contratos.

## Referências

- ADR VTX-175: [Isolamento por cliente](../seguranca/isolamento-clientes.md).
- [Fluxo de trabalho entre agentes](fluxo-entre-agentes.md).
- [Governança e aprovações](governanca-e-aprovacoes.md).
