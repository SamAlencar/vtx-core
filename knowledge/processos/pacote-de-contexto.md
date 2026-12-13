# Pacote de contexto por tarefa

## Objetivo

`python scripts/pacote_contexto.py VTX-000` monta um ponto de partida determinístico para uma tarefa do backlog. A saída é somente leitura: não altera tarefas, clientes, branches ou sistemas externos.

## Contrato de entrada

O gerador combina o backlog mestre com o diário mais recente:

- **Papel:** vem do campo `responsavel` no diário e precisa apontar para `agents/<papel>.md`.
- **Aceite:** deve existir como trecho `Aceite:` nas notas da tarefa.
- **Verificação:** deve existir explicitamente como trecho `Verificação:` nas notas. O gerador não inventa comando com base na extensão do entregável.
- **Entregável e dependências:** são resolvidos pelo ID no backlog; dependência sem registro é erro.
- **Exemplo e recursos:** são roteados por área por mapas curados no próprio script. Todo caminho é validado antes de aparecer na saída.

Quando faltar aceite, papel, entregável, verificação, exemplo, recurso ou arquivo referenciado, a geração falha com diagnóstico identificando a tarefa e o dado ausente.

## Orçamento e segurança

O limite é de 2.000 bytes UTF-8. É um teto conservador para tokenizadores byte-level: a quantidade de tokens não supera o número de bytes. Se exceder, o gerador recusa o pacote e orienta reduzir ou decompor a tarefa.

A saída inclui apenas campos selecionados e referências controladas. Não reproduz as notas completas, histórico de conversa, credenciais, segredos ou dados pessoais. O pacote cita caminhos, não copia o conteúdo dos documentos; o agente os abre sob demanda.

## Verificação

A suíte `tests/test_contexto_agente.py` cobre três tarefas reais de áreas distintas, determinismo, orçamento, referências existentes, geração pela CLI e recusas por ausência de aceite, papel ou verificação. Execute:

```bash
python -m unittest discover -s tests -p test_contexto_agente.py -v
python scripts/verificar_links.py
```

A matriz de capacidade continua sendo a referência para decidir quando decompor ou escalar; o gerador não aprova ações A2 nem substitui revisão independente.
