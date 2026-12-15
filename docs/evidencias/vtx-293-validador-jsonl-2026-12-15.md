# Evidência VTX-293 — validador local de eventos JSONL

Data: 15/12/2026

## Escopo

Terceiro incremento técnico da VTX-293, baseado na main `a6993238a530fb36b1d887d89464d523303a0dbb`. Acrescenta uma verificação local e somente leitura para arquivos JSONL previamente sanitizados.

## Entregas

- `scripts/validar_eventos_auditoria.py`: valida cada linha JSON não vazia contra `knowledge/seguranca/auditoria-de-acessos.schema.json`, incluindo o verificador de formato RFC 3339.
- `tests/test_validar_eventos_auditoria.py`: cobre evento válido, múltiplos eventos, linhas em branco, JSON malformado, violação de campo, timestamp fora do formato RFC 3339 e ausência de valores sensíveis nas mensagens de erro.
- O validador não altera arquivos, não faz coleta, não redige conteúdo e não imprime os valores dos eventos rejeitados.

## Uso

```bash
python scripts/validar_eventos_auditoria.py caminho/local/eventos.jsonl
```

Entrada deve ser um arquivo local previamente sanitizado, com um objeto JSON por linha. Linhas vazias são ignoradas. Código de saída 0 indica que todas as linhas não vazias atendem ao schema; código 1 indica JSON inválido, evento fora do contrato ou falha de leitura/schema. O diagnóstico contém somente número da linha, caminho do campo e palavra-chave da regra, nunca o valor rejeitado.

## Limites de segurança

O JSON Schema e este CLI verificam apenas estrutura e formato. Não detectam nem removem PII, tokens, senhas, cookies, IPs ou conteúdo privado. Não usar com logs brutos: a sanitização e a autorização da fonte permanecem pré-condições. Nenhuma conta, permissão, sessão, fonte real ou log real foi consultado. Nenhuma coleta, retenção, alerta, integração, alteração de acesso, A2, custo, deploy ou publicação foi realizada.

## Verificação

A revisão independente e a execução integral do CI foram realizadas na HEAD `a8c629f497220614e175b24ea1f68137e2c64952` (18/18 checks verdes). Esta evidência registra a entrega original; a revisão acrescentou cobertura explícita para timestamp RFC 3339 inválido, que deve ser validada pelo CI da nova HEAD. O diário `backlog/2026-12-15.yaml` não foi alterado nesta branch para evitar conflito com o PR #384, que já modifica esse mesmo arquivo; registrar a atualização após a consolidação das frentes concorrentes. ROADMAP não foi editado manualmente.

VTX-293 permanece parcial. O validador local não implementa coleta operacional nem comprova auditoria efetiva de contas.
