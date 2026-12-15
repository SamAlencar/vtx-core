# VTX-300 — continuidade diante de registros inválidos (lote 46)

Data: 15/12/2026  
Base exata: `4f7d2cad3463881600cc9672e62721c1a0f13d2e` (main após merge do PR #434, lote 45).

## Escopo

Incremento de cobertura contratual para a validação da coleção `documentos`: confirma que entradas individuais que não sejam objetos são reportadas por índice e ignoradas, sem impedir a validação de registros válidos posteriores.

Arquivos do lote:
- `tests/test_vtx300_lote46.py`: fixture temporária sintética com dois registros inválidos seguidos por um registro pendente válido e referência local existente.
- Esta evidência: registra método, resultado esperado e limites.

## Verificação

O teste cria uma árvore temporária isolada, com um documento e uma referência sintéticos. Confirma os dois diagnósticos indexados (`documentos[0]` e `documentos[1]`) e que o registro válido posterior não produz achados. Nenhum conteúdo do catálogo real é alterado ou promovido.

## Limites

- Somente teste e evidência; sem alteração de validador, catálogo, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não lê nem altera documentos de clientes.
- Não infere maturidade, proprietário ou datas de revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; o lote não constitui auditoria nem aceite do conteúdo catalogado.

## Checklist

- [x] Branch criada diretamente da main informada.
- [x] Escopo disjunto da validação do tipo da coleção no lote 45.
- [x] Teste sintético dedicado e evidência própria.
- [ ] Teste local e CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
