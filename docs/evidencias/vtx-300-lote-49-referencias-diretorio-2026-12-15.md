# VTX-300 — referências documentais devem apontar para arquivos (lote 49)

Data: 15/12/2026  
Base exata: `24c6bfa156317886550aca364019c7834374db54` (main informada).

## Escopo

Incremento contratual disjunto dos lotes 44–48. Confirma que uma referência documental cujo destino é um diretório não é aceita como arquivo e recebe diagnóstico de referência quebrada, sem impedir o processamento de uma referência válida posterior.

## Arquivos

- `tests/test_vtx300_lote49.py`: fixture temporária isolada com uma referência para diretório e uma referência para arquivo existente.
- Esta evidência: registra cenário, asserções e limites.

## Verificação

O teste chama `validar_documentos` com raiz temporária isolada. Confirma exatamente um diagnóstico de referência quebrada, apontando para o diretório, e confirma que o arquivo válido posterior não recebe diagnóstico de referência quebrada. Assim, o teste verifica tanto a rejeição do tipo de destino inadequado quanto a continuidade do processamento.

A execução local não foi realizada nesta sessão pela API do GitHub. Exigir CI integral verde na HEAD exata do PR; o resultado do CI será a evidência de execução automatizada.

## Limites

- Somente teste sintético e evidência; sem alteração do validador, catálogo, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não lê nem altera documentos reais de clientes ou conteúdo real do catálogo.
- Não infere maturidade, proprietário ou datas de revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; o lote não constitui auditoria nem aceite do conteúdo catalogado.

## Checklist

- [x] Branch criada diretamente da base exata informada.
- [x] Escopo disjunto dos lotes 44–48.
- [x] Teste sintético dedicado e evidência própria.
- [ ] Teste local executado.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
