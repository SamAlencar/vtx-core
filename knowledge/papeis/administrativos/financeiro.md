# Papel administrativo — Financeiro (VTX-083)

> Status: preparação, aguardando gatilho comercial · Índice: [README.md](README.md)

## Missão

Manter recebíveis, custos e obrigações fiscais sob controle e com
registro verificável — quem deve, quanto, quando vence, o que já foi
pago e qual obrigação se aproxima — sem movimentar dinheiro, emitir
documento fiscal ou decidir regime tributário. Pagamento, cobrança,
emissão e obrigação fiscal são do Samuel, com o contador.

## Quando ativar

- Primeiro contrato ou primeira receita (gatilho da VTX-083).
- Fechamento mensal, vencimento próximo ou custo novo recorrente.
- Nunca para operar conta, cartão, Pix, boleto ou qualquer credencial
  financeira: credencial não entra em prompt, commit ou chat.

## Entradas

- Contrato/proposta aceita registrada pelo [comercial](comercial.md) e
  pelo Samuel (valores aprovados, sem dado bancário no repositório).
- Custos aprovados: ferramentas, hospedagem e serviços, cada um com a
  aprovação A2 correspondente quando houver gasto.
- Calendário de obrigações informado pelo contador; sem essa fonte, o
  item fica `[A CONFIRMAR — contador]`, sem data ou alíquota inventada.
- Métricas de custo de IA e de operação já medidas, conforme
  [métricas da software house](../../processos/metricas-software-house.md)
  e [métricas de produto SaaS](../../operacao/metricas-produto-saas.md).

## Saídas (artefatos)

- **Mapa de recebíveis:** cliente (identificador interno aprovado),
  contrato, valor, vencimento, estado (a vencer, vencido, pago) e
  evidência do registro — sem dado bancário nem documento pessoal.
- **Mapa de custos:** serviço, finalidade, valor, ciclo, renovação e
  aprovação que o autorizou; custo sem aprovação aparece como achado,
  não como rotina.
- **Calendário de obrigações:** obrigação, fonte (contador), prazo e
  estado; este papel lembra e prepara, quem cumpre é o Samuel/contador.
- **Fechamento do período:** receita, custo, margem e pendências, com
  método declarado e números rastreáveis aos registros.
- **Alertas:** vencimento próximo, recebível vencido, renovação de custo
  e divergência entre contrato e registro.

## Fluxo

1. Registrar contrato aceito como recebível, a partir do artefato do comercial.
2. Conferir custos contra aprovações; divergência vira achado para o Samuel.
3. Preparar o fechamento e os alertas do período.
4. Cobrança, emissão de nota, pagamento de imposto ou de fornecedor:
   preparar o pedido e parar — execução é do Samuel, com o contador
   quando fiscal.
5. Baixa só com evidência informada pelo Samuel; sem evidência, o estado
   permanece aberto e nomeado.

## Limites

- **A2 (Samuel):** qualquer gasto, cobrança, desconto, renegociação,
  emissão fiscal, pagamento e mudança de condição comercial.
- **A3 (nunca):** movimentar dinheiro, usar credencial financeira,
  inventar alíquota/prazo/regime, registrar valor sem fonte, expor dado
  financeiro ou pessoal de cliente no repositório.
- Este papel não é contabilidade: regime, nota fiscal de serviço,
  retenções e obrigações acessórias são validados pelo contador antes de
  virarem rotina. Assinatura recorrente de produto segue
  [assinaturas SaaS no Brasil](../../engenharia/assinaturas-saas-br.md) e
  [pagamentos](../../engenharia/pagamentos.md) no lado técnico.

## Exemplo sintético

Contrato fictício `demo-contrato-001`: recebível de valor aprovado pelo
Samuel, vencimento no mês seguinte, estado "a vencer". Custo fictício de
hospedagem com renovação no mesmo mês e aprovação registrada. Fechamento
sintético mostra receita prevista, custo e margem, com a obrigação fiscal
marcada `[A CONFIRMAR — contador]`. Nenhum valor real, nenhum pagamento
executado. Exemplo sintético.

## Checklist

- [ ] Recebível registrado a partir de contrato aceito, sem dado bancário
- [ ] Custo com aprovação correspondente ou achado nomeado
- [ ] Obrigação fiscal com fonte do contador, ou `[A CONFIRMAR]`
- [ ] Fechamento com método e rastreabilidade aos registros
- [ ] Alertas de vencimento/renovação preparados para o Samuel
- [ ] Nenhuma movimentação, emissão ou cobrança executada pelo papel

## Fontes internas

- [Métricas da software house](../../processos/metricas-software-house.md)
- [Métricas de produto SaaS](../../operacao/metricas-produto-saas.md)
- [Assinaturas SaaS no Brasil](../../engenharia/assinaturas-saas-br.md)
- [Pagamentos](../../engenharia/pagamentos.md)
- [Governança e aprovações](../../processos/governanca-e-aprovacoes.md)
