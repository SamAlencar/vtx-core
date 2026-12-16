# Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto

> VTX-063 · Fase F9 · Integração Cursor. Mapeia cada fluxo de projeto de
> [fluxos/](fluxos/triagem.md) para labels de issue, papéis e agentes de
> nuvem (Cursor e equivalentes assíncronos), de modo que o Orquestrador
> despache trabalho sem reinventar a classificação a cada pedido. Este
> documento é a convenção; ele não cria labels, contas nem agentes em
> repositório algum — aplicar a convenção num repositório de cliente é
> parte do bootstrap desse projeto, e qualquer custo, conta nova ou
> publicação segue sendo decisão A2 do Samuel.

## 1. Conceitos

- **Issue é a unidade de trabalho.** Cada issue carrega o aceite completo
  da tarefa (o que entra, o que não entra e como se prova), não um
  fragmento. Tarefa extremamente grande é dividida **antes** do despacho
  em duas ou três issues nomeadas, cada uma fechando uma parte inteira do
  aceite.
- **Label é a classificação legível por máquina e por agente.** Quatro
  dimensões ortogonais — tipo, papel, estado e aprovação — mais tamanho.
  Uma issue tem exatamente um `tipo:` principal (módulos de projeto
  híbrido entram como `modulo:`), um `papel:` responsável por vez, um
  `estado:` e um `aprovacao:`.
- **Agente de nuvem é um executor assíncrono com um papel.** Um agente,
  uma issue, um papel por vez (WIP = 1 por agente). O agente recebe o
  pacote de contexto do papel (ver
  [roteador-de-papel.md](roteador-de-papel.md) e
  [pacote-de-contexto.md](pacote-de-contexto.md)), trabalha numa branch
  própria e entrega um PR; ele nunca revisa nem mescla o próprio PR.
- **PR é a entrega da issue.** O PR herda as labels `tipo:`/`modulo:` da
  issue, cita a issue e o aceite, e só está pronto com implementação,
  testes e evidência juntos. Revisão é de outro agente (papel
  `revisor`), com veredito na HEAD exata e CI verde antes do merge, como
  manda o [SOP entre agentes](fluxo-entre-agentes.md) e os
  [pontos de aprovação](pontos-de-aprovacao.md).

## 2. Taxonomia de labels

| Dimensão | Labels | Regra |
|---|---|---|
| Tipo principal | `tipo:sistema-web-saas`, `tipo:app-mobile`, `tipo:api-integracoes`, `tipo:site-landing-page`, `tipo:manutencao-evolucao`, `tipo:mvp-poc`, `tipo:agente-ia` | Exatamente um, definido na triagem ([triagem.md](fluxos/triagem.md)) |
| Módulo híbrido | `modulo:sistema-web-saas`, `modulo:app-mobile`, `modulo:api-integracoes`, `modulo:site-landing-page`, `modulo:manutencao-evolucao`, `modulo:mvp-poc`, `modulo:agente-ia` | Zero ou mais; nunca dois fluxos principais em paralelo |
| Papel responsável | `papel:orquestrador`, `papel:produto`, `papel:arquiteto`, `papel:dev-backend`, `papel:dev-frontend-mobile`, `papel:qa`, `papel:devops-sre`, `papel:especialistas`, `papel:revisor` | Um por vez; troca de papel é handoff registrado na issue |
| Estado | `estado:triagem`, `estado:pronto`, `estado:em-execucao`, `estado:em-revisao`, `estado:bloqueado`, `estado:aguardando-aprovacao`, `estado:concluido` | Um por vez; `bloqueado` exige o bloqueador nomeado na issue |
| Aprovação | `aprovacao:a0`, `aprovacao:a1`, `aprovacao:a2` | Nível mais alto que a issue pode exigir; `a2` para e escala ao Samuel |
| Tamanho | `tamanho:p`, `tamanho:m`, `tamanho:g` | Estimativa da triagem; `g` avalia divisão prévia em partes nomeadas |

Papéis de fluxo sem agente próprio mapeiam para o agente de nuvem mais
próximo, sem criar papel novo: Segurança (AppSec), UX/UI, Dados/IA e
Documentação Técnica despacham como `papel:especialistas` com o assunto
nomeado no título da issue; UX/UI de tela também pode ir a
`papel:dev-frontend-mobile` quando a entrega é a própria interface. Os
papéis e seus arquivos são os de
[papeis-de-agentes.md](../organizacao/papeis-de-agentes.md) e `agents/`.

## 3. Mapa fluxo → labels, papéis e agentes de nuvem

