# Métricas de produto SaaS (VTX-165)

Plano de eventos e consultas para acompanhar pagantes, churn e custo de
IA por projeto sem ferramenta paga e sem dado pessoal. A política
executável de referência é `core/metricas_saas.py`, com testes sintéticos
em `tests/test_metricas_produto_saas.py`; as consultas abaixo reproduzem
as mesmas definições sobre a tabela de eventos do produto adotante.

## 1. Princípios

- **Sem dado pessoal no evento.** Só identificadores opacos internos
  (`conta_id`, `projeto_id`, `evento_id`), plano, valores em centavos e
  contagens. E-mail, nome, CPF/CNPJ, telefone, endereço, IP e dados de
  cartão nunca entram; a política recusa o evento se aparecerem.
- **Ferramenta grátis ou auto-hospedada.** As consultas rodam no Postgres
  que o produto já usa (por exemplo, o plano gratuito já contratado pelo
  projeto). Painel visual, se um dia for necessário, é decisão separada
  (ferramenta open-source auto-hospedada ou relatório Markdown gerado);
  nada é contratado por este plano.
- **Definição antes do número.** Cada métrica tem fórmula escrita aqui;
  mudar a fórmula muda o documento e os testes no mesmo PR.
- **Taxa sem denominador é ausência, não zero.** Churn sem pagantes no
  início do período e razão custo/receita sem receita são reportados
  como "sem base", nunca como 0%.

## 2. Plano de eventos

Tabela `eventos_produto` (append-only), uma linha por evento:

| Coluna | Tipo | Regra |
|---|---|---|
| `evento_id` | texto | único; produtor idempotente, duplicidade é erro |
| `tipo` | texto | um dos tipos fechados abaixo |
| `ocorrido_em` | timestamptz | instante do fato, gravado em UTC |
| `conta_id` | texto | identificador opaco interno, nunca e-mail |
| `projeto_id` | texto, nulo | só em eventos de projeto/uso de IA |
| `plano` | texto, nulo | `free`, `pro` ou `premium` |
| `valor_centavos` | inteiro, nulo | pagamento, em centavos de BRL |
| `valor_mensal_centavos` | inteiro, nulo | preço mensal vigente da assinatura |
| `custo_centavos` | inteiro, nulo | custo de IA do uso registrado |
| `tokens` | inteiro, nulo | tokens do uso de IA (VTX-149) |
| `moeda` | texto, nulo | `BRL` nos eventos de pagamento; outra moeda é fora do plano |

Tipos fechados de evento:

| Tipo | Quando | Campos além dos comuns |
|---|---|---|
| `conta_criada` | conta criada | `plano` |
| `projeto_criado` | projeto criado | `projeto_id` |
| `assinatura_iniciada` | assinatura começa ou troca de plano | `plano`, `valor_mensal_centavos` |
| `assinatura_cancelada` | cancelamento efetivado | `plano` |
| `pagamento_confirmado` | gateway confirma o pagamento | `valor_centavos`, moeda BRL |
| `pagamento_falhou` | gateway recusa o pagamento | `valor_centavos`, moeda BRL |
| `uso_ia_registrado` | uso de IA medido (VTX-149) | `projeto_id`, `custo_centavos`, `tokens` |

Regras de emissão:

- Assinatura paga tem `valor_mensal_centavos > 0`; `free` tem zero.
  Troca de plano emite novo `assinatura_iniciada` com o novo valor; o
  estado vigente é o último evento de assinatura da conta.
- Cancelamento só é emitido quando efetivado (fim do ciclo pago), não
  quando solicitado; solicitação sem efetivação não é churn.
- `uso_ia_registrado` nasce da medição da VTX-149 já agregada por
  projeto e período curto (dia), nunca com prompt, arquivo ou conteúdo
  do cliente. Chave própria (BYOK) registra custo zero para a VTX e
  tokens mesmo assim, para não misturar custo do projetista com o nosso.
- Evento atrasado entra com `ocorrido_em` do fato; relatórios fechados
  não são reescritos em silêncio — divergência vira nota no fechamento
  do mês seguinte.

## 3. Definições das métricas

Período é sempre `[inicio, fim)` em UTC; o relatório mensal usa o mês
civil em America/Sao_Paulo convertido para UTC na consulta.

| Métrica | Definição |
|---|---|
| Pagantes no início/fim | contas cujo último evento de assinatura antes do instante é `assinatura_iniciada` em plano pago |
| Novos pagantes | contas cuja primeira assinatura paga cai no período |
| Cancelamentos de pagantes | contas pagantes que efetivaram cancelamento no período, uma vez por conta |
| Churn | cancelamentos de pagantes ÷ pagantes no início; sem base se início é zero |
| MRR | soma do `valor_mensal_centavos` vigente das assinaturas pagas ativas no fim |
| ARPA | MRR ÷ pagantes no fim; sem base se fim é zero |
| Receita do período | soma de `pagamento_confirmado` no período |
| Pagamentos falhos | contagem de `pagamento_falhou` no período |
| Custo de IA por projeto | soma de `custo_centavos` de `uso_ia_registrado` agrupada por `projeto_id` |
| Margem após IA | receita do período − custo de IA do período |
| Razão custo de IA/receita | custo de IA ÷ receita; sem base se receita é zero |

