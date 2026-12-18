# VTX-172 — identidade paralela do autor e conta revisora controlada (parcial nomeada)

Rodada watchdog de 2026-12-18, follow-up do PR #790, sobre a main `52143742a758e62215da86b4c5b40d55e3471b6c`. Reconferência pela API antes da produção e antes da escrita: PR #790 mesclado e nenhum PR VTX-172 aberto. Produção exclusivamente pelo conector GitHub; nenhum clone utilizado.

## Variantes sintéticas reproduzidas

A sondagem do mesmo mecanismo fechado no PR #790 encontrou formulações residuais que disfarçam auto-revisão como independência de identidade:

- autor/produtor aprova usando segunda conta, conta alternativa, login alternativo, conta reserva ou identidade paralela;
- conta de revisão/login do revisor controlado, operado ou administrado pelo autor/produtor;
- mesma pessoa usando dois logins para produzir e aprovar;
- equivalentes em inglês de secondary account e reviewer account.

O contrato foi ampliado no mesmo `tests/test_vtx172_revisao_obrigatoria.py`, sem parser paralelo, mudança de template/CODEOWNERS/governança ou alteração administrativa. Sete cláusulas contraditórias sintéticas foram adicionadas como recusadas; sete controles preservam negação explícita e plano futuro após A2.

## Verificação

- Testes locais, suíte completa, lint e ruff não executados: rota exclusivamente GitHub API, sem clone. Não se afirma resultado local.
- CI obrigatório deve executar `unittest`, `lint-python`, `lint-markdown`, `qualidade` e `ci-required` na HEAD exata do PR.
- Nenhum dado real ou pessoal, conta, credencial, segredo ou identidade real foi usado.

## Declaração de reuso

Foram reaproveitados o contrato e os testes existentes de `tests/test_vtx172_revisao_obrigatoria.py`, a evidência acumulada `docs/evidencias/vtx-172-variantes-contrato-2026-12-17.md`, a nota única da VTX-172 em `backlog/projeto.yaml`, a entrada única aguardando em `backlog/2026-12-18.yaml`, o índice de conhecimento e o registro canônico de frequência. Nenhum ROADMAP foi editado manualmente; status, título e entregável permanecem inalterados, com geração/paridade reservadas ao gerador oficial e ao gate de qualidade.

## Pendência e limites

Parcial nomeada preservada, status `aguardando`, etiqueta `precisa do Samuel`. Pendência inalterada, dono Samuel: ativar a trava administrativa somente junto com a identidade distinta do revisor (A2 com VTX-250/VTX-227) e, depois, evidência de recusa/aceite. Nada administrativo ativado. Sem A2 executada, custo, publicação, segredo, dado real ou pessoal.

Produtor não revisa nem mescla o próprio PR. Branch congelada após a abertura; aguardar revisão independente e CI integral verde na HEAD final exata.
