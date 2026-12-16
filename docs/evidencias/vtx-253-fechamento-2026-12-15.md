# Evidência — VTX-253 fechamento do contrato de handoff

## Base existente
O PR #271 foi mesclado em `9cca00b8a0d6314ab727f54448af17bd4ffb086d`, após aprovação independente de Devi na HEAD `31cb9fcbce185edc9707afacc1ac5b5c9c530522` e CI 12/12. O contrato Draft 2020-12, o validador estrito, os testes negativos de campos obrigatórios e os prompts `executar-tarefa`/`revisar-pr` já estão na main.

## Fechamento complementar nesta branch
- `validar_arquivo` passa a tratar `OSError` e `UnicodeError` com mensagem explícita, mantendo exit code não zero.
- Os prompts `auditar-repositorio`, `registrar-diario` e `buscar-repositorio` passam a referenciar o schema e o comando de validação, com handoff exigido apenas quando houver transferência real de responsabilidade.
- `knowledge/processos/handoff.md` registra a avaliação dos cinco prompts e a fronteira para evitar handoffs artificiais.
- `tests/test_validar_handoff.py` cobre arquivo ausente e presença do contrato nos cinco prompts.

## Verificação pendente
CI remoto e revisão independente devem confirmar esta HEAD exata. Não se declara teste executado localmente neste ambiente. O diário mantém VTX-253 em andamento até aprovação e integração autorizada; o ROADMAP gerado deve permanecer sem alteração enquanto o status efetivo continuar aberto.

## Governança
Nenhuma permissão, decisão A2/A3, merge, deploy, custo, credencial ou dado pessoal é concedido por este contrato. Produtor não integra o próprio PR; auto-merge proibido.
