# Evidência VTX-293 — leitura incremental limitada de JSONL

Data: 15/12/2026

## Escopo

Décimo terceiro incremento técnico da VTX-293, baseado na `main` `8464e543536670923048fbd26ed8bbf819211dcf` (após o merge do PR #404). Trata somente da validação local de arquivos JSONL previamente sanitizados.

## Achado tratado

A iteração com `io.StringIO` eliminou a lista de linhas, mas ainda exigia ler todo o arquivo em bytes e manter o texto UTF-8 decodificado antes de validar o primeiro registro. O limite de 10 MiB restringia o volume, mas não evitava essa carga integral.

## Entregas

- `scripts/validar_eventos_auditoria.py`: abre a entrada em modo binário e lê com `readline` limitado a 256 KiB mais a margem necessária para CRLF.
- Conta os bytes lidos e mantém o teto de 10 MiB, incluindo uma conferência inicial do tamanho do arquivo.
- Descarta linhas excessivas até o próximo LF em blocos limitados, sem interpretar fragmentos como registros independentes.
- Decodifica UTF-8 por registro, preservando LF/CRLF e U+0085/U+2028/U+2029 dentro de strings JSON.
- Mantém o teto de 100 diagnósticos e a validação de schema sob demanda.
- `tests/test_validar_eventos_auditoria.py`: cobre linha excessiva seguida de evento válido e linha válida no limite de bytes com CRLF.
- Atualiza o procedimento de auditoria para descrever a leitura incremental.

## Verificação

Os testes novos foram adicionados, mas a execução local não foi realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata antes de qualquer integração.

## Limites e governança

A ferramenta continua somente leitura e aceita apenas JSONL previamente sanitizado. A leitura incremental reduz a memória auxiliar para o registro atual, mas não torna os eventos seguros, não sanitiza PII/segredos e não altera o contrato JSON Schema. Não consulta sistemas externos, não coleta eventos reais e não altera contas, credenciais, permissões ou dados de clientes.

Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP. VTX-293 permanece parcial. Produtor não mescla.
