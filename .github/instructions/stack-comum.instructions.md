---
name: "stack-comum"
description: "Regras comuns de código para qualquer stack (adaptadas do ECC) — VTX-138 — espelho Copilot VTX-238"
applyTo: "**/*.ts,**/*.tsx,**/*.js,**/*.jsx,**/*.mjs,**/*.py,**/*.sh"
---

# Código: regras comuns

Complementa `knowledge/engenharia/padroes-de-codigo.md` (nomes, DRY/YAGNI, review) e as regras de `.github/instructions/ (testes-api, frontend-seguranca)` (testes, APIs, frontend e segurança). Em conflito, vale o padrão VTX.

## Forma

- Arquivo coeso e por domínio, não por tipo: 200 a 400 linhas é o normal, acima de 800 divida.
- Função com um motivo para mudar, de preferência abaixo de 50 linhas; aninhamento até 4 níveis (use retorno antecipado).
- Prefira não mutar: devolva cópia nova em vez de alterar o objeto recebido, salvo em laço quente medido.
- Sem número ou texto mágico: constante nomeada ou configuração validada na subida.
- Acesso a dado atrás de uma interface pequena (repositório); a regra de negócio não conhece o banco.

## Erros

- Trate o erro onde ele faz sentido; nunca engula exceção. Mensagem amigável para o usuário, contexto técnico no log do servidor.
- Valide toda entrada externa (usuário, API, arquivo, resposta de LLM) na borda, com schema, e falhe cedo.

## Fluxo

- Plano curto antes de mexer, teste vermelho antes do código, revisão por outro agente antes do merge.
- Commit em Conventional Commits; PR pequeno, com o diff inteiro conferido contra a base e o plano de teste na descrição.
- Antes de criar do zero, procure o que o template ou o vtx-core já tem.
