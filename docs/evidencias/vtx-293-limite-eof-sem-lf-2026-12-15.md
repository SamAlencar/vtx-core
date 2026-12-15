# Evidência VTX-293 — linha no limite exato no EOF sem LF final

Data: 15/12/2026  
Base: `ddff050954fe3bd9446893fdc40582b246895a21`.

## Incremento parcial

Adiciona uma regressão sintética isolada para a fronteira inclusiva de `MAX_LINHA_BYTES` quando a última linha do JSONL termina exatamente no EOF, sem LF ou CRLF.

## Cobertura

- Constrói evento JSON válido inteiramente fictício.
- Completa a linha com espaços até exatamente `MAX_LINHA_BYTES`.
- Confere o tamanho físico do arquivo e a ausência de LF final.
- Exige um evento validado e nenhum diagnóstico.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_limite_eof_sem_lf.py`.
- Teste adicionado; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata.
- Somente arquivo temporário e conteúdo sintético; nenhum log real, fonte externa, conta, credencial, segredo ou dado pessoal.
- Sem alteração do validador de produção, JSON Schema, coleta, integração, retenção, permissões ou procedimento operacional.
- Sem A2, custo, deploy ou publicação; ROADMAP não editado manualmente.
- VTX-293 permanece parcial.

**Produtor não mescla.**
