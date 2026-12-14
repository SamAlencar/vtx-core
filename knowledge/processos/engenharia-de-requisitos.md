# Engenharia de requisitos

> VTX-011 · Fase F1 · Base de Conhecimento. Como a VTX descobre, escreve, valida e mantém requisitos. Vale para todos os fluxos (VTX-066 a 072). A entrevista com o cliente ([entrevista-cliente.md](fluxos/entrevista-cliente.md)) é a principal fonte de entrada; este documento cobre o que vem depois dela até o PRD aprovado e durante o projeto.

## 1. Conceitos
- **Requisito:** necessidade ou condição que o sistema deve atender, escrita de forma verificável (ISO/IEC/IEEE 29148).
- **Níveis:** *negócio* (por que o projeto existe, metas e métricas) → *usuário* (o que cada perfil precisa fazer) → *sistema* (comportamento e qualidades do software).
- **Funcional:** o que o sistema faz (ex.: "agendar consulta").
- **Não funcional (atributo de qualidade):** como faz: desempenho, segurança, usabilidade, disponibilidade, manutenibilidade etc. Usar as características da ISO/IEC 25010 como lista de verificação.
- **Restrição:** decisão já tomada que limita a solução (prazo, orçamento, stack, LGPD, só ferramentas gratuitas).
- **Premissa:** algo tido como verdadeiro sem prova; vira risco se falhar.
- **Critério de aceite:** condição objetiva que diz se uma história está pronta.
- **Rastreabilidade:** ligação objetivo → requisito → issue/PR → teste.

## 2. Atividades (ciclo contínuo)

| # | Atividade | Dono | Entrada | Saída |
|---|---|---|---|---|
| 1 | Elicitação | Produto (+ Orquestrador) | Ficha de triagem, entrevista, documentos e sistemas existentes | Notas brutas, glossário inicial |
| 2 | Análise | Produto + Arquiteto | Notas | Requisitos classificados, conflitos e lacunas listados, prioridade (MoSCoW) |
| 3 | Especificação | Produto | Requisitos analisados | PRD + histórias com critérios de aceite + NFRs mensuráveis |
| 4 | Validação | QA + Arquiteto, depois Samuel | PRD | PRD revisado; **aprovação do Samuel (escopo)** |
| 5 | Gestão | Orquestrador | PRD aprovado, pedidos de mudança | PRD versionado, registro de mudanças, rastreabilidade |

Técnicas de elicitação por situação: entrevista (padrão), análise de documentos e do sistema atual (manutenção), observação de tela/gravação do processo, protótipo de baixa fidelidade (quando o cliente "só sabe quando vê"), oficina tipo Lean Inception (vários interessados).

## 3. Como escrever

**História de usuário** (Cohn), com critérios INVEST (independente, negociável, valiosa, estimável, pequena, testável):
```text
Como <perfil>, quero <ação> para <benefício>.
```

**Critérios de aceite** em Gherkin (viram teste automatizado pelo QA). Modelo completo para copiar, com INVEST e exemplo: [história de usuário](../templates/historia-de-usuario.md).
```gherkin
Cenário: horário já ocupado
  Dado que o horário 10h de 20/11 está reservado
  Quando o paciente tenta reservar 10h de 20/11
  Então o sistema recusa e sugere os 3 horários livres mais próximos
```

**Requisito de sistema** no padrão EARS (frases curtas e sem ambiguidade):
- Ubíquo: "O sistema deve registrar data e autor de cada alteração no agendamento."
- Por evento: "Quando um agendamento for cancelado, o sistema deve notificar o profissional em até 1 minuto."
- Indesejado: "Se o pagamento falhar, então o sistema deve manter a reserva por 15 minutos."

**Não funcionais sempre com número e forma de medir** (nada de "rápido" ou "seguro"):
"95% das buscas respondem em até 500 ms com 100 usuários simultâneos (teste de carga k6)."

**Boas qualidades de um requisito** (29148): necessário, sem ambiguidade, verificável, viável, consistente, completo e rastreável. Palavras proibidas sem número: *rápido, fácil, intuitivo, flexível, robusto, etc., e/ou, adequado*.

## 4. Estrutura mínima do PRD
1. Contexto e problema · 2. Objetivos e métricas de sucesso · 3. Perfis de usuário · 4. Escopo (dentro / fora) · 5. Histórias com critérios de aceite, priorizadas (MoSCoW) · 6. Requisitos não funcionais (checklist ISO 25010) · 7. Restrições e premissas · 8. Dados pessoais tratados e base legal (LGPD) · 9. Riscos e dúvidas em aberto · 10. Glossário · 11. Histórico de versões.

Salvar em `docs/produto/PRD.md` no repositório do projeto. Um PRD por projeto; histórias grandes viram épicos com histórias filhas.

