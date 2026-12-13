# Pontos de aprovação e portões do GitHub

## Portões desejados (configuração-alvo)

- Branch principal protegida: sem push direto, PR obrigatório.
- CI verde obrigatório antes do merge, usando um único check agregado estável: `ci-required`.
- O check agregado só passa quando todos os jobs da workflow `testes` concluem com sucesso: `unittest`, `lint-python`, `lint-markdown`, `ifc-web`, `web-next`, `web-gerado`, `site`, `site-gerado`, `api`, `api-gerado` e `qualidade`.
- Push da workflow de CI é limitado à `main`; branches de PR são validadas pelo evento `pull_request`, evitando duplicidade de checks com o mesmo nome no SHA do PR.
- Exigir revisão aprovada por identidade diferente do autor, descartar aprovações obsoletas após novos commits e exigir resolução das conversas.
- Bloquear force-push e exclusão da branch principal.
- Etiqueta "precisa do Samuel" em mudança de regra, permissão ou ferramenta de agente.

## Estado observado em 13/12/2026

A consulta de leitura à API do GitHub retornou:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: false`, `protection.enabled: false` e `required_status_checks.enforcement_level: off`.
- `GET /repos/SamAlencar/vtx-core/rulesets`: lista vazia (`[]`).

Conclusão: a `main` não tem proteção de branch nem rulesets ativos e aceita push direto. Os itens acima são o desenho-alvo, não uma configuração já aplicada. A VTX-250 permanece em andamento; habilitar a proteção é decisão A2 do Samuel.

## Verificação

O PR VTX-250 de CI adiciona o check agregado `ci-required`, que evita depender de uma lista mutável de onze contextos de jobs. O evento `push` fica restrito à `main`, enquanto PRs continuam executando o workflow. Após o merge, confirmar pela API que `ci-required` aparece no SHA do PR e então configurar a proteção para exigir esse check, PR e revisão.

Check `ci-required` confirmado no commit atual de `main` (`16ec75e`, run `49121572948`) com `success`; os onze jobs também passaram. A regra administrativa continua ausente: API ainda retorna `protected=false`, `protection.enabled=false`, enforcement `off` e nenhum ruleset. Após a configuração administrativa, testar por API que push direto é recusado e confirmar PR, CI verde e revisão. Registrar data e evidência no diário. Divergência entre o desenho e a configuração vira tarefa, não ajuste silencioso. Mudança de proteção é A2.
