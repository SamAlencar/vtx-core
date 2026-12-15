# VTX-300 — validação de itens individuais de referências (lote 47)

Data: 15/12/2026  
Base exata: `f0ca6a14ee680f61fd7c29d5405b851baa41d09d` (main informada para o PR #440).

## Escopo

Incremento de cobertura contratual para entradas individuais da lista `referencias`: valores nulos, strings em branco e valores de tipo não textual devem gerar diagnóstico sem impedir o processamento de uma referência textual posterior.

Arquivos do lote:
- `tests/test_vtx300_lote47.py`: fixture temporária sintética com três itens inválidos e, ao final, uma referência textual sintaticamente válida cujo destino não existe.
- Esta evidência: registra cenário, asserções e limites.

## Verificação

O teste chama `validar_documentos` com uma raiz temporária isolada. Confirma exatamente três diagnósticos de referência inválida e exatamente um diagnóstico `referência quebrada` para o caminho textual posterior. Esse diagnóstico positivo demonstra que o processamento continuou após os três itens inválidos; a ausência de diagnóstico, isoladamente, não seria evidência suficiente de continuidade.

A execução local não foi realizada via API nesta sessão. O CI será reconfirmado na HEAD final após a correção.

## Limites

- Somente teste e evidência; sem alteração do validador, catálogo, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não lê nem altera documentos de clientes ou conteúdo real do catálogo.
- Não infere maturidade, proprietário ou datas de revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; o lote não constitui auditoria nem aceite do conteúdo catalogado.

## Checklist

- [x] Branch criada diretamente da main informada.
- [x] Escopo disjunto do tipo da coleção (lote 45), dos registros inválidos (lote 46) e do tipo da coleção de referências (lote 44).
- [x] Teste sintético dedicado e evidência própria.
- [ ] Teste local executado.
- [ ] CI integral verde na HEAD final.
- [ ] Revisão independente na HEAD final.
- [x] Produtor não mescla.
