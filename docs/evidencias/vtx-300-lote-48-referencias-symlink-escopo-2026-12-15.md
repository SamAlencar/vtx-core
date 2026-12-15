# VTX-300 — contenção de referências simbólicas (lote 48)

Data: 15/12/2026  
Base exata: `4b87005b37fb0f33b85f3bb10bca6d3a3e667c3f`.

## Escopo

Incremento contratual disjunto dos lotes 44–47. Verifica que a validação de referências documentais considera o destino resolvido de links simbólicos: um link cujo destino permanece dentro da raiz do repositório é aceito, enquanto um link cujo destino está fora da raiz gera o diagnóstico de escopo correspondente.

## Arquivos

- `tests/test_vtx300_lote48.py`: fixture temporária com documento e link simbólico internos, além de destino sintético externo à raiz.
- Esta evidência: cenário, asserções e limites.

## Verificação

O teste chama `validar_documentos` com raiz temporária isolada e confirma:
- exatamente um diagnóstico de referência fora do repositório;
- o diagnóstico identifica o link simbólico externo;
- o link simbólico interno não é classificado como externo;
- nenhum dos dois links é tratado como referência quebrada.

A execução local não foi realizada nesta sessão pela API do GitHub. Exigir CI integral verde na HEAD exata do PR; o resultado do CI será a evidência de execução automatizada.

## Limites

- Apenas teste sintético e evidência; sem alteração do validador, catálogo, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Nenhum documento real de cliente ou conteúdo do catálogo foi lido ou alterado.
- Não infere maturidade, proprietário ou datas de revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; o lote não constitui auditoria nem aceite do conteúdo catalogado.

## Checklist

- [x] Branch criada diretamente da base exata informada.
- [x] Escopo disjunto dos lotes 44–47.
- [x] Teste sintético dedicado e evidência própria.
- [ ] Teste local executado.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
