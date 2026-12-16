# Evidência VTX-293 — limite para literais inteiros JSON

Data: 15/12/2026

## Escopo

Décimo incremento técnico da VTX-293, baseado na `main` `f7ab8cff4e0363b32054364997c9e467b5c1f57b` (após o merge do PR #401). Trata somente do parser local de eventos JSONL previamente sanitizados.

## Achado tratado

O parser JSON converte literais inteiros antes da validação pelo JSON Schema. Um inteiro com milhares de dígitos pode exceder o limite de conversão decimal do Python e provocar `ValueError` não tratado, interrompendo o CLI com traceback. Como o schema do evento não admite campos numéricos, aceitar essa conversão não agrega capacidade válida ao contrato.

## Entregas

- `scripts/validar_eventos_auditoria.py`: adiciona limite explícito de 128 dígitos para literais inteiros JSON, antes da conversão; excesso gera exceção controlada e diagnóstico genérico.
- `tests/test_validar_eventos_auditoria.py`: acrescenta caso sintético com inteiro acima do limite, verificando rejeição, ausência de traceback na API de validação e ausência de eco do literal.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta o limite operacional.
- JSON Schema permanece inalterado.

## Verificação

- Teste de regressão adicionado para 129 dígitos.
- Execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata antes da integração.

## Limites e governança

O validador continua somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial. Produtor não mescla.
