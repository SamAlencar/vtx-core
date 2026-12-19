# VTX-227 — bloqueio com qualificador, sinal malformado e instante futuro (parcial nomeada)

Data: 2026-12-18. Base/main da auditoria:
`387cbe70940150247e211fa2016f96f30c6dc52e`. Abertos ao despachar, em
áreas disjuntas e não tocados: os PRs de números 733 (VTX-081), 735
(VTX-154) e 742 (VTX-251); frentes do ChatGPT VTX-091/187/302/118/162/285 não
duplicadas. PR anterior da tarefa, #723, já mesclado.

## Aceite do mestre e reverificação

Dar ao revisor uma identidade própria (conta GitHub ou GitHub App) e
fazer `scripts/mesclar_pr.sh` aceitar o veredito só dessa identidade:
comentário no formato de veredito publicado por outra identidade é
recusado; o veredito da identidade do revisor na HEAD exata é aceito.

Reverificado pela API na main acima: mestre `em andamento`, entregável
`scripts/mesclar_pr.sh`, depende de VTX-214; diário de 2026-12-17 com
uma entrada VTX-227 `em andamento`; ROADMAP lista a tarefa; nenhuma
decisão de ativação em `backlog/decisoes.yaml`. Ruleset `29515867`
reverificado somente-leitura: ativo em `refs/heads/main`, sem bypass,
`allow_auto_merge=false`, `required_approving_review_count=0`,
`require_code_owner_review=false` e checks obrigatórios `unittest`,
`lint-python`, `qualidade` e `ci-required`. Nenhuma configuração foi
alterada, nenhuma conta foi criada.

## Lacunas fail-open encontradas por sondagem sintética

Sobre o portão mesclado, só com casos sintéticos (stub de `gh`, sem
rede nem conta real), liberavam o merge atrás de aprovação anterior:

- **Bloqueio com qualificador era ignorado:** `Veredito final:`,
  `Veredito (final):`, `Veredito do revisor:`, plural `Vereditos:` e
  fechamento de negrito `**Veredito**:` não casavam o reconhecimento
  de bloqueio. Acento precomposto (`Veredíto:`) e invisível novo
  partindo a palavra (caractere tag, braille em branco) também
  escondiam o sinal. De quebra, a classe do separador casava por
  acidente letras como `u` e dígitos (faixa acidental dos travessões
  multibyte na classe), e o travessão como separador não casava de
  verdade.
- **Sinal malformado sumia da fila:** comentário de bloqueio com
  `user` nulo, review `CHANGES_REQUESTED` com `user` nulo, review
  `COMMENTED` com estado em caixa variante e review `APPROVED` com
  corpo não-texto eram descartados em silêncio; a aprovação anterior
  liberava sozinha.
- **Instante futuro vencia o bloqueio:** aprovação (comentário ou
  review formal) datada de 9998 ordenava depois de qualquer bloqueio
  real. Bloqueio com `updated_at` anterior à criação ordenava antes
  da aprovação e sumia.
- **Etiqueta e login em outra grafia:** etiqueta sensível com acento
  combinante, pontuação final ou hífen não exigia o aval delegado;
  autor com espaço no login parecia outra pessoa para a conferência
  de produtor.

## Correção entregue

- **Bloqueio com qualificador:** o reconhecimento aceita plural,
  fechamento de negrito/HTML, qualificador entre parênteses ou até
  três palavras antes do separador obrigatório; normalização ganha
  acento precomposto, tag, braille e travessão virando hífen, e a
  classe do separador fica só ASCII. Sem sobrebloquear prosa que só
  menciona o veredito (`O veredito anterior foi discutido...`),
  bloqueio só de HEAD antiga com qualificador nem aprovação legítima.
  A liberação segue exigindo a primeira linha exata.
- **Sinal malformado nunca some:** comentário/review com identidade
  ausente ou malformada, estado de review fora do conjunto da API ou
  corpo não-texto entra na fila como recusa nomeada no seu instante
  (aprovação válida posterior ainda pode superar); `DISMISSED` e
  `PENDING` seguem fora, e comentário comum sem sinal não bloqueia.
- **Instante íntegro:** instante válido exige data real, não futura
  (margem de um dia) e não anterior à era do GitHub; cronologia
  invertida de comentário vale pelo instante maior.
- **Etiqueta e login íntegros:** etiqueta sensível normalizada com
  combinante, acento, pontuação e hífen/underscore; login de autor e
  executor conferido no formato do GitHub.
- Documentação alinhada em `AGENTS.md` e em
  `knowledge/processos/porta-para-producao.md` §1.

## Evidência e limites declarados

- `tests/test_mesclar_pr.py`: 4 testes novos com stub de `gh`
  (qualificador e grafias sem sobrebloquear prosa/HEAD antiga; sinal
  malformado; instante futuro e cronologia invertida; etiqueta
  variante e login malformado), totalizando 61 testes no arquivo.
- Suíte do arquivo executada localmente pelo produtor: 61/61 verdes.
  Ruff indisponível no ambiente local (declarado;
  `lint-python` do CI na HEAD exata é o portão) e suíte completa só
  no CI.
- ROADMAP regenerado pelo gerador oficial (base 18/12/2026, 37
  pendentes; status, título e entregável da VTX-227 inalterados).
  ROADMAP nunca editado à mão.
- O script mantém o modo executável; a escrita é por lote da API com
  modo `100755` declarado e o diff do PR deve ser conferido na
  revisão.

## Declaração de reuso

Reusado sem duplicar: allowlist, modo de ativação, fila de vereditos,
`bloqueio_no_corpo`, stub de `gh` e fixture de checks das entregas
anteriores da VTX-227, roteiro de ativação de
`porta-para-producao.md` §3, retrato de checks obrigatórios do
ruleset reverificado na VTX-250, esquema de frequência de acesso e
gerador oficial do ROADMAP. Esta entrega não edita governança,
CODEOWNERS, template de PR nem retrato da proteção, para não duplicar
VTX-172/250.

## Follow-up da revisão do PR #746 (2026-12-18)

