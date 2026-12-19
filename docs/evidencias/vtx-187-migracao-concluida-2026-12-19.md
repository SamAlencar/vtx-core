# VTX-187 — migração concluída em 2026-12-19

Decisão de Samuel em 2026-12-19 às 06:37 America/Sao_Paulo: migrar os 23
documentos e tornar os destinos privados.

- `SamAlencar/4medco-med-hub`: 12 documentos no PR #8, HEAD
  `98325ced73ab7547759bc8c0236d65592f7db506`, CI verde (`qualidade`, `web`),
  revisão independente aprovada, merge
  `7a86dbae1fc11404d394aeff1872940781f92287` em 2026-12-19T09:41:25Z.
- `SamAlencar/plataforma-projetos`: 11 documentos no PR #12, HEAD
  `16ef0e5ae6331f7fb7d0c9bc21fc311795e9eca0`, CI 3/3 verde, revisão
  independente aprovada, merge `45e4a1980225f18f600affa5dac159cbd5810422`
  em 2026-12-19T09:40:36Z. As minutas jurídicas mantêm avisos de
  rascunho não aprovado, não vigente e não publicar.
- Blob SHA e bytes idênticos ao manifesto em 23/23.
- Os dois repositórios foram tornados privados pela API após os merges e
  reconferidos `private: true`. Cópias/forks do período público, se
  existirem, não são recolhidos pela mudança de visibilidade.
- Neste pacote do core o legado é removido; cada pasta fica só com
  README-ponteiro e metadados públicos (`conexoes.yaml` na
  plataforma-projetos). Links e testes de conteúdo passam a apontar para
  o ponteiro/manifesto.
- Sem segredo lido ou movido.

## Declaração de reuso

Reaproveitados: `docs/evidencias/vtx-187-manifesto.yaml` (allowlist de
identidade), `tests/test_vtx187_migracao.py` (contrato, estendido),
`scripts/gerar_roadmap.py` e o registro de frequência de acesso. Nada de
conteúdo de produto foi copiado para o core.
