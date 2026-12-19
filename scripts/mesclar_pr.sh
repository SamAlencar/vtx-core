#!/usr/bin/env bash
# Portão de merge do vtx-core (VTX-214/VTX-227): só chama gh pr merge com CI
# verde e veredito do revisor na HEAD exata. Com VTX_REVISOR_LOGINS
# configurada (logins separados por vírgula), o veredito — comentário no
# formato ou review formal (APPROVED/CHANGES_REQUESTED) com commit_id igual
# à HEAD — só vale se vier de uma dessas identidades e nunca do autor do PR.
# Sem a variável, vale a fase atual registrada (mesma conta, sessão revisora
# distinta) com aviso explícito; com VTX_EXIGIR_IDENTIDADE_REVISOR=1 (modo
# de ativação da VTX-227), a ausência da allowlist recusa o merge em vez de
# cair para a fase atual, para a configuração perdida nunca virar silêncio.
# Sinais conflitantes ou ambíguos nunca liberam: linha de veredito fora do
# formato exato, review CHANGES_REQUESTED com linha liberadora no corpo,
# veredito negativo em review COMMENTED e empate de instante entre
# liberação e bloqueio recusam o merge (fail-closed). Sem allowlist (fase
# atual), só o veredito liberador do próprio usuário autenticado (executor,
# distinto do autor) conta: autor e terceiro qualquer nunca liberam.
# Comentário liberador editado não libera: a API expõe o login de quem
# criou o comentário, não de quem o editou, então edição posterior pode
# trocar o texto mantendo a identidade aparente do revisor; veredito novo
# se publica em comentário novo (bloqueio editado continua bloqueando).
# O portão só integra SamAlencar/vtx-core, exige os checks obrigatórios do
# ruleset por nome em pass/SUCCESS e recusa metadado/sinal malformado:
# bloqueio com qualificador/plural/acento precomposto/invisível novo,
# sinal com identidade/estado/corpo malformados (nunca some da fila),
# instante futuro ou cronologia invertida e etiqueta sensível em outra
# grafia também não liberam nem ficam escondidos. Follow-up do PR #746:
# qualificador longo/com nº/colchetes/guillemets/barra/vírgula/itálico/
# HTML e etiqueta fullwidth/tab/quebra/prefixo/sufixo também não
# escondem (correção do revisor do PR #752: qualificador com mais de
# oito tokens, n.º, chaves/ângulos e etiqueta com prefixo).
# Follow-up da revisão do PR #752: qualificador aninhado/longo/【】/
# ?!~…/&+@/apóstrofo e etiqueta com pontuação/barra/math-bold/circled
# também não escondem nem dispensam. Correção do revisor do PR #763:
# parênteses/colchetes longos tokenizados (abertura solta, até 128
# tokens), 〚〛/⁽⁾/⦅⦆, separadores fracos /•·→», símbolos # $ % e
# etiqueta em outros estilos Unicode também não escondem/dispensam.
# Continuação da revisão do PR #763: qualificador com mais de 128
# tokens, colchetes 〈〉/《》/〔〕/⟦⟧/⟪⟫/❨❩/⦃⦄, separadores fracos
# ^ \ " ' ` _ * + & @ # $ % e de colchete, símbolos ^ \ " ' ` no
# qualificador e etiqueta em small caps/sobrescrito/regional também
# não escondem nem dispensam. Reconciliação do achado do revisor
# dedicado (comentário 7833522830): o teto de 512 tokens do
# qualificador liberava bloqueio com 513+ tokens atrás de aprovação
# anterior (reproduzido só com sintético); o qualificador não tem
# mais teto de tokens, sem sobrebloquear prosa longa sem valor de
# veredito. Revisao rodada 05:20: separadores fracos
# fullwidth/geometricos, colchetes novos, simbolos no qualificador
# e etiqueta subscrita tambem nao escondem/dispensam, sem
# sobrebloquear prosa com separador fraco.
# Revisao rodada 06:50: separador fraco generico (qualquer simbolo
# so bloqueia com valor de veredito), token de qualificador generico
# e homoglifos cirilico/grego/armenio/IPA na etiqueta tambem nao
# escondem/dispensam, sem sobrebloquear prosa. Revisao rodada 07:20:
# homoglifo copta/schwa/sigma lunate/cherokee/lisu na etiqueta tambem
# nao dispensa o aval, sem sobrebloquear etiqueta distinta negada.
# Revisao rodada 08:05: homoglifo maiusculo cirilico/grego/armenio,
# marca envolvente combinante e variantes latinas/gregas/cirilicas
# (i sem ponto, s longo, sigma final, ghe, ye) na etiqueta tambem
# nao dispensam o aval, sem sobrebloquear etiqueta distinta negada.
# Revisao rodada 09:50: modificador maiusculo, numeral romano,
# script/letterlike, IPA, cirilico estendido, armenio vo, cherokee,
# ligadura e invisivel/combinante novo na etiqueta tambem nao
# dispensam o aval, sem sobrebloquear etiqueta distinta negada.
# Revisao rodada 12:05: homoglifo latino/IPA restante (p/r/e/c/i/
# s/a/d/o/m/u/l com traco, gancho ou virado) na etiqueta tambem
# nao dispensa o aval, sem sobrebloquear etiqueta distinta negada.
# Revisao rodada 13:50: digito/simbolo como letra (0/1/3/5/@/ordinal/
# grau/barra final) e homoglifo restante (epsilon lunate, yi, r longa,
# d retroflexo, m com gancho, palochka, i de informacao) na etiqueta
# tambem nao dispensam o aval, sem sobrebloquear distinta negada.
# Revisao rodada 20:35 (watchdog): valor de bloqueio fora da lista
# (mudancas sem cedilha, rejeitado, indeferido, desaprovado, vetado,
# changes requested, substantivos e feminino/plural) com separador
# fraco ou sem separador, e etiqueta com sigma/℘/℮/armenio restante/
# mtavruli tambem nao escondem/dispensam, sem sobrebloquear prosa nem
# etiqueta distinta negada (nu/mtavruli no nao).
# Revisao watchdog 21:05: valor de bloqueio em ingles/substantivo
# restante (rejected/blocked/denied/not approved/pending/on hold,
# rejeicao/indeferimento/veto/ressalvas/em espera) com separador
# fraco ou sem separador, e etiqueta com digito/simbolo inicial ou
# final (5/$/!) e homoglifo restante (armenio reh, l virado, s com
# traco, izhitsa, uk) tambem nao escondem/dispensam, sem
# sobrebloquear prosa nem etiqueta distinta negada.
# Revisao watchdog 22:50: etiqueta com preposicao variante ou
# omitida, adverbio/titulo interposto, needs Samuel e omissao de
# letra (precsa/Samul) tambem nao dispensa o aval, espelhado na
# negacao, sem sobrebloquear etiqueta distinta.
# Revisao watchdog 23:20: etiqueta com 4 como A (S4muel/54muel/d4)
# e apelido Sam/Samu, e valor de bloqueio restante (barrado/
# travado/congelado/cancelado/devolvido/aguardar/segura/nao
# mesclar/do not merge/not ready/ajustes) com separador fraco
# tambem nao dispensam/escondem, espelhado na negacao, sem
# sobrebloquear etiqueta distinta (Samira/Sandra/Samuca) nem prosa.
set -euo pipefail

uso() {
  echo "uso: $0 <numero-do-pr>" >&2
  exit 2
}

