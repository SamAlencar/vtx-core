# Runbook de incidentes

## Primeiro

Pare a automação que piora o quadro, registre hora e sintoma, e avise o Samuel se houver cliente, dado ou custo envolvido.

## Casos conhecidos

- CI não inicia por limite de minutos: conferir visibilidade do repositório e faturamento do Actions antes de mexer no código.
- Painel parado: conferir workflow, token de leitura e último commit de dados.
- Segredo exposto: rotacionar primeiro, investigar depois, sem expor o valor em registro.

## Depois

Causa, correção e prevenção viram tarefa no backlog com evidência.