| Fluxo | Labels de tipo | Papéis que executam (agente de nuvem) | Revisor | Portões típicos |
|---|---|---|---|---|
| Triagem ([triagem.md](fluxos/triagem.md)) | — (define o `tipo:`) | `papel:orquestrador` classifica e abre as issues; `papel:produto` na entrevista ([entrevista-cliente.md](fluxos/entrevista-cliente.md)) | `papel:orquestrador` confere a ficha | Escopo aprovado pelo Samuel antes de `estado:pronto` |
| Sistema web / SaaS ([sistema-web-saas.md](fluxos/sistema-web-saas.md)) | `tipo:sistema-web-saas` | `papel:produto` (PRD), `papel:arquiteto` (C4, tenancy, OpenAPI), `papel:dev-backend` e `papel:dev-frontend-mobile` (fatias verticais), `papel:qa`, `papel:devops-sre`, `papel:especialistas` (Segurança) | `papel:revisor` | `aprovacao:a2` em escopo/MVP, custo recorrente e produção |
| App mobile ([app-mobile.md](fluxos/app-mobile.md)) | `tipo:app-mobile` | `papel:produto`, `papel:especialistas` (UX/UI), `papel:arquiteto` (stack, sync, push), `papel:dev-frontend-mobile`, `papel:dev-backend` (API), `papel:qa`, `papel:devops-sre` (assinatura, trilhas) | `papel:revisor` | `aprovacao:a2` em escopo/MVP, contas de loja pagas, permissões sensíveis e submissão |
| API e integrações ([api-integracoes.md](fluxos/api-integracoes.md)) | `tipo:api-integracoes` | `papel:produto`, `papel:arquiteto` (contrato OpenAPI/AsyncAPI), `papel:dev-backend`, `papel:qa` (contrato e falha do parceiro), `papel:devops-sre`, `papel:especialistas` (Segurança) | `papel:revisor` | `aprovacao:a2` em escopo/parceiros, custo de API e credenciais de produção |
| Site / landing page ([site-landing-page.md](fluxos/site-landing-page.md)) | `tipo:site-landing-page` | `papel:produto` (mensagem, conteúdo), `papel:especialistas` (UX/UI), `papel:arquiteto` (stack, hospedagem), `papel:dev-frontend-mobile`, `papel:qa` (Lighthouse, WCAG) | `papel:revisor` | `aprovacao:a2` em escopo/mensagem, domínio/hospedagem paga e publicação |
| Manutenção e evolução ([manutencao-evolucao.md](fluxos/manutencao-evolucao.md)) | `tipo:manutencao-evolucao` (+ `modulo:` do tipo original) | `papel:devops-sre` e `papel:arquiteto` (inventário, diagnóstico), `papel:produto` (plano), `papel:dev-backend`/`papel:dev-frontend-mobile` (incrementos), `papel:qa`, `papel:especialistas` (Segurança) | `papel:revisor` | `aprovacao:a2` em acessos/confidencialidade, plano/custo e release em produção |
| MVP / prova de conceito ([mvp-poc.md](fluxos/mvp-poc.md)) | `tipo:mvp-poc` (+ `modulo:` do produto final) | `papel:produto` (hipóteses, experimento), `papel:arquiteto`, `papel:dev-backend`/`papel:dev-frontend-mobile` (timebox), `papel:qa`, `papel:devops-sre` (exposição) | `papel:revisor` | `aprovacao:a2` em hipóteses/critérios/apetite e na decisão continuar/pivotar/parar |
| Agente de IA / IA embutida ([agente-ia.md](fluxos/agente-ia.md)) | `tipo:agente-ia` | `papel:produto` (escopo do agente), `papel:arquiteto` (harness, ferramentas, privacidade), `papel:dev-backend`, `papel:qa` (evals), `papel:devops-sre` (telemetria de custo) | `papel:revisor` | `aprovacao:a2` em provedor pago, dado pessoal no prompt e deploy em produção |

Em todos os fluxos, `papel:orquestrador` mantém a fila: garante que cada
agente tenha uma issue `estado:pronto` disjunta (sem dois agentes nos
mesmos arquivos), move `estado:` conforme o ciclo e escala
`aprovacao:a2` e `estado:bloqueado` sem bloqueador atacável.

## 4. Ciclo issue → agente de nuvem → PR

1. **Triagem.** O Orquestrador classifica o pedido
   ([triagem.md](fluxos/triagem.md)), fixa `tipo:`/`modulo:`,
   `tamanho:` e `aprovacao:`, e escreve o aceite completo na issue.
   Sem aceite verificável, a issue fica em `estado:triagem`.
2. **Pronto (DoR).** Aceite, dependências resolvidas ou bloqueador
   nomeado, área de arquivos disjunta das issues em execução e papel
   definido: a issue recebe `estado:pronto` e `papel:` do executor.
3. **Despacho.** O agente de nuvem do papel recebe a issue e o pacote
   de contexto (regras do papel, fluxo do tipo, aceite). A issue vai a
   `estado:em-execucao`; o agente trabalha em branch própria, sem tocar
   arquivos de outra issue em execução.
4. **PR.** Pacote inteiro pronto — implementação, testes, evidência e
   reconciliação de backlog/diário quando aplicável. O PR herda
   `tipo:`/`modulo:`, cita a issue e o aceite item a item; a issue vai
   a `estado:em-revisao` e o produtor fica livre para preparar a
   próxima issue sem abrir PR conflitante.
