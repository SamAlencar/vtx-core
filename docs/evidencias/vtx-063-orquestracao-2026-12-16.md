# VTX-063 — evidência de fechamento (2026-12-16)

Tarefa: orquestração com issues, PRs e agentes de nuvem por papel e tipo
de projeto. Entregável do mestre:
`knowledge/processos/orquestracao-cursor.md`.

## Aceite conferido item a item

| Item do aceite | Evidência |
|---|---|
| Mapear cada fluxo de `knowledge/processos/fluxos/` | Tabela da seção 3 cobre triagem, entrevista e os sete tipos (sistema web/SaaS, app mobile, API/integrações, site/landing, manutenção/evolução, MVP/PoC, agente de IA) |
| Labels de issue por fluxo | Taxonomia da seção 2: `tipo:`, `modulo:`, `papel:`, `estado:`, `aprovacao:` e `tamanho:`, com regra de cardinalidade por dimensão |
| Papéis por fluxo | Coluna de papéis executores por fluxo, alinhada a `agents/` e ao roteador de papel; Segurança/UX/UI/Dados-IA mapeiam para `papel:especialistas` |
| Agentes de nuvem por papel | Seção 4: um agente, uma issue, um papel (WIP = 1), branch própria, PR com pacote inteiro, revisor distinto com veredito na HEAD exata |
| Exercício sintético de roteamento | Seção 5: cinco casos fictícios (SaaS híbrido, hotfix, MVP landing, agente de IA, pedido sem aceite) com labels, agente e portão resultantes |
| Testes de contrato | `tests/test_orquestracao_cursor.py`: cada fluxo tem label/link, papéis têm agente, estados/aprovação completos, regras, exercício, links internos, INDEX e roteamento |
| Descoberta do documento | Entrada no `knowledge/INDEX.md` e no `knowledge/roteamento.json` (com intenção simulada); registro no `knowledge/catalogo.yaml` fica na fila de curadoria da VTX-300 (`sem registro: 1` nomeado, sem reescrever as contagens/matriz da VTX-300 neste pacote) |

## Limites nomeados

- Nenhuma label, conta ou agente foi criado em repositório algum; aplicar
  a convenção num projeto é bootstrap desse projeto.
- Uso real no Cursor continua sendo o piloto da VTX-279; o ambiente de
  nuvem é a VTX-062. O mapa é contrato testado, não prova de operação.
- O status formal das tarefas de fluxo dependentes no mestre não foi
  alterado por este pacote; os documentos de fluxo já existem na base.
- Sem A2, custo, conta nova, segredo, dado pessoal ou publicação.
