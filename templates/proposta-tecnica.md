# Proposta técnica — estimativa e escopo

> VTX-261 · Template da parte técnica da proposta. Copiar este arquivo, substituir todos os campos entre `{{ }}` e apagar esta instrução e as notas de preenchimento antes de enviar.

## Fronteira deste documento

Este template cobre só a parte técnica, conforme a fronteira da F14: escopo, fora de escopo, prazo, premissas e estimativa em horas. Preço, condições comerciais, contrato e negociação ficam fora do `vtx-core` e fora deste documento; nenhum valor monetário entra aqui. A estimativa em horas é faixa de esforço técnico para comunicação externa, não compromisso de preço nem de data: o método interno segue [Estimativas e planejamento](../knowledge/gestao/estimativas.md) (itens P/M, classe de referência, faixa otimista a P85, sem story points), e as horas abaixo são a tradução dessa faixa, com as horas do Samuel contadas à parte.

## 1. Identificação

- Projeto: {{nome do projeto}}
- Cliente: {{nome ou "simulado"}}
- Data e versão da proposta técnica: {{data}} · v{{número}}
- Responsável técnico: {{nome}}
- Validade técnica desta estimativa: {{data ou condição que a invalida}}

## 2. Problema e objetivo

{{Problema em linguagem do cliente, sem jargão. O que muda quando o escopo abaixo estiver entregue, e como isso será percebido: métrica, comportamento ou decisão que passa a ser possível.}}

## 3. Escopo

Cada entregável tem critério de aceite verificável; entregável sem critério não entra na proposta.

| # | Entregável | O que inclui | Critério de aceite |
|---|---|---|---|
| 1 | {{entregável}} | {{inclui}} | {{como se demonstra que está pronto}} |
| 2 | {{entregável}} | {{inclui}} | {{como se demonstra que está pronto}} |

## 4. Fora de escopo

Listar explicitamente o que o cliente poderia supor incluído e não está. Item fora de escopo que virar necessidade entra por mudança de escopo (seção 9), com nova estimativa.

- {{não inclui, ex.: aplicativo móvel, migração de dados históricos, integração com sistema X}}
- {{não inclui}}

## 5. Premissas e dependências

A estimativa vale enquanto estas premissas forem verdadeiras. Premissa que cair move a faixa (seção 7) ou vira mudança de escopo.

| Premissa ou dependência | Quem fornece | Se não se confirmar |
|---|---|---|
| {{acesso, conta, dado, decisão ou material}} | {{cliente / VTX / terceiro}} | {{efeito na faixa ou no prazo}} |
| {{premissas de volume, usuários e ambiente}} | {{quem}} | {{efeito}} |

Decisões do cliente necessárias antes ou durante a execução, com o marco em que cada uma trava o trabalho:

- {{decisão}} — necessária até {{marco}}; sem ela, {{espera ou alternativa}}.

## 6. Abordagem e marcos

| Marco | Entregáveis | Demonstração ao cliente |
|---|---|---|
| {{marco 1}} | {{números da seção 3}} | {{o que o cliente vê e aprova}} |
| {{marco 2}} | {{números da seção 3}} | {{o que o cliente vê e aprova}} |

## 7. Estimativa em horas

Três pontos por entregável (otimista `a`, provável `m`, pessimista `b`), com PERT `E = (a + 4m + b) / 6` apenas para somar a faixa; o número comunicado é a faixa provável–pessimista, nunca um ponto só. Trabalho com histórico comparável usa a classe de referência do método interno em vez de três pontos, e a base usada fica registrada na última coluna. Arredonde o PERT de cada linha para uma casa decimal; o PERT total deve ser recalculado sobre as somas não arredondadas de `a`, `m` e `b`, não pela soma dos PERTs já arredondados. Horas são sempre positivas, com vírgula decimal (ex.: `6,3`); separador de milhar não entra na tabela. Número e nome de cada entregável são os mesmos na seção 3 e nesta tabela.

| # | Entregável | Otimista (h) | Provável (h) | Pessimista (h) | PERT (h) | Base da estimativa |
|---|---|---|---|---|---|---|
| 1 | {{entregável}} | {{a}} | {{m}} | {{b}} | {{E}} | {{comparável ou três pontos}} |
| 2 | {{entregável}} | {{a}} | {{m}} | {{b}} | {{E}} | {{comparável ou três pontos}} |
| | **Total de horas de execução** | **{{soma}}** | **{{soma}}** | **{{soma}}** | **{{soma}}** | |

- **Faixa comunicada:** {{provável}} a {{pessimista}} horas de execução técnica. O menor número exige: {{premissas e decisões sem espera}}.
- **Horas do Samuel (à parte):** {{faixa}} horas de decisões, revisões e homologação, contadas separadas das horas de execução.
- **Riscos que movem a faixa:** {{risco}} move {{entregável}} para perto do pessimista porque {{motivo}}.
- **Re-estimativa:** a faixa é revista a cada marco com o escopo vigente; escopo que cresce derruba prazo e faixa mesmo com ritmo estável.

## 8. Prazo

- **Faixa de prazo corrido:** {{otimista}} a {{P85}} após {{evento que destrava o início, ex.: premissas da seção 5 confirmadas}}.
- **Esperas incluídas:** {{decisões do cliente, acessos, terceiros}}; espera além do previsto desloca o prazo na mesma medida.
- **Data-alvo:** só é compromisso quando registrada no plano de base com aprovação; antes disso, é a faixa acima.

## 9. Mudança de escopo

Pedido fora da seção 3 ou premissa da seção 5 que não se confirma não é absorvido em silêncio: registra-se o pedido, estima-se o impacto em horas e prazo neste mesmo formato e só executa após aprovação registrada de quem decide pelo cliente e pela VTX.

## 10. Aceite por marco

- Cada marco da seção 6 é aceito contra os critérios da seção 3, em homologação com {{ambiente ou material de demonstração}}.
- Defeito é divergência do critério de aceite; pedido novo é mudança de escopo (seção 9).
- O aceite final registra entregáveis, critérios demonstrados e pendências nomeadas com responsável; pendência sem responsável não fecha o marco.

## 11. Checklist antes de enviar

- [ ] Nenhum campo `{{ }}` nem placeholder em outra grafia (`[A CONFIRMAR]`, `[preencher]`, `a preencher`, `TODO`, `<preencher>`) e nenhuma nota de preenchimento no texto enviado
- [ ] Todo entregável tem critério de aceite verificável, número e nome idênticos no escopo e na estimativa, e aparece em exatamente um marco
- [ ] Fora de escopo lista o que o cliente poderia supor incluído
- [ ] Premissas, dependências e decisões do cliente têm responsável e efeito se falharem
- [ ] Somar as colunas da estimativa e conferir o PERT de cada linha e do total
- [ ] Faixa comunicada, horas do Samuel e prazo estão separados e sem valor monetário em qualquer formato (símbolo, código de moeda, por extenso ou como preço/valor/custo/honorários/orçamento/cobrança/pagamento/tarifa/fatura/remuneração/a pagar/taxa/desconto/entrada/sinal/subtotal/montante/salário/comissão/multa/despesa/receita/aluguel/assinatura/anuidade/reembolso/saldo ou sinônimo em inglês, parcelado, à vista, recorrência por semana/mês/ano, em cripto ou fechamento coloquial com quantia, com qualquer separador)
- [ ] Riscos que movem a faixa estão nomeados, não embutidos em folga escondida

## 12. Registro de revisão

| Data | Quem revisou | Resultado |
|---|---|---|
| {{data}} | {{nome}} | {{aprovado / ajustes pedidos}} |
