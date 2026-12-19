# VTX-030/VTX-302 — registros de 2026-12-19: med-hub parado e escopo da VTX-302

## VTX-030 — med-hub parado por decisão de Samuel

Samuel avaliou em 2026-12-19 o preview sintético do med-hub
(https://2edba4a7.med-hub-preview.pages.dev, só dado fictício, login
falso, nada salvo em servidor) como versão extremamente inicial, cedo
demais para aprovar, com quase nada desenvolvido. Às 08:07
America/Sao_Paulo decidiu deixar o med-hub parado por enquanto.

Consequência registrada: a VTX-030 segue parcial nomeada, sem aceite
do incremento 1 e sem retrospectiva de calibração. O aceite não é
inferido da entrega técnica. Quando Samuel retomar, o caminho é a
concepção com ele como cliente, em etapas e com desenho aprovado como
portão, antes de desenvolver mais; só depois aceite e retrospectiva.
Sem cobrança repetida enquanto estiver parado.

Estado conferido: preview sintético no ar no endereço acima; o PR #9
do `SamAlencar/4medco-med-hub` (modo preview sintético) mesclou com CI
verde após o repositório ficar público só para o CI, por autorização
de Samuel, e o repositório voltou a privado e foi confirmado pela API.
Nenhum dado real, segredo ou produção envolvido.

## VTX-302 — correção de escopo de Samuel

Em 2026-12-19 às 06:44 America/Sao_Paulo Samuel corrigiu: os
repositórios `acestep-runpod`, `percept-drive`, `pub-policy` e
`tek-token` não são da VTX e cuidar de repositórios fora dos projetos
da VTX não é escopo da VTX-302. Apenas o `tek-token` deveria ficar
privado; os demais permanecem públicos. Executado no mesmo dia:
`tek-token` tornado privado e confirmado pela API; os outros três sem
alteração. A pendência de intenção dos quatro sai da VTX-302; restam
as demais pendências nomeadas da tarefa (proteção de branch B-09,
token de leitura para alertas e inspeção de logs/artefatos), parcial
não concluída.

## Declaração de reuso

Consultados e reaproveitados: `backlog/projeto.yaml` e
`backlog/2026-12-19.yaml` (notas e formato das entradas),
`knowledge/INDEX.md` (formato da linha de evidência) e o registro de
frequência existente. Úteis: sim, mantiveram o pacote no formato do
repositório. Lacuna: nenhuma nova; o registro é documental e não
exigiu código novo.

## Revisão corretora independente (watchdog 08:20)

Revisor corretor independente conferiu as decisões registradas e os
fatos pela API: `tek-token` privado, `acestep-runpod`,
`percept-drive` e `pub-policy` públicos, `4medco-med-hub` privado —
como Samuel decidiu. Correções no mesmo PR: sincronização em união
sem reversão com a main pós-#832 (VTX-187 concluída preservada),
`sucesso_fluxo` do registro de frequência do produtor corrigido de
booleano para o objeto do esquema (derrubava o `unittest`) e
frequência do revisor em união de ids únicos. Parcial nomeada e
etiqueta preservadas; nada concluído sem evidência.

## Reconfirmação do revisor corretor (watchdog 08:50)

Revisor corretor independente reconfirmou sem duplicar o revisor
anterior interrompido: HEAD atrás 0 da main pós-#832, diff só os
5 arquivos do escopo, frequência em união sem perda (ids únicos,
produtor e revisor anterior presentes, `sucesso_fluxo` conforme o
esquema), parcial nomeada e etiqueta `precisa do Samuel`
preservadas, ROADMAP fora do diff com status inalterado. Fatos
reconferidos pela API só por metadados: `tek-token` e
`4medco-med-hub` privados, `acestep-runpod`, `percept-drive` e
`pub-policy` públicos por decisão de Samuel, e PR #9 do med-hub
mesclado. Med-hub segue parado por decisão dele, sem cobrança de
aceite; VTX-030 e VTX-302 seguem parciais nomeadas, nada concluído
sem evidência. Declaração de reuso deste revisor: evidência,
mestre, diário, INDEX e registro de frequência consultados e
úteis para reconciliar sem duplicar; lacuna: nenhuma nova, só
faltava o registro de frequência desta reconfirmação, incluído em
união neste mesmo PR.

