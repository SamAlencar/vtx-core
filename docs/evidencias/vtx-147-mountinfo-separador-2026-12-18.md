# VTX-147 — separador forjado no mountinfo (2026-12-18)

## Estado

Parcial nomeada, não concluída (`em andamento` preservado no mestre
e no diário de 2026-12-18, uma entrada em cada). Entregável
`knowledge/seguranca/sandbox-codigo-ia.md`. Reverificação pela API
sobre a `main` `c362200b` (reverificada em `6319f409` e
sincronizada em união sem reversão após os merges dos PRs
746 e 745): mestre
e diário de 2026-12-17 `em andamento`, uma entrada em cada,
ROADMAP (37 pendentes) listando a VTX-147 uma vez na linha do
entregável, nenhum PR da VTX-147 aberto (abertos de outras
frentes não tocados: #745 VTX-300 e #747 VTX-251, com revisores
próprios; produtores VTX-154/081/172 e frentes ChatGPT
VTX-091/118/162/187/261/302 disjuntos).

## Lacuna executável sondada só com sintético

Variantes do mecanismo de mountinfo/raiz/montagem ainda não
cobertas pelos endurecimentos anteriores (mountinfo em bytes com
surrogateescape, presente ilegível/vazio/sem `/` recusa, linha
malformada, ponto relativo/não canônico, escape octal fora dos
quatro do kernel, raiz da cópia como ponto de montagem). O parser
separava linhas com `splitlines()` e campos com `split()`, que
quebram em qualquer espaço Unicode — mas o kernel escapa só
espaço, tabulação, quebra de linha e barra em octal e emite cru
qualquer outro caractere do nome. Reproduzido só com sintético na
`main` atual:

- Linha forjada com espaço, NBSP (U+00A0) ou tabulação crus no
  ponto de montagem e um campo omitido truncava o caminho no
  campo do ponto de montagem e passava como válida: bind mount
  atrás de nome com espaço/NBSP/tabulação ficava escondido atrás
  do nome truncado, sem casar com a raiz da cópia.
- Opções de montagem forjadas (sem `rw`/`ro` inicial, que o
  kernel sempre emite) e id de montagem em dígito Unicode ou com
  zero à esquerda também passavam — este último furava a
  unicidade do id comparada como texto.
- No sentido contrário, nome legítimo com NBSP, U+2028 ou form
  feed (que o kernel emite cru no mountinfo) quebrava a linha e
  era recusado: qualquer montagem do sistema com nome assim
  sobrebloqueava toda cópia.

## Correção no mesmo validador

- `scripts/sandbox_agente.py`: separador fiel ao kernel — linha
  termina só em quebra de linha e campo é separado só por espaço
  simples, campo vazio (espaço duplo/borda) recusa; opções de
  montagem precisam começar com `rw`/`ro`; tipo de sistema de
  arquivos sem forma de caminho; ids ASCII sem zero à esquerda
  (montagem, pai, `major:minor` e campo opcional); raiz dentro do
  sistema de arquivos também absoluta canônica, inclusive na
  forma de arquivo apagado (`/.#nome//deleted`). Fail-closed, sem
  ecoar caminho.
- Sem sobrebloqueio: nome legítimo com NBSP, U+2028 ou form feed
  casa com o ponto de montagem real, opções `ro`/`rw` do kernel,
  tipo `fuse.portal`, raiz de arquivo apagado e o mountinfo real
  do ambiente seguem aceitos.
- `tests/test_sandbox_agente.py`: regressão sintética nova — 10
  linhas forjadas recusadas e formas legítimas acima aceitas,
  incluindo o mountinfo real do ambiente quando presente. Local:
  16/16 no arquivo (29/29 nos três arquivos do sandbox); ruff
  indisponível local e suíte completa só no CI, declarados.
- `knowledge/seguranca/sandbox-codigo-ia.md` §4 alinhado; nenhum
  limite, flag de isolamento ou perfil mudou.
- Mestre e diário de 2026-12-18, uma entrada `em andamento` em
  cada, frequência do produtor registrada, entrada no
  `knowledge/INDEX.md`; ROADMAP pelo gerador oficial em árvore
  simulada idêntico ao da `main` (sem diff, 37 pendentes),
  paridade no gate de qualidade.

Correção do revisor independente (rodada watchdog das 00:50,
sincronização em união sem reversão sobre a `main` `0808ffa4` do
merges dos PRs 747/VTX-251 e 750/VTX-300 e 748/VTX-154 e 749/VTX-172): variantes do mesmo mecanismo
reproduzidas só com sintético ainda passavam — sufixo
`//deleted` sem caminho virava `/` e satisfazia a montagem da
raiz sem ela existir, byte NUL no ponto de montagem, última
linha sem quebra de linha (mountinfo truncado), super-opções
forjadas fora da forma do kernel, opções contraditórias `rw,ro`
e campo opcional repetido do mesmo tipo. Fechadas no mesmo
validador fail-closed, com regressões sintéticas nos mesmos
testes e o mountinfo real do ambiente seguindo aceito; ruff
indisponível local declarado, suíte completa no CI. Frequência
do revisor registrada em união (279 registros, ids únicos).

