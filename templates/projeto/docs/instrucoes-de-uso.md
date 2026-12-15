# Instruções de uso deste projeto

Este arquivo é a entrada operacional para a pessoa responsável e para agentes sem histórico anterior. Leia-o antes de iniciar uma tarefa.

## Para a pessoa responsável

1. Abra o repositório no editor adotado pela equipe.
2. Consulte `docs/produto/PRD.md` e `docs/plano.md`; indique ao Orquestrador o objetivo ou ID da tarefa.
3. Confirme responsável, escopo, dependências e critério de aceite antes da execução.
4. Acompanhe o estado nos artefatos do projeto e no PR correspondente.
5. Aprove explicitamente as decisões A2. Não é necessário aprovar escolhas reversíveis A0/A1 dentro do escopo.

## Para agentes

1. Leia `AGENTS.md` e identifique o papel designado para a tarefa.
2. Leia somente os documentos necessários: PRD, arquitetura, ADRs, plano, testes e runbook.
3. Confirme objetivo, entregável, responsável, dependências e critério de aceite. Se faltar algum desses elementos, pare e peça esclarecimento ao Orquestrador.
4. Classifique a ação antes de executá-la:
   - **A0:** ação reversível, dentro do escopo e sem custo; execute e registre.
   - **A1:** escolha reversível relevante; escolha a opção conservadora e registre motivo e alternativa.
   - **A2:** escopo/prazo, dinheiro, publicação, comunicação externa, dados pessoais, novas credenciais/permissões, ação irreversível ou decisão jurídica/estratégica; pare e aguarde aprovação explícita da pessoa responsável.
   - **A3:** contornar controles, expor segredos/dados pessoais, usar credencial fora do escopo, aprovar o próprio trabalho ou copiar material de terceiros; não execute.
5. Faça uma alteração pequena em branch própria, acrescente testes e abra PR. Quem produz não aprova o próprio trabalho.

## Segurança e dados

- Segredos ficam em variáveis locais ou no cofre autorizado; nunca em commits, issues, PRs ou conversas.
- Não use dados reais de clientes em testes; prefira fixtures sintéticas.
- Não colete, importe, compartilhe ou publique dados pessoais sem aprovação A2 e controles definidos no projeto.
- Não faça deploy, configure domínio ou contrate serviços sem a aprovação aplicável.

## Entrega e retomada

Registre no plano/diário e no PR: tarefa, resultado, arquivos alterados, branch, HEAD, comandos e resultados dos testes, classificação A0–A3, riscos, dependências e próximo passo. O handoff deve permitir que outro agente retome o trabalho sem depender do histórico da conversa.

## Referências do projeto

- Requisitos: [docs/produto/PRD.md](produto/PRD.md)
- Arquitetura e decisões: [docs/arquitetura.md](arquitetura.md) e [docs/adr/](adr/)
- Plano: [docs/plano.md](plano.md)
- Testes: [testes/plano.md](../testes/plano.md)
- Operação: [docs/runbook.md](runbook.md)
- Perfil e contratos condicionais: [docs/perfil-projeto.yaml](perfil-projeto.yaml)

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: Orquestrador
evidencia: PRD, arquitetura, plano e runbook versionados no repositório.
gate: Handoff conferido e revisão independente antes da integração.
-->
