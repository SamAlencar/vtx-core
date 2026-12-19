# VTX-062 — variantes restantes do contrato do documento (watchdog 09:20, 2026-12-19)

Parcial nomeada (não concluída): a VTX-062 segue `em andamento`, com a
etiqueta `precisa do Samuel`. O aceite continua exigindo a prova real
que só Samuel fornece — criar o ambiente na conta Cursor dele
apontando para o `.cursor/environment.json` do med-hub (imagem base
Node 24; qualquer segredo só no cofre do provedor, A2, nunca em chat,
PR ou arquivo) e despachar a prova registrando PR, HEAD, CI, tempo e
intervenções. Nenhuma conta foi criada, nenhum ambiente real foi
executado e nada foi cobrado de Samuel nesta rodada; o piloto no
editor segue VTX-279.

## Escolha da tarefa

Rodada do produtor Devi do watchdog das 09:20 de 2026-12-19, sobre a
main `4c96a79220e86b69e1d38dd9b4878bec62109e41` (merge do PR #834,
VTX-285 parcial nomeada). Fila reconfirmada pela API antes de produzir:
3 PRs abertos no vtx-core (#833 VTX-030/VTX-302, #830 VTX-292/VTX-227
    e #821 VTX-292), abaixo do teto de trabalho em andamento de 4 de Samuel
(2026-12-18 14:49), área disjunta dessas e de VTX-285/VTX-162, sem
duplicar a frente produtora do ChatGPT. Nenhuma das 36 pendentes do
ROADMAP na main atual fecha integral agora sem decisão ou evidência
de Samuel, coleta da VTX-076, validação comercial ou concepção
aprovada; a VTX-062 tinha passo nomeado executável sem A2, no mesmo
contrato já mesclado do documento do ambiente de nuvem.

## Escape reproduzido e fechado

Sondagem só com sintético sobre o contrato de cláusulas contraditórias
de `tests/test_ambiente_nuvem.py` reproduziu a mesma cláusula contrária
à política escapando em outra grafia: tarefa dada como pronta ou sem
pendência, hífen Unicode no identificador, inglês de tarefa
concluída, ambiente criado e prova aprovada, segredo podendo ser
colado, ficar ou ir pelo chat (inclusive token embutido dado como
permitido e colar o valor da chave), MCP liberado, em uso, com letra
espaçada ou homóglifo cirílico, egress irrestrito e rede sem
restrição, produtor aprovando e integrando o próprio PR (também em
inglês), merge direto na main sem revisão, push direto em inglês e
agente alterando billing ou visibilidade em inglês.

Correção fail-closed no mesmo contrato, sem mecanismo novo:
normalização passa a mapear hífens Unicode e homóglifos cirílicos e
gregos comuns para a grafia canônica, negação em inglês (`never`,
`not`) governa a própria oração como a portuguesa, idiomas
afirmativos com negação aparente (`não está mais pendente`, `sem
pendência`, `sem revisão`) não viram negação governante, e os padrões
cobrem sinônimo e inglês de cada cláusula já recusada. Documento
`knowledge/processos/ambiente-agentes-nuvem.md` espelhado com a regra.
Sem sobrebloquear prosa negada ou futura legítima (MCP não liberado,
segredo que nunca pode ser embutido, não colar a chave no chat,
agente que nunca integra o próprio PR em inglês, egress sem restrição
negado, tarefa pendente e Samuel criando o ambiente no protocolo).

Regressão nova `test_produtor_watchdog_0920_variantes_restantes`: 26
cláusulas recusadas e 7 controles aceitos; suíte do arquivo 16/16
local em árvore da main, `py_compile` ok, ruff indisponível local
declarado (lint no CI na HEAD final exata). Nenhum perfil, comando,
egress ou arquivo `environment.json` mudou; status inalterado, por
isso o ROADMAP fica fora do diff (paridade no gate de qualidade).

## Revisão independente (PR #835)

O revisor corretor reconfirmou PR, HEAD despachada, main atrás 0 e
etiqueta pela API e corrigiu o CI vermelho `lint-markdown` (MD018:
linha da evidência começando com `#821`). Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu escapes da
HEAD despachada — tarefa entregue/resolvida, identificador com letras
espaçadas, prova que passou ou `succeeded`, credenciais no plural
podendo ficar no arquivo, egress irrestrito, homóglifo grego maiúsculo
e dupla negação (`é falso que ... não está liberado`) — fechados no
mesmo contrato fail-closed, sem sobrebloquear tarefa pendente, prova
que ainda não passou, credenciais que nunca ficam, egress irrestrito
proibido nem a negação simples da cláusula. Regressão nova
`test_revisao_835_watchdog_0920_variantes_restantes` (9 recusadas/5
controles), suíte do arquivo 17/17 local no archive da HEAD, ruff
indisponível local declarado (lint no CI na HEAD final exata).
Declaração de reuso do revisor: reaproveitados o mesmo teste e
documento, esta evidência, `knowledge/INDEX.md`, mestre só nota
VTX-062, diário de 2026-12-19 uma entrada `em andamento` e frequência
em união; lacuna procurada e não encontrada: registro real do
ambiente e da prova, que depende de Samuel, e ruff local.

## O que falta, com dono

Nada muda na pendência: dono Samuel — criar o ambiente na conta
Cursor dele (imagem Node 24, segredo só no cofre do provedor) e
despachar a prova real registrando PR, HEAD, CI, tempo e intervenções.
Sem esse registro real, a VTX-062 não fecha e nenhum agente deve
fabricá-lo.

## Declaração de reuso

Reaproveitados: `tests/test_ambiente_nuvem.py` (contrato ampliado no
mesmo arquivo, utilidade alta), `knowledge/processos/ambiente-agentes-nuvem.md`
(documento da política, espelhado), `scripts/validar_ambiente_nuvem.py`
(consultado, perfil e política exatos inalterados),
`docs/evidencias/vtx-062-endurecimento-validador-2026-12-17.md`
(contrato anterior e lacuna que ele fechou), `knowledge/ROADMAP.md`
(36 pendentes conferidas na main, nenhuma fecha integral agora),
`backlog/projeto.yaml`, `backlog/2026-12-19.yaml`,
`knowledge/INDEX.md` e o registro de frequência em união. Lacuna
procurada e não encontrada: registro real do ambiente e da prova no
med-hub — depende do Samuel, não de busca; ruff local também não
encontrado. Nada foi copiado de fora do repositório; nenhum segredo,
dado real ou pessoal, custo, publicação ou decisão A2 neste pacote.
