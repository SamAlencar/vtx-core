# Estratégia de testes e qualidade

> VTX-018 · Fase F2 · Base de Conhecimento. O que o **QA** ([qa.md](../../agents/qa.md)) planeja e cobra, e o que os **Devs** entregam junto com o código. Liga [requisitos](../processos/engenharia-de-requisitos.md) (critérios de aceite) ao [code review](padroes-de-codigo.md) e à [CI](git-e-ci-cd.md).

## 1. Conceitos
- **Pirâmide de testes:** muitos testes de **unidade** (rápidos, isolados), alguns de **integração** (banco, API real em contêiner local), poucos **E2E** (fluxo do usuário no navegador). Inverter a pirâmide deixa a suíte lenta e instável ([Fowler](https://martinfowler.com/articles/practical-test-pyramid.html)).
- **Critério de aceite → teste:** cada Given/When/Then da história vira pelo menos um teste automatizado; é a ponte entre o PRD e o código.
- **TDD (vermelho → verde → refatorar):** obrigatório em regra de negócio (cálculo, permissão, estado); opcional em tela e cola de integração.
- **Qualidade ≠ só teste:** linter, tipos, revisão e testes de segurança fazem parte (modelo de qualidade da ISO/IEC 25010, só citado: adequação funcional, confiabilidade, usabilidade, segurança, manutenibilidade, desempenho).

## 2. Ferramentas (grátis, open source, locais)
| Camada | TypeScript/React/RN | Python |
|---|---|---|
| Unidade/integração | [Vitest](https://vitest.dev/) (+ [Testing Library](https://testing-library.com/)) · Jest no React Native | [pytest](https://docs.pytest.org/) |
| E2E web | [Playwright](https://playwright.dev/) (já avaliado no catálogo) | Playwright for Python |
| Banco real em teste | [Testcontainers](https://testcontainers.com/) ou Supabase local (CLI) | idem |
| Cobertura | `vitest --coverage` (v8) | [coverage.py](https://coverage.readthedocs.io/) |
| Acessibilidade | [axe-core](https://github.com/dequelabs/axe-core) dentro do Playwright | — |

## 3. Metodologia (por história)
1. **Planejar** (QA, na refinação): listar os critérios de aceite e o caso de erro de cada um em `projects/<proj>/testes/plano.md`.
2. **Escrever o teste antes** da regra (Dev, TDD); nome do teste = comportamento (`deve recusar receita negativa`).
3. **Integração** para tudo que cruza fronteira (API ↔ banco, autenticação, RLS do Supabase): banco real local, nunca mock do banco.
4. **E2E** só para os fluxos críticos (login, cadastro principal, pagamento/fechamento): 5–15 por projeto.
5. **CI verde** é pré-requisito do review. Teste instável (*flaky*) é defeito: corrigir ou colocar em quarentena com issue em até 1 dia.
6. **Defeito achado** → primeiro um teste que reproduz, depois a correção (não volta).

## 4. Metas objetivas
- Cobertura de linhas ≥ **80 % nos módulos de regra de negócio**; sem meta global (cobertura alta com asserção fraca não vale). [Teste de mutação](https://stryker-mutator.io/) é opcional para módulos críticos.
- Suíte de unidade < 2 min; E2E < 10 min na CI.
- Severidade do defeito: **crítico** (perda de dado, segurança, bloqueio) bloqueia release; **alto** bloqueia o PR; **médio/baixo** vira issue.

## 5. Exemplo (Vitest, critério de aceite → teste)
```ts
// HU-07: Dado receita mensal de 10.000, Quando calcular, Então imposto = 600
import { describe, it, expect } from "vitest";
import { calcularImpostoSimples } from "./imposto";
describe("calcularImpostoSimples", () => {
  it("aplica 6% na faixa 1 (HU-07)", () => expect(calcularImpostoSimples(10_000)).toBe(600));
  it("recusa receita negativa", () => expect(() => calcularImpostoSimples(-1)).toThrow(RangeError));
});
```

## 6. Checklist
- [ ] `testes/plano.md` lista critérios de aceite e casos de erro.
- [ ] Cada critério tem teste; regra nova nasceu com TDD.
- [ ] Integração usa banco real local; E2E só nos fluxos críticos.
- [ ] Cobertura ≥ 80 % nos módulos de regra; nenhum teste instável sem issue.
- [ ] Defeito corrigido veio com teste de regressão.

## 7. Seleção do nível de verificação

Escolher o menor nível que prove o comportamento e acrescentar níveis quando houver risco de integração ou de fluxo. Não duplicar toda a suíte em E2E.

| Nível | Usar quando | Evidência esperada |
|---|---|---|
| Unidade | Regra pura, cálculo, validação, transição de estado e limites | Teste determinístico isolado, incluindo caminhos válidos e inválidos relevantes |
| Integração | Fronteira entre módulos, persistência, autenticação, autorização, serialização ou contrato de API | Teste com componentes reais da aplicação e dependências descartáveis/localizadas; validar o contrato da fronteira |
| E2E | Jornada crítica observável pelo usuário, cuja falha não é demonstrada adequadamente em níveis inferiores | Poucos fluxos representativos, com pré-condições, resultado e limpeza explícitos |
| Estático e não funcional | Riscos de estilo, tipos, dependências, segurança, acessibilidade e desempenho | Ferramenta, versão/configuração, escopo e resultado registrados; não substitui teste comportamental |

Regras de seleção:

- Cada critério de aceite deve apontar para ao menos uma verificação adequada; cenários de erro, limites e permissões entram quando forem relevantes ao risco.
- Usar banco real descartável/local quando o comportamento sob teste depender de SQL, transações, constraints, políticas de acesso ou RLS. Não substituir o próprio banco por mock nesses casos.
- Dobles (mocks, stubs e fakes) são aceitáveis nas fronteiras externas ou não determinísticas quando o contrato real não for o objeto do teste; declarar o que foi isolado e cobrir o contrato separadamente quando necessário.
- Priorizar testes de unidade para regras e integração para contratos. Reservar E2E para jornadas críticas; não usar quantidade de testes como métrica de qualidade.
- Para defeito corrigido, acrescentar primeiro um caso que reproduza a falha e depois verificar a correção e a regressão relacionada.

## 8. Isolamento, dados e reprodutibilidade

- Usar fixtures sintéticas e dados mínimos. Não colocar dados reais de clientes, dados pessoais, tokens, credenciais ou segredos em fixtures, logs, snapshots ou relatórios.
- Cada teste deve criar ou receber estado isolado, não depender da ordem de execução e limpar recursos temporários mesmo quando falhar.
- Fixar relógio, aleatoriedade e identificadores quando afetarem o resultado; evitar dependência de horário, rede pública ou serviço externo instável.
- CI não deve exigir conta, segredo pessoal, serviço pago ou acesso a produção para executar a suíte padrão. Integrações externas devem usar ambiente descartável ou substituto determinístico na fronteira, sem afirmar que isso prova a operação real do fornecedor.
- Um teste ignorado (*skip*) deve ter motivo verificável. Se a condição for temporária, registrar responsável/issue e condição para reativação; *skip* não equivale a aprovação.

## 9. Evidência por PR e decisão de qualidade

O PR deve permitir que outra pessoa reproduza e confira o que foi verificado. Registrar, conforme aplicável:

1. tarefa/issue e critérios de aceite cobertos;
2. riscos e níveis de teste escolhidos, inclusive justificativa para nível não aplicável;
3. comandos efetivamente executados e resultado observado, separando execução local, CI e inspeção estática;
4. testes ignorados, falhas conhecidas e limitações, sem convertê-los em sucesso;
5. link da execução de CI e SHA exata avaliada;
6. evidência manual com ambiente, procedimento e resultado somente quando a operação tiver sido realmente executada.

Portões para revisão:

- Todos os jobs obrigatórios devem concluir com sucesso na mesma HEAD proposta. Falha, cancelamento ou job obrigatório ignorado não é CI verde.
- Corrigir a causa da falha antes de pedir nova aprovação; não enfraquecer teste, lint ou gate apenas para obter verde.
- QA confere a rastreabilidade entre aceite, teste e resultado e registra ressalvas. Quem implementa não substitui a revisão independente.
- Defeito crítico ou alto sem mitigação bloqueia a aprovação. Defeito médio/baixo deve ter issue ou ressalva explícita, responsável e impacto.
- Teste instável é defeito: corrigir ou colocar em quarentena com issue, prazo/responsável e critério de retorno. Quarentena não pode ocultar regressão nem transformar falha em aprovação.

Cobertura é indicador de alcance, não prova de assertividade: observar linhas e branches separadamente, informar o escopo medido e não inflar números com código gerado ou módulos sem regra de negócio. Quando houver gate por módulo, aplicar o limiar a cada módulo incluído, sem compensação por média global. A meta de 80% de linhas dos módulos de regra de negócio é tratada no gate específico VTX-303; branches permanecem informativos e não substituem os critérios funcionais desta estratégia.

## 10. Fontes
- Fowler/Vocke, [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) · Fowler, [Test Coverage](https://martinfowler.com/bliki/TestCoverage.html)
- Google Testing Blog, [Just Say No to More End-to-End Tests](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html)
- K. Beck, *Test-Driven Development: By Example* (2002) · ISO/IEC 25010 (norma paga: só citada, não copiada)
- Docs: [Vitest](https://vitest.dev/), [Playwright](https://playwright.dev/), [pytest](https://docs.pytest.org/), [Testing Library](https://testing-library.com/)
