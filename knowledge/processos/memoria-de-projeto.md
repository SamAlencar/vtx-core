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

## Checkpoint e retomada entre agentes

Ao pausar uma tarefa longa, grave em `contexto-ativo.md`: estado (`ativo`), incremento/tarefa, objetivo atual, feito com evidência verificável (caminho, commit ou PR), próximo passo exato (ação, alvo e critério de saída), o que não repetir, bloqueios e data da atualização. Não use frases vagas como “continuar implementação”. Quem retoma deve conseguir identificar a tarefa, conferir o que foi feito e executar o próximo passo lendo somente o checkpoint e os artefatos apontados — nunca depender da conversa anterior. Valide antes de transferir: `python scripts/validar_memoria.py --checkpoint docs/memoria/contexto-ativo.md`. O validador exige os campos e rejeita placeholders em checkpoints ativos.

Ao fechar o incremento, mude o estado para `inativo`, remova detalhes operacionais concluídos do contexto ativo e mantenha apenas decisões duradouras em `decisions.md` e observações reutilizáveis em `observacoes.md`. A compactação deve preservar motivo, evidência e pendências reais; não é exclusão silenciosa de histórico relevante.

## Validação

Cada arquivo do memory bank declara responsável, data de revisão e validade em dias. Antes de usar ou compactar memória, rode `python scripts/validar_memoria.py docs/memoria/`: o comando valida esses metadados em todos os Markdown e também sinaliza observações sem data, com data inválida ou vencida. Para conferir os modelos ainda com placeholders, use `python scripts/validar_memoria.py --template knowledge/templates/memoria-projeto/`.
