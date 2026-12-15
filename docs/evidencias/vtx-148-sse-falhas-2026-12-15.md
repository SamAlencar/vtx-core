# Evidência — VTX-148: contrato de falha do transporte SSE

Data: 2026-12-15

## Incremento

Amplia a regressão automatizada do adaptador HTTP SSE existente, sem alterar seu comportamento de produção.

## Lacunas cobertas

- Uma exceção lançada pela fonte assíncrona resulta em evento `erro` com código estável `ERRO_STREAMING`; a mensagem interna não aparece no corpo enviado ao leitor.
- Um `AbortSignal` já abortado antes da primeira leitura resulta em evento `interrompido` com zero fragmentos emitidos; a fonte não recebe chamada a `next()` e recebe uma única solicitação de `return()`.
- Intervalos de heartbeat zero, negativos, `NaN` e infinito são rejeitados com `RangeError`.

Os testes anteriores de serialização, ordem, fragmentos vazios, heartbeat periódico, cancelamento externo e desconexão durante `next()` pendente permanecem no mesmo arquivo.

## Limites

Não altera o adaptador de produção, o contrato dos eventos, a integração com `streamText`, rotas, cliente, provedor, runtime, credenciais, rede, custos ou deploy. Não declara streaming operacional. Nenhuma decisão A2 é tomada ou contornada. VTX-148 permanece parcial.

## Validação

Os testes locais não foram executados nesta sessão: as alterações foram preparadas pela API do GitHub, sem checkout local. Exigir CI integral (Vitest, typecheck, lint, build e verificações obrigatórias) na HEAD exata e revisão independente antes de qualquer integração. O produtor não mescla.

## Disjunção

Somente o teste SSE do template web-next e esta evidência VTX-148 são alterados. Não modifica arquivos da VTX-300 (#381) nem da VTX-293 (#380).
