# VTX-300 — detectar referências documentais duplicadas (lote 50)

Data: 15/12/2026  
Base exata: `4df1ffcab008e0fbfac04d72fc308822da4feb62` (main informada).

## Escopo

Incremento contratual disjunto dos lotes 44–49. O validador passa a registrar referência duplicada dentro da lista de um mesmo documento, sem repetir a resolução do destino duplicado. A primeira ocorrência continua sujeita às verificações de confinamento e existência; referências válidas posteriores continuam sendo processadas.

## Arquivos

- `scripts/validar_catalogo.py`: identifica repetição textual exata na lista de referências de cada registro.
- `tests/test_vtx300_lote50.py`: fixture temporária isolada com uma referência válida repetida e outra referência válida posterior.
- Esta evidência: método, asserções e limites do incremento.

## Verificação

O teste dedicado chama `validar_documentos` com raiz temporária isolada. Confirma exatamente um diagnóstico de referência duplicada, ausência de referências quebradas e processamento sem diagnóstico de duplicidade para a referência válida posterior. A detecção é por igualdade textual exata; não declara equivalência de caminhos com grafias distintas.

A execução local não foi realizada nesta sessão pela API do GitHub. Exigir CI integral verde na HEAD exata do PR; o resultado do CI será a evidência de execução automatizada.

## Limites

- Sem alteração do catálogo YAML, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não lê nem altera documentos reais de clientes ou conteúdo real do catálogo.
- Não infere maturidade, proprietário ou datas de revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; o lote não constitui auditoria nem aceite do conteúdo catalogado.

## Checklist

- [x] Branch criada diretamente da base exata informada.
- [x] Escopo disjunto dos lotes 44–49.
- [x] Alteração restrita ao validador, teste sintético dedicado e evidência.
- [ ] Teste local executado.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
