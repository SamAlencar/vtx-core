# VTX-300 — lote 78: follow-up do lote 77/PR #841 (2026-12-19)

Parcial nomeada (não concluída), produtor Devi nos bastidores
com autorização expressa de Samuel em 2026-12-19 para
trabalhar da árvore baixada e enviar pela API helper, regra
da vaga do orquestrador: nenhum PR aberto por este
produtor; pacote inteiro atrás da vaga, produzido sobre a
main `7f10ac8c` com o PR #843 (VTX-311) ocupando a vaga e
sincronizado em união sem reversão sobre a main atual
`194ab589` pós-#843 antes do envio da branch (arquivos
desse merge preservados, diário/mestre só nota VTX-300,
frequência em união sem duplicar). É a correção pendente do lote 77: o PR
#841 mesclou (merge `c4a764b3`, HEAD `071c0ea5`) sem a
correção preparada pelo revisor redespachado registrada no
estado das frentes às 15:37, cujo push parou por aviso de
segurança sobre a árvore baixada.

## Reverificação dos bloqueados (contagem na main atual)

`python3 scripts/validar_catalogo.py` na main atual: 75
recursos, **135 documentos com metadados completos, 10 em
curadoria pendente, 0 sem registro**. Os 10 bloqueados
seguem intactos: seis exclusões de escopo da matriz do lote
36 sob a decisão A2-2026-003 (dono Samuel, revogar a
exclusão) e os registros de VTX-251, VTX-147, VTX-292 e
VTX-285, `em andamento` (dono: cada tarefa fechar com
evidência verificável). Nenhuma promoção, maturidade,
proprietário ou revisão foi inferida; A2-2026-003 não
executada. VTX-300 segue parcial nomeada/`em andamento`.

## Lacuna reproduzida (só sintético)

Sondagem só com valores sintéticos sobre `contem_sensivel`
da main reproduziu os escapes do estado das frentes às
15:37: sinônimo próximo de rótulo seguido de valor opaco
misto — "pass phrase:", "chave de recuperacao:" e com
acento, "chave mestra:", "mestra:", "master key:",
"verification phrase:", "mnemonico:" e com acento, "frase
de recuperacao:" e com acento, "palavras semente:" e
"seed:" sozinho — e separador restante entre rótulo
conhecido e valor — "senha >", "senha —" (travessão),
"senha –" (meio-traço), "senha •" (bullet), "senha ·"
(ponto médio), "senha « valor »" e "senha »" (aspas
angulares) e valor entre aspas direto após o rótulo
(aspa dupla, simples ou angular), inclusive com
qualificador ("senha do usuario >") e sem espaço
("senha>valor"). Todos escapavam; os controles de prosa
sem valor já passavam e seguem passando.

## Correção fail-closed, sem sobrebloquear

No mesmo `scripts/validar_catalogo.py`, no padrão do lote
77 em `PADROES_SENSIVEIS`, sem segundo parser: os sinônimos
acima entram na lista de rótulos (com/sem acento, plural e
`[ _-]` onde o padrão já admite) e os separadores `>`,
travessão, meio-traço, bullet, ponto médio e aspas
angulares entram nas classes de separador dos dois ramos
de qualificador, com valor entre aspas/angulares direto
após o rótulo no ramo de valor envolvido. Só recusa com
valor opaco misto (letra e dígito, 6+ caracteres,
referência `VTX-\d` excluída). Sem sobrebloqueio: "pass
phrase: nunca compartilhar", "chave de recuperacao:
guardada no cofre", "chave mestra: guardada no cofre",
"master key: nao versionar", "verification phrase:
documentada", "mnemonico: documentado", "palavras
semente: nunca compartilhar", "seed: documentada", "senha
— documentada", "senha • documentada", contagem entre
aspas angulares e "senha" entre aspas sem valor seguem
aceitos; o catálogo real segue válido. Regressão sintética
nova em `tests/test_catalogo_coringa.py`: 27 recusadas e
12 controles novos no mesmo teste de grafias/formatos;
suíte do arquivo 33/33 local, `validar_catalogo.py` ok
(135/10/0), `validar_backlog.py`/`validar_index.py` ok,
ROADMAP regenerado pelo gerador e idêntico ao versionado
(status `em andamento` inalterado, fora do diff), ruff
indisponível local declarado (lint no CI da HEAD final).
Sondagem limitada não prova ausência de outras variantes;
próximo lote segue o follow-up nomeado se houver.

## Declaração de reuso

Reaproveitados e úteis: `scripts/validar_catalogo.py`
(instrumento do aceite), `tests/test_catalogo_coringa.py`
(regressões dos lotes 67–77),
`docs/evidencias/vtx-300-lote-77-sinonimos-separadores-2026-12-19.md`
(bloqueados, mecanismo e revisão do PR #841),
`knowledge/INDEX.md`, `knowledge/ROADMAP.md`,
`backlog/projeto.yaml`, `backlog/2026-12-19.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, além da skill
`github_official_change` e do conector `custom.github-vtx`.
Lacuna: nenhuma de skill/knowledge/script/template além
das variantes do mesmo mecanismo; ruff local indisponível,
declarado.

Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético. Produtor
não revisa nem mescla o próprio pacote; orquestrador abre
pela vaga quando ela liberar, sincronizando em união sem
reversão se a main avançar, com revisão independente e CI
integral verde na HEAD final exata.