[[ $# -eq 1 && "$1" =~ ^[0-9]+$ ]] || uso
PR="$1"

precisa() {
  echo "mesclar_pr: $*" >&2
  exit 1
}

REPO="$(gh repo view --json nameWithOwner --jq '.nameWithOwner')"
repo_min="$(printf '%s' "$REPO" | tr '[:upper:]' '[:lower:]')"
[[ "$repo_min" == "samalencar/vtx-core" ]] \
  || precisa "este portão só integra SamAlencar/vtx-core (repositório atual: $REPO)."
meta="$(gh pr view "$PR" --json headRefOid,state,labels,url,author,baseRefName,isDraft)"
printf '%s' "$meta" | jq -e '
  type == "object"
  and (.state | type == "string")
  and (.headRefOid | type == "string")
  and (.url | type == "string")
  and (.baseRefName | type == "string")
  and (.isDraft | type == "boolean")
  and (.author | type == "object" and (.login | type == "string"))
  and (.labels | type == "array"
       and all(.[]; type == "object" and (.name | type == "string")))
' >/dev/null || precisa "metadados do PR #$PR malformados; recuso o merge."
estado="$(printf '%s' "$meta" | jq -r '.state')"
sha="$(printf '%s' "$meta" | jq -r '.headRefOid')"
url="$(printf '%s' "$meta" | jq -r '.url')"
sensivel="$(printf '%s' "$meta" | jq -r '[.labels[].name | gsub("[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u206a-\u206f\u20d0-\u20ff\u2800\u3164\ufe00-\ufe0f\ufe20-\ufe2f\ufeff\uffa0]"; "") | gsub("[\\x{e0000}-\\x{e00ff}\\x{e0100}-\\x{e01ef}]"; "") | gsub("[\u180b-\u180d\u180f\ufff9-\ufffc]"; "") | gsub("[\\x{1bca0}-\\x{1bca3}\\x{1d173}-\\x{1d182}]"; "") | gsub("[\u0483-\u0489\u0591-\u05bd\u05bf\u05c1-\u05c2\u05c4-\u05c7\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e4\u06e7-\u06e8\u06ea-\u06ed\u0711\u0730-\u074a\u07a6-\u07b0\u07eb-\u07f3\u0816-\u0819\u081b-\u0823\u0825-\u0827\u0829-\u082d\u0859-\u085b\u08d3-\u08e1\u08e3-\u0902\u093a\u093c\u0941-\u0948\u094d\u0951-\u0957\u0962-\u0963\u0981\u09bc\u09c1-\u09c4\u09cd\u09e2-\u09e3\u1ab0-\u1aff\u1dc0-\u1dff]"; "") | gsub("[\u0300-\u036f]"; "") | gsub("[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]"; " ") | gsub("[\u00e0-\u00e5\u00c0-\u00c5\u0430\u03b1]"; "a") | gsub("[\u00e8-\u00eb\u00c8-\u00cb\u0435\u03b5]"; "e") | gsub("[\u00ec-\u00ef\u00cc-\u00cf]"; "i") | gsub("[\u00f2-\u00f6\u00d2-\u00d6\u043e\u03bf]"; "o") | gsub("[\u00f9-\u00fc\u00d9-\u00dc]"; "u") | gsub("[\u00e7\u00c7]"; "c") | gsub("[\uff21\uff41]"; "a") | gsub("[\uff23\uff43]"; "c") | gsub("[\uff24\uff44]"; "d") | gsub("[\uff25\uff45]"; "e") | gsub("[\uff29\uff49]"; "i") | gsub("[\uff2c\uff4c]"; "l") | gsub("[\uff2d\uff4d]"; "m") | gsub("[\uff2f\uff4f]"; "o") | gsub("[\uff30\uff50]"; "p") | gsub("[\uff32\uff52]"; "r") | gsub("[\uff33\uff53]"; "s") | gsub("[\uff35\uff55]"; "u") | gsub("[\\x{1d41a}\\x{1d400}\\x{24d0}\\x{24b6}]"; "a") | gsub("[\\x{1d41c}\\x{1d402}\\x{24d2}\\x{24b8}]"; "c") | gsub("[\\x{1d41d}\\x{1d403}\\x{24d3}\\x{24b9}]"; "d") | gsub("[\\x{1d41e}\\x{1d404}\\x{24d4}\\x{24ba}]"; "e") | gsub("[\\x{1d422}\\x{1d408}\\x{24d8}\\x{24be}]"; "i") | gsub("[\\x{1d425}\\x{1d40b}\\x{24db}\\x{24c1}]"; "l") | gsub("[\\x{1d426}\\x{1d40c}\\x{24dc}\\x{24c2}]"; "m") | gsub("[\\x{1d428}\\x{1d40e}\\x{24de}\\x{24c4}]"; "o") | gsub("[\\x{1d429}\\x{1d40f}\\x{24df}\\x{24c5}]"; "p") | gsub("[\\x{1d42b}\\x{1d411}\\x{24e1}\\x{24c7}]"; "r") | gsub("[\\x{1d42c}\\x{1d412}\\x{24e2}\\x{24c8}]"; "s") | gsub("[\\x{1d42e}\\x{1d414}\\x{24e4}\\x{24ca}]"; "u") | gsub("[\\x{1d44e}\\x{1d434}\\x{1d482}\\x{1d468}\\x{1d5ba}\\x{1d5a0}\\x{1d5ee}\\x{1d5d4}\\x{1d622}\\x{1d608}\\x{1d656}\\x{1d63c}\\x{1d68a}\\x{1d670}\\x{1d552}\\x{1d538}\\x{1d51e}\\x{1d504}\\x{1d586}\\x{1d56c}\\x{249c}\\x{1f150}\\x{1f130}\\x{1f170}]"; "a") | gsub("[\\x{1d450}\\x{1d436}\\x{1d484}\\x{1d46a}\\x{1d5bc}\\x{1d5a2}\\x{1d5f0}\\x{1d5d6}\\x{1d624}\\x{1d60a}\\x{1d658}\\x{1d63e}\\x{1d68c}\\x{1d672}\\x{1d554}\\x{2102}\\x{1d520}\\x{212d}\\x{1d588}\\x{1d56e}\\x{249e}\\x{1f152}\\x{1f132}\\x{1f172}]"; "c") | gsub("[\\x{1d451}\\x{1d437}\\x{1d485}\\x{1d46b}\\x{1d5bd}\\x{1d5a3}\\x{1d5f1}\\x{1d5d7}\\x{1d625}\\x{1d60b}\\x{1d659}\\x{1d63f}\\x{1d68d}\\x{1d673}\\x{1d555}\\x{1d53b}\\x{1d521}\\x{1d507}\\x{1d589}\\x{1d56f}\\x{249f}\\x{1f153}\\x{1f133}\\x{1f173}]"; "d") | gsub("[\\x{1d452}\\x{1d438}\\x{1d486}\\x{1d46c}\\x{1d5be}\\x{1d5a4}\\x{1d5f2}\\x{1d5d8}\\x{1d626}\\x{1d60c}\\x{1d65a}\\x{1d640}\\x{1d68e}\\x{1d674}\\x{1d556}\\x{1d53c}\\x{1d522}\\x{1d508}\\x{1d58a}\\x{1d570}\\x{24a0}\\x{1f154}\\x{1f134}\\x{1f174}]"; "e") | gsub("[\\x{1d456}\\x{1d43c}\\x{1d48a}\\x{1d470}\\x{1d5c2}\\x{1d5a8}\\x{1d5f6}\\x{1d5dc}\\x{1d62a}\\x{1d610}\\x{1d65e}\\x{1d644}\\x{1d692}\\x{1d678}\\x{1d55a}\\x{1d540}\\x{1d526}\\x{2111}\\x{1d58e}\\x{1d574}\\x{24a4}\\x{1f158}\\x{1f138}\\x{1f178}]"; "i") | gsub("[\\x{1d459}\\x{1d43f}\\x{1d48d}\\x{1d473}\\x{1d5c5}\\x{1d5ab}\\x{1d5f9}\\x{1d5df}\\x{1d62d}\\x{1d613}\\x{1d661}\\x{1d647}\\x{1d695}\\x{1d67b}\\x{1d55d}\\x{1d543}\\x{1d529}\\x{1d50f}\\x{1d591}\\x{1d577}\\x{24a7}\\x{1f15b}\\x{1f13b}\\x{1f17b}]"; "l") | gsub("[\\x{1d45a}\\x{1d440}\\x{1d48e}\\x{1d474}\\x{1d5c6}\\x{1d5ac}\\x{1d5fa}\\x{1d5e0}\\x{1d62e}\\x{1d614}\\x{1d662}\\x{1d648}\\x{1d696}\\x{1d67c}\\x{1d55e}\\x{1d544}\\x{1d52a}\\x{1d510}\\x{1d592}\\x{1d578}\\x{24a8}\\x{1f15c}\\x{1f13c}\\x{1f17c}]"; "m") | gsub("[\\x{1d45c}\\x{1d442}\\x{1d490}\\x{1d476}\\x{1d5c8}\\x{1d5ae}\\x{1d5fc}\\x{1d5e2}\\x{1d630}\\x{1d616}\\x{1d664}\\x{1d64a}\\x{1d698}\\x{1d67e}\\x{1d560}\\x{1d546}\\x{1d52c}\\x{1d512}\\x{1d594}\\x{1d57a}\\x{24aa}\\x{1f15e}\\x{1f13e}\\x{1f17e}]"; "o") | gsub("[\\x{1d45d}\\x{1d443}\\x{1d491}\\x{1d477}\\x{1d5c9}\\x{1d5af}\\x{1d5fd}\\x{1d5e3}\\x{1d631}\\x{1d617}\\x{1d665}\\x{1d64b}\\x{1d699}\\x{1d67f}\\x{1d561}\\x{2119}\\x{1d52d}\\x{1d513}\\x{1d595}\\x{1d57b}\\x{24ab}\\x{1f15f}\\x{1f13f}\\x{1f17f}]"; "p") | gsub("[\\x{1d45f}\\x{1d445}\\x{1d493}\\x{1d479}\\x{1d5cb}\\x{1d5b1}\\x{1d5ff}\\x{1d5e5}\\x{1d633}\\x{1d619}\\x{1d667}\\x{1d64d}\\x{1d69b}\\x{1d681}\\x{1d563}\\x{1d549}\\x{1d52f}\\x{211c}\\x{1d597}\\x{1d57d}\\x{24ad}\\x{1f161}\\x{1f141}\\x{1f181}]"; "r") | gsub("[\\x{1d460}\\x{1d446}\\x{1d494}\\x{1d47a}\\x{1d5cc}\\x{1d5b2}\\x{1d600}\\x{1d5e6}\\x{1d634}\\x{1d61a}\\x{1d668}\\x{1d64e}\\x{1d69c}\\x{1d682}\\x{1d564}\\x{1d54a}\\x{1d530}\\x{1d516}\\x{1d598}\\x{1d57e}\\x{24ae}\\x{1f162}\\x{1f142}\\x{1f182}]"; "s") | gsub("[\\x{1d462}\\x{1d448}\\x{1d496}\\x{1d47c}\\x{1d5ce}\\x{1d5b4}\\x{1d602}\\x{1d5e8}\\x{1d636}\\x{1d61c}\\x{1d66a}\\x{1d650}\\x{1d69e}\\x{1d684}\\x{1d566}\\x{1d54c}\\x{1d532}\\x{1d518}\\x{1d59a}\\x{1d580}\\x{24b0}\\x{1f164}\\x{1f144}\\x{1f184}]"; "u") | gsub("[\\x{2090}\\x{1d00}\\x{1d43}\\x{1f1e6}]"; "a") | gsub("[\\x{1d04}\\x{1d9c}\\x{1f1e8}]"; "c") | gsub("[\\x{1d05}\\x{1d48}\\x{1f1e9}]"; "d") | gsub("[\\x{2091}\\x{2094}\\x{1d07}\\x{1d49}\\x{1f1ea}]"; "e") | gsub("[\\x{026a}\\x{2071}\\x{1f1ee}]"; "i") | gsub("[\\x{2097}\\x{029f}\\x{02e1}\\x{1f1f1}]"; "l") | gsub("[\\x{2098}\\x{1d0d}\\x{1d50}\\x{1f1f2}]"; "m") | gsub("[\\x{2099}\\x{0274}\\x{207f}\\x{1f1f3}]"; "n") | gsub("[\\x{2092}\\x{1d0f}\\x{1d52}\\x{1f1f4}]"; "o") | gsub("[\\x{209a}\\x{1d18}\\x{1d56}\\x{1f1f5}]"; "p") | gsub("[\\x{1d63}\\x{0280}\\x{02b3}\\x{1f1f7}]"; "r") | gsub("[\\x{a731}\\x{02e2}\\x{1f1f8}]"; "s") | gsub("[\\x{1d1c}\\x{1d58}\\x{1f1fa}]"; "u") | gsub("[\\x{1d02}\\x{1d47}\\x{1f1e7}]"; "b") | gsub("[\\x{a730}\\x{1da0}\\x{1f1eb}]"; "f") | gsub("[\\x{0262}\\x{1d4d}\\x{1f1ec}]"; "g") | gsub("[\\x{2095}\\x{029c}\\x{02b0}\\x{1f1ed}]"; "h") | gsub("[\\x{1d0a}\\x{02b2}\\x{1f1ef}]"; "j") | gsub("[\\x{2096}\\x{1d0b}\\x{1d4f}\\x{1f1f0}]"; "k") | gsub("[\\x{1f1f6}]"; "q") | gsub("[\\x{209c}\\x{1d1b}\\x{1d57}\\x{1f1f9}]"; "t") | gsub("[\\x{1d65}\\x{1d20}\\x{2c7d}\\x{1f1fb}]"; "v") | gsub("[\\x{1d21}\\x{02b7}\\x{1f1fc}]"; "w") | gsub("[\\x{2093}\\x{02e3}\\x{1f1fd}]"; "x") | gsub("[\\x{028f}\\x{02b8}\\x{1f1fe}]"; "y") | gsub("[\\x{1d22}\\x{1dbb}\\x{1f1ff}]"; "z") | gsub("[\\x{0440}\\x{03c1}\\x{057a}\\x{01a5}]"; "p") | gsub("[\\x{0441}\\x{0255}\\x{0581}]"; "c") | gsub("[\\x{0455}\\x{057d}\\x{0282}]"; "s") | gsub("[\\x{0456}\\x{03b9}\\x{056b}]"; "i") | gsub("[\\x{0501}\\x{0564}]"; "d") | gsub("[\\x{043c}\\x{03bc}\\x{0574}]"; "m") | gsub("[\\x{0443}\\x{03c5}\\x{028a}]"; "u") | gsub("[\\x{04bb}\\x{056c}]"; "l") | gsub("[\\x{0251}\\x{0250}\\x{0561}]"; "a") | gsub("[\\x{025b}\\x{0565}]"; "e") | gsub("[\\x{057c}\\x{027e}]"; "r") | gsub("[\\x{0585}]"; "o") | gsub("[\\x{0442}\\x{03c4}\\x{057f}]"; "t") | gsub("[\\x{043d}\\x{0576}]"; "n") | gsub("[\\x{2ca0}\\x{2ca1}]"; "p") | gsub("[\\x{2ca2}\\x{2ca3}]"; "r") | gsub("[\\x{2c88}\\x{2c89}\\x{0259}\\x{018f}]"; "e") | gsub("[\\x{2ca4}\\x{2ca5}]"; "c") | gsub("[\\x{2c92}\\x{2c93}]"; "i") | gsub("[\\x{2c8a}\\x{2c8b}\\x{03f2}\\x{03f9}]"; "s") | gsub("[\\x{2c80}\\x{2c81}\\x{13aa}]"; "a") | gsub("[\\x{2c86}\\x{2c87}]"; "d") | gsub("[\\x{2c9e}\\x{2c9f}]"; "o") | gsub("[\\x{2c98}\\x{2c99}]"; "m") | gsub("[\\x{2ca8}\\x{2ca9}]"; "u") | gsub("[\\x{2c96}\\x{2c97}]"; "l") | gsub("[\\x{a4d1}]"; "p") | gsub("[\\x{a4da}]"; "c") | gsub("[\\x{a4d3}]"; "d") | gsub("[\\x{a4ee}]"; "a") | gsub("[\\x{a4f3}]"; "o") | gsub("[\\x{a4e2}]"; "s") | gsub("[\\x{a4df}]"; "m") | gsub("[\\x{a4f4}]"; "u") | gsub("[\\x{a4f0}]"; "e") | gsub("[\\x{a4e1}]"; "l") | gsub("[\\x{a4f2}]"; "i") | gsub("[\\x{0420}\\x{03a1}\\x{054a}]"; "p") | gsub("[\\x{0413}\\x{0433}\\x{054c}]"; "r") | gsub("[\\x{0415}\\x{0395}\\x{0535}\\x{0454}]"; "e") | gsub("[\\x{0421}]"; "c") | gsub("[\\x{0406}\\x{0399}\\x{053b}\\x{0131}]"; "i") | gsub("[\\x{0405}\\x{054d}\\x{017f}\\x{03c2}]"; "s") | gsub("[\\x{0410}\\x{0391}\\x{0531}\\x{ab7a}]"; "a") | gsub("[\\x{0500}\\x{0534}\\x{0111}\\x{00f0}]"; "d") | gsub("[\\x{041e}\\x{039f}\\x{0555}\\x{0548}\\x{00f8}\\x{00d8}]"; "o") | gsub("[\\x{041c}\\x{039c}\\x{0544}]"; "m") | gsub("[\\x{0423}\\x{03a5}\\x{0552}]"; "u") | gsub("[\\x{041b}\\x{053c}\\x{04ba}\\x{0142}\\x{0141}]"; "l") | gsub("[\\x{041d}]"; "n") | gsub("[\\x{0422}\\x{03a4}]"; "t") | gsub("[\\x{1d2c}\\x{212b}\\x{028c}\\x{04d0}\\x{04d1}\\x{04d2}\\x{04d3}\\x{04d4}\\x{04d5}\\x{13a0}\\x{ab70}\u00e6\u00c6]"; "a") | gsub("[\\x{216d}\\x{217d}\\x{04b6}\\x{04b7}\\x{04b8}\\x{04b9}\\x{04bc}\\x{04bd}\\x{04be}\\x{04bf}\\x{04cb}\\x{04cc}\\x{04f4}\\x{04f5}]"; "c") | gsub("[\\x{1d30}\\x{216e}\\x{217e}]"; "d") | gsub("[\\x{1d31}\\x{212f}\\x{2107}\\x{2130}\\x{04d6}\\x{04d7}\\x{04d8}\\x{04d9}\\x{04da}\\x{04db}\\x{04ec}\\x{04ed}\\x{13a1}\\x{ab71}]"; "e") | gsub("[\\x{1d35}\\x{2160}\\x{2170}\\x{04c0}\\x{04cf}\\x{04e2}\\x{04e3}\\x{04e4}\\x{04e5}\\x{13a2}\\x{ab72}]"; "i") | gsub("[\\x{1d38}\\x{216c}\\x{217c}\\x{2113}\\x{2112}\\x{04c5}\\x{04c6}]"; "l") | gsub("[\\x{1d39}\\x{216f}\\x{217f}\\x{2133}\\x{026f}\\x{04cd}\\x{04ce}\\x{13b9}]"; "m") | gsub("[\\x{1d3a}\u014b\u014a\\x{04a2}\\x{04a3}\\x{04a4}\\x{04a5}\\x{04c7}\\x{04c8}\\x{04c9}\\x{04ca}]"; "n") | gsub("[\\x{1d3c}\\x{2134}\\x{2126}\\x{04e6}\\x{04e7}\\x{04e8}\\x{04e9}\\x{04ea}\\x{04eb}\\x{0578}\\x{13a3}\\x{ab73}\u0153\u0152]"; "o") | gsub("[\\x{1d3e}\\x{04a6}\\x{04a7}\\x{03f1}]"; "p") | gsub("[\\x{1d3f}\\x{04f6}\\x{04f7}\\x{04fa}\\x{04fb}]"; "r") | gsub("[\\x{0283}\\x{04aa}\\x{04ab}\\x{13cd}\u00df]"; "s") | gsub("[\\x{1d41}\\x{04ae}\\x{04af}\\x{04b0}\\x{04b1}\\x{04ee}\\x{04ef}\\x{04f0}\\x{04f1}\\x{04f2}\\x{04f3}\\x{13a4}\\x{ab74}]"; "u") | gsub("[\\x{a7fc}\\x{2c63}\\x{1d7d}\\x{a750}\\x{a752}]"; "p") | gsub("[\\x{027d}\\x{a7fb}\\x{1d1a}\\x{0279}\\x{0281}]"; "r") | gsub("[\\x{0247}\\x{ab32}\\x{2c78}\\x{ab33}]"; "e") | gsub("[\\x{0254}\\x{0188}]"; "c") | gsub("[\\x{0269}\\x{1d7c}]"; "i") | gsub("[\\x{ab9d}]"; "s") | gsub("[\\x{0252}\\x{1d46}\\x{ab31}]"; "a") | gsub("[\\x{0257}\\x{1d81}]"; "d") | gsub("[\\x{0275}\\x{2c7a}]"; "o") | gsub("[\\x{1dac}]"; "m") | gsub("[\\x{0289}\\x{1d7e}\\x{ab4e}]"; "u") | gsub("[\\x{026c}\\x{2c61}]"; "l") | gsub("[\\x{03f5}]"; "e") | gsub("[\\x{0457}]"; "i") | gsub("[\\x{027c}]"; "r") | gsub("[\\x{0256}]"; "d") | gsub("[\\x{0271}]"; "m") | gsub("[\\x{04c0}]"; "l") | gsub("[\\x{2139}]"; "i") | gsub("(?<a>[a-zA-Z])@(?=[a-zA-Z])"; "\(.a)a") | gsub("(?<a>[a-zA-Z])0"; "\(.a)o") | gsub("(?<a>[a-zA-Z])1"; "\(.a)i") | gsub("(?<a>[a-zA-Z])3"; "\(.a)e") | gsub("(?<a>[a-zA-Z])5"; "\(.a)s") | gsub("(?<a>[a-zA-Z])4"; "\(.a)a") | gsub("(?<a>[a-zA-Z])[\u00ba\u00b0]"; "\(.a)o") | gsub("(?<a>[a-zA-Z])\\|(?=\\s|$)"; "\(.a)l") | gsub("[\\x{03c3}\\x{03a3}]"; "s") | gsub("[\\x{2118}\\x{0583}\\x{0553}\\x{1c9e}\\x{1ca4}]"; "p") | gsub("[\\x{212e}\\x{1c94}]"; "e") | gsub("[\\x{0582}\\x{1ca3}]"; "u") | gsub("[\\x{03bd}\\x{039d}\\x{1c9c}]"; "n") | gsub("[\\x{1c90}]"; "a") | gsub("[\\x{1c93}]"; "d") | gsub("[\\x{1c98}]"; "i") | gsub("[\\x{1c9a}]"; "l") | gsub("[\\x{1c9b}]"; "m") | gsub("[\\x{1c9d}]"; "o") | gsub("[\\x{1ca0}]"; "r") | gsub("[\\x{1ca1}]"; "s") | gsub("[\\x{1c97}\\x{1ca2}]"; "t") | gsub("[\\x{0580}]"; "r") | gsub("[\\x{a781}\\x{a7b0}]"; "l") | gsub("[\\x{a7a9}]"; "s") | gsub("[\\x{0474}\\x{0475}]"; "i") | gsub("[\\x{a64a}\\x{a64b}]"; "u") | gsub("(?<a>^| )5(?=[a-zA-Z4])"; "\(.a)s") | gsub("(?<a>^| )4(?=[a-zA-Z])"; "\(.a)a") | gsub("(?<a>[a-zA-Z])4"; "\(.a)a") | gsub("(?<a>^| )\\$(?=[a-zA-Z])"; "\(.a)s") | gsub("(?<a>[a-zA-Z])!(?=[a-zA-Z])"; "\(.a)i") | gsub("(?<a>[a-zA-Z])!(?=\\s|$)"; "\(.a)l") | ascii_downcase | gsub("(?<a>[a-z])\\k<a>+"; "\(.a)") | gsub("[-_]"; " ") | gsub("[\t\r\n]"; " ") | gsub("[^a-z0-9 ]"; " ") | gsub("\\s+"; " ") | gsub("^ | $";"")] | map(select(test("(^| )((precisa|presisa|precsa)[ileos]? (muito |urgente |urgentemente |ja |agora )?(d[oa][ileos]? |de )?(sr |senhor |dr )?((samue[li]|samul)[ileos]?|samu|sam)|(neds|ned) ((samue[li]|samul)[ileos]?|samu|sam))( |$)") and (test("(^| )nao ((precisa|presisa|precsa)[ileos]? (muito |urgente |urgentemente |ja |agora )?(d[oa][ileos]? |de )?(sr |senhor |dr )?((samue[li]|samul)[ileos]?|samu|sam)|(neds|ned) ((samue[li]|samul)[ileos]?|samu|sam))( |$)") | not))) | if length > 0 then "sim" else "nao" end')"
base="$(printf '%s' "$meta" | jq -r '.baseRefName // empty')"
rascunho="$(printf '%s' "$meta" | jq -r '.isDraft // false')"
autor="$(printf '%s' "$meta" | jq -r '.author.login // empty')"
executor="$(gh api user --jq .login)"

[[ "$estado" == "OPEN" ]] || precisa "PR #$PR não está aberto (estado=$estado)."
[[ "$rascunho" != "true" ]] || precisa "PR #$PR está em rascunho (draft); recuso o merge."
[[ "$base" == "main" ]] || precisa "PR #$PR não tem a main como base (base=$base); este portão só integra na main."
[[ -n "$autor" && -n "$executor" ]] || precisa "não consegui identificar o autor do PR e o usuário GitHub autenticado."
# Login malformado (espaço/invisível/caixa estranha) não pode fazer o
# autor parecer outra pessoa nem o executor parecer o revisor.
[[ "$autor" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,37}[A-Za-z0-9])?(\[bot\])?$ \
   && "$executor" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,37}[A-Za-z0-9])?(\[bot\])?$ ]] \
  || precisa "login do autor ou do usuário autenticado malformado; recuso o merge."
