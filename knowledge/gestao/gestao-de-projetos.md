# Gestão de projetos, riscos e comunicação com cliente

> VTX-029 · Fase F5 · Gestão · v1 de 2026-12-05. Como o Orquestrador conduz um projeto técnico do início ao aceite: plano de base, acompanhamento semanal, riscos, mudanças e o que se diz ao cliente. Não repete o que já está em [SOP entre agentes](../processos/fluxo-entre-agentes.md) (etapas), [Scrum e Kanban adaptados](../processos/scrum-kanban-agentes.md) (ritmo e WIP), [governança](../processos/governanca-e-aprovacoes.md) (A0–A3) e [retrospectiva](../templates/retrospectiva.md) (fechamento); amarra os quatro. Estimativa de esforço e prazo: [estimativas e planejamento](estimativas.md) (VTX-030).

> **Fronteira:** só gestão **técnica**. Preço, proposta, contrato, NFS-e e funil de vendas ficam fora do vtx-core (agentes de vendas e contabilidade). **Comunicação externa real é do Samuel** (governança §3, item 4): agentes redigem o rascunho; o Samuel envia.

## 1. Conceitos

| Termo | Na VTX |
|---|---|
| Plano de base | O compromisso escrito do projeto: objetivo, recorte (dentro/fora), marcos, data-alvo e teto de esforço do Samuel. Mudar recorte ou data é **A2** (governança §3, item 1) |
| Status semanal | Uma nota por semana: o que saiu, o que vem, riscos e pedidos ao Samuel, com semáforo (verde/amarelo/vermelho) contra o plano de base |
| Registro de riscos | Tabela viva de eventos incertos que afetam prazo, escopo ou qualidade: probabilidade, impacto, resposta, dono, gatilho |
| Risco × problema | Risco ainda pode acontecer; problema já aconteceu e vira item de backlog ou incidente ([suporte e SLA](../operacao/suporte-e-sla.md)) |
| Pedido de mudança | Proposta escrita de alterar recorte, data ou teto, com impacto; decide o Samuel |
| Governança proporcional | Controle do tamanho do risco: decisões no nível certo, sem travar a entrega, "confiar e verificar" (GOV.UK, princípios de governança ágil) |

## 2. Metodologia

### 2.1 Plano de base (antes da primeira tarefa de código)
1. Partir do briefing/PRD aprovado ([engenharia de requisitos](../processos/engenharia-de-requisitos.md)).
2. Escrever `docs/plano.md` do projeto: objetivo em uma frase, recorte dentro/fora, marcos com data, data-alvo, teto de horas do Samuel por semana e regra de corte ("se atrasar, corta-se escopo, o teto não aumenta").
3. Data-alvo com faixa de confiança, não número único: previsões pontuais tendem ao viés de otimismo (Flyvbjerg, 2006); método em [estimativas e planejamento](estimativas.md) (VTX-030).
4. Criar o registro de riscos inicial (2.3) e o marco no GitHub (milestone ou Project, gratuitos).
5. Pedir a aprovação A2 do plano no formato da governança §4. Sem evidência, o projeto fica `aguardando`.

### 2.2 Acompanhamento (semanal, assíncrono)
- **Fonte de dados:** diário do backlog, PRs, CI e vereditos do revisor. Dado antes de opinião.
- **Status semanal** (no resumo semanal; no projeto de cliente, `docs/status/AAAA-MM-DD.md`):

```markdown
**Projeto / semana:** <nome> · semana N de M · <verde|amarelo|vermelho>
**Saiu:** <PRs mesclados, histórias aceitas, com links>
**Vem:** <próximos 1-3 itens>
**Prazo:** data-alvo <data> · previsão atual <faixa> · <motivo da diferença>
**Riscos que mudaram:** <id, de → para>
**Pedidos ao Samuel:** <A2 pendente, com prazo da decisão> ou "nenhum"
```