## 5. Regras específicas para agentes
- **Não inventar requisito.** Lacuna vira pergunta registrada em "Dúvidas em aberto", nunca suposição silenciosa. Toda afirmação do PRD cita a fonte (trecho da entrevista, documento, decisão do Samuel).
- **Separar fato de sugestão.** Ideias do agente vão marcadas como *proposta* até o cliente aceitar.
- **Revisão cruzada.** Quem escreve (Produto) não valida sozinho: QA verifica testabilidade, Arquiteto verifica viabilidade e NFRs.
- **Contexto enxuto.** O agente de implementação recebe só a história, os critérios e os NFRs que a afetam, não o PRD inteiro.
- **Rastreabilidade leve:** cada issue cita o id da história (ex.: `HU-07`); cada PR cita a issue; cada teste de aceite leva o id no nome.

## 6. Gestão de mudanças
1. Pedido novo entra como item no PRD com status *proposto*.
2. Produto avalia impacto (escopo, prazo, arquitetura, custo); Arquiteto opina se mexe em decisão registrada (ADR).
3. Mudança de escopo ou prazo → **aprovação do Samuel**; ajuste de detalhe dentro do escopo → Produto decide e registra.
4. Atualizar versão do PRD e histórico; avisar os agentes afetados pela passagem padrão (SOP).

## 7. Exemplo curto
Entrevista do sistema de agendamento: cliente diz "o sistema tem que ser rápido e não deixar marcar em cima". Produto escreve `HU-03 Como paciente, quero ver só horários livres para não ter conflito`, com o cenário Gherkin acima, e o NFR "listagem de horários em até 500 ms (p95)". A dúvida "pode haver encaixe de urgência?" fica em aberto e vai para o cliente. QA confirma que o critério é testável; Samuel aprova o escopo v1.0.

## 8. Checklist
- [ ] Objetivos de negócio com métrica de sucesso
- [ ] Perfis de usuário definidos
- [ ] Escopo dentro / fora explícito
- [ ] Toda história com critério de aceite testável (Gherkin)
- [ ] NFRs com número e forma de medir (revisados contra ISO 25010)
- [ ] Restrições, premissas e dados pessoais (LGPD) registrados
- [ ] Nenhuma suposição sem fonte; dúvidas em aberto listadas
- [ ] Revisado por QA e Arquiteto; aprovado pelo Samuel
- [ ] PRD versionado; issues citam os ids das histórias

## Fontes
- ISO/IEC/IEEE 29148:2018, *Requirements engineering*: https://www.iso.org/standard/72089.html
- IEEE Computer Society, *SWEBOK Guide v4.0* (2024), cap. Software Requirements: https://www.computer.org/education/bodies-of-knowledge/software-engineering
- IREB, *CPRE Foundation Level* (sílabo): https://www.ireb.org/en/cpre/foundation/
- Wiegers, K.; Beatty, J. *Software Requirements*, 3ª ed. (2013).
- Cohn, M. *User Stories Applied* (2004).
- Wake, B. *INVEST in Good Stories* (2003): https://xp123.com/invest-in-good-stories-and-smart-tasks/
- Mavin, A. et al. *EARS: Easy Approach to Requirements Syntax* (2009): https://alistairmavin.com/ears/
- Cucumber, *Gherkin Reference*: https://cucumber.io/docs/gherkin/reference/
- ISO/IEC 25010:2023, *Product quality model*: https://www.iso.org/standard/78176.html
- Lei 13.709/2018 (LGPD): https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm


## 9. Identificação, estado e registro de requisitos

Cada requisito deve ter um identificador estável, único no projeto e nunca reutilizado:

- OBJ-001: objetivo de negócio;
- REQ-F-001: requisito funcional;
- REQ-NF-001: requisito não funcional;
- CON-001: restrição;
- ASM-001: premissa;
- RISK-001: risco;
- HU-001: história de usuário.

O identificador permanece estável quando o texto é refinado. Se o significado mudar materialmente, criar nova versão ou novo requisito e registrar a substituição; não reciclar IDs.

**Ciclo de vida:** proposto → em análise → aprovado → implementado → verificado. Estados terminais/alternativos: rejeitado, substituído e cancelado. Um requisito aprovado não pode ser alterado silenciosamente. Implementado significa que existe uma entrega associada; verificado exige evidência de que os critérios foram satisfeitos.

**Registro mínimo por requisito:**

| Campo | Regra |
|---|---|
| ID e tipo | Identificador estável e categoria |
| Enunciado | Uma obrigação/necessidade por item, sem solução prematura |
| Fonte | Pessoa, entrevista, documento, sistema ou decisão, com data/localização |
| Justificativa | Problema ou objetivo que o requisito atende |
| Prioridade | MoSCoW, com justificativa e responsável pela priorização |
| Critério de aceite | Resultado observável e verificável |
| Verificação | Teste, inspeção, análise ou demonstração; indicar evidência |
| Dependências | IDs relacionados, ou “nenhuma” |
| Estado e versão | Estado atual, responsável e histórico de alteração |