# Login do GitHub não distingue caixa: comparar em minúsculas para o
# produtor nunca integrar o próprio PR com grafia diferente da conta.
autor_min="$(printf '%s' "$autor" | tr '[:upper:]' '[:lower:]')"
executor_min="$(printf '%s' "$executor" | tr '[:upper:]' '[:lower:]')"
[[ "$autor_min" != "$executor_min" ]] || precisa "o usuário autenticado ($executor) é o autor do PR #$PR; produtor não pode integrar o próprio PR. O verificador autorizado deve integrar pela API do GitHub."
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || precisa "não consegui ler a HEAD do PR #$PR."

curto="${sha:0:7}"

# VTX-227: identidade do revisor. A allowlist é configuração do ambiente,
# nunca inferida do comentário: login fora dela (ou o do autor, mesmo se
# listado) não produz veredito válido. Entrada inválida recusa o merge em
# vez de ser ignorada em silêncio.
exigir_identidade=0
case "${VTX_EXIGIR_IDENTIDADE_REVISOR:-}" in
  ""|0) ;;
  1) exigir_identidade=1 ;;
  *) precisa "VTX_EXIGIR_IDENTIDADE_REVISOR inválida: use 1 para exigir a identidade do revisor ou remova a variável (0 desliga)." ;;