Ressincronização em união sem reversão sobre a main pós-#825
(VTX-162 parcial nomeada preservada), frequência em união de ids
únicos e parcial nomeada inalterada.
Ressincronização em união sem reversão sobre a main pós-#834
(VTX-285 parcial nomeada preservada), frequência em união de ids
únicos e parcial nomeada inalterada.

## Reconfirmação do revisor corretor (watchdog 09:20)

Revisor corretor independente reconfirmou sem duplicar os revisores
anteriores interrompidos por timeout: diff só os 5 arquivos do
escopo, diário uma entrada por tarefa, mestre só notas VTX-030
(`aguardando`) e VTX-302 (`em andamento`), frequência em união de
ids únicos, parcial nomeada e etiqueta `precisa do Samuel`
preservadas, ROADMAP fora do diff com status inalterado. Fatos
reconferidos pela API só por metadados: `tek-token` e
`4medco-med-hub` privados, `acestep-runpod`, `percept-drive` e
`pub-policy` públicos por decisão de Samuel, PR #9 do med-hub
mesclado. O CI da HEAD anterior ficou vermelho só por timeout de
infraestrutura ao baixar `actions/setup-node` no job
`npm audit (templates/web-next)`; redisparo da run na mesma HEAD
ficou integral verde (22/22). Durante esse CI a main avançou com o
merge do #835 (VTX-062 parcial nomeada); esta ressincronização em
união sem reversão preserva a VTX-062 e a frequência/diário/mestre/
INDEX das duas linhas. Declaração de reuso deste revisor: evidência,
mestre, diário, INDEX e registro de frequência consultados e úteis
para reconciliar sem duplicar; lacuna: nenhuma nova. Ruff
indisponível local declarado (sem código no diff deste PR), lint no
CI da HEAD final exata. Med-hub segue parado por decisão de Samuel,
sem cobrança de aceite; nada concluído sem evidência.

## Reconfirmação do revisor corretor (watchdog 09:50)

Revisor corretor independente reconfirmou sem duplicar os revisores
anteriores interrompidos por timeout: HEAD atrás 0 da main pós-#835,
diff só os 5 arquivos do escopo, diário uma entrada por tarefa,
mestre só notas VTX-030 (`aguardando`) e VTX-302 (`em andamento`),
frequência em união de ids únicos, parcial nomeada e etiqueta
`precisa do Samuel` preservadas, ROADMAP fora do diff com status
inalterado, 0 comentários/reviews. Fatos reconferidos pela API só
por metadados: `tek-token` e `4medco-med-hub` privados,
`acestep-runpod`, `percept-drive` e `pub-policy` públicos por
decisão de Samuel, PR #9 do med-hub mesclado. Validação local no
archive da HEAD: YAML do mestre e do diário ok, JSONL de frequência
com ids únicos, `validar_backlog.py` e `validar_index.py` ok. Ruff
indisponível local declarado (sem código no diff deste PR), lint no
CI da HEAD final exata. Declaração de reuso deste revisor: skill
`github_official_change`, conector `custom.github-vtx`, evidência,
mestre, diário, INDEX e registro de frequência consultados e úteis
para reconciliar sem duplicar; lacuna: nenhuma nova, só faltava o
registro de frequência desta reconfirmação, incluído em união neste
mesmo PR. Med-hub segue parado por decisão de Samuel, sem cobrança
de aceite; VTX-030 e VTX-302 seguem parciais nomeadas, nada
concluído sem evidência.
