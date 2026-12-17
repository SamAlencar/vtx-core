# VTX-057 — fechamento da regra de testes e APIs (2026-12-17)

## Reverificação do status efetivo

- Mestre (`backlog/projeto.yaml`): `a fazer`, sem notas — defasado.
- Diários: `backlog/2026-12-11.yaml` registra `em andamento` (PR #89
  aberto) e depois `concluído` (PR #89 mesclado em 2026-12-11, squash
  `97b7a5e`, CI 22/22 na época). Nenhum diário posterior cita a VTX-057.
- ROADMAP (`knowledge/ROADMAP.md`, 37 pendentes): a VTX-057 não aparece,
  coerente com o status efetivo concluído.
- Decisões (`backlog/decisoes.yaml`, até A2-2026-012): nenhuma sobre a
  VTX-057.
- Entregável na main `9d3781a9ec51b8bda58c559f7a2bcb673f9465fd`:
  `.cursor/rules/assuntos/testes-api.mdc` (29 linhas, opt-in por glob),
  versão do cliente em `templates/projeto/` (VTX-236) e espelhos Copilot
  em `.github/instructions/` e no template (VTX-238).

Conclusão: tarefa concluída de fato; restava reconciliar o mestre e
fechar lacunas reais de uso por agentes, sem fabricar entrega nova.

## Lacunas reais encontradas e fechadas

1. **Globs não alcançavam teste e API reais do repositório.** Varredura
   sintética da árvore da main (1.539 arquivos): dos 330 arquivos com
   cara de teste (`tests/`, `e2e/`, `*.test.*`, `*.spec.*`,
   `test_*.py`), os globs antigos alcançavam 320. Ficavam fora os seis
   `*.test.mjs` e o harness `e2e/*.mjs` de `.cursor/skills/ifc-web/`.
   Também não alcançavam `templates/web-next/lib/http/` (só havia
   `src/http/`), `templates/api/src/contrato/` (schemas e rotas do
   contrato), `templates/api/scripts/gerar-openapi.ts` (o glob
   `**/openapi.*` não casa nome com prefixo) nem route handler fora de
   `app/api/`. Globs novos cobrem `.test`/`.spec` em
   ts/tsx/js/jsx/mjs/cjs, `e2e/`, `*_test.py`, `conftest.py`,
   `**/route.ts`/`route.js`, `lib/http/`, `src/contrato/` e
   `**/*openapi*`: 330 de 330 arquivos de teste alcançados, e os
   negativos conferidos (`knowledge/INDEX.md`, página do template web,
   `backlog/projeto.yaml`, README do template de API, documento de
   design de APIs e a regra de frontend/segurança) continuam fora.
2. **"Use dado fictício" sem a metade que a operação já aprendeu.** A
   lacuna observada na VTX-206 foi valor sintético de teste em formato
   de credencial como literal, derrubando o scanner de segredos que
   varre o histórico inteiro em PR alheio. A regra de testes agora
   manda montar esse valor em tempo de execução, nunca como literal.

A correção entrou nas quatro superfícies espelhadas com os mesmos
globs — raiz, versão do cliente (VTX-236) e os dois espelhos Copilot
(VTX-238) — porque glob divergente faz o agente receber a regra num
editor e não no outro; os testes de paridade existentes já exigem
isso. Nenhuma superfície passa de 29 linhas (limite de 40).

## Contrato e verificação

- `tests/test_regras_assunto_testes_api.py` ampliado: exemplos
  positivos reais das lacunas acima (existência conferida), negativos
  novos, a frase do valor sintético em tempo de execução e a paridade
  de globs e dessa frase nas quatro superfícies. Oito testes, verdes
  localmente num recorte com os arquivos reais citados.
- Ruff indisponível no ambiente local e suíte completa não rodada
  localmente (declarado); a verificação integral é o CI na HEAD exata
  do PR, incluindo `unittest`, `lint-python`, `lint-markdown` e
  `qualidade`.
- ROADMAP sem diff esperado: status efetivo, título e entregável não
  mudam; a paridade com o gerador é conferida no gate `qualidade`.
  Nenhuma edição manual do ROADMAP.
- Mestre reconciliado para `concluído` só nesta tarefa; diário de
  2026-12-17 com uma entrada `concluído`; registro de frequência do
  produtor acrescentado.

## Declaração de reuso

Reaproveitados sem duplicar: a regra vigente e suas fontes
(`knowledge/engenharia/testes-e-qualidade.md`,
`knowledge/tecnologia/design-de-apis.md` e
`knowledge/seguranca/desenvolvimento-seguro.md`, só apontadas, sem
copiar o detalhe), o plano `docs/planos/2026-12-11-vtx-057.md`, o
contrato de teste existente, a lista de superfícies espelhadas dos
testes de paridade VTX-236/VTX-238 e a lição registrada na VTX-206.
Nenhum documento novo de conhecimento foi criado; esta evidência é o
único arquivo novo.

## Limites

Uso real da regra no editor (Cursor e VS Code) continua sendo o
piloto VTX-279, com Samuel; nada aqui prova esse uso. Sem A2
executada, custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa; só dado sintético nas sondagens.

Revisão independente (2026-12-17): sincronização em união sem reversão
sobre a main do merge do PR #707 (VTX-034), preservando VTX-034 e
VTX-084 em mestre, diário e frequência (216 registros, ids únicos).
Sondagem sintética de variantes do mesmo mecanismo encontrou
`.spec.cjs`, `.test`/`.spec` em `.mts`/`.cts` e `__tests__/` ainda
fora dos globs; fechados nas quatro superfícies com regressão
sintética no contrato, que também passou a exigir uma única linha de
globs por superfície e a frase inteira do valor sintético. Ruff
indisponível local declarado; verificação integral no CI da HEAD
final exata.