esac
revisores_json="[]"
if [[ -n "${VTX_REVISOR_LOGINS:-}" ]]; then
  revisores=()
  IFS=',' read -r -a entradas <<< "$VTX_REVISOR_LOGINS"
  for entrada in "${entradas[@]}"; do
    login="$(printf '%s' "$entrada" | tr '[:upper:]' '[:lower:]' | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
    [[ -n "$login" ]] || continue
    [[ "$login" =~ ^[a-z0-9]([a-z0-9-]{0,37}[a-z0-9])?(\[bot\])?$ ]] \
      || precisa "VTX_REVISOR_LOGINS contém login inválido: $entrada"
    revisores+=("$login")
  done
  [[ "${#revisores[@]}" -gt 0 ]] \
    || precisa "VTX_REVISOR_LOGINS configurada mas vazia; recuso o merge sem identidade de revisor."
  revisores_json="$(printf '%s\n' "${revisores[@]}" | jq -R . | jq -s 'unique')"
  # Allowlist só com o autor é erro de configuração, não revisão: nenhum
  # revisor distinto poderia liberar o merge, então recusa nomeando isso.
  if printf '%s' "$revisores_json" | jq -e --arg autor "$autor_min" \
      'map(select(. != $autor)) | length == 0' >/dev/null; then
    precisa "VTX_REVISOR_LOGINS só contém o autor do PR ($autor); nenhum revisor distinto configurado (VTX-227). Recuso o merge."
  fi