Churn aqui é churn de contas pagantes, não de receita; churn de receita
(MRR cancelado ÷ MRR inicial) só entra quando houver histórico real que
o sustente, com definição própria neste documento.

## 4. Consultas de referência (Postgres)

Pagantes e MRR num instante (`:instante`):

```sql
with ultimo as (
  select distinct on (conta_id) conta_id, tipo, plano, valor_mensal_centavos
  from eventos_produto
  where tipo in ('assinatura_iniciada', 'assinatura_cancelada')
    and ocorrido_em < :instante
  order by conta_id, ocorrido_em desc, evento_id desc
)
select count(*) as pagantes,
       coalesce(sum(valor_mensal_centavos), 0) as mrr_centavos
from ultimo
where tipo = 'assinatura_iniciada' and plano in ('pro', 'premium');
```

Novos pagantes, receita, falhas e custo de IA no período
(`:inicio`, `:fim`):

```sql
select count(*) as novos_pagantes
from (
  select conta_id, min(ocorrido_em) as primeira
  from eventos_produto
  where tipo = 'assinatura_iniciada' and plano in ('pro', 'premium')
  group by conta_id
) t
where primeira >= :inicio and primeira < :fim;

select
  coalesce(sum(valor_centavos) filter (where tipo = 'pagamento_confirmado'), 0)
    as receita_centavos,
  count(*) filter (where tipo = 'pagamento_falhou') as pagamentos_falhos
from eventos_produto
where ocorrido_em >= :inicio and ocorrido_em < :fim;

select projeto_id,
       sum(custo_centavos) as custo_ia_centavos,
       sum(tokens) as tokens
from eventos_produto
where tipo = 'uso_ia_registrado'
  and ocorrido_em >= :inicio and ocorrido_em < :fim
group by projeto_id
order by custo_ia_centavos desc;
```

Cancelamentos de pagantes e churn no período (`:inicio`, `:fim`):
contas com `assinatura_cancelada` no período que eram pagantes
imediatamente antes do cancelamento (mesma regra da política
executável: último evento de assinatura anterior ao cancelamento é
`assinatura_iniciada` em plano pago), contadas uma vez por conta;
churn divide pelos pagantes no início e é nulo sem base.

```sql
with cancelamentos as (
  select distinct on (c.conta_id) c.conta_id
  from eventos_produto c
  join lateral (
    select tipo, plano
    from eventos_produto a
    where a.conta_id = c.conta_id
      and a.tipo in ('assinatura_iniciada', 'assinatura_cancelada')
      and (a.ocorrido_em, a.evento_id) < (c.ocorrido_em, c.evento_id)
    order by a.ocorrido_em desc, a.evento_id desc
    limit 1
  ) anterior on anterior.tipo = 'assinatura_iniciada'
             and anterior.plano in ('pro', 'premium')
  where c.tipo = 'assinatura_cancelada'
    and c.ocorrido_em >= :inicio and c.ocorrido_em < :fim
  order by c.conta_id, c.ocorrido_em, c.evento_id
),
inicio as (
  select count(*) as pagantes_inicio
  from (
    select distinct on (conta_id) conta_id, tipo, plano
    from eventos_produto
    where tipo in ('assinatura_iniciada', 'assinatura_cancelada')
      and ocorrido_em < :inicio
    order by conta_id, ocorrido_em desc, evento_id desc
  ) ultimo
  where tipo = 'assinatura_iniciada' and plano in ('pro', 'premium')
)
select (select count(*) from cancelamentos) as cancelamentos_pagantes,
       (select pagantes_inicio from inicio) as pagantes_inicio,
       case when (select pagantes_inicio from inicio) > 0
            then (select count(*) from cancelamentos)::numeric
                 / (select pagantes_inicio from inicio)
       end as churn;
```

## 5. Qualidade e reconciliação

- Receita do período é reconciliada mensalmente com o relatório do
  gateway de pagamento; divergência acima de zero é investigada antes
  de publicar o número, nunca ajustada à mão na tabela de eventos.
- Ausência de `uso_ia_registrado` num dia com uso conhecido é alerta de
  instrumentação, não custo zero.
- Contagem de pagantes é conferida contra as assinaturas ativas no
  gateway no fechamento do mês.
- Retenção: eventos agregados sem dado pessoal podem ser mantidos para
  série histórica; qualquer campo novo no plano passa pela revisão de
  privacidade da VTX-150 antes de entrar.

## 6. Checklist de adoção num produto

- [ ] Tabela `eventos_produto` criada com `evento_id` único e os tipos
      fechados validados na escrita.
- [ ] Emissores ligados: conta, projeto, assinatura, pagamento e uso de
      IA (VTX-149), sem dado pessoal.
- [ ] Consultas da seção 4 salvas no repositório do produto com teste
      sobre dados sintéticos.
- [ ] Fechamento mensal agendado com reconciliação do gateway.
- [ ] Nenhuma ferramenta nova contratada sem decisão registrada.

## 7. Limites

Este plano não cria tabela, painel, conta ou ferramenta em produto
algum, e nenhum número real de pagantes, churn ou custo é afirmado
aqui: os testes usam eventos sintéticos. Eventos de produção, painel
visual e a primeira série histórica nascem no produto adotante, com a
medição de tokens da VTX-149 e as assinaturas da VTX-155 como fontes.
