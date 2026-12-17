# med-hub (4med.co) — ponteiro

Plataforma chat-first para médicos PJ (3 MCPs), implementada pelos agentes da VTX **em paralelo ao piloto plataforma-projetos** (decisão do Samuel, 20/10/2026).

- **Repositório do produto:** [SamAlencar/4medco-med-hub](https://github.com/SamAlencar/4medco-med-hub), gerado em 12/12/2026 por `scripts/bootstrap_projeto.sh --tipo web` com CI verde (VTX-197). É lá que vivem código, testes e, ao fim da VTX-187, a documentação de produto.
- **Migração da documentação (VTX-187, parcial nomeada):** índice e destinos em `docs/migracao-vtx-187.md` no repositório do produto; manifesto classificado por arquivo em [`docs/evidencias/vtx-187-manifesto.yaml`](../../docs/evidencias/vtx-187-manifesto.yaml) e evidência em [`docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md`](../../docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md). PRD, ADRs, plano e pesquisa ainda estão nesta pasta porque o repositório do produto está público temporariamente (para o CI rodar) e copiar documento interno para repositório público seria publicação nova. Eles migram quando o destino estiver privado, ou com autorização expressa de publicação do Samuel; aí esta pasta fica só com este ponteiro e metadados públicos, conforme a política de isolamento (VTX-175).
- Enquanto a cópia não acontece, os documentos legados seguem aqui: [PRD](docs/produto/PRD.md) · [ADRs](docs/adr/) · [Pesquisa de domínio](conhecimento/pesquisa-dominio.md) · [plano do incremento 1](docs/plano.md) (destino `docs/plano.md` no repositório do produto, substituindo o modelo atual de lá).
- Fonte única de verdade do planejamento: [SamAlencar/4medco-base-conhecimento](https://github.com/SamAlencar/4medco-base-conhecimento) (importado de `planejamento/vtx/`, commit 0da4cba, preparado pelo Bil).
- Aprovação de escopo (A2): 18/10/2026. ADR-0002 (Supabase) **aceito** em 24/10/2026, confirmado pela VTX-023 (stack de referência).
- **Piloto interno** (VTX-196): HU-01, 02 e 04, data-alvo 31/01/2027, teto de 1,5 h/semana do Samuel. **Não há pagamento:** a VTX não fatura este piloto. Estudo de caso: não publicar sem autorização por escrito.
- Tarefas do incremento 1, nesta ordem: VTX-245 (HU-01), VTX-246 (HU-04) e VTX-247 (HU-02), no [backlog](../../backlog/projeto.yaml). HU-22 fica para o incremento 3.
- **HU-01 (VTX-245):** PR [SamAlencar/4medco-med-hub#1](https://github.com/SamAlencar/4medco-med-hub/pull/1) (cadastro, login e recuperação de senha com Supabase Auth atrás de porta injetável, testes com cliente falso). Pendência do Samuel: projeto Supabase de desenvolvimento no plano Free.

## Pendências
- Concluir a VTX-187 quando o repositório do produto estiver privado (ou houver autorização de publicação): copiar os 12 documentos do manifesto conferindo `blob_sha`, apagar o legado daqui e atualizar testes/INDEX no mesmo pacote.
- Issues por história (HU-xx, épicos A–G) só depois das convenções de issues/PRs da F9.
- Incremento 5 depende da base contábil; incremento 6 depende de uma base jurídica ainda não planejada.

## Incrementos (ordem sugerida)
1. Base segura (HU-01, 02, 04) · 2. Assinatura e onboarding (HU-03, 06, 07, 08) · 3. Parceiro contábil e consultas (HU-22, 10, 14, 09, 12) · 4. Assistente e MCP da plataforma (HU-21, 15, 11, 20) · 5. MCP contábil (HU-13) · 6. Jurídico (HU-16, 17, 23) · 7. Seguros, comunicação e admin (HU-18, 19, 24, 25, 05)
