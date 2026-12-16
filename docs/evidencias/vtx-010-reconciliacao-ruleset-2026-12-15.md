# VTX-010 — reconciliação do estado do ruleset (15/12/2026)

## Objetivo

Manter o SOP coerente com o estado administrativo atualmente observável, sem confundir a proteção parcial da branch com os gates ainda pendentes da VTX-250.

## Base e evidência consultada

- Repositório: `SamAlencar/vtx-core`.
- Main consultada: `d81a9cdfaad4cafd90a7c11a39e5365153cfe7e5`.
- `GET /repos/SamAlencar/vtx-core`: `allow_auto_merge=false`.
- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected=true`.
- `GET /repos/SamAlencar/vtx-core/rulesets/29515867`: ruleset `Proteção da main`, enforcement `active`, aplicado a `refs/heads/main`.
- Regras presentes: pull request obrigatório; bloqueio de exclusão e non-fast-forward; checks obrigatórios `unittest`, `lint-python`, `qualidade` e `ci-required`.
- Lacunas presentes: `required_approving_review_count=0`; `required_review_thread_resolution=false`.
- `GET /branches/main/protection` retornou 403 para a integração. Não foi realizado push direto de teste; não se declara essa recusa como evidência.

## Alterações desta entrega

- SOP e porta para produção atualizados para refletir o ruleset ativo e suas lacunas.
- Plano VTX-250 recebe reconciliação datada, mantendo a evidência histórica de 13/12 sem reescrevê-la.
- Teste contratual atualizado para impedir regressão documental e validar que o push direto não foi alegado como ensaiado.
- Diário de 15/12 atualizado; VTX-010 permanece `em andamento`.
- ROADMAP não editado manualmente: status efetivo permanece em andamento e a geração continua exclusiva de `scripts/gerar_roadmap.py`.

## Limites e pendências

- Nenhuma configuração administrativa, permissão, regra, branch protection ou auto-merge foi alterado.
- Nenhuma decisão A2 foi criada, presumida ou respondida.
- VTX-250 continua parcial até revisão obrigatória, resolução de conversas e evidência válida de recusa de push direto.
- VTX-227 continua como meta para a futura operação com clientes; não há operação de cliente iniciada nesta entrega.
- VTX-010 não está concluída.

## Verificação

- Teste contratual incluído em `tests/test_fluxo_entre_agentes.py`; execução será confirmada pelo CI do PR.
- Produtor não mescla; aguardar CI integral e revisão independente na HEAD exata.
