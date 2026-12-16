# Evidência VTX-293 — iteração de JSONL sem lista intermediária

Data: 15/12/2026

## Escopo

Décimo segundo incremento técnico da VTX-293, baseado na `main` `3cf5c11ed46428d0476580f9194da6d5c4e8ac80` (após o merge do PR #403). Trata somente da leitura local de arquivos JSONL previamente sanitizados pelo validador existente.

## Achado tratado

O validador limitava o arquivo a 10 MiB, mas `texto.split("\\n")` materializava uma lista com uma entrada por linha antes de iniciar a validação. Um arquivo pequeno em bytes, mas composto por muitas linhas vazias, podia gerar uma estrutura intermediária desproporcional ao tamanho do conteúdo.

## Entregas

- `scripts/validar_eventos_auditoria.py`: usa `io.StringIO` e percorre os registros por iteração LF, sem alocar uma lista adicional contendo todas as linhas.
- Mantém a semântica JSONL: LF delimita registros, CR final é removido, e U+0085/U+2028/U+2029 dentro de strings JSON não viram delimitadores.
- `tests/test_validar_eventos_auditoria.py`: adiciona regressão sintética com 100.000 linhas em branco antes de um evento válido; verifica contagem e ausência de erros.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta a leitura iterativa.
- Contrato JSON Schema e limites existentes permanecem inalterados.

## Verificação

- Teste de regressão adicionado; execução local não realizada nesta sessão via API.
- Exigir CI integral verde e revisão independente na HEAD exata antes de qualquer integração.

## Limites e governança

A ferramenta continua somente leitura e aceita apenas JSONL previamente sanitizado. A mudança remove a lista intermediária de linhas, mas não altera o limite de 10 MiB nem elimina a cópia do conteúdo decodificado em memória. Não consulta sistemas externos, não coleta eventos reais e não altera contas, credenciais, permissões ou dados de clientes.

Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP. VTX-293 permanece parcial. Produtor não mescla.