O PR #746 foi aprovado pelo Tzu na HEAD
`56b2331fbd11d25b13d0685813335ec32ee4b300`, sincronizado por ele para
`d33166771f6115fd661507722eb341b2f8e794e3` sobre a main
`6319f409e42a84f81043aa8fa3ecc6e039eb5448`, com CI 22/22 verde nessa
HEAD exata, e mesclado por ele (merge
`6200ab1b113de69b9f9a91b0e4e1c173741feb8e`). Na sondagem de variantes
do mesmo mecanismo, só com sintético e fora da HEAD mesclada, o revisor
independente reproduziu fail-open atrás de aprovação anterior:

- **Qualificador mais longo ou em outra grafia:** `Veredito final do
  revisor independente:` (quatro ou mais palavras), `Veredito nº 2:`,
  `Veredito (final) (revisado):`, `Veredito do revisor (final):`,
  `**Veredito final**:`, `*Veredito final*:`, `<strong>Veredito
  final</strong>:`, `Veredito [final]:`, `Veredito «final»:`,
  `Veredito final/revisado:` e `Veredito final, Mudanças necessárias`
  (vírgula como separador) ficavam escondidos.
- **Etiqueta sensível em outra grafia:** fullwidth
  (`ｐｒｅｃｉｓａ ｄｏ ｓａｍｕｅｌ`), tab ou quebra de linha entre as
  palavras e sufixo depois da frase (`precisa do Samuel (urgente)`)
  não exigiam o aval delegado.

Correção no mesmo portão, sem sobrebloquear prosa que só menciona o
veredito, bloqueio só de HEAD antiga nem etiqueta distinta
(`precisa do Samuelzinho`, `não precisa do Samuel`): o qualificador
aceita até oito tokens (palavra com barra/hífen/nº, parêntese,
colchete, guillemets e fechamento de ênfase/HTML) antes do separador,
que passa a incluir a vírgula; separador fraco (`.` ou `,`) só é
sinal com valor de veredito na linha, para prosa longa não
sobrebloquear. A etiqueta normaliza fullwidth e tab/quebra como
espaço e vale também com sufixo depois da frase. Dois testes novos
sintéticos com stub de `gh` (63 no arquivo); ruff indisponível local
declarado, CI integral na HEAD exata do follow-up. Revisão e merge do
follow-up são de revisor independente; o produtor do follow-up não
revisa nem mescla.

## Correção do revisor do PR #752 (2026-12-18)

A HEAD inicial do follow-up (`227325d9150f567f00e6835688ec1f003910626d`)
ficou vermelha em `unittest`/`ci-required`: o teste da etiqueta
fullwidth tinha a segunda metade como string crua (escapes literais),
então a etiqueta sintética não era fullwidth de verdade. Correção do
revisor corretor, sem devolver ao produtor: escapes reais no teste e,
na sondagem de variantes do mesmo mecanismo só com sintético, mais
fail-open atrás de aprovação anterior fechado no mesmo portão —
qualificador com mais de oito tokens (agora até dezesseis), `n.º`,
chaves e ângulos no qualificador e etiqueta sensível com prefixo
(`urgente: precisa do Samuel`), sem sobrebloquear prosa, HEAD antiga
nem etiqueta distinta (`não precisa do Samuel`, inclusive com
prefixo). Regressões nos mesmos dois testes (63 no arquivo, verdes
localmente; ruff indisponível local declarado, CI integral na HEAD
final exata). Sincronização em união sem reversão sobre a main com o
merges dos PRs #747/VTX-251, #750/VTX-300 e #748/VTX-154 e #749/VTX-172 (mestre e frequência).

## Follow-up da revisão do PR #752 (2026-12-18)

O PR #752 foi aprovado e mesclado como parcial nomeada (merge
`5497da9786eec1424d5cffffa85ef08f44321c64`, veredito na HEAD exata
`c7a65d7bee36fada3d7736dde9da60fcf486b603`, CI 22/22 verde). Na
sondagem do revisor, só com sintético e fora da HEAD mesclada,
liberavam atrás de aprovação anterior: qualificador entre parênteses
com mais de 60 caracteres ou aninhado, `【final】`, separador fraco
`?`/`!`/`~`/`…` e qualificador com `&`/`+`/`@`/apóstrofo; e
dispensavam o aval delegado etiqueta sensível com pontuação, barra ou
travessão entre as palavras, prefixo/sufixo com barra e letras
math-bold/circled. Fechado no mesmo portão: conteúdo de colchetes até
200 caracteres, `【】`/`『』`, fechamento solto, símbolos `&+@` como
token do qualificador (até 32 tokens), apóstrofo dentro da palavra,
separadores fracos `?!~…` só com valor de veredito na linha (prosa em
pergunta não sobrebloqueia), pontuação da etiqueta virando espaço em
vez de sumir e letras math-bold/circled normalizadas — sem
sobrebloquear prosa, HEAD antiga nem etiqueta distinta
(`precisa do Samuelzinho`, `não precisa do Samuel` inclusive com
hífen, `imprecisa do Samuel`). Regressões nos mesmos dois testes (63
no arquivo); declaração de reuso acima vale também para este
follow-up (mesmos arquivos reaproveitados, nenhuma lacuna nova de
reuso). Produtor do follow-up não revisa nem mescla; branch congelada.

## Correção do revisor do PR #763 (2026-12-18)

Revisão independente sondou variantes do mesmo mecanismo só com
sintético e reproduziu escapes na HEAD do produtor: parênteses com
mais de 200 caracteres e qualificador com mais de 32 tokens,
separadores `/`, `•`, `→` e `»`, colchetes `〚〛`/`⁽⁾`, símbolos
`#`/`$`/`%` no qualificador e etiqueta em math-italic, sans,
monospace, double-struck, fraktur e parenthesized dispensavam o
bloqueio ou o aval. Correção no mesmo portão: abertura de
parênteses/colchetes como token solto (qualificador longo tokenizado,
até 128 tokens), `〚〛`/`⁽⁾`/`⦅⦆`, separadores fracos `/•·→»` só com
valor de veredito na linha, símbolos `# $ %` como token e letras dos
demais estilos Unicode normalizadas na etiqueta — sem sobrebloquear
prosa com separador fraco nem etiqueta distinta negada. Regressões
nos mesmos dois testes (63 no arquivo); declaração de reuso acima
vale também para esta correção (mesmos arquivos reaproveitados,
nenhuma lacuna nova de reuso). Revisor não mescla com CI vermelho:
`qualidade`/`ci-required` vermelhos só no Gitleaks cross-branch
(diagnosticador dedicado), pronto aguardando CI integral verde na
HEAD final exata para veredito e merge.

