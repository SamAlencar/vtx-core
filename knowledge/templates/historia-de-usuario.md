# Modelo: história de usuário e critérios de aceite

> VTX-034 · Templates. Uma história por bloco na seção 5 do PRD (`docs/produto/PRD.md`), escrita pelo Produto e revisada por QA e Arquiteto, como manda a [engenharia de requisitos](../processos/engenharia-de-requisitos.md). Copie o bloco abaixo; não edite este arquivo.

## Como usar

- **Onde colar:** na seção 5 do PRD (`## 5.`), sob o épico (`###`). Por isso o bloco abre em negrito, como o PRD do med-hub (`**HU-04 (#4) · Must.**`), e não com título: `##` viraria seção irmã da 5.
- **Id:** `HU-xx`, estável e nunca reutilizado. A issue cita o id, o PR cita a issue e o teste de aceite leva o id no nome (ex.: `test_hu04_aceite_obrigatorio`).
- **Três partes (Jeffries):** cartão (a frase da história), conversa (dúvidas resolvidas com o cliente) e confirmação (os critérios de aceite). Sem confirmação, a história não entra na fila.
- **Fonte:** toda história cita de onde veio (trecho da entrevista, documento, decisão do Samuel). Lacuna vira linha em "Dúvidas em aberto", nunca suposição.
- **Critérios em Gherkin**, em português (`# language: pt`): um comportamento por cenário, no vocabulário do usuário, sem cliques nem nomes de tela técnicos. Cenários com a mesma regra e dados diferentes viram `Esquema do Cenário` com `Exemplos`.
- **Cenário completo e verificável:** todo cenário tem `Dado` (contexto), `Quando` (ação) e `Então` (resultado observável e mensurável), nessa ordem. Cubra o caminho principal, pelo menos uma recusa/erro com motivo e o limite ou fronteira da regra (o valor exato em que aceita e o primeiro em que recusa); permissão negada entra quando o perfil importa.
- **Número em vez de adjetivo:** nada de *rápido, fácil, intuitivo, adequado*; o que for qualidade vai para um NFR medível do PRD, citado pelo id.
- **Sem dado pessoal real** nos exemplos: nomes, CPF e e-mails fictícios.
- **Grande demais?** Fatie na vertical (um pedaço de valor que atravessa tela, regra e dados), não por camada. Uma história cabe num incremento; maior que isso vira épico com histórias filhas.

## Pronta para desenvolver

A história só sai de "a fazer" quando passa no INVEST (Wake) e na Definition of Ready do [Scrum e Kanban da VTX](../processos/scrum-kanban-agentes.md):

- [ ] **Independente:** pode ser feita em qualquer ordem, ou a dependência está em "Depende de".
- [ ] **Negociável:** descreve o objetivo, não a solução; detalhe fica para a conversa.
- [ ] **Valiosa:** o benefício é do usuário ou do cliente, não só do time.
- [ ] **Estimável:** o time consegue dar tamanho P/M ([estimativas](../gestao/estimativas.md)); se não, antes vem um spike com prazo.
- [ ] **Pequena:** cabe num incremento.
- [ ] **Testável:** cada critério vira um teste automatizado.
- [ ] Dependências resolvidas, NFRs afetados citados, dados pessoais e base legal conferidos na seção 8 do PRD.

## Feita

- [ ] Todos os cenários têm teste de aceite verde no CI, com o id da história no nome.
- [ ] NFRs citados medidos (comando ou teste registrado).
- [ ] Revisado por outro papel; PR cita a issue e a história.
- [ ] Diário do backlog atualizado; aceite do cliente ou do Samuel quando a história for de escopo (A2).

---

**HU-xx · \<título curto\>**

| Campo | Valor |
|---|---|
| Prioridade (MoSCoW) | Must / Should / Could / Won't |
| Épico | \<letra e nome\> |
| Perfil | \<perfil da seção 3 do PRD\> |
| Fonte | \<entrevista de AAAA-MM-DD, documento ou decisão\> |
| Depende de | \<HU-yy ou "nada"\> |
| NFRs afetados | \<NFR-xx ou "nenhum"\> |
| Dados pessoais | \<quais e base legal na seção 8 do PRD, ou "nenhum"\> |

