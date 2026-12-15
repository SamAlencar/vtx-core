# Evidência VTX-293 — falha de I/O durante descarte de linha excessiva

Data: 15/12/2026  
Base exata: `4bf8dc334806af0bf2a77329135057c1c12d0763`.

## Escopo

Regressão sintética isolada para falha de leitura depois que o validador identifica uma linha maior que `MAX_LINHA_BYTES` e inicia o descarte incremental até LF. Não altera o validador de produção, o parser, o JSON Schema ou o procedimento operacional.

## Caso coberto

- Simula arquivo temporário cujo `stat` inicial informa zero bytes.
- A primeira leitura entrega um fragmento sem LF com tamanho suficiente para iniciar o descarte da linha excessiva.
- A leitura seguinte lança `OSError` durante o descarte, com marcador interno fictício.
- Exige contagem zero e diagnóstico genérico de falha de leitura.
- Verifica o mesmo comportamento pela função `validar_arquivo` e pelo CLI, sem expor marcador interno ou caminho local.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_io_durante_descarte.py`.
- Teste sintético adicionado; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata.
- Nenhum log real, fonte externa, conta, credencial, segredo ou dado pessoal.
- Sem alteração de produção, schema, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