5. **Revisão.** Um agente `papel:revisor` distinto do produtor confere
   aceite e evidência, corrige achados e CI vermelho no próprio PR
   quando autorizado, e dá o veredito na HEAD final exata com CI
   verde. Produtor não revisa nem mescla o próprio PR.
6. **Merge e fechamento.** Merge sequencial, um por vez, guardado pela
   HEAD aprovada. A issue recebe `estado:concluido` somente com a
   evidência do aceite; parcial continua aberta com a pendência e o
   dono nomeados — nunca fechada por afirmação.
7. **Bloqueio e aprovação.** Dependência, CI ou evidência faltante:
   `estado:bloqueado` com bloqueador e dono nomeados, e o Orquestrador
   despacha o desbloqueador ou a próxima issue disjunta. Custo, conta,
   segredo, dado pessoal, publicação/deploy ou decisão do Samuel:
   `estado:aguardando-aprovacao` com `aprovacao:a2` e opções simples
   para decidir; o agente não executa antes da decisão.

## 5. Exercício sintético de roteamento

Casos fictícios, sem cliente, custo ou dado real, aplicando o mapa:

| Caso | Entrada | Labels resultantes | Agente despachado | Portão |
|---|---|---|---|---|
| SaaS com integração | "Painel de pedidos com login para várias lojas, sincronizando com o ERP" | `tipo:sistema-web-saas`, `modulo:api-integracoes`, `tamanho:g` → dividir antes em partes nomeadas | `papel:produto` (PRD), depois `papel:arquiteto`; fatias a `papel:dev-backend`/`papel:dev-frontend-mobile` | `aprovacao:a2` no escopo/MVP e no parceiro ERP |
| Hotfix em produção | "O relatório do sistema no ar parou de gerar" | `tipo:manutencao-evolucao`, `modulo:sistema-web-saas`, `tamanho:p` | `papel:dev-backend` com teste que reproduz o bug; `papel:qa` na regressão | `aprovacao:a2` só no release em produção |
| Validar ideia | "Landing para testar se lojistas pagam por agendamento" | `tipo:mvp-poc`, `modulo:site-landing-page`, `tamanho:m` | `papel:produto` (hipótese e critério), `papel:dev-frontend-mobile` (página) | `aprovacao:a2` em hipóteses, apetite e decisão final |
| Assistente no produto | "Chat que consulta pedidos e abre chamado" | `tipo:agente-ia`, `modulo:api-integracoes`, `tamanho:g` | `papel:arquiteto` (harness e ferramentas), `papel:qa` (evals antes do lançamento) | `aprovacao:a2` em provedor pago e dado pessoal no prompt |
| Pedido sem aceite | "Melhorar o sistema" | sem `tipo:` — fica `estado:triagem` | `papel:orquestrador` devolve para entrevista/triagem | Nenhum despacho até haver aceite verificável |

Leitura do exercício: o tipo principal decide o fluxo e o revisor é
sempre `papel:revisor` distinto; o que muda por caso é o módulo, o
papel executor da primeira issue e onde o `aprovacao:a2` aparece.

## 6. Checklist do Orquestrador

- [ ] Issue com aceite completo e verificável antes de `estado:pronto`.
- [ ] Exatamente um `tipo:`; híbrido usa `modulo:`, nunca dois principais.
- [ ] Um `papel:` responsável e um `estado:` por vez; handoff registrado.
- [ ] Agentes em áreas de arquivos disjuntas; WIP = 1 por agente.
- [ ] PR só com o pacote inteiro; produtor não revisa nem mescla o seu.
- [ ] Veredito na HEAD exata e CI verde antes do merge sequencial.
- [ ] `estado:bloqueado` sempre com bloqueador e dono nomeados.
- [ ] `aprovacao:a2` para e escala; nenhum agente executa custo, conta,
      segredo, dado pessoal ou publicação sem decisão do Samuel.
- [ ] Fechamento só com evidência; parcial permanece visível e nomeado.

## 7. Limites

- Esta convenção não cria labels nem agentes em repositório algum e não
  prova uso real no Cursor: a sessão real em editor é o piloto da
  VTX-279, e o ambiente de nuvem (`environment.json`, segredos,
  permissões) é a VTX-062. Sem esse piloto, o mapa é contrato
  verificado por teste de consistência, não evidência de operação.
- Os documentos de fluxo existem na base; o status formal de cada
  tarefa de fluxo no mestre é responsabilidade da própria tarefa e não
  é alterado por este mapa.
- Métrica de sucesso continua sendo tarefas concluídas com evidência
  por hora, não issues ou PRs abertos por hora.

## Fontes

- [Triagem de projetos](fluxos/triagem.md) e os sete fluxos em `fluxos/`
- [SOP entre agentes](fluxo-entre-agentes.md),
  [roteador de papel](roteador-de-papel.md) e
  [pacote de contexto](pacote-de-contexto.md)
- [Pontos de aprovação](pontos-de-aprovacao.md) e
  [papéis de agentes](../organizacao/papeis-de-agentes.md)
