# Evidência VTX-293 — rejeição de surrogates Unicode isolados

Data: 15/12/2026

## Escopo

Décimo primeiro incremento técnico da VTX-293, baseado na main cac114b0960513771a14e94bf5a166a057be29e6 (após o merge do PR #402). Trata somente do parser local de eventos JSONL previamente sanitizados.

## Achado tratado

O parser padrão do Python aceita escapes JSON que representam surrogates UTF-16 isolados, como \\ud800, dentro de strings. Esses valores não representam pontos de código Unicode escalares válidos e podem ser aceitos pelo contrato como texto comum, embora a interoperabilidade posterior dependa de tratamento especial.

## Entregas

- scripts/validar_eventos_auditoria.py: percorre iterativamente a estrutura JSON decodificada e rejeita qualquer surrogate isolado encontrado em strings ou nomes de propriedades.
- tests/test_validar_eventos_auditoria.py: regressões sintéticas para surrogate em valor e em chave JSON; ambas verificam rejeição e diagnóstico genérico.
- knowledge/seguranca/auditoria-de-acessos.md: documenta a rejeição operacional.
- JSON Schema permanece inalterado.

## Verificação

- Testes de regressão adicionados; execução local não realizada nesta sessão via API.
- Exigir CI integral verde e revisão independente na HEAD exata antes da integração.

## Limites e governança

O validador continua somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial. Produtor não mescla.