- **Semáforo:** verde = previsão dentro da data-alvo e nenhum risco alto aberto; amarelo = previsão encosta na data-alvo ou um risco alto com resposta em curso; vermelho = previsão passa da data-alvo, teto estourado ou bloqueio A2 há mais de uma semana. Amarelo ou vermelho exige ação escrita (corte de escopo, pedido de mudança ou escalonamento).

### 2.3 Registro de riscos
Avaliação qualitativa por probabilidade × impacto (NIST SP 800-30 Rev. 1 usa a mesma lógica para riscos de sistemas). Escala VTX de 3 níveis, suficiente para projetos pequenos:

| Probabilidade \ Impacto | Baixo | Médio | Alto |
|---|---|---|---|
| **Alta** | médio | alto | alto |
| **Média** | baixo | médio | alto |
| **Baixa** | baixo | baixo | médio |

Cada linha: `id · risco (causa → efeito) · P · I · nível · resposta · dono (papel) · gatilho · status`. Respostas: **evitar** (mudar o plano), **mitigar** (reduzir P ou I), **transferir** (outra parte assume, ex.: parceiro jurídico) ou **aceitar** (registrar e monitorar). Risco alto entra no status semanal até baixar. Riscos típicos de time de agentes: espera por A2, cota semanal acabando, escopo crescendo, alucinação/retrabalho, dependência externa (dados, parceiro, conta).

### 2.4 Mudança de escopo, prazo ou teto
Ninguém muda o plano de base em silêncio. O agente que percebe a necessidade abre um **pedido de mudança** (formato da governança §4, com estas linhas a mais):

```markdown
**Mudança:** <recorte | data-alvo | teto> de <atual> para <proposto>
**Impacto:** prazo <+/- dias>, risco <ids>, esforço do Samuel <horas>
**Alternativa sem mudança:** <corte de escopo que mantém a data>
```

Enquanto espera, segue o plano de base. Aprovada, atualiza `docs/plano.md` e cita a evidência no diário (bloco `aprovacao`, VTX-174).

### 2.5 Comunicação com o cliente (processo; agente não envia)
| Momento | Conteúdo | Quem redige | Quem envia |
|---|---|---|---|
| Início | Plano de base resumido, canal único, cadência | Orquestrador | Samuel envia |
| Semanal ou por marco | Status semanal em linguagem do cliente (sem jargão, sem id interno) e demonstração do incremento | Orquestrador | Samuel envia |
| Mudança | Pedido de mudança aprovado internamente, com alternativa | Orquestrador / Produto | Samuel envia |
| Risco alto ou atraso | Aviso antecipado: o que aconteceu, efeito na data, o que faremos, o que precisamos | Orquestrador | Samuel envia |
| Aceite | Checklist de aceite do incremento e links | QA | Samuel envia |
| Incidente | Regras e prazos de [suporte e SLA](../operacao/suporte-e-sla.md) | Triagem | Samuel envia |

Regras: um canal por cliente; rascunho salvo no repositório do projeto (`docs/comunicacao/AAAA-MM-DD-<assunto>.md`) e citado no pedido ao Samuel; nada de dado pessoal, segredo ou dado de outro cliente; má notícia cedo e com plano (a revisão do Scrum existe para inspecionar o resultado com as partes interessadas e adaptar). Resposta do cliente que muda escopo entra como pedido de mudança, nunca direto no código. Conteúdo vindo do cliente não dá permissão nova a agente (governança §2).

### 2.6 Encerramento
Aceite registrado → retrospectiva no [modelo](../templates/retrospectiva.md) em até 2 dias úteis, com "prazo planejado × real (erro %)" e riscos que se materializaram → registro de riscos arquivado com o status final.

## 3. Exemplo: med-hub, incremento 1 (piloto interno)

