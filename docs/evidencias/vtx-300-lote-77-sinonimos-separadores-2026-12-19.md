# VTX-300 — lote 77: sinônimos de rótulo e separadores restantes (2026-12-19)

Parcial nomeada (não concluída), produtor Devi nos bastidores,
pós-merge do PR #838 (VTX-147 parcial nomeada) em 2026-12-19
14:21 America/Sao_Paulo, regra da vaga do orquestrador (produção
em paralelo sem abrir PR; o orquestrador abre 1 por vez). Fila
reconfirmada pela API antes de produzir: 0 PRs abertos no
`SamAlencar/vtx-core`, main `15daa4e1b67e35d08d88e8cbf526b798f32c39d3`
(merge do #838); pacote VTX-250 parcial nomeada abrindo pela vaga
e pacote VTX-076 parcial nomeada pronto atrás (HEAD `10fed052`),
ambos intocados, nenhum PR aberto por este produtor. Nenhuma das
36 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial
ou concepção aprovada; passo executável é o follow-up nomeado do
lote 76 registrado no estado das frentes às 13:36 (achado de
sondagem descartado sem push).

## Reverificação dos bloqueados (contagem na main atual)

`python3 scripts/validar_catalogo.py` na main atual: 75 recursos,
**135 documentos com metadados completos, 10 em curadoria
pendente, 0 sem registro**. Os 10 bloqueados seguem intactos: seis
exclusões de escopo da matriz do lote 36 sob a decisão A2-2026-003
(dono Samuel, revogar a exclusão) e os registros de VTX-251,
VTX-147, VTX-292 e VTX-285, `em andamento` (dono: cada tarefa
fechar com evidência verificável). Nenhuma promoção, maturidade,
proprietário ou revisão foi inferida; A2-2026-003 não executada.

## Lacuna reproduzida (só sintético)

Sondagem só com valores sintéticos sobre `contem_sensivel` da
main reproduziu os escapes do follow-up nomeado: sinônimo de
rótulo de credencial seguido de valor opaco misto — "codigo
secreto:", "codigo secreto do usuario:", "codigos secretos:",
"seed phrase:", "mnemonic:", "mnemonic phrase:", "frase
semente:", "frase mnemonica:", "ssh key:", "chave ssh:", "totp:"
sozinho e "cookie de sessao:" — e separador restante entre
rótulo conhecido e valor — "senha ~", "senha @", "senha #",
"senha ,", "senha .", "token ~", "api key #", "segredo @",
"credencial ,", "password .", "senha do usuario ~" e "token de
acesso @", todos seguidos de valor opaco misto sintético. Os
demais itens do follow-up (verification code, session cookie,
webhook com três segmentos extras e Google OAuth mais curto) já
estavam recusados na main atual e não foram duplicados.

## Correção fail-closed, sem sobrebloquear

No mesmo `scripts/validar_catalogo.py`, em `PADROES_SENSIVEIS`,
sem segundo parser: um padrão novo do lote 77 cobre os rótulos
conhecidos e os sinônimos acima, com até três qualificadores em
prosa, separador `:`, `=`, `~`, `@`, `#`, `,` ou `.` e valor
opaco misto (letra e dígito, 6+ caracteres, referência `VTX-\d`
excluída). Sem sobrebloqueio: "codigo secreto: deve ser
guardado", "seed phrase: nunca compartilhar", "mnemonic:
documentado", "ssh key: configurada", "totp: configurado",
"senha ~ documentada", "token @ documentado", "chave ssh:
registrada no cofre", "cookie de sessao: expira no logout",
"frase semente: nao versionar", "senha, token e credencial no
cofre" e "token de acesso. Politica definida" seguem aceitos.
Regressão sintética nova em `tests/test_catalogo_coringa.py`: 24
recusadas e 12 controles novos no mesmo teste de
grafias/formatos; suíte do arquivo 33/33 local na árvore da main
com a correção, `validar_catalogo.py` ok (135/10/0), ruff
indisponível local declarado (lint no CI da HEAD final).
ROADMAP fora do diff (status, título e entregável inalterados;
paridade no gate qualidade), sem edição manual.

## Declaração de reuso

Reaproveitados e úteis: `scripts/validar_catalogo.py`
(instrumento do aceite), `tests/test_catalogo_coringa.py`
(regressões dos lotes 67–76),
`docs/evidencias/vtx-300-lote-76-atribuicao-prosa-2026-12-19.md`
(bloqueados, mecanismo e follow-up nomeado), `knowledge/INDEX.md`,
`knowledge/ROADMAP.md`, `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, além da skill
`github_official_change` e do conector `custom.github-vtx`.
Lacuna: nenhuma de skill/knowledge/script/template além das
variantes do mesmo mecanismo; ruff local indisponível, declarado.

Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio pacote; orquestrador abre pela vaga
após os pacotes VTX-250 e VTX-076, sincronizando em união sem
reversão se a main avançar.

Nota de sincronização da vaga (2026-12-19): pacote sincronizado
em união sem reversão sobre a main atual pós-#839/#840 (arquivos
desses merges preservados, diário/INDEX/mestre só nota VTX-300,
frequência em união sem duplicar, ROADMAP fora do diff com
status inalterado); parcial nomeada preservada, sem revisão,
veredito ou merge por quem abriu.

Nota da revisão independente (2026-12-19, PR #841): sondagem só
com sintético sobre a HEAD do produtor reproduziu escapes da
mesma classe — sinônimo próximo (recovery/backup phrase, seed
words, codigo reserva, cookie de autenticacao), qualificador
além de três palavras nos rótulos novos, vírgula/ponto sem
espaço antes e separador restante `; - / _ ! ? * + % $ ^ & \`
ou valor entre parênteses/colchetes/chaves direto após o
rótulo. Correção fail-closed no mesmo padrão do lote 77, sem
ampliar escopo: `-/_` só com espaços (slug/campo como
`medicao-tokens-byok.md`/`token_count2` não sobrebloqueia),
qualificador longo só com separador forte (prosa do catálogo
real não sobrebloqueia) e `otp` sozinho fora do padrão de
prosa (query promocional é controle existente; campo `otp`
segue coberto). Regressão sintética nova: 26 recusadas e 10
controles; suíte do arquivo 33/33 local, `validar_catalogo.py`
ok (135/10/0), `validar_backlog.py`/`validar_index.py` ok,
ruff indisponível local declarado (lint no CI da HEAD final).
Reuso do revisor: este documento, `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, `knowledge/INDEX.md` e
`registro/frequencia-acesso/2026-12.jsonl`, além da skill
`github_official_change` e do conector `custom.github-vtx`;
nenhuma lacuna de skill/knowledge/script/template além das
variantes do mesmo mecanismo. Parcial nomeada preservada, 10
bloqueados intactos; sem A2, custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa; só sintético.
