# VTX-062 — evidência do ambiente no med-hub (2026-12-17)

Tarefa: ambiente dos agentes de nuvem (`environment.json`, segredos,
permissões). Base: `main` em `b433a2f6` do vtx-core e `05f0ab92` do
med-hub, conferidas pela API antes de escrever (nenhum PR aberto no
núcleo nem no med-hub; áreas das frentes VTX-091/VTX-251 não tocadas).
Aceite original: um agente de nuvem abre um PR verde no repositório do
med-hub sem intervenção. Esta rodada entrega o restante executável sem
A2 e mantém a parcial nomeada honesta, sem inventar prova.

## Lacuna encontrada e fechada

O protocolo da prova real (documento, seção 4) tinha como passo 1 o
`environment.json` do produto entrar no med-hub por PR revisado, e o
validador do núcleo recusava o `name` do produto real
(`4medco-med-hub`) em qualquer perfil — ou seja, nem o arquivo existia
lá, nem havia como validá-lo aqui. Fechamento nesta rodada:

| Item | Evidência |
|---|---|
| Arquivo no produto | SamAlencar/4medco-med-hub PR #7 (HEAD `3a4c5997` ao abrir): `.cursor/environment.json` cópia do template `web-next` com o `name` do produto, contrato `tests/unit/ambiente-nuvem.test.ts`, documento `docs/ambiente-agentes-nuvem.md` e link no `AGENTS.md`; CI de lá (qualidade + web) é a prova integral na HEAD exata |
| Perfil `med-hub` no validador | `scripts/validar_ambiente_nuvem.py`: terceiro perfil exato, reusando install/egress do produto Node (`_PRODUTO_NODE` compartilhado com `web-next`, sem duplicar política); perfil trocado ou nome trocado falha fechado |
| Testes | `tests/test_ambiente_nuvem.py` 11/11 local (10 anteriores + perfil med-hub: válido, cruzado recusado, mutações recusadas); validador CLI verde nos três perfis, inclusive sobre o arquivo entregue ao med-hub |
| Documento | `knowledge/processos/ambiente-agentes-nuvem.md` atualizado: perfil `med-hub`, rodada registrada e protocolo com o passo 1 entregue |

Simulação local do contrato do med-hub (Node 24, sem clone): nome,
`engines` 24.x, `.nvmrc` 24, MCP desligado e egress só
`registry.npmjs.org` conferem. Ruff indisponível no ambiente do
produtor e suíte completa não rodada localmente (sem clone); lint e
suíte integrais são os gates do CI nos dois PRs, na HEAD exata.
ROADMAP sem diff esperado (status/título/entregável inalterados;
paridade do gerador conferida pelo gate qualidade).

## Declaração de reuso

Reaproveitado sem duplicar: template `web-next` e política fail-closed
já na main (o arquivo do produto é a cópia prescrita pelo protocolo,
só com o `name` trocado), validador estendido por perfil com o bloco
de produto compartilhado, padrão de teste de contrato dos dois
repositórios, gerador oficial de ROADMAP e registro de frequência da
VTX-076. Nada novo foi criado onde já havia mecanismo.

## Bloqueio real nomeado (aceite ainda não fechado)

O aceite literal continua exigindo o que só Samuel fornece: criar o
ambiente na conta Cursor dele apontando para o
`.cursor/environment.json` do med-hub, confirmando imagem base com
Node 24 e cadastrando qualquer segredo no cofre do provedor (A2,
valor nunca em chat/PR/arquivo), e despachar a tarefa pequena da
prova real registrando PR/HEAD/CI/tempo/intervenções. Sem isso a
VTX-062 permanece **em andamento**, parcial nomeada. Piloto no editor
é a VTX-279. Sem A2 executado, custo, conta, segredo, dado pessoal ou
publicação nova neste pacote. Produtor não mescla nem revisa o
próprio PR; ordem da cadeia: med-hub PR #7 antes desta reconciliação.
