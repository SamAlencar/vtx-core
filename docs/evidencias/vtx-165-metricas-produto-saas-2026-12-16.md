# Evidência VTX-165 — métricas de produto SaaS (2026-12-16)

## Aceite do mestre

Eventos e painel das métricas do briefing com ferramenta
grátis/auto-hospedada, sem dados pessoais; aceite: plano de eventos e
consultas. Dependências: VTX-022 concluída; VTX-149 (medição de
tokens/custo) concluída. A A2-2026-002 mantinha a VTX-165
aguardando; Samuel a liberou em 2026-12-16 09:11
America/Sao_Paulo, supersedendo essa parte da decisão, e o pacote
foi ressincronizado, revisado e mesclado no PR #549.

## Entrega

- `knowledge/operacao/metricas-produto-saas.md`: plano de eventos
  fechado (7 tipos), tabela `eventos_produto`, definições de pagantes,
  novos pagantes, cancelamentos, churn, MRR, ARPA, receita, pagamentos
  falhos, custo de IA por projeto, margem após IA e razão
  custo/receita, consultas Postgres de referência, reconciliação com o
  gateway e checklist de adoção. Ferramenta: consultas no Postgres que
  o produto já usa; painel visual é decisão separada, nada contratado.
- `core/metricas_saas.py`: política pura fail-closed com as mesmas
  definições — recusa tipo fora do plano, campo desconhecido ou
  pessoal (sem ecoar o valor), valor não inteiro/negativo, assinatura
  paga com valor zero, timestamp sem UTC/Z e `evento_id` duplicado;
  taxa sem denominador é `None`, nunca zero inventado.
- `tests/test_metricas_produto_saas.py`: 15 testes sintéticos (cenário
  completo com 2 pagantes no início, 1 cancelamento, churn 1/2, MRR e
  receita de 19.800 centavos, custo de IA de 1.200 centavos em 2
  projetos; período meio-aberto; cancelamento de não pagante fora do
  churn; troca de plano atualizando o MRR; validações fail-closed;
  contrato do documento, INDEX e roteamento).
- INDEX item 109 e entrada/intenção em `knowledge/roteamento.json`;
  registro no `catalogo.yaml` na fila de curadoria da VTX-300
  (`sem registro: 2` nomeado em `tests/test_catalogo_coringa.py`, junto
  da VTX-063).

## Verificação

Testes novos verdes localmente a partir dos arquivos obtidos pela API
(sem clone local executado); suíte completa, ruff e lint de Markdown
pelo CI na HEAD do PR. ROADMAP regenerado somente pelo gerador oficial
`scripts/gerar_roadmap.py` no mesmo diff.

## Limites

Nenhuma tabela, painel, conta ou ferramenta foi criada e nenhum número
real de pagantes, churn ou custo é afirmado: eventos de produção e a
primeira série histórica nascem no produto adotante, com a medição da
VTX-149 e as assinaturas da VTX-155 como fontes. Churn de receita só
entra com histórico real e definição própria. Sem custo novo,
conta, segredo, dado pessoal ou publicação.