Continuação da revisão independente (rodada watchdog das 01:20,
revisor anterior interrompido por timeout sem veredito, HEAD
`986fbc0e` sobre a `main` `0808ffa4` reconferida com CI 23/23
verde): variantes do mesmo mecanismo reproduzidas só com
sintético ainda passavam — escape octal fora dos quatro do kernel
na fonte, nas opções e nas super-opções, tabulação crua no ponto
de montagem com todos os campos presentes, tipo de sistema de
arquivos forjado (`..`, `-`, `fuse..portal`), opções duplicadas
ou com valor vazio, campo opcional `shared:0` e id de montagem
desmedido. Fechadas no mesmo validador fail-closed, sem
sobre-bloquear formas legítimas do kernel (NFS, CIFS, overlay,
9p, autofs, `binfmt_misc`, `fuse.portal`, raiz de arquivo
apagado e o mountinfo real do ambiente seguem aceitos; fonte
arbitrária e pai fora do namespace não foram restringidos, pois
o kernel os emite). Regressões sintéticas nos mesmos testes,
16/16 local no arquivo; ruff indisponível local declarado,
suíte completa no CI. Frequência deste revisor registrada em
união (282 registros na união com a main, ids únicos).

Segunda continuação da revisão independente (rodada watchdog
das 02:05, HEAD `ba9884e8` sobre a `main` `5497da97`
reconferida, CI 21/23 nessa HEAD com `qualidade`/`ci-required`
vermelhos só no gitleaks cross-branch, diagnosticador dedicado,
sem enfraquecer o gitleaks; nenhum comentário ou review prévio,
sem veredito duplicado): variantes do mesmo mecanismo
reproduzidas só com sintético ainda passavam — id de montagem
0, major:minor 0:0, campo opcional em combinação ou ordem que
o kernel não emite (`unbindable` com `shared`/`master`,
`propagate_from` sem `master`, ordem fora de
shared/master/propagate_from/unbindable) e chave de opção ou
super-opção começando com dígito/pontuação ou terminando em
pontuação. Fechadas no mesmo validador fail-closed, sem
sobre-bloquear propagação legítima (`shared` e `master`
coexistindo, `master` com `propagate_from`, `unbindable`
sozinho), chave legítima com dígito/sublinhado
(`inode64`, `nr_inodes`) nem o mountinfo real do ambiente.
Regressões sintéticas nos mesmos testes; ruff indisponível
local declarado, suíte completa no CI. Frequência deste
revisor registrada em união (283 registros, ids únicos). Sem
veredito nem merge nesta rodada: a HEAD final aguarda o
gitleaks sair dos refs e o revisor seguinte aguarda CI
integral verde na HEAD final exata antes de dar veredito. A
HEAD inicial desta continuação ficou vermelha também em
`unittest` (descrição da lacuna no registro de frequência
acima do teto de 240 caracteres do esquema), corrigida pelo
revisor encurtando a descrição, sem mudar o validador.

## Declaração de reuso

Reaproveita o validador da cópia e o parser estrito de mountinfo
dos endurecimentos anteriores da VTX-147 (`_pontos_de_montagem`,
`caminho_canonico`, escape octal só dos quatro do kernel), o
padrão de regressão sintética com Docker simulado de
`tests/test_sandbox_agente.py`, o guia §4 e o registro de
frequência da VTX-076. Nenhuma dependência nova, nenhum código
copiado de fora do repositório, catálogo VTX-300 não tocado.
Lacuna: a validação continua por nome/caminho/dispositivo
conhecido — não prova que arquivo com outro nome não contenha
segredo, e mountinfo perfeitamente forjado (indistinguível do
formato do kernel, omitindo a montagem) continua fora do alcance
deste parser; o que fecha aqui é a forma malformada que truncava
o caminho ou sobrebloqueava nome legítimo.

## Limites nomeados (parcial)

- Dono Samuel: imagem aprovada para uso operacional no host.
- Agente real (não sintético) em worktree descartável com essa
  imagem.
- Imposição no runtime Cursor/VS Code (piloto VTX-279).

Sem A2 executada, custo, publicação, segredo, dado pessoal ou
mudança administrativa. Só sintético. Produtor não mescla nem
revisa o próprio PR.

## Sincronização independente com a main após o PR #765

A main estava em `093026729949cb24121a24dc08e7ef261c2cfe85`. A tentativa de clone falhou por DNS (`Could not resolve host: github.com`); a sincronização foi feita pela Git Data API, sem bypass: merge commit `c8f306ceb7706e4a68b6a2be2f6f4555f490704f`, com pais na ordem HEAD anterior do PR e main. A árvore preservou os oito arquivos do pacote e as alterações da main, inclusive as entradas VTX-187 no INDEX e na frequência. A ordem do JSONL foi preservada; comparação com a main mostra quatro linhas adicionais, sem reescrita do histórico. HEAD de revisão após ajuste de ordenação: `774acad6c94757191190c527b0c97612a34e3645`, descendente do merge commit e com base exatamente na main acima. A revisão final aguarda CI integral nesta HEAD.
