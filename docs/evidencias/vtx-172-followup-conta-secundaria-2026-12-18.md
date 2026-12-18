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

## Correção do revisor corretor independente (PR #799, rodada das 12:05)

HEAD despachada `58f7daf69879efc9ab17821d54874ca0b0991fe2` reconfirmada pela API: CI 20 verdes e 2 vermelhos (`unittest`/`ci-required`), 0 comentários/reviews e sem etiqueta — nenhum veredito a reconciliar ou duplicar; etiqueta existente `precisa do Samuel` aplicada pelo revisor guardada pela HEAD. O CI vermelho era real e do escopo: a cláusula inglesa de conta secundária do autor escapava porque o primeiro padrão só aceitava autor/produtor em português.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes adicionais da HEAD despachada e fechou no mesmo contrato fail-closed, sem parser paralelo: identidade/conta paralela, perfil alternativo/paralelo e segundo perfil, outro usuário/login/perfil/identidade, conta fantasma/laranja, `sockpuppet`/`alt account`/`dummy account`/`throwaway account`, verbo antes da identidade paralela, conta/perfil/usuário do revisor pertencendo ou sob controle do autor/produtor, autor e revisor como a mesma pessoa, pessoa interposta aprovando a pedido do autor, revisor aprovando sob comando do autor e equivalentes em inglês. Regressões novas do revisor: 20 cláusulas contraditórias recusadas e 6 controles legítimos aceitos (negação explícita, plano futuro e identidade distinta pendente de A2 sem conta ativa), sem sobrebloquear prosa negada nem plano futuro.

Sincronização em união sem reversão sobre a main atual pós-#795: arquivos dos merges preservados, mestre só a nota da VTX-172, diário uma única entrada `aguardando`, frequência em união com ids únicos, ROADMAP fora do diff (paridade no gate de qualidade). Teste do follow-up executado localmente em árvore simulada e verde; `py_compile` ok; ruff indisponível localmente (declarado, lint no CI). Declaração de reuso do revisor: reaproveitados o mesmo contrato/teste, esta evidência, a nota única da VTX-172, a entrada única do diário e o registro canônico de frequência; nenhuma skill, template ou script novo foi necessário e nenhum foi fabricado.

Parcial nomeada preservada, status `aguardando`, etiqueta `precisa do Samuel`. Nada administrativo ativado: ruleset somente leitura conferido pela API, sem bypass e sem auto-merge. Pendência inalterada, dono Samuel: ativar a trava somente junto com a identidade distinta do revisor (A2 com VTX-250/VTX-227) e, depois, evidência de recusa/aceite. Sem A2 executada, custo, publicação, segredo, dado real ou pessoal.
