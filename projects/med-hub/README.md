# med-hub (4med.co) — ponteiro

Plataforma chat-first para médicos PJ (3 MCPs), implementada pelos agentes da VTX **em paralelo ao piloto plataforma-projetos** (decisão do Samuel, 20/10/2026).

- **Repositório do produto:** [SamAlencar/4medco-med-hub](https://github.com/SamAlencar/4medco-med-hub), gerado em 12/12/2026 por `scripts/bootstrap_projeto.sh --tipo web` com CI verde (VTX-197). É lá que vivem código, testes e a documentação de produto (repositório privado desde 2026-12-19).
- **Migração da documentação (VTX-187, concluída em 2026-12-19):** os 12 documentos migraram no PR #8 do produto com `blob_sha` idênticos, o repositório foi tornado privado e esta pasta fica só com este ponteiro e metadados públicos. Manifesto em [`docs/evidencias/vtx-187-manifesto.yaml`](../../docs/evidencias/vtx-187-manifesto.yaml); evidência em [`docs/evidencias/vtx-187-migracao-concluida-2026-12-19.md`](../../docs/evidencias/vtx-187-migracao-concluida-2026-12-19.md). PRD, ADRs, plano e pesquisa vivem no repositório privado do produto.
- Fonte única de verdade do planejamento: [SamAlencar/4medco-base-conhecimento](https://github.com/SamAlencar/4medco-base-conhecimento) (importado de `planejamento/vtx/`, commit 0da4cba, preparado pelo Bil).
- Aprovação de escopo (A2): 18/10/2026. ADR-0002 (Supabase) **aceito** em 24/10/2026, confirmado pela VTX-023 (stack de referência).
- **Piloto interno** (VTX-196): HU-01, 02 e 04, data-alvo 31/01/2027, teto de 1,5 h/semana do Samuel. **Não há pagamento:** a VTX não fatura este piloto. Estudo de caso: não publicar sem autorização por escrito.
- Tarefas do incremento 1, nesta ordem: VTX-245 (HU-01), VTX-246 (HU-04) e VTX-247 (HU-02), no [backlog](../../backlog/projeto.yaml). HU-22 fica para o incremento 3.
- **HU-01 (VTX-245):** PR [SamAlencar/4medco-med-hub#1](https://github.com/SamAlencar/4medco-med-hub/pull/1) (cadastro, login e recuperação de senha com Supabase Auth atrás de porta injetável, testes com cliente falso). Pendência do Samuel: projeto Supabase de desenvolvimento no plano Free.

## Pendências
- Issues por história (HU-xx, épicos A–G) só depois das convenções de issues/PRs da F9.
- Incremento 5 depende da base contábil; incremento 6 depende de uma base jurídica ainda não planejada.

## Incrementos (ordem sugerida)
1. Base segura (HU-01, 02, 04) · 2. Assinatura e onboarding (HU-03, 06, 07, 08) · 3. Parceiro contábil e consultas (HU-22, 10, 14, 09, 12) · 4. Assistente e MCP da plataforma (HU-21, 15, 11, 20) · 5. MCP contábil (HU-13) · 6. Jurídico (HU-16, 17, 23) · 7. Seguros, comunicação e admin (HU-18, 19, 24, 25, 05)
