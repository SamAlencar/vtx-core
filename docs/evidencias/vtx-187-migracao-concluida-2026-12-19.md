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

## Revisão independente (PR #832, watchdog 06:35)

Revisor corretor independente reconferiu pela API, sem ler conteúdo de
documento migrado: `SamAlencar/4medco-med-hub` e
`SamAlencar/plataforma-projetos` estão `private: true`; os PRs de destino
os PRs nº 8 e nº 12 estão mesclados nos merges citados acima; e as árvores dos
destinos contêm os 23 documentos internos com `blob_sha` e bytes
idênticos ao manifesto (mais `conexoes.yaml` publicável já migrado).
Sincronização em união sem reversão com a main pós-#828 (diário,
mestre, INDEX e frequência em união de ids), notas das entradas da
plataforma-projetos no manifesto espelhadas para o estado migrado e
frequência do revisor registrada. Reuso do revisor: manifesto VTX-187,
evidência do produtor, teste contratual `tests/test_vtx187_migracao.py`
e registro de frequência; nenhuma lacuna nova encontrada.

Correção do redespacho da revisão (watchdog 07:05): CI vermelho na HEAD
anterior corrigido sem ampliar escopo — MD018 nesta evidência e quatro
links restantes para documentos migrados (supabase, versionamento-ifc e
decisões de 2026-12-11) apontando para os README-ponteiro e testes
restantes de conteúdo migrado (`test_historia_de_usuario`,
`test_tekto_ferramentas`, `test_vtx050_plataforma_projetos`) no mesmo
contrato `skipUnless` dos já adaptados. Destinos
`private: true`, PRs de destino mesclados e 23/23 `blob_sha`/bytes
idênticos ao manifesto reconferidos por metadados sanitizados, sem ler
conteúdo migrado. Reuso: manifesto, evidência e registro de frequência;
nenhuma lacuna nova.

Continuação da revisão (watchdog 07:50): revisor corretor independente
reconferiu pela API, sem ler conteúdo migrado, destinos
`private: true`, PRs de destino nº 8 e nº 12 mesclados nos merges
citados e 23/23 `blob_sha`/bytes idênticos ao manifesto nas árvores
dos destinos; sincronização em união sem reversão com a main
pós-#829 (diário, mestre, INDEX e frequência em união de ids),
ROADMAP pelo gerador e frequência do revisor registrada. Reuso do
revisor: manifesto VTX-187, evidência do produtor, teste contratual
`tests/test_vtx187_migracao.py` e registro de frequência; nenhuma
lacuna nova encontrada. Ressincronização em união
com a main pós-#819 (teste VTX-160 unindo os helpers do PR #819 ao
`skipUnless` do conteúdo migrado) e fonte dos dois registros
retrospectivos VTX-052 apontando para o README-ponteiro, pois a
retrospectiva migrou para o destino privado (CI vermelho de
frequência corrigido).

Continuação da revisão (watchdog 08:20): revisor corretor independente
reconferiu pela API, sem ler conteúdo migrado, destinos
`private: true`, PRs de destino nº 8 e nº 12 mesclados nos merges
citados, 23/23 `blob_sha`/bytes idênticos ao manifesto nas árvores
dos destinos e legado ausente da árvore do core (só README-ponteiro
e `conexoes.yaml`); ressincronização em união sem reversão com a
main pós-#831, ROADMAP pelo gerador e frequência do revisor em
união. Reuso do revisor: manifesto VTX-187, evidência do produtor,
teste contratual `tests/test_vtx187_migracao.py` e registro de
frequência; nenhuma lacuna nova encontrada.
