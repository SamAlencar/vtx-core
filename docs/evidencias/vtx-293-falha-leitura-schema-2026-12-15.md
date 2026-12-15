# Evidência VTX-293 — falha de leitura do JSON Schema

Data: 15/12/2026  
Base exata: `4f7d2cad3463881600cc9672e62721c1a0f13d2e` (merge do PR #434).

## Escopo

Vigésimo segundo incremento técnico da VTX-293. Teste sintético isolado para falha de I/O em `schema_path.read_text()`, durante a carga do contrato JSON Schema. Não altera o validador de produção, parser, schema ou procedimento operacional.

## Caso coberto

- Cria arquivo JSONL e schema temporários com conteúdo sintético.
- Injeta `OSError` com marcador interno fictício somente na leitura do schema.
- Confirma contagem zero e diagnóstico genérico.
- Confirma que o JSONL de entrada não chega a ser aberto após a falha na carga do schema.
- Confirma que marcador interno e caminho do schema não aparecem no diagnóstico.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_falha_leitura_schema.py`.
- Teste dedicado; CI integral e revisão independente devem ser confirmados na HEAD exata do PR.
- Sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- Sem alteração de produção, parser, JSON Schema, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
