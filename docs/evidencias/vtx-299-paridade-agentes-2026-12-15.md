# VTX-299 — paridade funcional dos agentes entre runtimes

Data: 2026-12-15
Base do produtor: `834c629669d8e14713c240cf45575be8c9a36d68` (main vigente no despacho).

## Aceite e evidência

Aceite do mestre (`backlog/projeto.yaml`, VTX-299): matriz de cobertura por papel entre fonte canônica `agents/*.md` e adaptadores Cursor/Copilot, comparando responsabilidades, limites A0–A3, entradas/saídas e critérios de conclusão sem exigir igualdade textual; testes nomeiam o adaptador/papel que omite requisito essencial e diferenças específicas de runtime ficam documentadas. Reaproveita a VTX-243 (paridade de customizações/arquivos), sem redefini-la.

- **Matriz:** seção "Matriz de paridade funcional por papel (VTX-299)" em `knowledge/templates/vscode/README.md`, com os 8 papéis com adaptador (`orquestrador`, `produto`, `arquiteto`, `dev-backend`, `dev-frontend-mobile`, `qa`, `revisor`, `devops-sre`) e `especialistas`, fonte canônica, superfície Cursor, superfície Copilot e requisito essencial repetido.
- **Teste:** `tests/test_paridade_agentes.py` (8 testes) confere cobertura canônica/adaptadores, completude da fonte por papel (responsabilidades, entradas, saídas, limites, Definition of Done), requisito essencial por papel em cada adaptador, ponteiros comuns (fonte do papel, `AGENTS.md`, fluxo, governança, quem produz não aprova, A2/A3, HEAD exata), ferramentas mínimas do Copilot, limites A0–A3 definidos e apontados, diferença dos especialistas e matriz documentada. Controle negativo sintético prova que remover requisito essencial nomeia `copilot/qa` e o requisito omitido.
- **Limites A0–A3:** os quatro níveis vivem em `knowledge/processos/governanca-e-aprovacoes.md` e todo adaptador aponta para lá; A2/A3 explícitos em cada agente Copilot, A2 explícito nas regras de papel e A1 onde o papel decide e registra (arquiteto/planejamento); A0 e o A1 dos demais valem pelo ponteiro, registrado na matriz.

## Lacunas reais encontradas e corrigidas neste pacote

A primeira execução do teste falhou nomeando as omissões, corrigidas sem afrouxar marcador:

- `cursor/revisor`: nenhuma regra de papel do Cursor cobria o revisor. A regra `papeis/execucao` (e o espelho Copilot `papel-execucao`, com `applyTo` igual ao glob) passou a cobrir o papel: glob `agents/revisor.md`, papel ativo e requisito essencial (revisa PR pela porta oficial, veredito na HEAD exata, não escreve código na entrega revisada, não aprova o próprio trabalho).
- `copilot/revisor`: o agente apontava só para a porta de produção, sem a fonte canônica do papel. Passou a apontar `agents/revisor.md` e a porta oficial, como os demais papéis.
- `cursor-planejamento/orquestrador` e espelho: faltavam fatiamento, handoff e o limite de não implementar feature no resumo da regra; incluídos.
- `cursor-execucao/dev-backend`, `dev-frontend-mobile` e espelhos: a regra resumia os dois devs num bullet genérico, sem API/interface nem o limite de não aprovar o próprio PR; separados por papel.

## Diferenças específicas de runtime documentadas

Na matriz do README: ferramentas mínimas declaradas só no Copilot (Cursor sem restrição de ferramentas por papel na regra); disparo por `globs` x `applyTo`/seleção de agente com o mesmo conteúdo técnico; `especialistas` sem agente Copilot próprio por serem sob demanda (no Cursor, especialista chamado pela regra de execução; definição completa quando ativado pela primeira vez); versão do cliente em `templates/projeto/` sem caminhos do vtx-core (VTX-242).

## Limite nomeado

Esta validação prova paridade do conteúdo versionado entre runtimes. O carregamento/disparo real no Cursor e no VS Code do Samuel é o piloto VTX-279, dependência ainda `a fazer`; diferença encontrada lá vira tarefa nova. A VTX-243 já está concluída e foi reaproveitada, não refeita.

## Verificação

- Local: `python3 -m unittest tests.test_paridade_agentes tests.test_vscode_customizacoes tests.test_vscode_skills_agentes` — 16 testes, OK, incluindo a paridade VTX-243 com o glob novo do revisor.
- Ruff local indisponível nesta máquina; coberto pelo check `lint-python` do CI.
- CI integral verde e veredito independente na HEAD final exata são exigidos antes do merge sequencial da coordenação; o produtor não mescla.
- VTX-299 registrada como concluída no mestre e no diário `backlog/2026-12-15.yaml`, com ROADMAP regenerado somente pelo gerador oficial.

## Restrições

Sem custo, publicação, deploy, segredo, dado pessoal, mudança administrativa ou A2. Nenhuma ferramenta nova de agente foi concedida: as correções só alinham resumo e ponteiro à fonte canônica já aprovada.
