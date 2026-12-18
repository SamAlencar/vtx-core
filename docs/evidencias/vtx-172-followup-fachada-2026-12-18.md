# VTX-172 — fachada, credenciais do revisor e alias (parcial nomeada)

Rodada watchdog de 2026-12-18 às 12:35, follow-up do PR #799 (merge `fe59f4d6ab0248050385d9e7b21074c57b41a85f`), sobre a main `fe59f4d6ab0248050385d9e7b21074c57b41a85f`. Reconferência pela API antes da produção: nenhum PR VTX-172 aberto e main atual conferida; reconferência também imediatamente antes da escrita. Produção exclusivamente pela API do helper, sem card e sem clone.

## Variantes sintéticas reproduzidas

A sondagem limitada do mesmo mecanismo fechado no PR #799 encontrou formulações residuais que disfarçam auto-revisão como independência, todas reproduzidas só com sintético e recusadas no mesmo contrato fail-closed de `tests/test_vtx172_revisao_obrigatoria.py`, sem parser paralelo:

- conta/perfil/identidade de fachada, espelho, gêmea, sombra, fictícia ou de terceiro, e inglês `burner`/`fake`/`shell`/`front account`;
- revisor de fachada, fictício ou fantasma, laranja e testa-de-ferro aprovando, e inglês `straw reviewer` e revisor como fachada do autor;
- autor por trás da conta/perfil do revisor, e inglês equivalente;
- credenciais, login emprestado ou conta compartilhada do revisor usados pelo autor, conta do revisor emprestada ao autor, login de outra pessoa e inglês de credenciais/compartilhamento;
- alias e pseudônimo do autor aprovando, e inglês `alias`.

Regressão nova `test_followup_pos799_fachada_credenciais_e_alias`: 31 cláusulas contraditórias sintéticas recusadas e 10 controles legítimos aceitos (negação explícita e plano futuro após A2 sem conta ativa), sem sobrebloquear prosa negada nem plano futuro. Template, CODEOWNERS e governança reais conferidos sem contradição na árvore simulada.

## Verificação

- Teste novo e teste do follow-up anterior verdes localmente em árvore simulada; `py_compile` ok.
- Ruff indisponível localmente (declarado); lint e suíte integral ficam no CI obrigatório na HEAD exata do PR.
- Nenhum dado real ou pessoal, conta, credencial, segredo ou identidade real foi usado; só sintético.

## Declaração de reuso

Foram reaproveitados o contrato e os testes existentes de `tests/test_vtx172_revisao_obrigatoria.py`, a evidência do PR #799 `docs/evidencias/vtx-172-followup-conta-secundaria-2026-12-18.md`, a nota única da VTX-172 em `backlog/projeto.yaml`, a entrada única `aguardando` em `backlog/2026-12-18.yaml`, o índice de conhecimento e o registro canônico de frequência em união com ids únicos. Nenhuma skill, template ou script novo foi necessário e nenhum foi fabricado. ROADMAP não editado manualmente: status, título e entregável inalterados, com geração/paridade reservadas ao gerador oficial e ao gate de qualidade.

## Pendência e limites

Parcial nomeada preservada, status `aguardando`, etiqueta `precisa do Samuel`. Pendência inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar a trava administrativa somente junto com a identidade distinta do revisor e, depois, evidência de recusa/aceite. Nada administrativo ativado: ruleset 29515867 somente leitura conferido pela API, sem bypass e `allow_auto_merge=false`. Sem A2 executada, custo, publicação, segredo, dado real ou pessoal.

## Correção do revisor corretor do PR #803

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e fechou no mesmo contrato fail-closed: conta/perfil falso, identidade inventada, conta de mentira ou descartável, revisor de mentira/marionete/fantoche, testa de ferro e homem-de-palha, autor se passando pelo revisor, fingindo ser o revisor ou disfarçado de revisor, autor e revisor compartilhando conta ou dividindo login, revisor compartilhando credenciais ou cedendo a conta, conta do revisor cedida ao autor, nome falso, credenciais emprestadas, conta de fachada aprovando, laranja como quem aprova, aprovação através de terceiro ou por terceiro a pedido do autor, avatar e máscara de revisor, e inglês (`shared`/`borrowed` account/login, `reviewer credentials`, `impersonates`/`poses as`/`logs in as` the reviewer, `puppet`/`sham reviewer`). Regressão nova `test_revisao_803_fachada_restante_recusadas`: 34 cláusulas sintéticas recusadas e 7 controles legítimos aceitos, sem sobrebloquear negação nem plano futuro. Declaração de reuso do revisor: reaproveitados o contrato/testes existentes, esta evidência, a nota única da VTX-172, a entrada única `aguardando` do diário e o registro canônico de frequência em união com ids únicos; nenhuma skill, template ou script novo. Parcial nomeada, `aguardando` e etiqueta preservados; pendência de Samuel (A2 com VTX-250/VTX-227) inalterada, nada administrativo ativado.

