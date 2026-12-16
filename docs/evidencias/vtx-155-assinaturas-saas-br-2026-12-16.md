# VTX-155 — evidência de fechamento (2026-12-16)

Base: `main` `025e7a14ac569f8dc908ac7854ff098c3b60895a` (74 pendentes; largada em `f4e648d7`/75, ressincronizada após o merge da VTX-151),
conferida pela API. Dependência VTX-106 concluída. Sem PR aberto da tarefa
e disjunta dos PRs abertos e dos produtores registrados no estado.

## Aceite e evidência

| Item do aceite (mestre) | Evidência |
|---|---|
| Estende `knowledge/engenharia/pagamentos.md` | `knowledge/engenharia/assinaturas-saas-br.md` referencia e estende o padrão (checkout hospedado, centavos/BRL, webhook manda no estado) |
| Free/Pro/Premium | Tabela de planos no documento e `PLANOS` em `core/assinaturas.py`; teste `test_planos_free_pro_premium` |
| Compra de créditos extras | Pacotes fechados `PACOTES_CREDITOS`, crédito só via evento confirmado, sem expiração na virada; testes de compra, valor divergente, consumo ciclo→extras e renovação |
| Pix recorrente | Seção 3 do documento (autorização do pagador, cartão alternativo, boleto só avulso) e fluxo falha→carência→regularização/suspensão testado |
| Webhooks verificados | HMAC com janela de 5 min, idempotência por `event_id`, fora de ordem ignorado; testes de assinado, duplicado, adulterado, expirado e fora de ordem |
| Só modo de teste | Tudo sintético: nenhum gateway, conta, chave, dado pessoal, custo ou dinheiro real; segredo de teste montado em tempo de execução |

Casos adicionais fechados no modelo: cancelamento até o fim do ciclo pago
com volta ao Free, downgrade agendado valendo no próximo ciclo e reembolso
revogando créditos não consumidos com saldo devedor bloqueando consumo —
todos com teste em `tests/test_assinaturas_saas_br.py`.

## Limites nomeados (fora do aceite)

- Escolha do gateway (Asaas preferido pelo Samuel, Stripe principal hoje)
  fica para o ADR do projeto; a ficha do Asaas no radar entra quando o ADR
  abrir. Conta, contrato, taxas, modo live e dinheiro real são do Samuel.
- A idempotência em memória do modelo é ilustrativa: a garantia real é a
  constraint de unicidade de `event_id` na persistência do projeto, com RLS
  por dono/organização (checklist na seção 6 do documento).
- Nota fiscal, tributação e cobrança real não foram exercitados nem
  declarados.
- Registro em `knowledge/catalogo.yaml` fica na fila de curadoria da
  VTX-300: o documento entra no INDEX (109) e os testes de catálogo nomeiam
  o segundo documento sem registro, sem reescrever contagens/matriz da
  VTX-300.
- ROADMAP somente pelo gerador oficial `scripts/gerar_roadmap.py`; o
  produtor não executou código de clone local, então a regeneração/paridade
  é pendência formal nomeada para a revisão, como nos pacotes recentes.

Produtor não mescla o próprio PR; merge só após revisão independente, CI
verde na HEAD final exata e merge sequencial da coordenação.