**História:** `Como <perfil>, quero <ação> para <benefício>.`

**Critérios de aceite:**

```gherkin
# language: pt
Funcionalidade: <título curto>

  Cenário: <caminho principal>
    Dado <contexto inicial>
    Quando <ação do usuário>
    Então <resultado observável>

  Cenário: <regra de negócio ou erro>
    Dado <contexto>
    Quando <ação que viola a regra>
    Então <recusa com motivo>
    Mas <o que não pode acontecer>

  Esquema do Cenário: <mesma regra, dados diferentes>
    Dado <valor de entrada> "<entrada>"
    Quando <ação>
    Então <resultado> "<saida>"

    Exemplos:
      | entrada | saida |
      | <valor> | <resultado> |
```

**Fora do escopo:** \<o que esta história não faz\>

**Dúvidas em aberto:** \<pergunta, para quem, desde quando\>

**Rastreabilidade:** issue #000 · PR #000 · teste `test_huxx_<cenario>`

---

## Exemplo

HU-04 do PRD do med-hub (`docs/produto/PRD.md` no repositório privado `SamAlencar/4medco-med-hub`) (épico A, incremento 1 no plano (`docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub`)), com os campos deste modelo:

| Campo | Valor |
|---|---|
| Prioridade (MoSCoW) | Must |
| Épico | A: Conta e assinatura |
| Perfil | Médico |
| Fonte | Item 4 do escopo do PRD (termos e privacidade) |
| Depende de | HU-01 (o login leva ao aceite) |
| NFRs afetados | NFR-04 (o registro do aceite fica em tabela com RLS: cada médico só vê o seu). NFR-07 cobre escrita via chat; o aceite não passa pelo chat, mas o registro segue o mesmo padrão (quem, quando, o quê) |
| Dados pessoais | Conta do médico ligada à versão dos termos, data e hora do aceite; execução de contrato (art. 7º, V), linha da conta na seção 8 do PRD. A seção 8 não tem linha própria para o registro de aceite: lacuna a registrar na seção 9 do PRD |

**História:** Como médico, quero ler e aceitar os termos de uso, a política de privacidade e o contrato de serviço para saber como meus dados são tratados.

```text
Cenário: aceite obrigatório
  Dado que entrei pela primeira vez
  Quando tento usar o chat sem aceitar os termos
  Então sou levado à tela de aceite
Cenário: registro do aceite
  Quando aceito
  Então o sistema guarda a versão dos termos, a data e a hora
Cenário: nova versão dos termos
  Dado que os termos mudaram
  Então peço aceite de novo no próximo acesso
```

O que o modelo cobra a mais: o cenário "registro do aceite" começa sem `Dado` e "nova versão dos termos" não tem `Quando`; o QA completa o contexto e a ação antes de escrever o teste (ex.: `Dado que tenho conta e aceitei a versão 1` / `Quando a versão 2 é publicada e eu entro`).

## Exemplo sintético

História fictícia e completa, só para copiar o formato: nenhum dado, pessoa
ou instituição real. Diferente do exemplo anterior (HU-04 real, com lacunas
apontadas), aqui todos os campos estão preenchidos e todo cenário tem
`Dado`, `Quando` e `Então`.

**HU-S1 · Reservar exemplar disponível**

| Campo | Valor |
|---|---|
| Prioridade (MoSCoW) | Must |
| Épico | R: Reservas da Biblioteca Horizonte (fictícia) |
| Perfil | Leitora cadastrada |
| Fonte | Entrevista sintética de 2026-12-17, criada para este modelo |
| Depende de | nada |
| NFRs afetados | nenhum |
| Dados pessoais | nenhum dado real; conta e exemplar são sintéticos |

**História:** Como leitora cadastrada, quero reservar um exemplar
disponível para retirar em até 48 horas sem ir à biblioteca antes.

**Critérios de aceite:**

