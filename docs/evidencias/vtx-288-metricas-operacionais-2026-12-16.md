# Evidência — VTX-288: métricas operacionais

Data: 2026-12-16. Base de trabalho: `main` em
`025e7a14ac569f8dc908ac7854ff098c3b60895a`.

## Aceite × evidência

| Aceite | Evidência |
|---|---|
| Tempo de ciclo | M1 define despacho→merge, unidade, fonte, janela, responsável, cobertura, baseline N/D e proxy VTX-254 claramente separado. |
| CI vermelho evitável | M2 define classificação causal, numerador/denominador, fonte, janela, responsável e baseline N/D porque a amostra anterior só preserva CI final. |
| Custo por entrega | M3 define custo variável BRL/entrega, fontes faturadas, regra de não rateio e baseline N/D; não cria conta, cobrança ou gasto. |
| Capacidade | M4 define entregas/agente-semana, fonte de disponibilidade, WIP, janela e baseline N/D sem inferir horas. |
| Governança | Os quatro indicadores têm limiar/ação, distinção entre observado e proposto, tratamento de ausência e responsável funcional. |

## Verificações de fonte

- `knowledge/processos/evals-agentes.md` e
  `evals-agentes-registro.yaml` foram consultados para não duplicar a
  VTX-254. A fonte declara 20 PRs, mediana de 0,23 h abertura→merge e
  CI final verde 20/20; não fornece despacho por tarefa nem histórico de
  tentativas de CI.
- Não foi encontrada série de faturas/consumo atribuível por entrega nem
  disponibilidade planejada por agente. Esses indicadores permanecem N/D,
  não zero.
- Nenhum dado de cliente, pessoal, segredo, credencial, conta ou serviço pago
  foi usado.

## Limites

Os limiares são propostas iniciais para validação após dez entregas com dados
suficientes. Este documento não autoriza orçamento, contratação, conta,
cobrança, deploy ou publicação. ROADMAP não foi editado manualmente; a
paridade é verificada pelo job de qualidade que executa o gerador oficial.
Produtor não mescla o próprio PR.
