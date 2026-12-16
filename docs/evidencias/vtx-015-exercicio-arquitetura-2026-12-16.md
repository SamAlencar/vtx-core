# VTX-015 — exercício sintético de arquitetura, C4 e ADR

Data: 2026-12-16  
Base: `025e7a14ac569f8dc908ac7854ff098c3b60895a`

## Objetivo e limites

Este exercício verifica a aplicação do guia `knowledge/engenharia/arquitetura-de-software.md` a um cenário inteiramente fictício: um sistema interno de registro e acompanhamento de solicitações. Não representa arquitetura implantada, cliente, contrato, decisão comercial ou autorização de infraestrutura. Metas numéricas abaixo são critérios hipotéticos do exercício, não medições.

## 1. Contexto e atributos de qualidade

Atores: solicitante interno e agente de atendimento. Sistemas externos: nenhum obrigatório para o fluxo principal.

Metas hipotéticas, mensuráveis:
- **Desempenho:** p95 de leitura/criação inferior a 300 ms sob carga de referência de 20 requisições/s.
- **Confiabilidade:** disponibilidade mensal de 99,5%, excluídas janelas de manutenção previamente comunicadas.
- **Recuperabilidade:** RPO de até 24 h e RTO de até 4 h em exercício de restauração.

Restrições do exercício: equipe pequena, domínio inicial, operação simples; nenhum fornecedor, plano pago, ambiente, dado pessoal ou implantação é selecionado.

## 2. Estilo e trade-offs

**Escolha didática: monólito modular**, com módulos Solicitações, Identidade local simulada e Relatórios. A escolha minimiza deploys e coordenação enquanto o domínio e a carga são pequenos; fronteiras explícitas permitem extrair um módulo depois, caso métricas e ownership justifiquem.

Alternativas consideradas:
- **Microsserviços:** rejeitados neste cenário por acrescentarem deploy, observabilidade e consistência distribuída sem necessidade demonstrada.
- **Camadas sem fronteiras de domínio:** rejeitadas como estrutura única porque facilitariam dependências cruzadas e regras espalhadas.
- **Arquitetura hexagonal em todo o sistema:** não adotada como requisito global; portas/adaptadores podem ser aplicados pontualmente quando houver integração real a isolar.

A decisão é apenas um resultado de exercício. Não cria compromisso de stack ou fornecedor para a VTX.

## 3. C4 — nível 1 (contexto)

```mermaid
flowchart LR
  S["Solicitante interno"] -->|"registra e consulta solicitações"| SYS["Sistema de solicitações"]
  A["Atendente interno"] -->|"classifica e atualiza"| SYS
```

## 4. C4 — nível 2 (contêineres)

```mermaid
flowchart LR
  S["Solicitante / Atendente"] -->|"HTTPS"| WEB["Aplicação web"]
  WEB -->|"chamadas internas"| APP["Aplicação modular"]
  APP -->|"SQL"| DB[("Banco relacional")]
  APP -->|"evento interno"| JOB["Worker de notificações (opcional)"]
```

O worker é opcional e não depende de serviço externo neste exercício. Os diagramas identificam atores, contêineres, responsabilidades e protocolos; não especificam topologia de produção.

## 5. ADR sintético

**ADR-0001 — Adotar monólito modular para o exercício**

- Status: proposto
- Contexto: domínio pequeno, equipe única e ausência de requisito comprovado para escala ou deploy independente.
- Decisão: organizar Solicitações, Identidade simulada e Relatórios como módulos com interfaces explícitas no mesmo processo.
- Alternativas: microsserviços (complexidade distribuída sem benefício demonstrado); camadas sem fronteiras (risco de acoplamento); hexagonal global (custo estrutural desnecessário).
- Consequências: deploy e testes de integração mais simples; exige disciplina de dependências entre módulos; extração futura depende de evidência e novo ADR.
- Governança: proposta reversível e sem gasto, fornecedor, dado pessoal ou publicação; não solicita nem registra aprovação A2.

## 6. Riscos e rastreabilidade

| Risco | Controle verificável no desenho |
|---|---|
| Acoplamento entre módulos | Interfaces públicas pequenas; dependência em uma direção; teste de fronteiras |
| Degradação de desempenho | Medir p95 sob carga de referência antes de qualquer decisão de escala |
| Falha de restauração | Exercício periódico de backup/restauração; conferir RPO/RTO |
| Notificação indisponível | Fluxo principal não depende do worker opcional |

Rastreabilidade do exercício:
- Desempenho p95 → contêiner Aplicação modular → teste de carga futuro.
- Disponibilidade → Aplicação web + Aplicação modular + Banco → monitoramento futuro.
- RPO/RTO → Banco → exercício de restauração futuro.

## 7. Resultado do checklist

- [x] Três metas hipotéticas mensuráveis definidas.
- [x] Estilo escolhido e trade-offs comparados.
- [x] C4 níveis 1 e 2 representados em Mermaid.
- [x] ADR contém contexto, decisão, alternativas e consequências.
- [x] Riscos e rastreabilidade para contêineres registrados.
- [x] Nenhuma decisão de produção, fornecedor, gasto, dado pessoal ou A2 tomada.

## Verificação

O teste `tests/test_arquitetura_software.py` verifica a presença dos contratos documentais e a consistência do exercício. A frente produtora não rodou testes locais nem o gerador (arquivos preparados via API do GitHub); a revisão independente corrigiu o status no mestre/diário, regenerou o ROADMAP somente pelo gerador oficial `scripts/gerar_roadmap.py` a partir dos arquivos obtidos pela API e confirmou testes e paridade pelo CI na HEAD final exata do PR.

## Fora do escopo

Não foram criados ADRs reais de produto, arquitetura de cliente, código de runtime, infraestrutura, contas, credenciais, integrações ou ambientes. O exercício não prova desempenho, disponibilidade ou recuperação reais.
