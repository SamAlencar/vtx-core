# Changelog — template web-next

## 2.0.0 — 2026-12-16

- Orquestração de LLM completa no harness (VTX-148): novo `transmitirTextoAgente` (`src/agentes/harness/streaming-texto.ts`) com `streamText` só para texto, sem tools/efeitos e sem fallback/retry após emissão parcial; retry transitório com jitter e `Retry-After`; limite `maxTokensSaida`.
- **Mudança incompatível:** `fallback` deixa de ser o modelo solto e passa a `FallbackAgente` (`{ modelo, autorizacao }`, com classe de dados, região, retenção e orçamento); sem autorização completa o harness recusa antes de chamar o modelo. Migração manual: envolver o modelo atual e registrar a autorização; projetos já gerados não são atualizados automaticamente.

## 1.5.0 — 2026-12-15

- Ciclo de vida do cliente (VTX-256): `docs/suporte.md` completo (canal, SLA, severidade, manutenção técnica) e novo `docs/checklist-encerramento.md` cobrindo acessos, dados e código; ambos obrigatórios para perfil cliente no validador de contratos.
- Para projetos existentes, copiar e adaptar os documentos manualmente; nenhum projeto gerado é atualizado automaticamente.

## 1.4.0 — 2026-12-15

- O adaptador SSE envia comentários `: keep-alive` a cada 15 segundos por padrão enquanto a fonte não produz fragmentos; o intervalo pode ser configurado pelo chamador.
- A desconexão do leitor aborta a espera pendente, solicita `return()` à fonte e não aguarda indefinidamente uma operação que ignore cancelamento.
- Testes Vitest cobrem heartbeats repetidos e desconexão durante `next()` pendente. A adoção continua manual e opt-in.

## 1.3.0 — 2026-12-15

- Adicionado `docs/suporte.md` com contrato condicional para perfil cliente, critérios de canal, escopo, SLA e encerramento.
- Para projetos existentes, copiar e adaptar o documento manualmente; nenhum projeto gerado é atualizado automaticamente.

## 1.1.0 — 2026-12-15

- Adicionados `src/agentes/harness/streaming-sse.ts` e o teste `tests/unit/streaming-sse.test.ts`: adaptador HTTP SSE genérico para fontes `AsyncIterable<string>`, com serialização segura de eventos, cancelamento externo/do leitor e erro genérico sem exposição de mensagens internas.
- Não altera a rota de agentes nem troca `generateText` por `streamText`; o adaptador não é conectado automaticamente ao runtime ou a um provedor.
- Compatibilidade: adição compatível e opt-in. Projetos já gerados não são atualizados automaticamente.
- Migração manual: para adotar, copiar o adaptador e manter junto `src/agentes/harness/streaming-seguro.ts`; integrar uma fonte textual autorizada em rota própria, tratar evento `interrompido` como resposta incompleta e testar cancelamento no runtime antes de uso. Não conectar provedor, credencial ou dados reais sem as aprovações aplicáveis.
