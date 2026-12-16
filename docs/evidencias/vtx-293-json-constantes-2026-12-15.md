# Evidência VTX-293 — rejeição de constantes fora do JSON

Data: 15/12/2026

## Escopo

Nono incremento técnico da VTX-293, baseado na main `4aef791afdcf958b61e2dcf2484de557da0006e9` (após o merge do PR #400). Trata somente do parser local de eventos JSONL previamente sanitizados; não altera o contrato JSON Schema nem habilita coleta.

## Achado tratado

O módulo `json` do Python aceita, por padrão, os tokens `NaN`, `Infinity` e `-Infinity`, embora eles não pertençam à sintaxe JSON padronizada. Sem rejeição explícita, esses valores poderiam ultrapassar a etapa de parsing e ser tratados como dados JSON.

## Entregas

- `scripts/validar_eventos_auditoria.py`: configura `parse_constant` para rejeitar as três constantes não padronizadas por meio de exceção controlada.
- O diagnóstico permanece genérico e não reproduz o token recebido.
- `tests/test_validar_eventos_auditoria.py`: acrescenta casos sintéticos individuais para `NaN`, `Infinity` e `-Infinity`, verificando rejeição e ausência de eco do valor.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta a rejeição.

## Verificação

- Testes sintéticos adicionados; execução local não realizada nesta sessão via API.
- Exigir CI integral verde e revisão independente na HEAD exata antes de integração.
- O JSON Schema Draft 2020-12 permanece inalterado.

## Limites e governança

O validador continua somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial. Produtor não mescla.
