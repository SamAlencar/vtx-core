# Evidência VTX-293 — UTF-8 inválido com CRLF e registro final sem LF

Data: 15/12/2026

## Escopo

Décimo quinto incremento técnico da VTX-293. Regressão de fronteira para o parser local de eventos JSONL previamente sanitizados; não altera o comportamento de produção.

## Caso coberto

A entrada sintética contém:
- primeiro registro com byte UTF-8 inválido, terminado em CRLF;
- segundo registro JSON válido, no fim do arquivo e sem delimitador LF final.

O teste confirma que o primeiro registro produz somente `linha 1: UTF-8 inválido`, que a leitura prossegue e que o evento final é validado (quantidade 1). Nenhum byte ou conteúdo rejeitado é reproduzido.

## Arquivos

- `tests/test_validar_eventos_auditoria.py`: novo teste `test_utf8_invalido_com_crlf_preserva_registro_final_sem_lf`.
- `knowledge/seguranca/auditoria-de-acessos.md`: procedimento atualizado para indicar a cobertura combinada CRLF/EOF.

## Verificação e limites

Teste sintético adicionado; execução local não realizada nesta sessão via API. Aguardar CI integral verde e revisão independente na HEAD exata.

Ferramenta permanece somente leitura e restrita a JSONL previamente sanitizado. Sem fontes reais, contas, credenciais, segredos, dados pessoais, permissões, coleta, integração, retenção, A2 nova, custo, deploy ou publicação. VTX-293 permanece parcial. ROADMAP não editado manualmente. Produtor não mescla.
