# Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks

> Engenharia · VTX-155 · Revisado em 2026-12-16
> Estende o [padrão de pagamentos](pagamentos.md). Modelo e política pura
> executável em [`core/assinaturas.py`](../../core/assinaturas.py), com
> testes sintéticos em
> [`tests/test_assinaturas_saas_br.py`](../../tests/test_assinaturas_saas_br.py).
> Só modo de teste/simulado: nenhum gateway, conta, chave ou dinheiro real
> foi usado. A escolha do gateway (Asaas preferido pelo Samuel, Stripe
> principal hoje) fica para o ADR do projeto; ativar conta, modo live,
> taxas e contrato são decisão do Samuel, e dinheiro real é sempre dele.

## 1. Planos

| Plano | Preço/mês (referência) | Créditos por ciclo | Para quem |
|---|---|---|---|
| Free | R$ 0 | 10 | experimentar sem cartão nem Pix |
| Pro | R$ 49,00 | 200 | uso individual recorrente |
| Premium | R$ 149,00 | 1.000 | uso intenso / equipe pequena |

Preços e franquias são valores de referência do modelo, em centavos de BRL
no código (`PLANOS`); o preço final de cada produto é decisão comercial do
Samuel no ADR do projeto, não deste documento. Crédito é a unidade de uso
medido (ex.: uma ação de IA); o consumo debita primeiro a franquia do ciclo
e depois os créditos extras.

## 2. Créditos pré-pagos

- Pacotes fechados (`PACOTES_CREDITOS`): 100, 500 ou 2.000 créditos, com
  preço fixo em centavos. Compra fora de pacote ou com valor divergente do
  pacote é recusada — o valor confirmado pelo webhook tem de bater.
- Crédito extra **não expira** na virada do ciclo; só a franquia do plano é
  reposta (sem acumular) a cada renovação.
- Crédito só entra após o evento de pagamento confirmado e verificado
  (seção 4). Redirect do checkout, tela de sucesso ou promessa de pagamento
  não creditam nada.
- Reembolso ou chargeback revoga os créditos extras ainda não consumidos;
  o que já foi consumido vira saldo devedor e bloqueia novo consumo até a
  regularização. Nunca deixar saldo negativo silencioso.

## 3. Pix recorrente (e cartão)

- Método preferencial no Brasil: **Pix recorrente** (autorização de débito
  recorrente do pagador, cobrança a cada ciclo); cartão é o alternativo.
  Boleto não serve para recorrência automática — só para pacote avulso de
  créditos, se o produto quiser.
- A autorização do Pix recorrente é do pagador no banco dele; o sistema só
  agenda a cobrança do ciclo e reage aos eventos do gateway. Cancelar a
  autorização no banco equivale a falha de pagamento (carência, seção 5).
- Valores sempre em centavos, moeda `brl`; nenhum dado de cartão ou chave
  Pix passa pelos nossos servidores (checkout hospedado do gateway, como no
  padrão de pagamentos).

## 4. Webhooks verificados e idempotentes

- Verificar a assinatura HMAC do corpo bruto com o segredo do endpoint
  (cofre do ambiente, nunca no repositório) e janela de tempo curta
  (5 minutos) contra replay; assinatura inválida ou expirada não altera
  estado nenhum. O formato de referência `t=<ts>,v1=<hmac>` está em
  `assinar_payload`/`verificar_assinatura`; o adaptador traduz o formato
  real do gateway escolhido.
- **Idempotente**: guardar `event_id` com unicidade no banco e aplicar cada
  evento uma vez só; reentrega do gateway retorna sucesso sem recreditar.
  A checagem em memória do modelo é ilustrativa — a garantia real é a
  constraint de unicidade na persistência do projeto.
- **Fora de ordem**: evento com `ocorrido_em` anterior ao último aplicado
  da mesma assinatura é ignorado e registrado; nunca regride o estado
  (ex.: uma falha antiga não derruba uma regularização mais nova).
- O estado da assinatura muda pelo webhook, não pelo redirect. Eventos
  mínimos: `assinatura.ativada`, `assinatura.renovada`,
  `pagamento.falhou`, `pagamento.regularizado`, `assinatura.cancelada`,
  `creditos.comprados`, `creditos.reembolsados`,
  `plano.downgrade_agendado`.

## 5. Falha, carência, cancelamento e downgrade

- Falha de pagamento (Pix sem saldo/autorização cancelada, cartão recusado)
  abre **carência** de 7 dias com acesso mantido e aviso ao usuário
  (dunning); regularizar dentro da carência restaura sem perda.
- Carência esgotada suspende a assinatura e recusa consumo; créditos
  extras continuam guardados para quando regularizar.
- Cancelamento vale até o fim do ciclo já pago; encerrado o ciclo, a conta
  volta ao Free com a franquia do Free.
- Downgrade é agendado e vale no próximo ciclo (nunca corta o ciclo pago);
  upgrade pode valer de imediato com cobrança proporcional no gateway, fora
  deste modelo puro.

## 6. Checklist de implementação no projeto

- [ ] ADR do projeto escolhe o gateway (Asaas/Stripe/outro) e registra
  taxas, limites do Pix recorrente e modo de teste.
- [ ] Tabelas de assinatura, carteira de créditos e eventos de webhook com
  `event_id` único; RLS por dono/organização.
- [ ] Endpoint de webhook verifica assinatura sobre o corpo bruto antes de
  qualquer parse que altere estado; responde rápido e processa idempotente.
- [ ] Testes automáticos de cada evento, duplicado, fora de ordem, carência
  e reembolso — os casos de `tests/test_assinaturas_saas_br.py` são a base.
- [ ] Só modo de teste até o Samuel aprovar conta, contrato e modo live.

## Limites

Este pacote fecha o modelo e a política com evidência sintética. Não prova
integração com gateway nenhum: conta, chaves, Pix recorrente real, nota
fiscal, tributação e cobrança de verdade dependem do ADR do projeto e de
decisão do Samuel. A ficha do Asaas no radar de ferramentas segue como
trabalho próprio quando o ADR for aberto.
