# VTX-300 — tipo da coleção de documentos validado (lote 45)

Data: 15/12/2026  
Base exata: `10eb8e80fd4925cc5a63991e3e126e7d404b489a` (main após merge do PR #432, lote 44).

## Escopo

Incremento contratual do validador documental: validar o tipo do campo de topo `documentos` antes de iterá-lo. Quando o campo não for uma lista, o validador registra um achado explícito e continua com coleção vazia, sem interromper a execução por exceção.

Arquivos do lote:
- `scripts/validar_catalogo.py`: guarda de tipo para a coleção `documentos`.
- `tests/test_vtx300_lote45.py`: cobre `None`, string, mapa e inteiro em entradas sintéticas.

## Limites

- Teste com estruturas sintéticas, sem leitura ou modificação de documentos de clientes.
- Não altera `knowledge/catalogo.yaml`, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não promove curadoria, maturidade, proprietário ou datas de revisão.
- Incremento isolado: somente validador, teste dedicado e esta evidência.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.

## Checklist

- [x] Branch criada diretamente da main informada.
- [x] Contrato explícito para o tipo da coleção `documentos`.
- [x] Teste sintético com quatro tipos inválidos.
- [x] Evidência própria e limites registrados.
- [ ] Teste local e CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] VTX-300 permanece parcial.
- [x] Produtor não mescla.

A mudança melhora a robustez diagnóstica da entrada do catálogo; não constitui auditoria nem aceite do conteúdo dos documentos catalogados.