```gherkin
# language: pt
Funcionalidade: Reserva de exemplar

  Cenário: reserva dentro do limite
    Dado um exemplar disponível e 1 reserva ativa na minha conta
    Quando confirmo a reserva desse exemplar
    Então a reserva fica registrada com retirada em até 48 horas
    E o exemplar sai da lista de disponíveis

  Cenário: limite de reservas atingido
    Dado um exemplar disponível e 3 reservas ativas na minha conta
    Quando tento reservar esse exemplar
    Então a reserva é recusada com o motivo "limite de 3 reservas ativas"
    Mas as 3 reservas existentes permanecem ativas

  Cenário: exemplar indisponível
    Dado um exemplar emprestado e nenhuma reserva ativa na minha conta
    Quando tento reservar esse exemplar
    Então a reserva é recusada com o motivo "exemplar indisponível"
    Mas nenhuma reserva nova é criada

  Esquema do Cenário: fronteira do limite de reservas
    Dado um exemplar disponível e "<ativas>" reservas ativas na minha conta
    Quando confirmo a reserva desse exemplar
    Então o resultado é "<resultado>"

    Exemplos:
      | ativas | resultado |
      | 0      | aceita    |
      | 2      | aceita    |
      | 3      | recusada  |
```

**Fora do escopo:** renovação de empréstimo, multa e fila de espera.

**Dúvidas em aberto:** nenhuma.

**Rastreabilidade:** história sintética, sem issue nem PR reais; teste de
aceite ilustrativo `test_hus1_reserva_exemplar`.

## Anti-padrões

História ou critério com qualquer sinal abaixo volta para a conversa antes
de entrar na fila; não se corrige com suposição do agente.

| Anti-padrão | Sinal | Correção |
|---|---|---|
| Tarefa técnica disfarçada | "Como sistema, quero uma tabela nova" | Reescrever pelo benefício do perfil; a solução vai para a arquitetura |
| Solução embutida | História nomeia tela, botão, biblioteca ou endpoint | Descrever o objetivo; detalhe de solução fica para a conversa |
| Critério com adjetivo | "rápido", "fácil", "intuitivo", "adequado" no `Então` | Número mensurável no cenário ou NFR citado pelo id |
| Cenário incompleto | Falta `Dado` ou `Quando`, ou o `Então` não é observável | Completar contexto, ação e resultado antes do teste |
| Vários comportamentos num cenário | Um `Quando` com ações independentes e vários `Então` sem relação | Um cenário por comportamento; fatiar a história se crescer |
| Épico disfarçado de história | Não cabe num incremento nem passa no INVEST | Virar épico com histórias filhas fatiadas na vertical |
| Dependência escondida | Só funciona depois de outra história não citada | Preencher "Depende de" ou reordenar a fila |
| Dado real no exemplo | Nome, documento ou contato de pessoa real | Exemplo sintético e fictício, sempre |
| Recusa sem motivo | Erro genérico, sem dizer o que não aconteceu | Motivo da recusa no `Então` e o que permanece intacto no `Mas` |
| Fonte ausente | Ninguém sabe de onde a história veio | Citar entrevista, documento ou decisão; lacuna vira dúvida em aberto |

## Fontes

Conferidas em 05/12/2026.

- Cohn, M., *User Stories* (formato "As a … I want … so that …"): https://www.mountaingoatsoftware.com/agile/user-stories
- Jeffries, R., *Essential XP: Card, Conversation, Confirmation* (2001): https://ronjeffries.com/xprog/articles/expcardconversationconfirmation/
- Wake, B., *INVEST in Good Stories, and SMART Tasks* (2003), inclusive o fatiamento vertical: https://xp123.com/invest-in-good-stories-and-smart-tasks/
- Cucumber, *Gherkin Reference* (Scenario Outline, Examples, Background, `# language:`): https://cucumber.io/docs/gherkin/reference/
- Cucumber, *Localisation* (palavras-chave em português: Funcionalidade, Contexto, Cenário, Esquema do Cenário, Exemplos, Dado, Quando, Então, E, Mas): https://cucumber.io/docs/gherkin/languages/
- Agile Alliance, *Definition of Ready*: https://www.agilealliance.org/glossary/definition-of-ready/
- Schwaber & Sutherland, *The Scrum Guide* (2020), Definition of Done: https://scrumguides.org/scrum-guide.html