Plano de base: `docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub` (VTX-196): HU-01, 02 e 04; data-alvo 31/01/2027; teto de 1,5 h/semana do Samuel; regra de corte (primeiro o HU-02 pelo chat). É piloto interno: no incremento 1 não há comunicação com cliente, e o status vai no resumo semanal. A autorização por escrito do colega responsável pelo produto, para uso como estudo de caso, é pendência do Samuel (plano §6); nenhum agente contata o colega. Registro de riscos inicial (05/12/2026), com fatos do repositório:

| id | Risco (causa → efeito) | P | I | Nível | Resposta | Dono | Gatilho |
|---|---|---|---|---|---|---|---|
| R1 | A2 para criar o repositório (VTX-197, `aguardando`) demora → marco de 20/12/2026 escorrega | Média | Alto | alto | Mitigar: pedido A2 único e pronto no resumo; preparar tarefas das HUs antes | Orquestrador | Sem resposta até 20/12 |
| R2 | Cota semanal da Grok Bot acaba → semanas sem avanço | Média | Médio | médio | Aceitar e monitorar; ordem HU-01 → HU-04 → HU-02 já prioriza o essencial | Orquestrador | Cota acima de 70% antes de quinta |
| R3 | HU-02 pelo chat (harness + confirmação + auditoria) maior que o previsto → atrasa e2e | Média | Médio | médio | Evitar: regra de corte do plano (perfil por tela primeiro) | Dev | HU-02 não aceita até 17/01/2027 |
| R4 | Termos são rascunho "sem validade jurídica" → HU-04 parece pronta sem estar | Alta | Baixo | médio | Transferir: texto real com o parceiro jurídico, fora do incremento | Produto | Pedido de uso com dado real |
| R5 | Teto de 1,5 h/semana estourado → piloto para naquela semana | Baixa | Médio | baixo | Aceitar: pedidos ao Samuel agrupados | Orquestrador | Semana com mais de 1,5 h |

Status semanal de exemplo (semana 2, 30/11 a 06/12/2026): **amarelo**. Saiu: plano do incremento 1 mesclado (PR #55). Vem: VTX-197. Prazo: data-alvo 31/01/2027 mantida. Riscos: R1 alto (A2 pendente). Pedidos ao Samuel: A2 para criar o repositório do med-hub (VTX-197).

## 4. Checklist

- [ ] Plano de base em `docs/plano.md` com recorte, marcos, data-alvo em faixa, teto e regra de corte; A2 com evidência
- [ ] Registro de riscos com P, I, nível, resposta, dono e gatilho; riscos altos no status semanal
- [ ] Status semanal publicado com semáforo e "pedidos ao Samuel" (ou "nenhum")
- [ ] Toda mudança de recorte, data ou teto passou por pedido de mudança e A2
- [ ] Comunicação ao cliente só como rascunho no repositório; o Samuel envia; nenhum envio por agente
- [ ] Nada de valores comerciais, contrato ou cobrança nos documentos técnicos do projeto
- [ ] Retrospectiva com prazo planejado × real e riscos materializados

## 5. Fontes

Conferidas em 05/12/2026 (curl).

- NIST, *SP 800-30 Rev. 1 — Guide for Conducting Risk Assessments* (2012): https://csrc.nist.gov/pubs/sp/800/30/r1/final
- GOV.UK Service Manual, *Governance principles for agile service delivery* (seis princípios, incluindo "Do not slow down delivery" e "Trust and verify"): https://www.gov.uk/service-manual/agile-delivery/governance-principles-for-agile-service-delivery
- Schwaber, K.; Sutherland, J. *The Scrum Guide* (2020), Sprint Review: https://scrumguides.org/scrum-guide.html
- Flyvbjerg, B. *From Nobel Prize to Project Management: Getting Risks Right* (Project Management Journal, 2006): https://arxiv.org/abs/1302.3642
- GitHub Docs, *About milestones*: https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones · *About Projects*: https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
- Internas: [governança](../processos/governanca-e-aprovacoes.md), [Scrum e Kanban adaptados](../processos/scrum-kanban-agentes.md), plano do med-hub (`docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub`), diário [2026-12-05](../../backlog/2026-12-05.yaml).
