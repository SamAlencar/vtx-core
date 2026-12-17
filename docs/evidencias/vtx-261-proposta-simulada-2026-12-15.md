# VTX-261 — proposta técnica simulada com o template

> Evidência de uso do template `templates/proposta-tecnica.md` numa proposta simulada, em 2026-12-15, sobre a main `29cbfa93`. Cliente, projeto e números são fictícios e servem só para exercitar o template; nenhum dado pessoal, preço ou condição comercial entra aqui. O pacote é encaminhado para revisão independente no PR; essa revisão ocorre no fluxo do PR e não é pré-condição para sua abertura.

## Proposta simulada preenchida

### 1. Identificação

- Projeto: portal de agendamento de serviços (simulado)
- Cliente: empresa fictícia de serviços locais (simulado)
- Data e versão da proposta técnica: 2026-12-15 · v1
- Responsável técnico: VTX
- Validade técnica desta estimativa: até a confirmação das premissas da seção 5 ou mudança do escopo da seção 3

### 2. Problema e objetivo

Hoje o agendamento é feito por mensagens avulsas, sem visão única de horários livres, o que gera conflito de horário e retrabalho de confirmação. Com o escopo abaixo, o cliente final agenda num portal, o prestador vê a agenda do dia num painel e conflitos são impedidos pela regra do sistema, não pela atenção de quem atende.

### 3. Escopo

| # | Entregável | O que inclui | Critério de aceite |
|---|---|---|---|
| 1 | Descoberta e desenho técnico | Regras de agenda, perfis e desenho das telas | Documento de regras aprovado e telas navegáveis dos fluxos principais |
| 2 | Cadastro e autenticação | Cadastro de prestador e cliente, login e recuperação de acesso | Usuário novo se cadastra, entra e recupera o acesso em homologação |
| 3 | Agendamento | Horários livres, reserva, cancelamento e regra de conflito | Dois agendamentos no mesmo horário: o segundo é recusado com mensagem clara |
| 4 | Painel administrativo | Agenda do dia, lista de agendamentos e bloqueio de horário | Prestador bloqueia um horário e ele some das opções do portal |
| 5 | Notificações por e-mail | Confirmação e lembrete de agendamento | Agendar dispara confirmação; lembrete sai na véspera em homologação |
| 6 | Testes, homologação e entrega | Testes dos fluxos, ambiente de homologação e roteiro de aceite | Roteiro de aceite executado sem defeito bloqueante aberto |

### 4. Fora de escopo

- Aplicativo móvel nativo; o portal é web responsivo.
- Pagamento online e emissão de nota fiscal.
- Migração de agendamentos históricos de planilhas ou mensagens.
- Integração com agenda externa (Google Calendar ou similar) nesta versão.

### 5. Premissas e dependências

| Premissa ou dependência | Quem fornece | Se não se confirmar |
|---|---|---|
| Regras de horário e cancelamento decididas na descoberta | Cliente | Entregável 3 vai para perto do pessimista |
| Conta de envio de e-mail transacional disponível | Cliente | Entregável 5 espera; prazo desloca na mesma medida |
| Um prestador e uma unidade; sem múltiplas filiais | Cliente | Múltiplas unidades viram mudança de escopo |
| Textos e identidade visual básicos fornecidos | Cliente | Portal sai com textos provisórios e ajuste posterior estimado à parte |

Decisões do cliente necessárias:

- Regras de cancelamento e antecedência mínima — necessárias até o fim do marco 1; sem elas, o entregável 3 não começa.
- Quem homologa cada marco — necessário antes do marco 2; sem homologador nomeado, o aceite espera.

### 6. Abordagem e marcos

| Marco | Entregáveis | Demonstração ao cliente |
|---|---|---|
| Marco 1 — desenho aprovado | 1 | Regras e telas navegáveis aprovadas |
| Marco 2 — agendamento funcionando | 2, 3, 4 | Agendar, conflitar, cancelar e bloquear em homologação |
| Marco 3 — entrega | 5, 6 | Notificações e roteiro de aceite completo |

