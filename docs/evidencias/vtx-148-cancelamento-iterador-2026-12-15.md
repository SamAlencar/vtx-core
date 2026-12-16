# Evidência — VTX-148: cancelamento do iterador de streaming

## Escopo deste incremento

Aprimorar o contrato puro de streaming textual já existente para que o cancelamento não dependa da chegada de outro fragmento.

## Implementação

- `templates/web-next/src/agentes/harness/streaming-seguro.ts`: a espera pendente por `iterator.next()` compete com o evento de abort; no cancelamento, o consumidor recebe `StreamingInterrompidoError` imediatamente com `chunksEmitidos`.
- O contrato solicita `iterator.return()` uma única vez, sem aguardar o término da fonte. Erros de encerramento não substituem o erro de interrupção.
- A ordem, a filtragem de fragmentos vazios, a rejeição de valores não textuais e a proibição de concatenar fallback/retry após emissão são preservadas.
- `templates/web-next/tests/unit/streaming-seguro.test.ts` acrescenta teste com fonte cuja segunda chamada a `next()` permanece pendente; o teste aborta o sinal, confirma rejeição imediata e verifica uma chamada a `return()`.

## Limites

A fonte precisa implementar `return()` para receber o pedido de encerramento. Uma operação interna que ignore esse contrato não pode ser forçada a parar; o adaptador de origem deve propagar seu próprio sinal de cancelamento. Não há integração com `streamText`, SSE, provedor, cliente ou runtime. Não há benchmark nem alegação de streaming operacional.

## Validação

O checkout local permanece sem DNS; nenhuma validação local é alegada. CI GitHub é a validação executável desta entrega. Registrar resultado somente após conclusão dos jobs na HEAD exata do PR. O job `qualidade` verifica o ROADMAP por `scripts/gerar_roadmap.py`; o arquivo não é editado manualmente.

VTX-148 permanece em andamento/parcial até CI integral verde e revisão independente na HEAD exata.
