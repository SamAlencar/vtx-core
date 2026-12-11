# PRD — __NOME_DO_PROJETO__

Modelo inicial (VTX-170; histórias na VTX-060). Substitua as seções pelo conteúdo do projeto.

## Objetivo

Uma frase com o resultado esperado para o cliente.

## Escopo

- Dentro:
- Fora:

## Personas e contexto

## Histórias e critérios de aceite

Uma história por bloco, escrita pelo Produto e revisada por QA e Arquiteto. Cada critério vira um teste automatizado com o id no nome. A história cita a fonte; o que faltar vai para "Dúvidas em aberto", nunca para suposição. Sem dado pessoal real nos exemplos. O modelo completo, com o checklist INVEST e um exemplo preenchido, fica no vtx-core em `knowledge/templates/historia-de-usuario.md`.

**HU-xx · \<título curto\>**

| Campo | Valor |
|---|---|
| Prioridade (MoSCoW) | Must / Should / Could / Won't |
| Perfil | \<persona desta página\> |
| Fonte | \<entrevista de AAAA-MM-DD, documento ou decisão\> |
| Depende de | \<HU-yy ou "nada"\> |
| NFRs afetados | \<NFR-xx ou "nenhum"\> |
| Dados pessoais | \<quais e com que base legal, ou "nenhum"\> |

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
```

**Dúvidas em aberto:** \<pergunta, para quem, desde quando\>

**Rastreabilidade:** issue #000 · PR #000 · teste `test_huxx_<cenario>`

## Requisitos não funcionais

## Pontos de aprovação

Escopo e publicação em produção exigem aprovação do Samuel (A2).