elif [[ "$exigir_identidade" -eq 1 ]]; then
  precisa "VTX_EXIGIR_IDENTIDADE_REVISOR=1, mas VTX_REVISOR_LOGINS não está configurada; recuso o merge sem identidade distinta do revisor (VTX-227)."
else
  echo "mesclar_pr: aviso: VTX_REVISOR_LOGINS não configurada; fase atual sem identidade GitHub distinta do revisor (VTX-227)." >&2
fi

# Campos reais de `gh pr checks --json` (gh 2.103.0): bucket, completedAt,
# description, event, link, name, startedAt, state, workflow. Não existe
# `conclusion`. O próprio `gh` classifica `state` em bucket: pass/skipping = ok,
# pending = pendente, fail/cancel = vermelho. Sem `|| true` o comando sai 1
# (vermelho) ou 8 (pendente) e, com set -e, o script morreria antes de recusar.
checks_json="$(gh pr checks "$PR" --json name,state,bucket || true)"
printf '%s' "$checks_json" | jq -e '
  type == "array"
  and all(.[]; type == "object"
    and (.name | type == "string" and length > 0)
    and (.bucket | type == "string")
    and (.state | type == "string"))
' >/dev/null || precisa "falha ao ler os checks do PR #$PR (entrada malformada)."
total="$(printf '%s' "$checks_json" | jq 'length')"
[[ "$total" -gt 0 ]] || precisa "PR #$PR não tem checks."

falha=0
pend=0
ok=0
verde=0
while IFS=$'\t' read -r bucket name estado_check; do
  b="$(printf '%s' "$bucket" | tr '[:upper:]' '[:lower:]')"
  e="$(printf '%s' "$estado_check" | tr '[:lower:]' '[:upper:]')"
  # Bucket e state precisam concordar: pass com FAILURE (ou skipping com
  # SUCCESS) é sinal contraditório e conta como vermelho, nunca verde.
  case "$b/$e" in
    pass/SUCCESS) ok=$((ok + 1)); verde=$((verde + 1)) ;;
    skipping/SKIPPED) ok=$((ok + 1)) ;;
    pending/IN_PROGRESS|pending/QUEUED|pending/PENDING|pending/EXPECTED|pending/REQUESTED|pending/WAITING)
      pend=$((pend + 1)) ;;
    fail/FAILURE|fail/ERROR|fail/TIMED_OUT|fail/ACTION_REQUIRED|fail/STARTUP_FAILURE|fail/STALE)
      falha=$((falha + 1)) ;;
    cancel/CANCELLED) falha=$((falha + 1)) ;;
    *) falha=$((falha + 1)) ;;
  esac
done < <(printf '%s' "$checks_json" | jq -r '.[] | [.bucket, .name, .state] | @tsv')

[[ "$falha" -eq 0 ]] || precisa "PR #$PR tem check vermelho ($falha). Recuso o merge."
[[ "$pend" -eq 0 ]] || precisa "PR #$PR tem check pendente ($pend). Recuso o merge."
[[ "$verde" -gt 0 ]] || precisa "PR #$PR não tem check verde (skipping sozinho não libera)."
# Checks obrigatórios do ruleset 29515867 por nome: um pass genérico não
# prova o CI do portão. Cada obrigatório precisa de ao menos um pass/SUCCESS
# e nenhum registro com outro bucket/state (duplicado contraditório recusa).
for obrigatorio in unittest lint-python qualidade ci-required; do
  printf '%s' "$checks_json" | jq -e --arg nome "$obrigatorio" '
    ([.[] | select(.name == $nome)] | length) > 0
    and all(.[] | select(.name == $nome);
            (.bucket | ascii_downcase) == "pass"
            and (.state | ascii_upcase) == "SUCCESS")
  ' >/dev/null \
    || precisa "PR #$PR não tem o check obrigatório «$obrigatorio» verde (pass/SUCCESS); recuso o merge."
done

# Sem --paginate o gh só devolve os 30 comentários mais antigos; jq -s add
# junta as páginas (cada uma é um array) numa lista só.
comentarios="$(gh api --paginate "repos/${REPO}/issues/${PR}/comments" | jq -s 'add // []')"
printf '%s' "$comentarios" | jq -e 'type == "array"' >/dev/null \
  || precisa "falha ao ler os comentários do PR #$PR."

# Reviews são lidos sempre, mas com papéis distintos: APPROVED e
# CHANGES_REQUESTED só contam com allowlist configurada (sem identidade
# distinta, aprovação formal da mesma conta não prova revisão
# independente); já veredito negativo explícito em review COMMENTED na
# HEAD entra na fila bloqueando em qualquer fase, para sinal de bloqueio
# nunca ficar escondido atrás de aprovação anterior. Review de commit
# antigo (stale), DISMISSED e PENDING não contam.
reviews_json="$(gh api --paginate "repos/${REPO}/pulls/${PR}/reviews" | jq -s 'add // []')"
printf '%s' "$reviews_json" | jq -e 'type == "array"' >/dev/null \
  || precisa "falha ao ler os reviews do PR #$PR."

