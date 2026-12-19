# Changelog — template web-next

## 2.2.0 — 2026-12-19

- Método de integração 1 PR por vez no `AGENTS.md` do esqueleto: produção em paralelo em áreas disjuntas, pacotes
  inteiros prontos sem abrir PR, só 1 PR aberto por vez por
  repositório sobre a branch principal atual, orquestrador
  controlando a vaga, revisão independente e CI verde na HEAD
  exata (decisões de Samuel em 2026-12-19; fonte canônica: SOP
  entre agentes, §4.1, no `vtx-core`).
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar a seção nova para o `AGENTS.md` do
  projeto manualmente na próxima sincronização de regras.

## 2.1.1 — 2026-12-17

- Medição/BYOK endurecidos (VTX-149): referência opaca com formato e teto (e-mail, documento com dígito verificador, controle/bidi/invisível e NUL recusados — NUL tornava o AAD ambíguo entre contextos), registro e envelope só com os campos do contrato (campo extra recusado sem ecoar o nome), leitura única de cada campo contra getter, base64 canônica sem padding excessivo e chave do provedor sem controle interno. Envelopes já cifrados com referências válidas seguem decifrando (AAD inalterado para esse caso).
- Para projetos existentes, copiar e adaptar `src/agentes/harness/medicao.ts` e `chaves-byok.ts` manualmente; validação mais estrita pode recusar entradas antes aceitas e nenhum projeto gerado é atualizado automaticamente.

## 2.1.0 — 2026-12-16

- Ambiente de agente de nuvem (VTX-062): novo `.cursor/environment.json` no schema oficial do Cursor — Node 24 conferido fail-closed no `baseInstall`, `install` idempotente `npm ci && npm run typecheck && npm test`, MCP desligado, egress `network_settings_only` só para `registry.npmjs.org`, sem segredo embutido e sem e2e no install (Playwright baixa navegador fora da lista; e2e segue no CI). Validado pelo perfil `web-next` de `scripts/validar_ambiente_nuvem.py` do vtx-core.
- Para projetos existentes (ex.: med-hub), copiar o arquivo para `.cursor/environment.json` ajustando o `name` para o do produto e registrar o perfil próprio antes de usar; nenhum projeto gerado é atualizado automaticamente.

## 2.0.0 — 2026-12-16

- Orquestração de LLM completa no harness (VTX-148): novo `transmitirTextoAgente` (`src/agentes/harness/streaming-texto.ts`) com `streamText` só para texto, sem tools/efeitos e sem fallback/retry após emissão parcial; retry transitório com jitter e `Retry-After`; limite `maxTokensSaida`.
- **Mudança incompatível:** `fallback` deixa de ser o modelo solto e passa a `FallbackAgente` (`{ modelo, autorizacao }`, com classe de dados, região, retenção e orçamento); sem autorização completa o harness recusa antes de chamar o modelo. Migração manual: envolver o modelo atual e registrar a autorização; projetos já gerados não são atualizados automaticamente.

## 1.6.0 — 2026-12-16

- Medição/BYOK fail-closed (VTX-149): envelope BYOK validado na leitura (IV/tag/ciphertext em base64 canônica e tamanhos exatos, erro genérico sem ecoar segredo, chave decifrada revalidada), contexto do AAD só com referências opacas aparadas e campo extra recusado, chave do provedor com espaços nas pontas recusada e registro mínimo com timestamp ISO 8601 em UTC existente, referências opacas e cache omitido normalizado para zero.
- Para projetos existentes, copiar e adaptar `src/agentes/harness/medicao.ts` e `chaves-byok.ts` manualmente; nenhum projeto gerado é atualizado automaticamente.
- Módulos reutilizáveis (VTX-200): consumidor sintético segundo projeto integra `auth-supabase` e `dados-com-rls` em teste; o domínio de conta passa a recusar destino pós-login externo (open redirect, inclusive `%2f`/`%5c`), URL de retorno relativa ou HTTP externa (localhost liberado), senha só de espaços ou acima de 72 bytes UTF-8, e normaliza o e-mail; adaptador sem cliente falha fechado com `indisponivel`.
- Compatibilidade: validação mais estrita pode recusar entradas antes aceitas; projetos existentes adotam copiando os módulos manualmente, nenhum projeto gerado é atualizado automaticamente.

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