## Continuação da revisão do PR #763 (2026-12-18)

Com o gate `qualidade` destravado na main pelos fingerprints exatos
do PR #765, a revisão independente sincronizou esta branch em união
sem reversão sobre a main atual e sondou variantes do mesmo
mecanismo só com sintético na HEAD despachada
`33fb0a1fa342f28b0325b17a09024fdbfde452d0`: qualificador com mais
de 128 tokens, colchetes `〈〉`/`《》`/`〔〕`/`⟦⟧`/`⟪⟫`/`❨❩`/`⦃⦄`,
separadores fracos `^`, `\`, `"`, `'`, crase, `_`, `*`, `+`, `&`,
`@`, `#`, `$`, `%` e de colchete, símbolos `^ \ " '` e crase no
qualificador, marcadores `›`/`‣`/`◦`/`▪` e etiqueta sensível em
small caps, sobrescrito/modificador e indicador regional liberavam
atrás de aprovação anterior ou dispensavam o aval delegado.
Correção no mesmo portão: qualificador até 512 tokens, os colchetes
acima como par e soltos, separadores fracos novos só com valor de
veredito na linha, símbolos novos como token do qualificador e
letras small caps/sobrescrito/regional normalizadas na etiqueta
(inclusive a negação e o sufixo distinto) — sem sobrebloquear prosa
com separador fraco, bloqueio só de HEAD antiga nem etiqueta
distinta negada. Regressões nos mesmos dois testes (63 no arquivo,
verdes localmente em árvore simulada; ruff indisponível local
declarado, CI integral na HEAD final exata); declaração de reuso
acima vale também para esta continuação (mesmos arquivos
reaproveitados, nenhuma lacuna nova de reuso). Mestre/diário uma
entrada `em andamento`, frequência em união, ROADMAP fora do diff
(status/título/entregável inalterados; paridade no gate qualidade).

## Reconciliação do achado do revisor dedicado (2026-12-18)

O revisor dedicado do ChatGPT registrou no comentário 7833522830,
sobre a HEAD `8ee8cfd73b91e30bc8484e353f5719838dbadf10`, bloqueio
de `lint-python` com 13 diagnósticos RUF001/RUF003 em
`tests/test_mesclar_pr.py` e lacuna de cobertura acima do teto de
512 tokens do qualificador. Reproduzido só com sintético nesta
revisão: bloqueio com 513, 600 e 2000 tokens liberava atrás de
aprovação anterior (o teto `{0,512}` fazia a captura falhar e o
sinal sumir), enquanto 512 bloqueava. Correção no mesmo portão sem
enfraquecer regra: qualificador sem teto de tokens (repetição
ilimitada), regressões sintéticas com 513 palavras e 600 símbolos
bloqueando e prosa longa de 600 palavras sem valor de veredito
passando (sem sobrebloqueio), e grafias ambíguas do arquivo de
teste em escape Unicode (`\u3014`, `\u3015`, `\u2768`, `\u2769`,
`\u2039`, `\u203a`, `\u1d0f`), preservando em tempo de execução
exatamente os mesmos caracteres sintéticos cobertos. Sincronização
em união sem reversão sobre a main atual (mestre só a linha
VTX-227, diário uma entrada `em andamento`, frequência em união
com ids únicos, ROADMAP fora do diff/paridade no gate qualidade;
`scripts/mesclar_pr.sh` modo 100755). Declaração de reuso acima
vale também para esta reconciliação (mesmos arquivos
reaproveitados, nenhuma lacuna nova de reuso); ruff indisponível
local declarado, lint e CI integral na HEAD final exata.

## Revisão independente rodada 05:20 (PR #763)

HEAD despachada `825560ec27e5b814a73dcefc8c58d6575325cc6c` sobre a
main `78fc93c01f72d161b3c360f7e704241ddb957d06` (merge do PR #768),
CI 22/22 verde reconferido nessa HEAD, um comentário (achado do
revisor dedicado 7833522830, já reconciliado) e zero reviews; sem
duplicar veredito. Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu liberação atrás de aprovação anterior
com separadores fracos fullwidth/geométricos (＝；｜¦‽▶❯⇒×≠©’«‚
e afins), colchetes novos (⟮⟯⦇⦈⦋⦌❪❫〘〙⁅⁆⸨⸩ e aspas-colchete
‚‘/„“), símbolo do qualificador colado ou espaçado (¦•·≠©°§†‰’”→⇒)
e etiqueta subscrita dispensando o aval. Correção no mesmo portão
fail-closed: separadores fracos novos só bloqueiam com valor de
veredito na linha (prosa com separador fraco segue liberada),
colchetes novos como token solto do qualificador (pares novos como
alternativa quebravam a captura por backtracking e foram
descartados), símbolo do qualificador não consome o separador
quando seguido de valor de veredito, ×/÷ fora da classe de palavra
e subscritos no mapa da etiqueta. Regressões sintéticas nos mesmos
dois testes (escapes Unicode, sem RUF001/RUF003), `AGENTS.md` e
`porta-para-producao.md` alinhados, sincronização em união sem
reversão sobre a main pós-#768 (mestre só a linha VTX-227, diário
uma entrada `em andamento`, frequência em união com ids únicos,
arquivos da main preservados, ROADMAP fora do diff/paridade no gate
qualidade, `scripts/mesclar_pr.sh` modo 100755). Declaração de
reuso: mesmos arquivos reaproveitados das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário e esta
evidência), úteis; nenhuma lacuna nova de reuso. Ruff indisponível
local declarado; sondagem e testes locais sintéticos declarados no
veredito, lint e CI integral na HEAD final exata.