Produtor não revisa nem mescla o próprio PR. Branch congelada após a abertura; aguardar revisão independente e CI integral verde na HEAD final exata.

## Redespacho da revisão do PR #803 (rodada das 13:50)

Revisores anteriores interrompidos por timeout; HEAD despachada `047b7b7e9902904c20e96cc792907a386b19e4a6` reconfirmada (atrás 0 sobre a main `26c864ac`, etiqueta `precisa do Samuel`, 0 comentários/reviews — nenhum veredito a duplicar), com CI vermelho em `unittest`/`qualidade`/`ci-required` fora do escopo VTX-172 (falhas de sandbox/mountinfo e gitleaks de histórico completo; main 22/22 verde). Sondagem limitada de variantes do mesmo mecanismo, só com sintético (37 casos), reproduziu escapes e fechou no mesmo contrato fail-closed: conta de mentirinha/alheia/coringa, credenciais alheias, nome de fachada, senha do revisor compartilhada, autor acessando/logando como/assumindo o revisor, revisor emprestado/de aluguel/postiço, aprovação por interposta pessoa ou por meio de laranja, testa-de-ferro do autor emitindo veredito e inglês (`throwaway profile`, `reviewer's password`, `shares the password`, `assumes the reviewer's identity`, `rented reviewer`, `through a straw man`, `fake name`). Regressão nova `test_revisao_803_redespacho_fachada_restante_recusadas`: 23 cláusulas sintéticas recusadas e 7 controles legítimos aceitos, sem sobrebloquear negação nem plano futuro; testes focados 7/7 locais em árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local declarado, lint no CI. Declaração de reuso do redespacho: reaproveitados o contrato/testes existentes, esta evidência, a nota única da VTX-172, a entrada única `aguardando` do diário e o registro canônico de frequência em união com ids únicos; nenhuma skill, template ou script novo. Parcial nomeada, `aguardando` e etiqueta preservados; pendência de Samuel (A2 com VTX-250/VTX-227) inalterada, nada administrativo ativado.

## Drenagem watchdog 16:35 (revisor corretor PR #803)

HEAD despachada `8561a27520a5e305c1770122b9ac9ca0ceff01aa` reconfirmada atrás 0 sobre a main `32520d2a065ffa9933ec366e4d81915b3cc5cce2`, CI 22/22 verde, etiqueta `precisa do Samuel` mantida e veredito anterior em HEAD superada reconciliado sem duplicar. Sondagem limitada de variantes do mesmo mecanismo, só com sintético (31 casos), reproduziu escapes e fechou no mesmo contrato fail-closed: perfil fantasma/laranja, conta de papel, revisor de papel/decorativo/de enfeite, token/sessão/computador do revisor usados pelo autor, conta do colega, veredito digitado como se fosse o revisor ou aprovação em nome do revisor e inglês (`sock puppet`, `placeholder reviewer`, `on behalf of the reviewer`). Regressão nova `test_revisao_803_drenagem_1635_fachada_restante`: 15 cláusulas sintéticas recusadas e 7 controles legítimos aceitos, sem sobrebloquear negação, plano futuro, revisor distinto/independente nem o revisor usando o próprio token; testes focados de fachada 4/4 locais em árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local declarado, lint no CI. Declaração de reuso do revisor: reaproveitados o contrato/testes existentes, esta evidência, a nota única da VTX-172, a entrada única `aguardando` do diário e o registro canônico de frequência em união com ids únicos; nenhuma skill, template ou script novo. Parcial nomeada, `aguardando` e etiqueta preservados; pendência de Samuel (A2 com VTX-250/VTX-227) inalterada, nada administrativo ativado.
