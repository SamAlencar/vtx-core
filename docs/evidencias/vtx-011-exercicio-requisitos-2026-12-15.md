# VTX-011 — Exercício sintético de engenharia de requisitos (2026-12-15)

Evidência de fechamento da VTX-011. O documento operacional
`knowledge/processos/engenharia-de-requisitos.md` foi entregue pelo PR #216
(merge `fb33ac2d487487f9af89f98c346cf978f125821b`, com CI e revisão
independente no merge) e consta do `knowledge/INDEX.md`. Este exercício
aplica o documento de ponta a ponta a um caso fictício — agendamento de
consultas de uma clínica inventada — para demonstrar que o método é
executável como escrito, sem inventar requisito, fonte, métrica ou
aprovação real. Nenhum dado pessoal, cliente ou sistema real participa.

## 1. Registro mínimo (seção 9 do documento)

| ID | Tipo | Enunciado | Fonte | Prioridade | Critério de aceite | Verificação | Dependências | Estado |
|---|---|---|---|---|---|---|---|---|
| OBJ-001 | objetivo | Reduzir horários vagos por falta sem aviso | entrevista fictícia, 2026-12-15 | Must | falta sem aviso abaixo de 10% dos agendamentos no mês | análise do relatório mensal fictício | nenhuma | aprovado |
| HU-001 | história | Como paciente, quero ver só horários livres para não marcar em cima de outro | entrevista fictícia, 2026-12-15 | Must | cenário Gherkin da seção 2 passa | teste automatizado do cenário | REQ-F-001 | verificado |
| REQ-F-001 | funcional | Quando um horário estiver reservado, o sistema deve recusar nova reserva nele e sugerir os 3 horários livres mais próximos | entrevista fictícia, 2026-12-15 | Must | reserva duplicada recusada com 3 sugestões | teste (executa comportamento) | OBJ-001 | verificado |
| REQ-F-002 | funcional | Quando faltarem 24 horas para a consulta, o sistema deve enviar um lembrete ao paciente | entrevista fictícia, 2026-12-15 | Should | lembrete registrado 24 h antes, uma única vez | demonstração (observa operação) | OBJ-001 | implementado |
| REQ-NF-001 | não funcional | A listagem de horários livres deve responder em até 500 ms (p95) com 100 usuários simultâneos | oficina fictícia, 2026-12-15 | Must | p95 ≤ 500 ms na condição registrada | análise (compara medição com o limiar) | REQ-F-001 | aprovado |
| CON-001 | restrição | Somente ferramentas gratuitas; nenhum dado pessoal real no exercício | decisão registrada do projeto | Must | nenhuma dependência paga nem dado real | inspeção (examina artefato) | nenhuma | aprovado |
| ASM-001 | premissa | Pacientes aceitam lembrete por mensagem | hipótese sem prova, registrada como premissa | Could | validar com os primeiros usuários antes de promover | demonstração (observa operação) | REQ-F-002 | proposto |
| RISK-001 | risco | Lembrete duplicado irrita o paciente e gera cancelamento | análise fictícia, 2026-12-15 | Should | no máximo um lembrete por agendamento | teste (executa comportamento) | REQ-F-002 | em análise |

Regras exercitadas: IDs estáveis e nunca reutilizados; um enunciado por
item; fonte identificada ou hipótese declarada (ASM-001 permanece
`proposto`, não vira requisito silencioso); `implementado` (REQ-F-002)
não é declarado `verificado` sem evidência; estados só do ciclo de vida
do documento.

## 2. Critério de aceite em Gherkin (seção 3 do documento)

```gherkin
Cenário: horário já ocupado
  Dado que o horário 10h de 20/12 está reservado
  Quando o paciente tenta reservar 10h de 20/12
  Então o sistema recusa e sugere os 3 horários livres mais próximos
```

## 3. NFR mensurável (seção 11 do documento)

REQ-NF-001 registra contexto (listagem de horários livres), métrica e
limiar (p95 ≤ 500 ms), carga/condição (100 usuários simultâneos) e
método de medição (análise do relatório de carga versionado). Nenhum
adjetivo vago ("rápido", "fácil") aparece sem número.

## 4. Matriz de rastreabilidade (seção 10 do documento)

| Origem/objetivo | Requisito/HU | Issue | PR/entrega | Teste/evidência |
|---|---|---|---|---|
| OBJ-001 | HU-001 | issue fictícia #1 | entrega fictícia A | cenário Gherkin da seção 2 |
| OBJ-001 | REQ-F-001 | issue fictícia #1 | entrega fictícia A | teste de reserva duplicada |
| OBJ-001 | REQ-F-002 | issue fictícia #2 | entrega fictícia B | demonstração do lembrete (pendente de verificação) |
| OBJ-001 | REQ-NF-001 | issue fictícia #3 | — | análise de carga (a executar) |
| CON-001 | CON-001 | issue fictícia #1 | entrega fictícia A | inspeção das dependências |

Toda linha navega da fonte até a evidência; requisito sem entrega
(REQ-NF-001) fica visível como pendente, não disfarçado.

## 5. Verificação versus validação (seção 10 do documento)

- Validação: o conjunto representa a necessidade? OBJ-001 e HU-001 foram
  confirmados com a parte interessada fictícia antes da baseline.
- Verificação: cada requisito está escrito corretamente e a entrega o
  satisfaz? HU-001 e REQ-F-001 têm teste; REQ-F-002 está só
  `implementado`, aguardando demonstração para virar `verificado`.

## 6. Mudança de baseline (seção 12 do documento)

Pedido fictício: reduzir o lembrete de 24 h para 2 h. Registro: requisito
afetado REQ-F-002; motivo/fonte, pedido da recepção fictícia; antes/depois
sem sobrescrever o histórico; impacto em escopo, prazo, custo,
arquitetura, dados, segurança, testes e dependências avaliado (RISK-001
aumenta: menos tempo para remarcar); opções e recomendação registradas;
aprovação exigida pela governança antes de atualizar a baseline. Enquanto
não aprovada, a mudança permanece proposta e não entra silenciosamente no
desenvolvimento.

## 7. Checklist de qualidade (seção 11 do documento)

- [x] Uma necessidade por enunciado; sem conjunções escondendo requisitos independentes.
- [x] Termos definidos; sem adjetivos vagos sem número.
- [x] Condição, ator e resultado observável identificados.
- [x] Fonte, justificativa, prioridade e responsável identificados (ou hipótese declarada).
- [x] Critério de aceite verificável, inclusive exceções (horário ocupado).
- [x] Viabilidade e dependências analisadas; conflitos registrados (RISK-001).
- [x] Sem contradição com requisitos, restrições ou decisões aprovadas.
- [x] Método de verificação e evidência esperada definidos por requisito.
- [x] Impacto em dados pessoais, segurança, acessibilidade e operação avaliado (CON-001).

## Limites

Exercício sintético: demonstra que o documento é aplicável e consistente,
não que um projeto real o usou. Uso em projeto real, com PRD aprovado pelo
Samuel, acontece nas tarefas de fluxo de projeto que consomem este
documento; não é aceite da VTX-011. Sem A2, custo, conta nova, segredo,
dado pessoal ou publicação.
