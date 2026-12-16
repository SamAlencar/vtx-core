# Receita de domínio — Pagamentos BR (VTX-274)

> Decisão: **Stripe adotado com restrições** como gateway principal
> (decisão do Samuel, 2026-10-23) via SDK oficial `stripe-node`;
> **Mercado Pago adotado com restrições** como alternativa quando Pix sem
> convite ou exigência do cliente. Asaas/Pagar.me: **não adotar** sem ADR
> (não avaliados). Revisado em 2026-12-16; **próxima revisão: 2027-03-16**.
> Registro: [`../recursos.yaml`](../recursos.yaml) (ids `stripe-node`,
> `mercadopago-sdk-nodejs`). Estar no catálogo não autoriza entrar em
> cliente nem mover dinheiro: conta, modo live, taxas e contrato são do
> Samuel.

## Candidatos oficiais avaliados (API do GitHub, 2026-12-16)

| Candidato | Licença | Manutenção (último push) | Decisão |
|---|---|---|---|
| [stripe/stripe-node](https://github.com/stripe/stripe-node) | MIT | 2026-12-16 | adotado com restrições |
| [mercadopago/sdk-nodejs](https://github.com/mercadopago/sdk-nodejs) | MIT | 2026-12-04 | adotado com restrições |

Pin: nenhum template instala SDK de pagamento ainda — o primeiro projeto
que usar fixa a versão exata no lockfile e registra o pin no ADR do
projeto antes do piloto; sem pin registrado, não usar. Taxas BR conferidas
em 2026-10-31 na ficha [`../pagamentos/stripe-mercado-pago.md`](../pagamentos/stripe-mercado-pago.md)
(Stripe cartão 3,99% + R$ 0,39, boleto R$ 3,45, Pix 1,19% só por convite;
Mercado Pago Pix 0,99%) — conferir de novo na revisão, taxa muda.

## Receita (uso permitido)

1. Regras gerais em [`../../engenharia/pagamentos.md`](../../engenharia/pagamentos.md):
   checkout hospedado primeiro (cartão nunca passa pelo nosso servidor,
   PCI SAQ A), valores em centavos, moeda `brl`.
2. Agentes só em modo de teste, com chave restrita; chave secreta e segredo
   de webhook só no servidor/cofre, nunca no repo ou no chat.
3. Webhook com verificação de assinatura (`Stripe-Signature` / `x-signature`
   do Mercado Pago), idempotência por `event.id`; o estado do pedido muda
   pelo webhook, nunca pelo redirect. Teste automático por evento tratado.
4. Pix: confirmar convite da Stripe para a empresa BR ou usar Mercado
   Pago — a escolha vai no ADR do projeto. Boleto é assíncrono (pendente,
   pago, vencido) e exige CPF/CNPJ do pagador: dado pessoal minimizado.
5. Piloto isolado em modo teste/sandbox com usuários e cartões de teste
   antes de qualquer cliente; MCP da Stripe (id `stripe-mcp`, em avaliação)
   não entra sem curadoria própria e chave de teste restrita.

## Segurança

Segredo fora do repo/chat; webhook assinado e idempotente; nenhuma chave
live em agente. A evidência aqui é metadados oficiais dos SDKs + decisão e
ficha já registradas — nenhuma integração de pagamento foi executada nesta
tarefa e nenhum custo foi assumido.
