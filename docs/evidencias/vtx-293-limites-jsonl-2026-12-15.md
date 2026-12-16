# Evidência VTX-293 — cobertura dos separadores Unicode em JSONL

Data: 15/12/2026

## Escopo

Oitavo incremento técnico da VTX-293, baseado na main `14db5744980e6318099f563ab26791a4a7c48d36` (merge do PR #396). Trata somente da cobertura de regressão do parser local de eventos JSONL previamente sanitizados; não altera o contrato do evento nem habilita coleta.

## Entregas

- `tests/test_validar_eventos_auditoria.py`: amplia a regressão para testar individualmente U+0085 (NEXT LINE), U+2028 (LINE SEPARATOR) e U+2029 (PARAGRAPH SEPARATOR) dentro de uma string JSON.
- Cada caso valida dois eventos: o primeiro contém o separador Unicode literal e o segundo é delimitado por CRLF. O teste verifica dois eventos aceitos e ausência de diagnósticos.
- `knowledge/seguranca/auditoria-de-acessos.md`: explicita os três caracteres preservados, sem tratá-los como delimitadores JSONL.
- O código de produção permanece inalterado: a separação por LF, com remoção opcional do CR imediatamente anterior, já foi introduzida e revisada no incremento anterior.

## Verificação

- A regressão cobre explicitamente os três separadores Unicode especiais que não fazem parte dos delimitadores de registro JSONL.
- Os testes são sintéticos e não usam logs, contas ou fontes reais.
- Execução local não realizada nesta sessão de edição via API; exigir CI integral verde e revisão independente na HEAD exata antes de integração.

## Limites e governança

O validador continua somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial. Produtor não mescla.