## Revisão independente rodada 06:50 (PR #763)

HEAD despachada `2ba778d191f9bfae4d4ecc3879b903da1b4abb98` sobre a
main `5b9dd48a0e9ee3dec20007f214d07475d59827f4` (merge do PR #757;
ressincronizado sobre a main pós-#771/#770 durante a revisão),
sem check runs nessa HEAD reconfirmado; três comentários e zero
reviews — achado de lint do revisor dedicado (7833522830) já
reconciliado, favorável em HEAD antiga (7835457620) e triagem
aguardando CI integral (7836385949) reconciliados sem duplicar
veredito. Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu liberação atrás de aprovação anterior com
separadores fracos novos (menos matemático, círculo/quadrado
cheio, setas, fullwidth de interrogação/exclamação/til/barra,
vírgula/ponto ideográfico, reticências de dois pontos, hífens,
barras matemáticas e de caixa, pontos médios de outros alfabetos,
estrela vazia, losango/coração, visto/cruz pesados e graus
Celsius/Fahrenheit), colchetes novos (⧘⧙⧚⧛⧼⧽, aspas de
citação, colchetes de canto, formas pequenas/fullwidth, ⟅⟆ e
parênteses subscritos), símbolo do qualificador novo (til,
parágrafo, estrela, registrado, marca, mais-menos, comparações,
infinito, somatório/produtório/integral, delta/pi), bloqueio sem
separador depois do qualificador e etiqueta com homóglifo
cirílico/grego/armênio/IPA dispensando o aval. Correção genérica
no mesmo portão fail-closed, sem enumerar símbolo a símbolo:
qualquer símbolo é separador fraco (só bloqueia com valor de
veredito na linha; separadores fortes `:=;|>-` inalterados),
qualquer símbolo é token do qualificador (sem consumir o
separador quando seguido de valor de veredito), separador
zero quando valor de veredito segue o qualificador e mapa de
homóglifos cirílico/grego/armênio/IPA na etiqueta, sem
sobrebloquear prosa com separador fraco, bloqueio só de HEAD
antiga nem etiqueta distinta negada (inclusive negação com
homóglifo). Regressões sintéticas representativas nos mesmos
dois testes (escapes Unicode, sem RUF001/RUF003), `AGENTS.md` e
`porta-para-producao.md` alinhados, sincronização em união sem
reversão sobre a main pós-#757/#771/#770 (mestre só a linha VTX-227,
diário uma entrada `em andamento`, frequência em união com ids
únicos, arquivos da main preservados, ROADMAP fora do
diff/paridade no gate qualidade, `scripts/mesclar_pr.sh` modo
100755). Declaração de reuso: mesmos arquivos reaproveitados das
seções anteriores (`scripts/mesclar_pr.sh`,
`tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário e
esta evidência), úteis; nenhuma lacuna nova de reuso. Ruff
indisponível local declarado; os dois testes do mecanismo
rodaram locais em árvore simulada, lint e CI integral na HEAD
final exata.

## Revisão independente — rodada 07:20 (PR #763)

HEAD despachada `f67a433e3cfbcb7c666f79c4f2667c08fde0e754` sobre a
main `abd9eb0c57ac7ad99d3b48a459e2d995d46fae89` (behind 0, CI 22/22
verde reconferido, 3 comentários e 0 reviews — achado de lint
7833522830 já reconciliado, favorável em HEAD antiga 7835457620 e
triagem aguardando CI 7836385949 reconciliados sem duplicar
veredito; revisor anterior interrompido após o push, sem
veredito/merge). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético: bloqueio com separador emoji/símbolo genérico,
NBSP, invisível e valor sem acento/caixa alta já falhava fechado
(12/12 recusados, prosa legítima aceita), mas etiqueta com
homóglifo copta em qualquer letra da frase, schwa no lugar do e,
sigma lunate no lugar do s, cherokee no lugar do a e lisu nas
letras correspondentes dispensava o aval (21/21 liberavam atrás
de aprovação simples). Correção no
mesmo mapa de homóglifos da etiqueta no portão fail-closed, sem
sobrebloquear etiqueta distinta negada (inclusive negação com
homóglifo copta) nem etiqueta de outra pessoa. Regressões
sintéticas no mesmo teste (escapes Unicode, sem RUF001/RUF003);
suíte do arquivo 63/63 local em árvore simulada antes da correção e
testes do mecanismo após a correção; ruff indisponível local
declarado, lint e CI integral na HEAD final exata. Declaração de
reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso. A main avançou durante o CI (merge do PR #766, main
`8a3def176192b9a2ebcc0a2fd17f0964bef6deb6`) e chegou aprovação do
revisor dedicado na HEAD anterior (comentário 7838323701),
reconciliada sem duplicar veredito; ressincronização em união sem
reversão sobre a main pós-#766 (mestre só a linha VTX-227, diário
uma entrada `em andamento` ao lado da VTX-302, frequência em união
366 registros ids únicos, arquivos do #766 preservados), aguardando
CI integral na nova HEAD final. ROADMAP fora do diff/paridade no
gate qualidade; modo 100755 preservado no lote.

## Revisão independente — rodada 08:05 (PR #763)

HEAD despachada `a2e3d6ed233d2247ac051c0900820b7d53a7081b` sobre a
main `8a3def176192b9a2ebcc0a2fd17f0964bef6deb6` (CI 22/22 verde
reconferido nessa HEAD, etiqueta `precisa do Samuel` presente;
main ao despachar `552aa35ef89b7462810114c21637de0fc1dec657`,
branch atrás dela). Quatro comentários e zero reviews — achado de
lint 7833522830 já reconciliado, favorável em HEAD antiga
7835457620, triagem aguardando CI 7836385949 e aprovação do
revisor dedicado 7838323701 na HEAD `f67a433e` reconciliados sem
duplicar veredito; revisor anterior cancelado sem veredito/merge.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu dispensa do aval com etiqueta em homóglifo
maiúsculo cirílico/grego/armênio (o mapa só tinha as minúsculas e
`ascii_downcase` não alcança essas caixas), marca envolvente
combinante (círculo/quadrado/keycap) partindo a palavra e
variantes latinas/gregas/cirílicas restantes (i sem ponto, s
longo, sigma final, ghe no lugar do r, ye no lugar do e, d/o/l
com traço, cherokee minúsculo). Correção no mesmo mapa de
homóglifos da etiqueta no portão fail-closed, com remoção das
marcas envolventes combinantes na normalização, sem
sobrebloquear etiqueta distinta negada (inclusive negação com
homóglifo maiúsculo ou marca envolvente) nem etiqueta de outra
pessoa. Regressões sintéticas no mesmo teste (escapes Unicode,
sem RUF001/RUF003); sondagem direta da normalização e testes do
mecanismo locais em árvore simulada declarados no veredito, ruff
indisponível local declarado, lint e CI integral na HEAD final
exata. Sincronização em união sem reversão sobre a main
`552aa35e` (mestre só a linha VTX-227, diário uma entrada
`em andamento`, frequência em união com ids únicos, arquivos da
main preservados, ROADMAP fora do diff/paridade no gate
qualidade, `scripts/mesclar_pr.sh` modo 100755). Declaração de
reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

## Revisão independente — rodada 09:50 (PR #763)

HEAD despachada `590dcd1df1290ed88d72975fc3cede08e6d334d2` sobre a
base `f74a9775db0e492239ffaa04adaca20398f334ce`, CI
`qualidade`/`ci-required` vermelhos (Gitleaks, 3 vazamentos
aparentes cross-branch) e mergeable dirty/conflito com a main
`31f72f4455770d6916d18222c3cd0d959c81523e` (merge do #773, que
trouxe `.gitleaksignore` para falsos positivos sintéticos);
etiqueta `precisa do Samuel` presente. Sete comentários e zero
reviews reconciliados sem duplicar veredito: achado de lint
7833522830 já corrigido, aprovações em HEADs antigas 7835457620,
7838323701 e 7839185310, triagens aguardando CI/sincronização
7836385949, 7839777949 e 7840417108 — nenhum estendido à HEAD
final sem novo veredito. Sincronização em união sem reversão
sobre a main atual (pós-#773/#783): fingerprints exatos do
`.gitleaksignore` em união sem afrouxar regra nem reproduzir
valor (varredura local do histórico completo e das branches de
origem sem vazamentos), mestre só a linha VTX-227, diário uma
entrada `em andamento`, frequência em união com ids únicos,
arquivos e modos da main preservados (`scripts/mesclar_pr.sh`
100755), ROADMAP fora do diff/paridade no gate qualidade.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu dispensa do aval com etiqueta em
modificador maiúsculo, numeral romano, script/letterlike
(script e/euler/o/m/l, angstrom, ohm), IPA (esh, m virado, v
virado), cirílico estendido (o barrado, schwa, palochka, u
reto, el/em com cauda, che com descendente e vogais
precompostas), armênio vo minúsculo, cherokee (vogais, s, ma e
minúsculas), ligadura (ß/œ/æ), rho símbolo e invisível ou
combinante novo partindo a palavra (seletor de variação
suplementar, tag, mongol, interlinear, formato shorthand/
musical e combinantes de outros blocos). Correção no mesmo
mapa de normalização da etiqueta do portão fail-closed, com
remoção dos invisíveis/combinantes também na normalização do
corpo, sem sobrebloquear etiqueta distinta negada (inclusive
negação com eng ou invisível novo) nem etiqueta de outra
pessoa. Regressões sintéticas no mesmo teste (escapes Unicode,
sem RUF001/RUF003); teste da etiqueta verde localmente, ruff
indisponível local declarado, lint e CI integral na HEAD final
exata. Declaração de reuso: mesmos arquivos das seções
anteriores (`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`,
`AGENTS.md`, `knowledge/processos/porta-para-producao.md`,
mestre/diário, esta evidência e o registro de frequência),
úteis; nenhuma lacuna nova de reuso.

## Revisão independente — rodada 12:05 (PR #763)

HEAD despachada `1412e905b72cf8eb5b8a90cc7a51e9aeec84d2f9` sobre a
base `52143742a758e62215da86b4c5b40d55e3471b6c` (merge do #790),
CI 22/22 verde nessa HEAD, etiqueta `precisa do Samuel` presente,
branch atrás da main atual (merge do #795) e mergeable dirty.
Oito comentários e zero reviews reconciliados sem duplicar
veredito: achado de lint 7833522830 já corrigido, aprovações do
revisor dedicado em HEADs antigas 7835457620, 7838323701 e
7839185310 e triagens/mudanças necessárias 7836385949,
7839777949, 7840417108 e 7841422761 — nenhum estendido à HEAD
final sem novo veredito. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu dispensa do aval com
etiqueta em homóglifo latino/IPA restante (p/r/e/c/i/s/a/d/o/m/
u/l com traço, gancho, virado ou forma epigráfica/cherokee s).
Correção no mesmo mapa de normalização da etiqueta do portão
fail-closed, sem sobrebloquear etiqueta distinta negada nem
`Samuelzinho`. Regressões sintéticas no mesmo teste (escapes
Unicode, sem RUF001/RUF003); teste da etiqueta local em árvore
simulada, ruff indisponível local declarado, lint e CI integral
na HEAD final exata. Sincronização em união sem reversão sobre a
main atual (mestre só a linha VTX-227, diário uma entrada
`em andamento`, frequência em união com ids únicos, arquivos e
modos da main preservados, `scripts/mesclar_pr.sh` 100755,
ROADMAP fora do diff/paridade no gate qualidade). Declaração de
reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna
nova de reuso.

## Revisão independente — rodada 13:50 (PR #763, redespacho)

HEAD despachada `8cee5fe6b8c98a67a72a3a37a26d0c25031b7494`, CI
22/22 verde nessa HEAD, etiqueta `precisa do Samuel` presente,
branch atrás 8 da main `26c864ac4e06f547fd979dd8e13a3c9a73f64303`
(merge do #802) e mergeable dirty. Nove comentários e zero reviews
reconciliados sem duplicar veredito: aprovações do revisor dedicado
em HEADs antigas, triagens e a triagem de reconciliação 7845721778
na HEAD despachada (sem novo veredito) — nenhum estendido à HEAD
final sem novo veredito. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético (etiqueta, bloqueio com qualificador e
controles legítimos), reproduziu dispensa do aval com etiqueta com
dígito/símbolo como letra (`d0`, `prec1sa`, `pr3cisa`, `preci5a`,
`S@muel`, `Samue1`, ordinal/grau como o, barra final como l) e
homóglifo restante (épsilon lunate, yi cirílico, r longa, c lunate
como c, d retroflexo, m com gancho, palochka como l, i de
informação); bloqueio com qualificador não escapou nas variantes
sondadas. Correção no mesmo mapa de normalização da etiqueta do
portão fail-closed (dígito/símbolo só colado a letra, sem derrubar
fronteira de prefixo com barra/@), sem sobrebloquear etiqueta
distinta negada (inclusive negação com dígito), `Samuelzinho` nem
`samuel2`. Regressões sintéticas no mesmo teste (escapes Unicode,
sem RUF001/RUF003); testes focados locais em árvore simulada, ruff
indisponível local declarado, lint e CI integral na HEAD final
exata. Sincronização em união sem reversão sobre a main atual
(arquivos da main pós-#799/#802 preservados, mestre só a nota da
VTX-227, diário uma entrada `em andamento`, frequência em união
com ids únicos, `scripts/mesclar_pr.sh` 100755, ROADMAP fora do
diff/paridade no gate qualidade). Declaração de reuso: mesmos
arquivos das seções anteriores (`scripts/mesclar_pr.sh`,
`tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

## Revisão independente — watchdog 20:35 (PR #763)

HEAD despachada `92a94efc9ab92598817edb85e69b042c4d64058c`, CI
22/22 verde nessa HEAD, etiqueta `precisa do Samuel` presente,
branch atrás 214 da main `8e130713a17ec08edcddadef4a5d382c2d54ba4d`
(merge do #803) e mergeable dirty. Dez comentários e zero reviews
reconciliados sem duplicar veredito: aprovações do revisor dedicado
em HEADs antigas, triagens e a triagem 7856064160 na HEAD despachada
(sem veredito, sincronização bloqueada na conexão dele) — nenhum
estendido à HEAD final sem novo veredito. Sincronização em união sem
reversão sobre a main atual pela rota do helper (árvore mesclada
completa, `.gitleaksignore` da main mais os fingerprints exatos
cross-branch do PR #804 (SHAs públicos citados, sem afrouxar
regra; o gate varre todas as refs), arquivos da main
preservados, mestre só a nota da VTX-227, diário uma entrada
`em andamento`, frequência em união com ids únicos,
`scripts/mesclar_pr.sh` 100755, ROADMAP fora do diff/paridade no
gate qualidade). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu bloqueio escondido atrás de aprovação
anterior com valor fora da lista reconhecida e separador fraco ou
sem separador (`Mudancas necessarias` sem cedilha, `Rejeitado`,
`Indeferido`, `Desaprovado`, `Vetado`, `Changes requested`,
`Reprovação`, `Bloqueio`, `Negativa`, `Recusa`, `Pendência`,
`Correções necessárias`, `Aguardando correções`, `Suspenso`,
`Impedido`, feminino/plural e `Mudança necessária`) e dispensa do
aval com etiqueta em sigma grego, weierstrass, estimated, armênio
restante (yiwn/piwr) e mtavruli; a negação com nu grego ou mtavruli
sobrebloqueava a etiqueta distinta. Correção no mesmo portão
fail-closed (vocabulário de valor ampliado nas cinco ocorrências e
homóglifos restantes no mapa da etiqueta), sem sobrebloquear prosa
que só menciona o veredito nem etiqueta distinta negada.
Regressão sintética nova
`test_revisao_763_watchdog_2035_valor_e_etiqueta_restantes`
(22 bloqueios, 3 prosas, 11 etiquetas que exigem o aval e 4
distintas negadas; escapes Unicode, sem RUF001/RUF003); suíte do
arquivo 63/63 local em árvore simulada antes da correção e
regressão nova verde depois, ruff indisponível local declarado,
lint e CI integral na HEAD final exata. Declaração de reuso: mesmos
arquivos das seções anteriores (`scripts/mesclar_pr.sh`,
`tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

## Limite nomeado — por que segue parcial

Nenhuma conta GitHub ou GitHub App do revisor foi criada, nenhuma
credencial foi gerada e nenhuma variável foi configurada em ambiente
real: isso é decisão A2/conta de Samuel, junto com ligar aprovação
obrigatória e revisão de dono no ruleset (VTX-172/VTX-250). A VTX-227
permanece `em andamento` (parcial nomeada), não concluída. Fechamento
exige, na ordem do roteiro: Samuel criar/configurar a identidade,
definir `VTX_REVISOR_LOGINS` e `VTX_EXIGIR_IDENTIDADE_REVISOR=1` no
ambiente do verificador, registrar evidência real de veredito aceito
dessa identidade e de outra recusada na HEAD exata e só depois a trava
do ruleset.

Sem A2 executado, custo, conta nova, segredo, dado pessoal ou real,
publicação ou mudança administrativa; só sintético. Classe sensível
(portão de merge e regra de processo): etiqueta `precisa do Samuel`.
Produtor não mescla nem revisa o próprio PR; merge só após CI verde e
veredito independente na HEAD final exata.

## Revisão independente — watchdog 21:05 (PR #763)

HEAD despachada `2e0128a0902bd76f2fd58263dec79155559f3c14` sobre a
main `8e130713a17ec08edcddadef4a5d382c2d54ba4d`, etiqueta
`precisa do Samuel`, CI ao despacho 20 verdes e `unittest` em
andamento; 10 comentários e 0 reviews reconciliados sem duplicar
(vereditos e triagens só em HEADs superadas; o revisor da rodada
anterior foi interrompido por timeout após corrigir/sincronizar
nesta HEAD, sem veredito/merge). A main avançou durante a revisão
com o merge do PR #808 (`d2459571d555adacb5164f3b16b817a5229fc2fc`);
sincronização em união sem reversão sobre a main atual (arquivos
preservados como estão, mestre só a nota da VTX-227, diário uma
entrada `em andamento`, frequência em união com ids únicos,
`scripts/mesclar_pr.sh` 100755, ROADMAP fora do diff/paridade no
gate qualidade). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu bloqueio escondido atrás de aprovação
anterior com valor em inglês ou substantivo restante e separador
fraco ou sem separador (`Rejected`, `Blocked`, `Denied`, `Refused`,
`Declined`, `Disapproved`, `Vetoed`, `Failed`, `Pending`,
`Not approved`, `On hold`, `Hold`, `Rejeição`, `Indeferimento`,
`Desaprovação`, `Veto`, `Suspensão`, `Impedimento`, `Objeção`,
`Ressalvas`, `Em espera`, `Segurar`) e dispensa do aval com
etiqueta com dígito/símbolo inicial ou final (`5amuel`, `$amuel`,
`Samue!`) e homóglifo restante (armênio reh, l virado, s com traço,
izhitsa, uk). Correção no mesmo portão fail-closed (vocabulário de
valor ampliado nas cinco ocorrências e homóglifos/dígito/símbolo
restantes no mapa da etiqueta), sem sobrebloquear prosa que só
menciona o veredito nem etiqueta distinta negada. Regressão
sintética nova
`test_revisao_763_watchdog_2105_valor_e_etiqueta_restantes`
(24 bloqueios, 2 prosas, 9 etiquetas que exigem o aval e 5
distintas negadas; escapes Unicode, sem RUF001/RUF003); suíte do
arquivo 64/64 local em árvore simulada na HEAD despachada e
regressões 20:35/21:05 verdes depois da correção, ruff indisponível
local declarado, lint e CI integral na HEAD final exata.
Declaração de reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

## Revisão independente — watchdog 21:35 (PR #763)

HEAD despachada `e39908d32bae0e9e0aeb55fa58d6b717d5eb6a53` sobre a
base `1ff6ab596c12c48aadb32d88b79e348b8d9fc59a`, main atual
`1904f1e1389fb92b5e64a8831fe8f232b3cd1ae7` pós-#809 (atrás 3),
etiqueta `precisa do Samuel`, 10 comentários e 0 reviews
reconciliados sem duplicar (vereditos só em HEADs superadas;
revisores anteriores interrompidos por timeout sem veredito/merge
nesta HEAD). CI nessa HEAD: `unittest` e `ci-required` vermelhos,
restante verde; o log do `unittest` (job 155566326796) mostra uma
única falha, reproduzida localmente em árvore simulada: a etiqueta
sintética com exclamação final não exigia o aval, porque a
normalização da rodada 21:05 trocava o símbolo final por `l`
(duplicando a letra final do nome) e o padrão deixava de casar.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu a mesma dispensa com dígito/símbolo como
letra ou excedente curto após palavra completa da etiqueta e com
exclamação interna. Correção no mesmo portão fail-closed: exclamação
interna normalizada como `i` e padrão final aceitando um
caractere excedente derivado de homóglifo após cada palavra da
etiqueta (sufixo numérico comum segue etiqueta distinta),
espelhado na negação, sem sobrebloquear etiqueta distinta
(diminutivo, advérbio) nem negação. Regressão sintética nova
`test_revisao_763_watchdog_2135_etiqueta_excedente` (14 etiquetas
que exigem o aval e 6 distintas/negadas; escapes Unicode, sem
RUF001/RUF003). Sincronização em união sem reversão sobre a main
atual (arquivos do #809 preservados como estão, mestre com as notas
VTX-227 da branch e VTX-252 da main, diário com a continuação da
VTX-252 da main, frequência em união por linhas originais com ids
únicos, `.gitleaksignore` da main como está fora do diff, ROADMAP
fora do diff/paridade no gate qualidade). Ruff indisponível local
declarado, lint e CI integral na HEAD final exata. Parcial nomeada
preservada; pendência de Samuel inalterada (identidade distinta do
revisor e trava administrativa, A2 não executada). Declaração de
reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

## Revisão independente — watchdog 22:20 (PR #763)

HEAD despachada `e51f27fe` sobre a main `1904f1e1` pós-#809
(atrás 0), etiqueta `precisa do Samuel`, 10 comentários e 0 reviews
reconciliados sem duplicar (vereditos só em HEADs superadas; revisor
da rodada 21:35 interrompido por timeout após empurrar essa HEAD,
sem veredito/merge). CI nessa HEAD: `qualidade` vermelho,
`unittest` em execução, demais verdes listados e `ci-required`
ainda não listado. Diagnóstico do `qualidade` pelo log sanitizado
do job: Gitleaks de histórico completo com 7 vazamentos, sem
nenhum valor lido ou impresso. Isolamento por metadados: os 7 são
falsos positivos cross-branch do PR #810 já isolados pelos
revisores das frentes vizinhas — SHAs públicos de commit citados
em diário/evidência (regra `sourcegraph-access-token`, 4
fingerprints do commit intermediário `ab475a32`) e rótulos
sintéticos de teste (regra `generic-api-key`, fingerprints dos
commits intermediários `ab475a32`/`680e907d`); o scanner varre
todas as refs e derruba PR alheio. Correção: `.gitleaksignore` em
união com os 11 fingerprints exatos já validados na branch do
PR #811, onde o `qualidade` está verde, sem afrouxar regra alguma e
sem tocar nos PRs vizinhos. Sondagem limitada de variantes do
mesmo mecanismo, só com sintético, reproduziu dispensa do aval com
letra duplicada dentro da palavra da etiqueta (`precisaa`,
`preecisa`, `precissaa`, `dooo`, `Samueel`, `Samuelll`); correção
no mesmo portão fail-closed: a normalização da etiqueta colapsa
letras repetidas, espelhado na negação, sem sobrebloquear etiqueta
distinta (diminutivo, advérbio, sufixo numérico comum) nem
negação. Regressão sintética nova
`test_revisao_763_watchdog_2220_etiqueta_letra_duplicada` (6
etiquetas que exigem o aval e 5 distintas/negadas; escapes
Unicode, sem RUF001/RUF003), verde localmente em árvore simulada;
ruff indisponível local declarado, lint e CI integral na HEAD
final exata. Mestre só a nota da VTX-227, diário uma entrada
`em andamento`, frequência em união com ids únicos, ROADMAP fora
do diff/paridade no gate qualidade. Parcial nomeada preservada;
pendência de Samuel inalterada (identidade distinta do revisor e
trava administrativa, A2 não executada). Declaração de reuso:
mesmos arquivos das seções anteriores (`scripts/mesclar_pr.sh`,
`tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis, mais o
`.gitleaksignore` em união das frentes vizinhas; nenhuma lacuna
nova de reuso.

## Revisão independente — watchdog 22:50 (PR #763)

HEAD despachada `5cca21a5c2f417cf54518298d214c3256f0ae086` sobre a
main `3ce1e336ea1632ac2171c4630b5c12f37f98538b` pós-#811 (atrás 0),
CI 22/22 verde nessa HEAD, etiqueta `precisa do Samuel`, 10
comentários e 0 reviews reconciliados sem duplicar (nenhum veredito
nesta HEAD). Sondagem limitada de variantes do mesmo mecanismo, só
com sintético: valores de bloqueio em formato de veredito e em
prosa com separador fraco seguiram bloqueando sem sobrebloquear
prosa legítima, mas etiqueta semanticamente idêntica com preposição
variante ou omitida (`precisa de Samuel`, `precisa Samuel`),
advérbio ou título interposto (`precisa muito do Samuel`,
`precisa do sr Samuel`), `needs Samuel` e omissão de letra
(`precsa`, `Samul`) dispensava o aval delegado. Correção no mesmo
portão fail-closed: o padrão da etiqueta aceita essas variantes,
espelhado na negação, sem sobrebloquear etiqueta distinta
(diminutivo, outro nome, advérbio) nem negação. Regressão sintética
nova `test_revisao_763_watchdog_2250_etiqueta_preposicao_e_interposto`
(11 etiquetas que exigem o aval e 7 distintas/negadas), verde
localmente em árvore simulada junto das regressões 21:35/22:20;
ruff indisponível local declarado, lint e CI integral na HEAD
final exata. Mestre só a nota da VTX-227, diário uma entrada
`em andamento`, frequência em união com ids únicos, ROADMAP fora
do diff/paridade no gate qualidade. Parcial nomeada preservada;
pendência de Samuel inalterada (identidade distinta do revisor e
trava administrativa, A2 não executada). Declaração de reuso:
mesmos arquivos das seções anteriores (`scripts/mesclar_pr.sh`,
`tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.

Ressincronização em união sem reversão sobre a main
`0e0a38f66e6b024d8cf4600a8e94518f2ecd9a20` pós-#810 (a main avançou
durante o CI da HEAD corrigida): arquivos da VTX-076 preservados
como estão, mestre com as notas VTX-227 e VTX-076, diário com as
duas entradas, frequência em união com 554 registros de ids
únicos, ROADMAP fora do diff/paridade no gate qualidade; parcial
nomeada e pendência de Samuel inalteradas.

## Revisão independente — watchdog 23:20 (PR #763)

HEAD despachada `558610e2ade1a0761c351683a74ef757d0114a2b` sobre a
main `0e0a38f66e6b024d8cf4600a8e94518f2ecd9a20` pós-#810 (atrás 0,
ressincronização em união do revisor anterior reconciliada sem
duplicar), CI integral 22/22 verde nessa HEAD, etiqueta
`precisa do Samuel`, 10 comentários e 0 reviews reconciliados
(vereditos só em HEADs superadas). Sondagem limitada de variantes
do mesmo mecanismo, só com sintético: etiqueta com `4` como A
(`S4muel`, `54muel`, `d4 Samuel`) e apelido (`Sam`, `Samu`,
`needs Sam`) dispensava o aval delegado, e valor de bloqueio
restante com separador fraco (`barrado`, `travado`, `congelado`,
`cancelado`, `devolvido`, `aguardar`, `segura`, `não mesclar`,
`do not merge`, `not ready`, `ajustes necessários`) ficava
escondido atrás de aprovação anterior. Correção no mesmo portão
fail-closed: normalização da etiqueta mapeia `4` para A e o padrão
aceita o apelido, espelhado na negação, e a lista de valores de
bloqueio ganha os termos restantes em todas as ocorrências, sem
sobrebloquear etiqueta distinta (`Samira`, `Sandra`, `Samuca`,
diminutivo, negação) nem prosa sem palavra-sinal. Regressão
sintética nova
`test_revisao_763_watchdog_2320_etiqueta_4_apelido_e_valor_restante`
(6 etiquetas que exigem o aval, 6 distintas/negadas, 11 valores
que bloqueiam e 3 prosas), verde localmente em árvore simulada
junto da sondagem; ruff indisponível local declarado, lint e CI
integral na HEAD final exata. Mestre só a nota da VTX-227, diário
uma entrada `em andamento`, frequência em união com ids únicos,
ROADMAP fora do diff/paridade no gate qualidade. Parcial nomeada
preservada; pendência de Samuel inalterada (identidade distinta
do revisor e trava administrativa, A2 não executada). Declaração
de reuso: mesmos arquivos das seções anteriores
(`scripts/mesclar_pr.sh`, `tests/test_mesclar_pr.py`, `AGENTS.md`,
`knowledge/processos/porta-para-producao.md`, mestre/diário, esta
evidência e o registro de frequência), úteis; nenhuma lacuna nova
de reuso.
