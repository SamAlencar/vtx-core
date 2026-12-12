# Decisões do Samuel de 11/12/2026 (pendências da VTX)

Registro das cinco decisões que o Samuel deu no chat do Sys em 11/12/2026, entre 22:28 e 22:38 (horário de Brasília), ao pedir para resolver as pendências que dependiam dele. Sem dado pessoal: este arquivo só registra o conteúdo de cada decisão. Aplicadas no backlog pelo diário [backlog/2026-12-11.yaml](../../backlog/2026-12-11.yaml).

| # | Tarefa | Decisão | Efeito no backlog |
|---|---|---|---|
| 1 | [VTX-197](../../projects/med-hub/docs/plano.md) | Criar o repositório do piloto med-hub, privado, na conta do Samuel | A2 dado; volta para "a fazer" |
| 2 | [VTX-201](../../templates/site/docs/runbook.md) | Preview do template de site no Cloudflare Pages, plano grátis | Segue "em andamento" |
| 3 | [VTX-201](../../templates/site/docs/adr/0001-destino-formulario-contato.md) | Mensagens do formulário de contato gravadas numa tabela no Supabase, com aviso ao Samuel | Segue "em andamento" |
| 4 | [VTX-227](../../backlog/projeto.yaml) | Manter o revisor de IA na mesma conta do GitHub por enquanto | Passa para "aguardando" |
| 5 | [VTX-050](../../projects/plataforma-projetos/README.md) | Começar o piloto plataforma-projetos agora | Sai do adiamento; volta para "a fazer" |

## 1. VTX-197: repositório do piloto med-hub

- Decisão: "Sim, crie o repositório do med-hub privado na minha conta".
- Feito pelo Sys em 11/12/2026: repositório privado [SamAlencar/4medco-med-hub](https://github.com/SamAlencar/4medco-med-hub), ainda vazio. O plano não definia nome; foi usado o padrão `4medco-*`, que o painel central lê sozinho.
- A estrutura inicial (bootstrap) e as tarefas por história do incremento 1 ficam para a rotina diária, na VTX-197.
- Continua pendente com o Samuel só a autorização por escrito do colega para publicar o med-hub como estudo de caso ([plano](../../projects/med-hub/docs/plano.md) §6 e §8).

## 2. VTX-201: hospedagem do preview

- Decisão: "Use o Cloudflare Pages no plano grátis para o preview". É o padrão do [runbook](../../templates/site/docs/runbook.md).
- Ainda não há conta nem projeto na Cloudflare. O deploy do preview depende do login do Samuel na Cloudflare e da criação do projeto.
- Publicar em produção continua A2.

## 3. VTX-201: destino do formulário de contato

- Decisão: "Grave as mensagens do formulário numa tabela no Supabase e me avise".
- Desenho registrado: o visitante anônimo só consegue inserir (RLS); a leitura é só por `service_role`; o aviso ao Samuel sai pelas mensagens da rotina, só com a quantidade de mensagens novas e um link, sem dado pessoal no chat.
- Detalhes no [ADR 0001](../../templates/site/docs/adr/0001-destino-formulario-contato.md).
- Ainda falta: criar o projeto Supabase, e a tabela, a migração e o endpoint que recebe o formulário (trabalho seguinte da VTX-201). O prazo de retenção não foi definido (TODO no ADR e no aviso de privacidade).

## 4. VTX-227: identidade do revisor de IA

- Decisão: "Mantenha o revisor na mesma conta por enquanto".
- A VTX-227 fica "aguardando" com esse motivo. A limitação conhecida continua: o portão de merge não autentica quem escreveu o veredito, e o autor nunca escreve linha de Veredito.

## 5. VTX-050: piloto plataforma-projetos

- Decisão: "Comece o piloto plataforma-projetos agora".
- Isso levanta o adiamento "até 3 clientes pagantes" da VTX-050. As dependências dela (VTX-066 a VTX-072) estão concluídas, então ela volta para "a fazer".
- As outras tarefas adiadas pela mesma regra da auditoria de 24/11/2026 (entre elas VTX-051 e VTX-052, que continuam o piloto) não mudam neste registro.
