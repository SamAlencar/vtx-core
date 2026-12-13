# Pontos de aprovação e portões do GitHub

## Portões desejados (configuração-alvo)

- Branch principal protegida: sem push direto, PR obrigatório.
- CI verde obrigatório antes do merge.
- Veredito do revisor na HEAD exata, pelo formato da porta para produção.
- Etiqueta "precisa do Samuel" em mudança de regra, permissão ou ferramenta de agente.

## Estado observado em 13/12/2026

A consulta de leitura à API do GitHub retornou:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: false`, `protection.enabled: false` e `required_status_checks.enforcement_level: off`.
- `GET /repos/SamAlencar/vtx-core/rulesets`: lista vazia (`[]`).

Conclusão: a `main` não tem proteção de branch nem rulesets ativos e aceita push direto. Os itens acima são o desenho-alvo, não uma configuração já aplicada. A VTX-250 permanece em andamento; habilitar a proteção é decisão A2 do Samuel. Após a configuração, testar por API que push direto é recusado e confirmar PR, CI verde e revisão.

## Verificação

Conferir nas configurações do repositório e registrar data e evidência no diário. Divergência entre o desenho e a configuração vira tarefa, não ajuste silencioso. Mudança de proteção é A2.
