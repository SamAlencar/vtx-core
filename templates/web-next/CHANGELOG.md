# Changelog — template web-next

## 1.1.0 — 2026-12-15

- Adicionados `src/agentes/harness/streaming-sse.ts` e o teste `tests/unit/streaming-sse.test.ts`: adaptador HTTP SSE genérico para fontes `AsyncIterable<string>`, com serialização segura de eventos, cancelamento externo/do leitor e erro genérico sem exposição de mensagens internas.
- Não altera a rota de agentes nem troca `generateText` por `streamText`; o adaptador não é conectado automaticamente ao runtime ou a um provedor.
- Compatibilidade: adição compatível e opt-in. Projetos já gerados não são atualizados automaticamente.
- Migração manual: para adotar, copiar o adaptador e manter junto `src/agentes/harness/streaming-seguro.ts`; integrar uma fonte textual autorizada em rota própria, tratar evento `interrompido` como resposta incompleta e testar cancelamento no runtime antes de uso. Não conectar provedor, credencial ou dados reais sem as aprovações aplicáveis.
