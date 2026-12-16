# VTX-301 — regressão dos contratos condicionais nos quatro esqueletos

Data: 15/12/2026

## Incremento nomeado

A suíte `tests/test_validar_templates.py` passa a verificar, em projetos gerados pelos quatro caminhos do bootstrap (`python`, `api`, `site` e `web`/web-next), as omissões condicionais que precisam bloquear a validação:

- runbook ausente quando o risco é alto;
- runbook ausente quando a etapa é operação;
- suporte ausente quando o tipo de projeto é cliente;
- bloco `vtx-contract` ausente de um runbook que continua presente.

Os cenários preservam os arquivos originais entre as variações e confirmam a mensagem de erro específica do validador.

## Resultado da inspeção

`scripts/validar_templates.py` já contém as verificações correspondentes: obrigatoriedade do runbook por risco/etapa, obrigatoriedade de suporte para cliente e exigência de exatamente um bloco de contrato em todo documento condicional presente. A lacuna identificada era a cobertura de regressão nos quatro esqueletos, não uma regra ausente; por isso, este incremento não altera a implementação do validador.

## Evidência e verificação

- `test_documentos_condicionais_ausentes_sao_rejeitados_nos_quatro_esqueletos`: matriz de três omissões em Python, API, site e web-next.
- `test_bloco_condicional_ausente_e_rejeitado_nos_quatro_esqueletos`: ausência do bloco no runbook presente em cada esqueleto.
- Execução integral da suíte e CI na HEAD exata ainda aguardados; não declarar os testes aprovados antes dos resultados.
- ROADMAP não editado manualmente; o status da VTX-301 permanece em andamento/parcial.

Sem A2, VTX-302, custos, deploy, publicação, segredos, dados pessoais ou mudanças administrativas. O produtor não mescla.