### 7. Estimativa em horas

| # | Entregável | Otimista (h) | Provável (h) | Pessimista (h) | PERT (h) | Base da estimativa |
|---|---|---|---|---|---|---|
| 1 | Descoberta e desenho técnico | 4 | 6 | 10 | 6,3 | Três pontos; regras ainda não decididas |
| 2 | Cadastro e autenticação | 8 | 12 | 20 | 12,7 | Três pontos; recuperação de acesso e validação de entrada movem a faixa |
| 3 | Agendamento | 12 | 18 | 30 | 19,0 | Três pontos; regra de conflito é o risco central |
| 4 | Painel administrativo | 8 | 12 | 18 | 12,3 | Três pontos; filtros e bloqueio concorrente ainda não foram exercitados |
| 5 | Notificações por e-mail | 4 | 6 | 10 | 6,3 | Três pontos; configuração do remetente e entrega na homologação |
| 6 | Testes, homologação e entrega | 6 | 8 | 12 | 8,3 | Três pontos; correções após homologação podem ampliar a rodada |
| | **Total de horas de execução** | **42** | **62** | **100** | **65,0** | |

- **Faixa comunicada:** 62 a 100 horas de execução técnica. O menor número exige regras decididas no marco 1, conta de e-mail disponível e homologação sem espera longa.
- **Horas do Samuel (à parte):** 3 a 5 horas de decisões, revisões de marco e homologação final, contadas separadas das horas de execução.
- **Riscos que movem a faixa:** regra de conflito com exceções não previstas move o entregável 3 para perto do pessimista; conta de e-mail indisponível trava o entregável 5 sem consumir horas, mas desloca o prazo.
- **Re-estimativa:** a faixa é revista a cada marco com o escopo vigente.

### 8. Prazo

- **Faixa de prazo corrido:** 3 a 5 semanas após as premissas da seção 5 confirmadas e o marco 1 aprovado.
- **Esperas incluídas:** decisão das regras no marco 1 e homologação de cada marco em até 3 dias úteis; espera além disso desloca o prazo na mesma medida.
- **Data-alvo:** só vira compromisso registrada no plano de base com aprovação; antes disso vale a faixa acima.

### 9. Mudança de escopo

Pedido fora da seção 3 (por exemplo, pagamento online ou múltiplas unidades) é registrado, estimado neste mesmo formato e só executado após aprovação registrada.

### 10. Aceite por marco

- Cada marco é aceito contra os critérios da seção 3, em homologação.
- Defeito é divergência do critério; pedido novo é mudança de escopo.
- O aceite final registra entregáveis demonstrados e pendências nomeadas com responsável.

### 11. Checklist antes de enviar

Conferido nesta simulação: nenhum campo de preenchimento restante na proposta acima; todo entregável tem critério, estimativa e marco; fora de escopo explícito; premissas com responsável e efeito; colunas somadas e PERT conferido por teste automatizado; faixa, horas do Samuel e prazo separados e sem valor monetário; riscos nomeados.

### 12. Registro de revisão

| Data | Quem revisou | Resultado |
|---|---|---|
| 2026-12-15 | Produtor VTX (simulação) | Template exercitado de ponta a ponta; encaminhado para revisão independente no PR |

## O que esta evidência demonstra e o que falta

Demonstra: o template foi usado numa proposta simulada completa, com escopo, fora de escopo, premissas, prazo e estimativa em horas. Os PERTs por linha são arredondados individualmente; o PERT total (65,0 h) é calculado sobre os totais 42/62/100, evitando erro por soma de arredondamentos intermediários. Os testes verificam os dois níveis (`tests/test_proposta_tecnica.py`). A VTX-261 permanece `em andamento` até a revisão independente no PR; essa revisão não bloqueia a abertura. A calibração do método de estimativa contra prazo real é a VTX-030, dependência declarada e fora deste pacote.
