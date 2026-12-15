# Evidência VTX-293 — leitura sintética de arquivo

Data: 15/12/2026

## Escopo

Incremento parcial de QA sobre a leitura local do validador de eventos JSONL. Base exata: `a6dbcff4875ea5f7583f5ca16c35532a696104fa`. Alteração disjunta do PR #428 (VTX-300).

## Teste incluído

- `tests/test_validar_eventos_auditoria_leitura.py`: cria em diretório temporário um arquivo JSONL com evento inteiramente sintético e valida a leitura pelo validador existente.
- Instrumenta a abertura do arquivo de entrada e exige modo binário somente leitura (`rb`).
- Compara SHA-256 antes e depois e exige que o conteúdo de origem permaneça idêntico.
- Confirma um registro válido e ausência de diagnósticos.

## Limites

Nenhum log real, conta, sessão, credencial, segredo ou dado pessoal foi consultado ou criado. O teste não conecta serviços externos, não coleta eventos, não altera permissões, não executa deploy e não gera custo. Não modifica o validador, o schema, o procedimento de auditoria, o diário ou o ROADMAP.

VTX-293 permanece parcial. Este teste comprova apenas o comportamento local de leitura sobre fixture sintética; não comprova auditoria operacional nem cobertura de fontes reais.

## Verificação

- [x] Branch criada diretamente da main informada.
- [x] Escopo limitado a um teste sintético e sua evidência.
- [x] PR #428 preservado e sem arquivos compartilhados alterados.
- [x] Correção local do lint de imports aplicada no teste.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
