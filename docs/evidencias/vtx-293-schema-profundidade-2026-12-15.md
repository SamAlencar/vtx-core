# Evidência VTX-293 — profundidade excessiva no JSON Schema

Data: 15/12/2026  
Base exata: `334622539216776203c0a68d6f89d2d53b38dca0`.

## Escopo

Incremento técnico dedicado ao tratamento de recursão excessiva durante a carga e validação inicial do JSON Schema. A exceção de profundidade passa a resultar no diagnóstico genérico já adotado pelo validador, sem traceback ou exposição de caminho.

## Caso coberto

- Schema temporário sintético com aninhamento acima da profundidade suportada pelo parser JSON.
- Verifica contagem zero e diagnóstico genérico.
- Verifica que o JSONL de entrada não é aberto depois da falha na carga do schema.
- Verifica ausência de caminho interno no diagnóstico.
- Altera somente o tratamento de exceção na fase inicial; não altera o contrato JSON Schema nem o fluxo de eventos válidos.

## Verificação e limites

- Teste dedicado: `tests/test_validar_eventos_auditoria_schema_profundidade.py`.
- Teste local e CI integral devem ser confirmados na HEAD exata do PR.
- Apenas arquivos e conteúdo sintéticos; sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- Sem coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
