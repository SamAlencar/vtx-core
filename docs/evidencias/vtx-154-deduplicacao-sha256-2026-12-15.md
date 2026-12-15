# Evidência VTX-154 — deduplicação SHA-256 por projeto

Data: 2026-12-15

## Escopo deste incremento

- core/vtx_ifc/armazenamento.py: IndiceDeduplicacaoProjeto calcula SHA-256 de bytes e indexa por chave composta (projeto_id, hash).
- A repetição do mesmo conteúdo no mesmo projeto é sinalizada como duplicada.
- Conteúdo idêntico em projetos diferentes mantém registros independentes; não é tratado como duplicidade entre projetos.
- O índice retém apenas hash e tamanho em memória. Não persiste conteúdo nem acessa storage, rede ou provedor.
- Testes sintéticos cobrem hash determinístico, tamanho, repetição intra-projeto, isolamento entre projetos, conteúdos distintos e entradas inválidas.

## Verificações e limites

Os testes serão executados pelo CI do PR, junto aos gates obrigatórios. Escritas feitas exclusivamente pela API do GitHub; não foi alegada execução local.

Este incremento comprova apenas a semântica do índice efêmero em memória. Não implementa persistência, RLS, autorização, upload, deduplicação física no provedor, contagem de referências, limpeza de órfãos ou tratamento transacional concorrente. Uma integração futura deve autorizar o projeto antes de consultar hashes e evitar qualquer resposta que revele existência em outro projeto.

Nenhuma conta, bucket, credencial, chave, serviço, plano ou custo foi criado. VTX-154 permanece parcial/em andamento.