# Formato do revisor daqui em diante (primeira linha, exata):
#   **Veredito: <texto>** (HEAD `<sha>`)
# <sha> é prefixo de 7+ hex da HEAD atual (curto ou completo). Texto fora
# desse formato (negação ou ressalva depois do veredito, por exemplo)
# torna a linha ambígua: se o texto liberaria o merge, ele é recusado em
# vez de interpretado a favor; se bloqueia, continua bloqueando. Na HEAD
# de merge só passa **Aprovado** (ou o aval delegado em PR sensível);
# review formal APPROVED sem linha de veredito vale como «Aprovado
# (review formal)», que não substitui o aval delegado em PR sensível.
# Estado formal e corpo em conflito não liberam: CHANGES_REQUESTED com
# linha liberadora no corpo vale como mudanças necessárias, e veredito
# negativo em review COMMENTED bloqueia sem que COMMENTED liberador
# libere. Com allowlist, só vereditos de identidade revisora configurada
# e distinta do autor contam; veredito de outra identidade é ignorado
# aqui e recusado abaixo quando é o único na HEAD. Sem allowlist (fase
# atual), o filtro de identidade não se aplica e o aviso acima já
# registrou isso.
# A fila é ordenada pelo instante do veredito (updated_at do comentário,
# submitted_at do review): comentário antigo editado por último vale na
# posição da edição, não na da criação. Empate de instante entre sinal
# liberador e bloqueador bloqueia: ordem ambígua nunca libera.
veredito_e_revisor="$(printf '%s' "$comentarios" | jq -r --arg sha "$sha" \
  --argjson revisores "$revisores_json" --arg autor "$autor_min" \
  --arg executor "$executor_min" \
  --argjson reviews "$reviews_json" '
  def captura_veredito:
    # // null: sem linha de veredito a captura é vazia, e review formal
    # sem corpo precisa continuar na fila pelo estado (APPROVED etc.).
    # meio/resto guardam o que cerca o HEAD para o formato estrito abaixo.
    ((. // "") | split("\n")[0]
     | (capture("^\\*\\*Veredito:\\s*(?<v>[^*]+)\\*\\*(?<meio>[^\\n]*?)HEAD[ `]*`(?<h>[0-9a-f]{7,40})`(?<resto>[^\\n]*)$")? // null));
  def na_head: . and (.h as $h | $sha | startswith($h));
  def liberador:
    . == "Aprovado"
    or . == "Aprovado (review formal)"
    or . == "Aprovado (aval do Samuel delegado ao Tzu)";
  def formato_estrito:
    (.meio | test("^\\s*\\(\\s*$")) and (.resto | test("^\\s*\\)\\s*$"));
  def texto_veredito:
    if . == null then ""
    else (.v | gsub("^\\s+|\\s+$";"")) as $v
      | if ($v | liberador) and (formato_estrito | not)
        then "Aprovado (formato ambíguo recusado)"
        else $v end
    end;
  def normalizar_sinal:
    gsub("[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u206a-\u206f\u2800\u3164\ufe00-\ufe0f\ufeff\uffa0]"; "")
    | gsub("[\\x{e0000}-\\x{e00ff}\\x{e0100}-\\x{e01ef}]"; "") | gsub("[\u180b-\u180d\u180f\ufff9-\ufffc]"; "") | gsub("[\\x{1bca0}-\\x{1bca3}\\x{1d173}-\\x{1d182}]"; "") | gsub("[\u0483-\u0489\u0591-\u05bd\u05bf\u05c1-\u05c2\u05c4-\u05c7\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e4\u06e7-\u06e8\u06ea-\u06ed\u0711\u0730-\u074a\u07a6-\u07b0\u07eb-\u07f3\u0816-\u0819\u081b-\u0823\u0825-\u0827\u0829-\u082d\u0859-\u085b\u08d3-\u08e1\u08e3-\u0902\u093a\u093c\u0941-\u0948\u094d\u0951-\u0957\u0962-\u0963\u0981\u09bc\u09c1-\u09c4\u09cd\u09e2-\u09e3\u1ab0-\u1aff\u1dc0-\u1dff]"; "")
    | gsub("[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]"; " ")
    | gsub("[\u0300-\u036f]"; "")
    | gsub("[\u00e8-\u00eb]"; "e") | gsub("[\u00c8-\u00cb]"; "E")
    | gsub("[\u00ec-\u00ef]"; "i") | gsub("[\u00cc-\u00cf]"; "I")
    | gsub("[\u00f2-\u00f6]"; "o") | gsub("[\u00d2-\u00d6]"; "O")
    | gsub("[\u0442\u03c4]"; "t") | gsub("[\u0422\u03a4]"; "T")
    | gsub("(?i)&colon;|&#0*58;?|&#x0*3a;?"; ":")
    | gsub("\uff1a"; ":")
    | gsub("[\u2014\u2013]"; "-")
    | gsub("[\uff21\uff41]"; "A") | gsub("[\uff24\uff44]"; "d")
    | gsub("[\uff25\uff45]"; "e") | gsub("[\uff29\uff49]"; "i")
    | gsub("[\uff2f\uff4f]"; "o") | gsub("[\uff30\uff50]"; "p")
    | gsub("[\uff32\uff52]"; "r") | gsub("[\uff34\uff54]"; "t")
    | gsub("[\uff36\uff56]"; "v")
    | gsub("[\u0430\u03b1]"; "a") | gsub("[\u0435\u03b5]"; "e")
    | gsub("[\u0456\u03b9]"; "i") | gsub("[\u043e\u03bf]"; "o")
    | gsub("[\u0440\u03c1]"; "p") | gsub("\u03bd"; "v");
  def bloqueio_no_corpo:
    # Bloqueio explícito em qualquer ponto do corpo nunca fica escondido
    # atrás de liberação anterior ou na primeira linha do mesmo corpo:
    # todos os sinais do corpo são varridos (dois na mesma linha, o
    # segundo não some atrás do primeiro), com separador :, =, ;, ., -,
    # travessão, |, > ou nenhum antes de valor de veredito, entidade
    # HTML com ou sem ponto e vírgula, fullwidth misturado, homoglifo ou
    # combinante na palavra, valor na linha seguinte e negação entre
    # parênteses depois de valor liberador (resto que não é só a
    # citação da HEAD é ambíguo e bloqueia). Só é ignorado o sinal com
    # todas as HEAD citadas na sua linha diferentes da atual. Liberação
    # continua exigindo a primeira linha no formato exato: a assimetria
    # é intencional e fail-closed.
    (normalizar_sinal) as $corpo
    | ([ $corpo | match("(?i)veredito"; "g") | .offset ]) as $inicios
    | [ range(0; $inicios | length) as $i
        | $corpo[$inicios[$i]
                 : (if $i + 1 < ($inicios | length)
                    then $inicios[$i + 1] else ($corpo | length) end)]
        | .[8:] as $depois
        | ($depois | split("\n")) as $linhas
        | (($linhas[0]
             | capture("^\\s*(?:s\\b)?[ \\t]*"
                       + "(?:[ \\t]*(?:\\([^)\\n]{0,200}\\)|\\[[^\\]\\n]{0,200}\\]"
                       + "|[«‹][^»›\\n]{0,200}[»›]"
                       + "|\\{[^}\\n]{0,200}\\}|<[^>\\n]{0,200}>"
                       + "|【[^】\\n]{0,200}】|『[^』\\n]{0,200}』"
                       + "|〚[^〛\\n]{0,200}〛|⁽[^⁾\\n]{0,200}⁾|⦅[^⦆\\n]{0,200}⦆"
                       + "|〈[^〉\\n]{0,200}〉|《[^》\\n]{0,200}》|〔[^〕\\n]{0,200}〕"
                       + "|⟦[^⟧\\n]{0,200}⟧|⟪[^⟫\\n]{0,200}⟫|❨[^❩\\n]{0,200}❩"
                       + "|⦃[^⦄\\n]{0,200}⦄"
                       + "|[(\\[{<«‹【『〚⁽⦅〈《〔⟦⟪❨⦃‚„⟮⦇⦉⦋⦍⦏⦑⦓⦕⦗❪❬❮❰〘〖⁅⸨⸦﴾]|[)\\]}>»›】』〛⁾⦆〉》〕⟧⟫❩⦄‘“⟯⦈⦊⦌⦎⦐⦒⦔⦖⦘❫❭❯❱〙〗⁆⸩⸧﴿](?!\\s+(?i:aprovad[oa]s?|reprovad[oa]s?|mudanças?|mudancas?|bloquead[oa]s?|negad[oa]s?|recusad[oa]s?|pendentes?|rejeitad[oa]s?|indeferid[oa]s?|desaprovad[oa]s?|vetad[oa]s?|reprovação|reprovacao|bloqueio|negativa|recusa|pendência|pendencia|correç[õo]es|correç[ãa]o|aguardando|suspens[oa]s?|impedid[oa]s?|rejeiç[ãa]o|rejeições|indeferimento|desaprovaç[ãa]o|veto|suspens[ãa]o|impedimento|objeç[ãa]o|objeções|ressalvas?|em espera|segurar|barrad[oa]s?|travad[oa]s?|congelad[oa]s?|cancelad[oa]s?|devolvid[oa]s?|aguardar|segura|não mesclar|nao mesclar|do not merge|not ready|ajustes|rejected|blocked|denied|refused|declined|disapproved|vetoed|failed|pending|not approved|on hold|hold|changes)\\b)"
                       + "|[^A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff0-9 \\t:=;.|>,<-]+(?!\\s+(?i:aprovad[oa]s?|reprovad[oa]s?|mudanças?|mudancas?|bloquead[oa]s?|negad[oa]s?|recusad[oa]s?|pendentes?|rejeitad[oa]s?|indeferid[oa]s?|desaprovad[oa]s?|vetad[oa]s?|reprovação|reprovacao|bloqueio|negativa|recusa|pendência|pendencia|correç[õo]es|correç[ãa]o|aguardando|suspens[oa]s?|impedid[oa]s?|rejeiç[ãa]o|rejeições|indeferimento|desaprovaç[ãa]o|veto|suspens[ãa]o|impedimento|objeç[ãa]o|objeções|ressalvas?|em espera|segurar|barrad[oa]s?|travad[oa]s?|congelad[oa]s?|cancelad[oa]s?|devolvid[oa]s?|aguardar|segura|não mesclar|nao mesclar|do not merge|not ready|ajustes|rejected|blocked|denied|refused|declined|disapproved|vetoed|failed|pending|not approved|on hold|hold|changes)\\b)"
                       + "|\\*\\*|__|\\*|_|<\\/strong>|<\\/b>|<\\/em>|<\\/i>"
                       + "|[A-Za-zÀ-ÖØ-öø-ÿ0-9ºª]+(?:[/._\u0027’-][A-Za-zÀ-ÖØ-öø-ÿ0-9ºª]+)*))*"
                       + "[ \\t]*(?<sep>[:=;.|>,?!~…/•·→»›‣◦▪―＝；．，｜¦‖∶﹕﹦﹔‽⁇⁈⁉☞▶▸►❯⟩⟫⇒➔▫◆◇★✓✗×÷≠≤≥©®™°§¶†‡‰′″‵‘’“”„‚^\\\\\"\u0027`_*+&@#$%()\\[\\]{}<«‹⦅⦆-]|[^A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff0-9 \\t]|(?=[ \\t]+(?i:aprovad[oa]s?|reprovad[oa]s?|mudanças?|mudancas?|bloquead[oa]s?|negad[oa]s?|recusad[oa]s?|pendentes?|rejeitad[oa]s?|indeferid[oa]s?|desaprovad[oa]s?|vetad[oa]s?|reprovação|reprovacao|bloqueio|negativa|recusa|pendência|pendencia|correç[õo]es|correç[ãa]o|aguardando|suspens[oa]s?|impedid[oa]s?|rejeiç[ãa]o|rejeições|indeferimento|desaprovaç[ãa]o|veto|suspens[ãa]o|impedimento|objeç[ãa]o|objeções|ressalvas?|em espera|segurar|barrad[oa]s?|travad[oa]s?|congelad[oa]s?|cancelad[oa]s?|devolvid[oa]s?|aguardar|segura|não mesclar|nao mesclar|do not merge|not ready|ajustes|rejected|blocked|denied|refused|declined|disapproved|vetoed|failed|pending|not approved|on hold|hold|changes)\\b))"
                       + "[ \\t]*(?:\\*\\*|__|<strong>|<b>)?[ \\t]*"
                       + "(?<linha>.*)$")?)
            // ($linhas[0]
                | capture("^\\s*(?<sep>[:=;.|>,?!~…/•·→»›‣◦▪―＝；．，｜¦‖∶﹕﹦﹔‽⁇⁈⁉☞▶▸►❯⟩⟫⇒➔▫◆◇★✓✗×÷≠≤≥©®™°§¶†‡‰′″‵‘’“”„‚^\\\\\"\u0027`_*+&@#$%()\\[\\]{}<«‹⦅⦆-]?)"
                          + "[ \\t]*(?:\\*\\*|__|<strong>|<b>)?[ \\t]*"
                          + "(?<linha>.*)$")?)
            // {sep: "", linha: ""}) as $cabeca
        | (if ($cabeca.linha | gsub("^\\s+|\\s+$"; "")) == ""
           then ([$linhas[1:3][]
                  | gsub("^\\s*(?:[-*>#]+\\s*)?"; "")
                  | select(gsub("^\\s+|\\s+$"; "") != "")] | .[0] // "")
           else $cabeca.linha end) as $linha
        | select((($cabeca.sep != "")
                  and ((($cabeca.sep | test("^[:=;|>-]$")))
                       or ($linha
                           | test("(?i)^[.\\s]*(aprovad[oa]s?|reprovad[oa]s?|mudanças?|mudancas?|bloquead[oa]s?|negad[oa]s?|recusad[oa]s?|pendentes?|rejeitad[oa]s?|indeferid[oa]s?|desaprovad[oa]s?|vetad[oa]s?|reprovação|reprovacao|bloqueio|negativa|recusa|pendência|pendencia|correç[õo]es|correç[ãa]o|aguardando|suspens[oa]s?|impedid[oa]s?|rejeiç[ãa]o|rejeições|indeferimento|desaprovaç[ãa]o|veto|suspens[ãa]o|impedimento|objeç[ãa]o|objeções|ressalvas?|em espera|segurar|barrad[oa]s?|travad[oa]s?|congelad[oa]s?|cancelad[oa]s?|devolvid[oa]s?|aguardar|segura|não mesclar|nao mesclar|do not merge|not ready|ajustes|rejected|blocked|denied|refused|declined|disapproved|vetoed|failed|pending|not approved|on hold|hold|changes)\\b"))))
                 or ($linha | test("(?i)^(aprovad[oa]s?|reprovad[oa]s?|mudanças?|mudancas?|bloquead[oa]s?|negad[oa]s?|recusad[oa]s?|pendentes?|rejeitad[oa]s?|indeferid[oa]s?|desaprovad[oa]s?|vetad[oa]s?|reprovação|reprovacao|bloqueio|negativa|recusa|pendência|pendencia|correç[õo]es|correç[ãa]o|aguardando|suspens[oa]s?|impedid[oa]s?|rejeiç[ãa]o|rejeições|indeferimento|desaprovaç[ãa]o|veto|suspens[ãa]o|impedimento|objeç[ãa]o|objeções|ressalvas?|em espera|segurar|barrad[oa]s?|travad[oa]s?|congelad[oa]s?|cancelad[oa]s?|devolvid[oa]s?|aguardar|segura|não mesclar|nao mesclar|do not merge|not ready|ajustes|rejected|blocked|denied|refused|declined|disapproved|vetoed|failed|pending|not approved|on hold|hold|changes)\\b")))
        | (($linha
            | capture("^(?<v>Aprovado \\(aval do Samuel delegado ao Tzu\\)"
                      + "|Aprovado \\(review formal\\)|[^(|]+?)"
                      + "(?:\\*\\*|__|<\\/strong>|<\\/b>)?\\s*"
                      + "(?<resto>\\(.*|HEAD.*|\\|.*|)$")) // null) as $sinal
        | select($sinal != null)
        | ([ $linha | match("HEAD[ `]*`(?<h>[0-9a-fA-F]{7,40})`"; "g")
             | .captures[0].string ]) as $heads
        | select(($heads | length) == 0
                 or ([$heads[] | . as $h
                      | select($sha | startswith($h | ascii_downcase))]
                     | length) > 0)
        | ($sinal.v | gsub("^\\s+|\\s+$"; "")
                      | gsub("[\\s\\*_`\\].]+$"; "")) as $valor
        | select($valor != "")
        | if ($valor | liberador)
          then select(($sinal.resto
                       | test("^(\\(\\s*HEAD[ `]*`[0-9a-fA-F]{7,40}`\\s*\\)"
                              + "|HEAD[ `]*`[0-9a-fA-F]{7,40}`"
                              + "|\\|\\s*HEAD[ `]*`[0-9a-fA-F]{7,40}`\\s*\\|?)"
                              + "\\s*[\\].*_`]*$|^\\s*[\\].*_`]*$") | not))
               | "\($valor) (resto ambíguo recusado)"
          else $valor end
      ] | .[0] // null;
  def instante_valido:
    # Formato da API e data real: mês/dia/hora fora do calendário
    # ordenaria depois de qualquer bloqueio e liberaria sem ordem.
    (capture("^(?<a>[0-9]{4})-(?<m>[0-9]{2})-(?<d>[0-9]{2})"
             + "T(?<hh>[0-9]{2}):(?<mm>[0-9]{2}):(?<ss>[0-9]{2})Z$")?
     // null) as $t
    | $t != null
      and ($t.m | tonumber) >= 1 and ($t.m | tonumber) <= 12
      and ($t.d | tonumber) >= 1
      and ($t.d | tonumber) <=
          ([31,
            (if (($t.a | tonumber) % 4 == 0
                 and ((($t.a | tonumber) % 100 != 0)
                      or (($t.a | tonumber) % 400 == 0)))
             then 29 else 28 end),
            31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
           [($t.m | tonumber) - 1])
      and ($t.hh | tonumber) <= 23
      and ($t.mm | tonumber) <= 59
      and ($t.ss | tonumber) <= 59
      # Instante futuro (ou anterior à era do GitHub) ordenaria depois
      # de qualquer bloqueio real e liberaria sem ordem: recusa.
      and ((. | fromdateiso8601) >= 1199145600)
      and ((. | fromdateiso8601) <= (now + 86400));
  def revisor_valido($login):
    ($revisores | length) == 0
    or (($revisores | index($login)) != null and $login != $autor);
  def liberador_valido($login):
    # Com allowlist, só identidade revisora listada e distinta do autor.
    # Sem allowlist (fase atual), só o usuário autenticado que executa o
    # portão (distinto do autor, já conferido): o autor nunca escreve a
    # linha que libera o próprio PR e terceiro qualquer não libera.
    if ($revisores | length) > 0
    then (($revisores | index($login)) != null and $login != $autor)
    else $login == $executor end;
  [ (to_entries[]
     | .key as $ordem | .value
     | (if (.body | type) == "string" then .body else "" end) as $corpo
     | (if (.user.login | type) == "string"
        then (.user.login | ascii_downcase) else "" end) as $login
     | ($corpo | captura_veredito) as $captura
     | (if (.body | type) != "string"
        then "Sinal malformado recusado"
        else ($corpo | bloqueio_no_corpo) end) as $bloqueio
     # Sinal potencial com identidade ausente/malformada nunca some da
     # fila: pode ser o bloqueio do revisor com metadado quebrado.
     | (($login
         | test("^[a-z0-9]([a-z0-9-]{0,37}[a-z0-9])?(\\[bot\\])?$"))
        | not) as $identidade_malformada
     | select(($captura | na_head) or $bloqueio != null)
     | select(if $identidade_malformada then true
              elif $bloqueio != null then revisor_valido($login)
              else liberador_valido($login) end)
     | (if (.created_at | type) == "string" then .created_at else "" end)
       as $criado
     | (if (.updated_at | type) == "string" then .updated_at else "" end)
       as $editado
     # Cronologia invertida vale pelo instante maior: bloqueio não
     # ordena antes da aprovação por updated_at anterior à criação.
     | (if ($criado | instante_valido) and ($editado | instante_valido)
        then ([$criado, $editado] | max)
        else "9999-12-31T23:59:59Z" end) as $tempo
     | {veredito: (if $identidade_malformada
                     then "Sinal com identidade malformada recusado"
                   elif $bloqueio != null then $bloqueio
                   elif $tempo == "9999-12-31T23:59:59Z"
                     then "Sinal sem instante válido recusado"
                   elif ($captura | texto_veredito | liberador)
                        and $criado != $editado
                     then "Aprovado (comentário editado recusado)"
                   else ($captura | texto_veredito) end),
        login: $login, tempo: $tempo, ordem: $ordem}),
    ($reviews | to_entries[]
     | .key as $ordem | .value
     | select(.commit_id == $sha)
     | (if (.body | type) == "string" then .body else "" end) as $corpo
     | (if (.user.login | type) == "string"
        then (.user.login | ascii_downcase) else "" end) as $login
     | ($corpo | captura_veredito) as $captura
     | (if (.body | type) != "string" and .body != null
        then "Sinal malformado recusado"
        else ($corpo | bloqueio_no_corpo) end) as $bloqueio
     | (($login
         | test("^[a-z0-9]([a-z0-9-]{0,37}[a-z0-9])?(\\[bot\\])?$"))
        | not) as $identidade_malformada
     # Estado fora do conjunto da API (caixa variante inclusive) na
     # HEAD é sinal malformado: nunca libera e nunca some da fila.
     # DISMISSED/PENDING seguem fora, como antes.
     | ((.state as $estado
         | ["APPROVED", "CHANGES_REQUESTED", "COMMENTED",
            "DISMISSED", "PENDING"] | index($estado)) == null)
       as $estado_malformado
     | ($estado_malformado
        or ($identidade_malformada
            and .state != "DISMISSED" and .state != "PENDING")
        or ($bloqueio == "Sinal malformado recusado"
            and .state != "DISMISSED" and .state != "PENDING"))
       as $sinal_malformado
     | select($sinal_malformado
              or (revisor_valido($login)
                  and (((.state == "APPROVED"
                         or .state == "CHANGES_REQUESTED")
                        and ($revisores | length) > 0)
                       or (.state == "COMMENTED"
                           and $bloqueio != null))))
     | (if (.submitted_at | type) == "string" then .submitted_at
        else "" end) as $enviado
     | {veredito: (if $sinal_malformado
                     then "Sinal malformado recusado"
                   elif $bloqueio != null then $bloqueio
                   elif (($enviado | instante_valido) | not)
                     then "Sinal sem instante válido recusado"
                   elif .state == "COMMENTED"
                     then ($captura | texto_veredito)
                   elif .state == "CHANGES_REQUESTED"
                        and ($captura | na_head)
                        and ($captura | texto_veredito | liberador)
                     then "Mudanças necessárias (review formal)"
                   elif ($captura | na_head)
                     then ($captura | texto_veredito)
                   elif .state == "APPROVED" then "Aprovado (review formal)"
                   elif .state == "CHANGES_REQUESTED"
                     then "Mudanças necessárias (review formal)"
                   else empty end),
        login: $login,
        tempo: (if ($enviado | instante_valido)
                then $enviado else "9999-12-31T23:59:59Z" end),
        ordem: (1000000 + $ordem)})
  ] | sort_by([.tempo, .ordem]) as $fila
    | if ($fila | length) == 0 then empty
      else ($fila | last | .tempo) as $ultimo_tempo
        | ([$fila[] | select(.tempo == $ultimo_tempo)]) as $empate
        | (([$empate[] | select((.veredito | liberador) | not)] | .[0])
           // ($empate | last))
        | [.veredito, .login] | @tsv
      end
')"
veredito="$(printf '%s' "$veredito_e_revisor" | cut -f1)"
revisor="$(printf '%s' "$veredito_e_revisor" | cut -f2)"

if [[ -z "$veredito" ]]; then
  veredito_outra_identidade="$(printf '%s' "$comentarios" | jq -r --arg sha "$sha" \
    --argjson reviews "$reviews_json" '
    ([ .[]
       | select((.body | type) == "string")
       | (.body | split("\n")[0])
       | capture("^\\*\\*Veredito:\\s*(?<v>[^*]+)\\*\\*[^\\n]*HEAD[ `]*`(?<h>[0-9a-f]{7,40})`")?
       | select(. and (.h as $h | $sha | startswith($h)))
     ] | length)
    + ([ $reviews[]
         | select(.commit_id == $sha
                  and (.state == "APPROVED"
                       or .state == "CHANGES_REQUESTED"))
       ] | length)
  ')"
  if [[ "$veredito_outra_identidade" -gt 0 && "$revisores_json" != "[]" ]]; then
    precisa "PR #$PR ($curto) tem veredito nesta HEAD, mas de identidade fora de VTX_REVISOR_LOGINS ou do próprio autor; só a identidade do revisor libera o merge (VTX-227). Recuso o merge."
  elif [[ "$veredito_outra_identidade" -gt 0 ]]; then
    precisa "PR #$PR ($curto) tem veredito nesta HEAD, mas não do usuário autenticado que executa o portão; sem VTX_REVISOR_LOGINS (fase atual), autor e terceiro qualquer nunca liberam o merge (VTX-227). Recuso o merge."
  fi
fi

[[ -n "$veredito" ]] || precisa "PR #$PR ($curto) não tem veredito do revisor nesta HEAD no formato «**Veredito: …** (HEAD \`sha\`)» nem review formal na HEAD exata. Recuso o merge."

if [[ "$veredito" == "Aprovado com ressalvas"* ]]; then
  precisa "PR #$PR tem «Aprovado com ressalvas» nesta HEAD; as ressalvas precisam ser aplicadas e pede-se veredito novo (Aprovado) na HEAD final."
fi

if [[ "$sensivel" == "sim" ]]; then
  [[ "$veredito" == "Aprovado (aval do Samuel delegado ao Tzu)" ]] \
    || precisa "PR #$PR é sensível e o veredito nesta HEAD não é «Aprovado (aval do Samuel delegado ao Tzu)» (obtido: $veredito)."
else
  [[ "$veredito" == "Aprovado" || "$veredito" == "Aprovado (review formal)" ]] \
    || precisa "PR #$PR não está Aprovado nesta HEAD (obtido: $veredito)."
fi

echo "mesclar_pr: #$PR $url HEAD $curto checks ok, veredito: $veredito (revisor: ${revisor:-fase atual sem identidade distinta})"
exec gh pr merge "$PR" --squash --match-head-commit "$sha"
