# VTX-147 — raiz da cópia descartável como ponto de montagem (2026-12-17)

## Estado

Parcial nomeada, não concluída (`em andamento` preservado no mestre
e no diário de 2026-12-17, uma entrada em cada). Entregável
`knowledge/seguranca/sandbox-codigo-ia.md`. Reverificação pela API
sobre a `main` `c9b149b1`: mestre e diário `em andamento`, uma
entrada em cada, ROADMAP (37 pendentes) listando a VTX-147 na
linha do entregável, nenhum PR da VTX-147 aberto (abertos de
outras frentes não tocados: #731 VTX-251, #733 VTX-081, #734
VTX-172, #735 VTX-154). Achado da frente ChatGPT não publicado,
sem correção nem regressão naquela frente por falta de Ruff/testes
locais; esta entrega é do produtor subagente, área disjunta.

## Lacuna executável sondada só com sintético

`validar_worktree` em `scripts/sandbox_agente.py` recusava ponto de
montagem estritamente dentro da cópia (`raiz in ponto.parents`),
mas aceitava a raiz da cópia ela própria como ponto de montagem
(`ponto != raiz` excluía a igualdade). Bind mount de diretório do
host — ou outro sistema de arquivos montado nela — atrás de nome
inocente passava como cópia descartável, e a escrita do agente no
único mount gravável iria para fora dela. Reproduzido só com
sintético na `main` atual (ponto de montagem simulado igual à
raiz: aceito; montagem dentro da cópia: já recusava).

## Correção no mesmo validador

- `scripts/sandbox_agente.py`: ponto de montagem igual à raiz
  também recusa, pela mesma mensagem sem ecoar caminho. Sem
  mountinfo (fora do Linux), raiz em dispositivo diferente do pai
  também recusa; cópia comum dentro de um ponto de montagem (pai
  montado, raiz não, ex.: subdiretório de `/tmp`) continua
  permitida, sem sobrebloqueio.
- `tests/test_sandbox_agente.py`: regressão sintética nova — raiz
  como ponto de montagem recusa antes do Docker, raiz em outro
  dispositivo que o pai recusa e cópia dentro de ponto de montagem
  continua permitida. Local: 13/13 no arquivo; ruff indisponível
  local e suíte completa só no CI, declarados.
- `knowledge/seguranca/sandbox-codigo-ia.md` §4 alinhado; nenhum
  limite, flag de isolamento ou perfil mudou.
- Mestre e diário de 2026-12-17 na mesma entrada `em andamento`,
  frequência do produtor registrada, entrada no
  `knowledge/INDEX.md`; ROADMAP regenerado pelo gerador oficial
  idêntico ao da `main` (sem diff, 37 pendentes), paridade no gate
  de qualidade.

## Declaração de reuso

Reaproveita o validador da cópia e o ensaio de montagem dos
endurecimentos anteriores da VTX-147 (bind mount dentro da cópia,
`_pontos_de_montagem` lendo mountinfo), o padrão de regressão
sintética com Docker simulado de `tests/test_sandbox_agente.py`, o
guia §4 e o registro de frequência da VTX-076. Nenhuma dependência
nova, nenhum código copiado de fora do repositório, catálogo
VTX-300 não tocado. Lacuna: a validação continua por
nome/caminho/dispositivo conhecido — não prova que arquivo com
outro nome não contenha segredo nem detecta bind mount se o
mountinfo estiver ilegível e o dispositivo for o mesmo do pai.

## Limites nomeados (parcial)

- Dono Samuel: imagem aprovada para uso operacional no host.
- Agente real (não sintético) em worktree descartável com essa
  imagem.
- Imposição no runtime Cursor/VS Code (piloto VTX-279).

Sem A2 executada, custo, publicação, segredo, dado pessoal ou
mudança administrativa. Só sintético. Produtor não mescla nem
revisa o próprio PR.

## Correção do revisor independente (mesma HEAD em revisão)

Variante do mesmo mecanismo reproduzida só com sintético: o parser do
mountinfo decodificava com `errors="replace"`, então ponto de
montagem com byte não UTF-8 no nome virava U+FFFD, não casava com a
raiz (que o sistema de arquivos devolve com surrogateescape) e bind
mount do mesmo dispositivo na raiz escapava. Mountinfo presente mas
vazio/mascarado (sem nem a montagem de `/`) ou ilegível também virava
"sem montagem" em silêncio ou erro cru. Correção no mesmo validador:
leitura em bytes com `surrogateescape`, mountinfo presente ilegível,
vazio ou sem a montagem da raiz recusa fail-closed sem ecoar caminho;
mountinfo ausente (fora do Linux) segue conjunto vazio, com o
dispositivo da raiz contra o pai valendo. Regressão sintética nova
(nome não UTF-8, espaço escapado em octal, vazio, sem raiz, ilegível,
ausente): 14/14 locais no arquivo; ruff indisponível local declarado,
suíte completa e CI integral na HEAD final exata. Sondagem do revisor
sem divergência: montagem em arquivo/profunda dentro da cópia recusa,
ancestral montado e irmão com prefixo textual permitem, raiz com
barra final/`./` recusa, raiz em outro dispositivo recusa mesmo com
mountinfo ancestral.
