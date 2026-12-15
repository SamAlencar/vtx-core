# Evidência VTX-293 — endurecimento do validador JSONL

Data: 15/12/2026

## Escopo

Sétimo incremento técnico da VTX-293, baseado na main `1bed3e9c458c1054237b808391cb8e27ad92786e`. Trata somente o processamento local de eventos JSONL previamente sanitizados, sem alterar o contrato do evento ou habilitar coleta.

## Entregas

- `scripts/validar_eventos_auditoria.py`: separa registros somente pelo delimitador LF, aceitando CRLF ao remover o CR imediatamente anterior ao LF. Não usa `str.splitlines()`, que também divide em separadores Unicode válidos dentro de strings JSON.
- `tests/test_validar_eventos_auditoria.py`: adiciona regressão sintética com U+2028 literal no campo `purpose`, seguido de segundo evento separado por CRLF; ambos devem validar.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta os delimitadores aceitos e a preservação de caracteres Unicode.

## Verificação

- Teste novo reproduz o comportamento anterior: `splitlines()` dividiria o evento no U+2028 e o reportaria como JSON inválido.
- O teste verifica simultaneamente preservação de U+2028, separação CRLF, contagem de dois eventos e ausência de diagnósticos.
- Execução local não realizada nesta sessão de edição via API; exigir CI integral verde e revisão independente na HEAD exata antes de integração.

## Limites e governança

O validador continua sendo somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial.
