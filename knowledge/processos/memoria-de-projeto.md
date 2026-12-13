# Memória de projeto: frescor e compactação

Memória boa é curta, datada e conferível. O modelo de arquivos fica em [template de memória](../templates/memoria-projeto/README.md); aqui ficam as regras de manutenção.

## O que guardar

Decisões e o motivo, estado atual, próximo passo, armadilhas conhecidas. Não guarde transcrição, log bruto nem segredo.

## Frescor

- Cada entrada tem data e fonte (PR, commit ou decisão).
- Fato substituído é marcado como substituído, com ponteiro para o novo; não fica ativo em dois lugares.
- Antes de usar memória antiga para decidir, confira contra o código ou o backlog atual.

## Compactação

Quando a memória passar do tamanho útil: resuma por tema, apague detalhe operacional encerrado e mantenha decisões, motivos e pendências. Compactar é tarefa com revisão, não faxina silenciosa.

## Checkpoint

Ao pausar uma tarefa longa, grave checkpoint: objetivo, feito com evidência, próximo passo exato e o que não repetir. Quem retoma lê o checkpoint e o pacote de contexto, não a conversa anterior.

## Validação

Cada arquivo do memory bank declara responsável, data de revisão e validade em dias. Antes de usar ou compactar memória, rode `python scripts/validar_memoria.py docs/memoria/`: o comando valida esses metadados em todos os Markdown e também sinaliza observações sem data, com data inválida ou vencida. Para conferir os modelos ainda com placeholders, use `python scripts/validar_memoria.py --template knowledge/templates/memoria-projeto/`.
