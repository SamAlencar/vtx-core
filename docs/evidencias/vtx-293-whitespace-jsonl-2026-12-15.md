# Evidência VTX-293 — whitespace JSONL estrito

Data: 15/12/2026  
Base sincronizada: `24c6bfa156317886550aca364019c7834374db54`.

## Escopo

Incremento isolado do parser JSONL para não classificar caracteres Unicode de espaço que não pertencem à gramática JSON como linhas vazias. A verificação de linha vazia passa a reconhecer somente espaço, tabulação e retorno de carro ASCII, preservando o tratamento de LF/CRLF já existente.

## Cobertura

- Casos sintéticos com U+00A0 (NO-BREAK SPACE) e U+2003 (EM SPACE) em linha própria.
- Cada linha fora do conjunto de whitespace JSON deve gerar `JSON malformado`, sem ser silenciosamente descartada.
- Um evento JSON válido subsequente continua sendo processado.
- Linha composta apenas por espaço, tabulação e CR continua sendo ignorada como vazia.
- Sem dados reais ou fontes externas.

## Verificação

- Teste dedicado: `tests/test_validar_eventos_auditoria_whitespace_jsonl.py`.
- Comando direcionado: `uv run --locked python -m unittest tests.test_validar_eventos_auditoria_whitespace_jsonl -v`.
- Teste local não executado nesta sessão via API; exigir CI integral verde na HEAD exata após sincronização.
- Alterações limitadas ao validador, teste dedicado e esta evidência; schema, procedimento, backlog e ROADMAP não alterados.

## Limites

Sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais. Sem coleta, integração, retenção, permissões, A2, custo, deploy ou publicação. VTX-293 permanece parcial.

**Produtor não mescla.**
