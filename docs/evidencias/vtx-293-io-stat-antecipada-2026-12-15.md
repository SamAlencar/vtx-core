# Evidência VTX-293 — interrupção antecipada após falha em stat

Data: 15/12/2026
Base exata: `9de1883487fe8d0b431a9680e6c38b8d96b64c8a`.

## Escopo

Vigésimo segundo incremento técnico da VTX-293. Complementa a regressão sintética de falha de `Path.stat()`: confirma que a falha de metadados encerra a validação antes de abrir o JSONL ou carregar o schema. Não altera o validador de produção, o parser, o JSON Schema ou o procedimento operacional.

## Caso coberto

- Cria arquivo JSONL temporário com conteúdo sintético.
- Injeta uma falha `OSError` somente na consulta de metadados desse arquivo.
- Confirma contagem zero e diagnóstico genérico.
- Confirma que `Path.open()` e `Path.read_text()` não são chamados após a falha.
- Não expõe o marcador interno da exceção.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_io_stat_antecipada.py`.
- Teste sintético dedicado; exigir CI integral verde e revisão independente na HEAD exata.
- Sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- Sem alteração de produção, schema, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
