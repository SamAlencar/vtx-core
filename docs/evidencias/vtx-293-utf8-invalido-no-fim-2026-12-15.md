# Evidência VTX-293 — UTF-8 inválido no EOF após evento válido

Data: 15/12/2026

## Escopo

Décimo sexto incremento técnico da VTX-293, baseado na `main` `bd7a63a68bec1307d2a539f2c981f30b59cd268e` (após a integração do décimo quinto incremento). Regressão de fronteira para o parser local de eventos JSONL previamente sanitizados; não altera código de produção nem o contrato JSON Schema.

## Caso coberto

A entrada sintética contém:
- primeiro registro JSON válido, terminado em CRLF;
- uma linha em branco;
- último registro com byte UTF-8 inválido, sem delimitador LF final.

O teste confirma que o evento válido anterior permanece contabilizado (quantidade 1), que o registro final produz somente `linha 3: UTF-8 inválido` e que nenhum conteúdo rejeitado é reproduzido.

## Arquivos

- `tests/test_validar_eventos_auditoria.py`: novo teste `test_utf8_invalido_no_fim_preserva_evento_anterior_e_numero_da_linha`.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta a cobertura complementar, na ordem válida → linha em branco → UTF-8 inválido no EOF.

## Verificação e limites

Teste sintético adicionado; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata antes de integração.

Ferramenta permanece somente leitura e restrita a JSONL previamente sanitizado. Sem fontes reais, contas, credenciais, segredos, dados pessoais, permissões, coleta, integração, retenção, A2 nova, custo, deploy ou publicação. VTX-293 permanece parcial. ROADMAP não editado manualmente. Produtor não mescla.
