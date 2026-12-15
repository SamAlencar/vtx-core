# VTX-300 — validação de itens individuais de referências (lote 47)

Data: 15/12/2026  
Base exata: `1575175a9dc39f845d26167389a6ff8c277cafa6` (main após merge do PR #437, lote 46).

## Escopo

Incremento de cobertura contratual para entradas individuais da lista `referencias`: valores nulos, strings em branco e valores de tipo não textual devem gerar diagnóstico sem impedir o processamento de uma referência válida posterior.

Arquivos do lote:
- `tests/test_vtx300_lote47.py`: fixture temporária sintética com três itens inválidos e uma referência local válida ao final da lista.
- Esta evidência: registra cenário, asserções e limites.

## Verificação prevista

O teste chama `validar_documentos` com uma raiz temporária isolada. Confirma exatamente três diagnósticos de referência inválida e ausência de diagnóstico de referência quebrada ou fora do repositório para a referência válida posterior.

Execução local nesta sessão via API: não realizada. Aguardar CI integral na HEAD exata após abertura do PR.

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
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
