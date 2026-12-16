# Evidência VTX-293 — falha de I/O no fechamento do fluxo

Data: 15/12/2026  
Base exata: `bb68e06c5ca21824c61e4f051e3790009ad964ec`.

## Escopo

Vigésimo incremento técnico da VTX-293. Regressão sintética isolada para falha de I/O levantada ao fechar o fluxo após a leitura de registros. Não altera o validador de produção, o parser, o JSON Schema ou o procedimento operacional.

## Caso coberto

- Substitui somente o fluxo do arquivo por um fluxo em memória determinístico.
- O fluxo entrega um registro JSON e chega ao EOF normalmente.
- O fechamento do fluxo lança `OSError` com marcador interno fictício.
- Exige contagem zero, descartando qualquer resultado parcial, e diagnóstico genérico.
- Verifica a função `validar_arquivo` e a interface CLI, sem expor marcador interno ou caminho local.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_io_fechamento.py`.
- Teste sintético adicionado; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata.
- Sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- Sem alteração de produção, schema, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
