# VTX-300 — lote 66: endurecimento fail-closed do validador (2026-12-17)

Base: `f482dd2c3860fd2562f3da760c6ca9c45f5f2f19` (main após o merge do
PR #671; único PR aberto ao produzir: #668 VTX-305, área disjunta não
tocada). Produtor não mescla nem revisa o próprio PR.

## Reverificação dos bloqueados (contagem na main atual)

O lote 65 deixou 10 registros bloqueados e nenhum executável. Conferido
nesta base, sem mudança: **144 registros, 134 completos, 10 pendentes,
0 sem registro** (o registro completo a mais desde o lote 65 veio de
outra tarefa; os pendentes são exatamente os mesmos 10).

- As seis exclusões de escopo da matriz do lote 36 seguem fora, intactas:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md`. A decisão A2-2026-003 mantém as
  exclusões fora; dono do desbloqueio: Samuel (revogar a exclusão).
- Registros de tarefas não concluídas seguem pendentes, intactos: backup
  e restauração (VTX-251, `em andamento`), sandbox de código (VTX-147,
  `em andamento`), contas de serviço (VTX-292, `em andamento`) e golden
  paths (VTX-285, `em andamento`). Dono do desbloqueio: cada tarefa
  fechar com evidência verificável.

Promover qualquer um dos 10 sem isso inventaria metadado ou executaria
decisão que não é do produtor. O restante executável real estava no
instrumento do aceite.

## Lacunas reproduzidas (só sintético)

Sondagem adversarial sobre `scripts/validar_catalogo.py` da base, com
raiz e registros sintéticos e `hoje=2026-12-17`. Passavam sem achado,
contra o aceite "índice e catálogo identificam documentos sem
metadados, links/referências quebrados e revisão vencida; mudanças de
maturidade têm evidência":

1. `revisado_em` no futuro (`2026-12-18`, `2999-01-01`): revisão que
   nunca vence.
2. `revisado_em` em formato não canônico (`20261216`, semana ISO
   `2026-W51-3`), aceito pelo `date.fromisoformat`.
3. `revisar_em_dias` absurdo (`366`, `36500`): revisão vencida escondida
   por décadas; `10**9` derrubava o validador com `OverflowError` em vez
   de achado nomeado.
4. Registro completo sem `referencias` (lista vazia ou campo ausente):
   maturidade declarada sem nenhuma referência verificável, contra o
   critério da A2-2026-003 (teste existente referenciado). Todos os 134
   registros completos vigentes têm referências.
5. Documento fora da descoberta: `INDEX.md`/`ROADMAP.md` em
   subdiretório eram tratados como estruturais e escapavam do "sem
   registro"; arquivos `.MD`/`.markdown` também não eram descobertos.

## Correção (fail-closed, mesmo validador)

- `revisado_em` só no formato canônico `AAAA-MM-DD` de calendário e
  nunca no futuro em relação a `hoje`.
- `revisar_em_dias` entre 1 e 365 (revisão pelo menos anual; o maior
  intervalo vigente é 365), sem estourar no cálculo de vencimento.
- Registro completo ou pendente sem referências vira achado nomeado.
- Descoberta cobre `.md`/`.markdown` em qualquer caixa; só
  `knowledge/INDEX.md` e `knowledge/ROADMAP.md` da raiz são
  estruturais.
- A fixture sintética de `tests/test_catalogo_coringa.py` passou a
  declarar referência verificável, como o contrato endurecido exige.
- Nenhum registro do catálogo foi alterado: o validador endurecido
  aprova o catálogo vigente (144/134/10/0) e
  `knowledge/ferramentas/recursos.yaml` não foi tocado; templates
  também não.

## Evidência e testes

- `tests/test_vtx300_lote66.py`: registro válido e limites aceitos
  (revisado hoje, intervalo 365, estruturais da raiz), futuro e
  formatos não canônicos recusados, intervalo absurdo recusado sem
  exceção, completo sem referências recusado, documento fora da
  descoberta identificado e catálogo vigente/bloqueados intactos.
- Contagens antes e depois idênticas:
  144 registros, 134 completos, 10 pendentes, 0 sem registro. Matriz histórica do lote 36 preservada
  sem edição (104 = 10 pendentes + promovidos dos lotes 53 a 65).

## Correção do revisor independente

Sondagem do revisor sobre a HEAD despachada reproduziu, só com
sintético: documento registrado como link simbólico quebrado, para
diretório ou para fora do repositório passava sem achado, subdiretório
link simbólico escondia documentos da descoberta, `.mdx`/`.mdown`
escapavam da descoberta e referência só ao próprio documento passava
como evidência verificável (a fixture do produtor fazia isso). O CI
também estava vermelho no `lint-python` (RUF100, `noqa` não usado no
teste novo). Correção no mesmo validador/testes: link simbólico na
`knowledge/` vira achado nomeado, descoberta cobre `.mdx`/`.mdown`,
referência ao próprio documento é recusada (nenhum registro vigente
se autorreferencia) e o `noqa` saiu. A main avançou durante a revisão
(PR #668/VTX-305 mesclado); sincronização em união sem reversão de
diário, mestre e frequência, preservando VTX-300 e VTX-305.

## Declaração de reuso

Reaproveitados sem duplicar: o validador `scripts/validar_catalogo.py`
e seu contrato de achados, o padrão de endurecimento fail-closed dos
lotes 39–52 da VTX-300 e das VTX-076/VTX-162 (data canônica, futuro
recusado), a evidência do lote 65 como fonte da lista de bloqueados e
o registro de frequência da VTX-076. Nenhum documento, script ou
template novo além deste arquivo de evidência e do teste dedicado.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 10 bloqueados acima,
  e a VTX-300 segue parcial até as exclusões serem revogadas por Samuel
  ou as tarefas donas (VTX-251, VTX-147, VTX-292, VTX-285) fecharem com
  evidência.
- O endurecimento não promove registro, não infere metadado e não
  declara maturidade de documento algum.
- Sem A2 executada, custo, publicação, segredo, dado real/pessoal ou
  mudança administrativa. ROADMAP somente pelo gerador oficial
  `scripts/gerar_roadmap.py`; neste lote status, título e entregável da
  VTX-300 não mudam, sem diff esperado.