Não inventar fontes, datas, métricas, aprovações ou evidências. Se a origem não estiver confirmada, registrar como hipótese e manter o requisito no estado proposto.

## 10. Verificação, validação e rastreabilidade

**Verificação** pergunta se o requisito está escrito corretamente e se a implementação o satisfaz. **Validação** pergunta se o conjunto de requisitos representa a necessidade real e o escopo aprovado. São atividades distintas:

1. Produto confirma origem, valor, prioridade e entendimento com as partes interessadas.
2. QA verifica atomicidade, clareza, testabilidade e cobertura dos critérios.
3. Arquiteto verifica viabilidade, interfaces, dados, segurança, atributos de qualidade e impactos.
4. O responsável pelo escopo aprova a baseline; mudança de escopo segue a regra de aprovação da seção 6.
5. Na entrega, QA registra o método e a evidência da verificação. “Implementado” não é sinônimo de “verificado”.

Manter uma matriz simples de rastreabilidade:

| Origem/objetivo | Requisito/HU | Issue | PR/entrega | Teste/evidência |
|---|---|---|---|---|
| Entrevista/documento/decisão identificada | OBJ, REQ ou HU | Issue correspondente | PR que implementa | Teste ou evidência de inspeção |

Toda linha deve permitir navegar da fonte até a evidência. Requisitos sem implementação ficam visíveis como pendentes; código sem requisito ou decisão associada deve ser justificado como trabalho técnico, correção ou débito, não disfarçado como requisito do cliente.

**Métodos de verificação:** teste (executa comportamento), inspeção (examina artefato), análise (compara cálculo/modelo/limite) e demonstração (observa operação). Escolher o método capaz de provar o critério; não usar “revisado” como evidência genérica.

## 11. Checklist de qualidade e atributos não funcionais

Antes de aprovar um requisito, verificar:

- [ ] Uma necessidade por enunciado; sem conjunções que escondam requisitos independentes.
- [ ] Termos definidos no glossário; sem adjetivos subjetivos ou palavras vagas.
- [ ] Condição, ator e resultado observável identificados quando aplicável.
- [ ] Fonte, justificativa, prioridade e responsável identificados.
- [ ] Critério de aceite verificável, inclusive para exceções e limites relevantes.
- [ ] Viabilidade e dependências analisadas; conflitos resolvidos ou registrados.
- [ ] Sem contradição com requisitos, restrições ou decisões aprovadas.
- [ ] Método de verificação e evidência esperada definidos.
- [ ] Impacto em dados pessoais, segurança, acessibilidade e operação avaliado.

Para cada atributo de qualidade relevante, registrar **contexto, métrica, limiar, carga/condição e método de medição**. Não preencher um catálogo inteiro por formalidade: justificar “não aplicável” ou “não crítico” quando o atributo não se aplicar ao produto.

Considerar, conforme o contexto, adequação funcional, eficiência de desempenho, compatibilidade, capacidade de interação, confiabilidade, segurança, manutenibilidade, flexibilidade e segurança operacional (safety), conforme o modelo de qualidade da ISO/IEC 25010:2023. Para cada atributo aplicável, converter a necessidade em cenário mensurável. Exemplo:

- **Contexto:** API de consulta sob carga representativa de produção.
- **Métrica/limiar:** p95 ≤ 500 ms, com 100 usuários simultâneos.
- **Condição:** conjunto de dados e ambiente de teste registrados.
- **Verificação:** teste de carga versionado; relatório anexado à issue/PR.

Para segurança e privacidade, identificar ativos, atores, limites de confiança, dados tratados, finalidade/base legal, retenção, acesso, auditoria e resposta a falhas. Requisitos legais/regulatórios devem citar a fonte aplicável e ser validados por pessoa competente; o agente não declara conformidade jurídica por inferência.

## 12. Controle de mudanças e baseline

A baseline é o conjunto de requisitos aprovados para uma versão/escopo. Toda mudança posterior registra:

1. requisito afetado e motivo/fonte da solicitação;
2. comparação antes/depois, sem sobrescrever o histórico;
3. impacto em escopo, prazo, custo, arquitetura, dados, segurança, testes e dependências;
4. opções e recomendação, com incertezas explícitas;
5. aprovação exigida pela governança antes de atualizar a baseline;
6. atualização de histórias, issues, testes e matriz de rastreabilidade.

Mudança não aprovada permanece proposta e não entra silenciosamente no desenvolvimento. Correções editoriais que não alterem significado podem ser registradas como revisão sem nova aprovação de escopo.
