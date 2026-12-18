# VTX-300 — lote 71: grafias e formatos que escondiam dado sensível (2026-12-17)

Base: `387cbe70940150247e211fa2016f96f30c6dc52e` (main reverificada
pela API ao despachar; PR 737 lote 70 já mesclado, PRs abertos
733 VTX-081, 735 VTX-154 e 742 VTX-251, áreas disjuntas não
tocadas). A main avançou durante a produção para `0cad30e9`:
mestre, diário, INDEX e frequência ressincronizados em união sem
reversão sobre ela antes do push (266 registros de frequência, ids
únicos); validador, teste, catálogo, recursos e ROADMAP idênticos
nas duas bases. Produtor não revisa nem mescla o próprio PR.

## Reverificação dos bloqueados (contagem na main atual)

Sem mudança desde o lote 70: **144 registros, 134 completos,
10 pendentes, 0 sem registro** e 75 recursos. Os 10 bloqueados
seguem intactos:

- Seis exclusões de escopo da matriz do lote 36, mantidas fora pela
  decisão A2-2026-003: `versionamento-ifc.md` (VTX-151),
  `funcoes-de-dominio.md` (VTX-146), `graphify.md`,
  `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md`. Dono do desbloqueio: Samuel
  (revogar a exclusão).
- Registros de tarefas não concluídas: backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço
  (VTX-292) e golden paths (VTX-285), todas `em andamento` no
  mestre. Dono do desbloqueio: cada tarefa fechar com evidência
  verificável.

Nenhuma promoção, atribuição de maturidade, proprietário ou revisão
foi inferida; A2-2026-003 não foi executada. O restante executável
real estava no instrumento do aceite de metadados/descoberta.

## Lacunas reproduzidas (só sintético)

Sondagem adversarial sobre `scripts/validar_catalogo.py` da base,
só com valores sintéticos montados em tempo de execução. Variantes
dos mecanismos dos lotes 67/69/70 ainda escapavam só pela grafia ou
pelo formato:

1. Identificador válido agrupado com separador fora da lista do
   lote 70 (asterisco, cerquilha, til, igual, barra invertida,
   aspas, parênteses), com agrupamento alternativo, dígito a
   dígito ou em notação científica textual passava.
2. Cartão com Luhn válido agrupado/contínuo e telefone brasileiro
   formatado (DDD entre parênteses ou código do país) passavam:
   dado pessoal/financeiro fora dos padrões nomeados.
3. Campo de credencial sinônimo ou composto aninhado
   (`encryption_key`, `chave_acesso`, `pwd`, `passphrase`, `jwt`,
   `session_id`), com sufixo numérico (`token2`) ou em largura
   cheia passava com valor opaco.
4. Atribuição com sinônimo (`pwd=`, `passphrase=`, `auth=`,
   `chave=`), código numérico (`pin=`/`otp=`), token sem separador
   de atribuição ou entre parênteses, segredo em query com nome
   genérico (`?key=`, `?signature=`) e webhook genérico com
   segmento opaco no caminho passavam.
5. Formato conhecido de provedor sem atribuição (Stripe live,
   `whsec_`, GitLab, Hugging Face, npm, SendGrid, Google OAuth)
   passava.
6. E-mail ofuscado com chaves (`{at}`/`{dot}`), `[arroba]`,
   palavra `at`/`dot`, ponto ideográfico ou underscore no domínio
   passava.

## Correção (fail-closed, mesmo validador)

- `_contem_documento`: acumula grupos de dígitos vizinhos
  separados só por pontuação/espaço curto e confere cada total de
  11 (CPF), 14 (CNPJ) ou 15/16 (cartão, Luhn) dígitos, mais a
  notação científica textual; o dígito verificador/Luhn segue
  sendo o portão.
- `_campo_credencial`: sinônimos/compostos novos, nome em NFKC
  (largura cheia e letra matemática) e sufixo numérico ignorado;
  `pin` de versão fixada dos recursos vigentes, `public_key`,
  `palavra_chave`, `chave_primaria`, `token_count` e `autenticacao`
  passam.
- Padrões ampliados: atribuição com sinônimo, `pin`/`otp`
  numérico, token sem separador com valor opaco misto longo ou
  entre parênteses, query genérica, webhook genérico com segmento
  opaco misto, telefone brasileiro formatado e formatos conhecidos
  de provedor. `auth`/`chave`/`pass` só com valor opaco misto:
  `auth: obrigatorio`, `chave: primaria` e `pass: aprovado`
  passam.
- E-mail com `{at}`/`{dot}`/`[arroba]`, palavra `at`/`dot`, ponto
  ideográfico traduzido na detecção e underscore no domínio.
- Sem sobrebloqueio: versão, data, cartão sem Luhn, prosa sobre
  token/senha no cofre, webhook sem segmento opaco e número comum
  passam. Nenhum registro do catálogo ou dos recursos foi
  alterado: o validador endurecido aprova o vigente (144/134/10/0,
  75 recursos, zero achados na varredura de todos os valores
  vigentes; a primeira sondagem recusava o campo `pin` legítimo
  dos recursos e ele foi preservado).

## Evidência e testes

- Regressão sintética em `tests/test_catalogo_coringa.py`
  (`test_grafias_e_formatos_que_escondiam_dado_sensivel_recusados`),
  identificador e segredos montados em tempo de execução, achado
  sem ecoar valor.
- Local: 4/4 testes do recorte (autorreferente do lote 68, inteiro
  aninhado do lote 69, grafias do lote 70 e grafias/formatos do
  lote 71); varredura do catálogo/recursos vigentes sem achado
  novo; ROADMAP pelo gerador oficial em árvore simulada idêntico
  ao versionado (37 pendentes, VTX-300 listada uma vez, sem diff).
  Ruff indisponível local (declarado); suíte completa e ruff no CI
  desta HEAD.
- Contagens antes e depois idênticas: 144 registros, 134
  completos, 10 pendentes, 0 sem registro.

## Declaração de reuso

Reaproveitados sem duplicar: o validador
`scripts/validar_catalogo.py`, sua conferência de dígito verificador
e padrões sensíveis (lote 67), a varredura iterativa por identidade
(lote 68), a conferência de número aninhado (lote 69) e as grafias
do lote 70; `tests/test_catalogo_coringa.py` como suíte coringa
existente; a evidência do lote 70 como fonte da lista de
bloqueados; `knowledge/INDEX.md`, o gerador oficial de ROADMAP e o
registro de frequência da VTX-076. Nenhum validador paralelo,
documento, script ou template novo além deste arquivo de evidência.
Lacuna procurada e não reaproveitada: nenhum padrão de cartão,
telefone ou formato de provedor existia no validador; foram
acrescentados ao mesmo instrumento, sem módulo novo.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 10 bloqueados
  acima, até as exclusões serem revogadas por Samuel ou as tarefas
  donas (VTX-251, VTX-147, VTX-292, VTX-285) fecharem com
  evidência.
- O endurecimento não promove registro, não infere metadado e não
  declara maturidade de documento algum.
- Sem A2 executada, custo, publicação, segredo, dado real/pessoal
  ou mudança administrativa. ROADMAP somente pelo gerador oficial
  `scripts/gerar_roadmap.py`; neste lote status, título e
  entregável da VTX-300 não mudam, sem diff e com paridade a
  conferir no gate de qualidade.

## Lote 72 — follow-up da revisão independente (2026-12-18)

O PR #745 foi aprovado e mesclado pelo revisor dedicado (HEAD
`f040a8d3`, merge `c362200b`) durante a sondagem deste revisor;
nenhuma sincronização, veredito ou merge duplicado. Sondagem só
com sintético reproduziu variantes do mesmo mecanismo fora da
HEAD mesclada: identificador válido com separador triplo ou
espaçado, cartão de 13 dígitos com Luhn válido, telefone
brasileiro contínuo com código do país ou DDD entre parênteses,
campo `key`/`db_pass`/`access_key_id`, webhook no plural ou
`hook` com segmento opaco, formato de provedor de teste ou de
outro provedor, e-mail com `[.]`, atribuição "senha é", valor
entre parênteses após o separador e PIN/OTP agrupado. Fechadas
no mesmo validador, sem sobrebloquear versão, data, cartão sem
Luhn, prosa de senha/token no cofre, contagem
(`pass_count`/`session_count`) nem webhook de configuração;
regressões sintéticas no mesmo teste, valores montados em tempo
de execução. Local: 4/4 testes dos lotes 68/69/70/71-72; ruff
indisponível local (declarado), suíte completa e ruff no CI da
HEAD deste follow-up. Reaproveitados o mesmo validador, teste
coringa, evidência, INDEX e registro de frequência; nenhum
validador paralelo. ROADMAP sem diff esperado (status, título e
entregável inalterados), paridade no gate de qualidade. VTX-300
segue parcial/em andamento, 10 bloqueados e A2-2026-003
intactos. Produtor deste follow-up não revisa nem mescla o
próprio PR.

## Lote 73 — follow-up da revisão independente (2026-12-18)

O PR #750 (lote 72) foi aprovado e mesclado por este revisor
independente na HEAD `cce378c1`, CI 22/22 verde nessa HEAD exata,
veredito comentário 7829876921, merge `aecbdd9c`, `merged=true`
confirmado; nenhuma sincronização, veredito ou merge duplicado.
Sondagem só com sintético reproduziu variantes do mesmo mecanismo
fora da HEAD mesclada: identificador válido com separador
quádruplo ou espaçado em trio, cartão de 12/14/17/18/19 dígitos
com Luhn válido, telefone fixo contínuo com código do país,
campo `keys`/`key_id`/`private_key_id`/`apikey_id`, webhook com
segmento de versão (`webhook/v1/...`, `webhooks/api/v2/...`),
formato de provedor `shpca`/`shpss`/`whsec` de teste, e-mail
ofuscado com espaços (`[at]` com ponto espaçado, `@` espaçado com
`[.]`), atribuição com valor entre colchetes e PIN/OTP agrupado
em pares ou sem separador de atribuição. Fechadas no mesmo
validador, sem sobrebloquear versão, data, cartão sem Luhn
(prefixo de agrupamento maior não dispara sozinho; cartão de
15/16 seguido de grupo curto, como CVV, dispara), prosa de
senha/token no cofre, contagem (`key_count`/`keys_count`), pin
de versão/commit fixado (sem separador, como no catálogo vigente)
nem webhook de configuração com versão;
regressões sintéticas no mesmo teste, valores montados em tempo
de execução. Local: 2/2 testes de grafias/formatos dos lotes
67/70/71/72/73; ruff indisponível local (declarado), suíte
completa e ruff no CI da HEAD deste follow-up. Reaproveitados o
mesmo validador, teste coringa, evidência, INDEX e registro de
frequência; nenhum validador paralelo. ROADMAP sem diff esperado
(status, título e entregável inalterados), paridade no gate de
qualidade. VTX-300 segue parcial/em andamento, 10 bloqueados e
A2-2026-003 intactos. Produtor deste follow-up não revisa nem
mescla o próprio PR.

Correção do revisor independente do lote 73 (2026-12-18):
sondagem só com sintético reproduziu variantes do mesmo
mecanismo ainda escapando — identificador válido com separador
repetido além do quádruplo, e-mail `at` com ponto literal
espaçado ou `[.]`, campo `key_ids`/`private_keys`/`api_keys`/
`keys_id`, webhook com segmento intermediário qualquer antes do
opaco, formato `whsec_live`/`shpca_test`, telefone contínuo sem
`+` ou com prefixo `00`, cartão de 12/13/14 dígitos seguido de
grupo de CVV e PIN/valor entre colchetes, parênteses ou chaves.
Fechadas fail-closed no mesmo validador, sem sobrebloquear
versão com separador repetido, prefixo de agrupamento maior com
grupo de 4, placeholder de template, contagem nem webhook de
configuração com segmento intermediário; regressões sintéticas
no mesmo teste, valores montados em tempo de execução. Local:
2/2 testes de grafias/formatos; ruff indisponível local
(declarado), suíte completa e ruff no CI da HEAD corrigida.
Reaproveitados o mesmo validador, teste coringa, evidência,
INDEX e registro de frequência; nenhum validador paralelo.
ROADMAP sem diff esperado (status, título e entregável
inalterados), paridade no gate de qualidade, não editado
manualmente. VTX-300 segue parcial/em andamento, 10 bloqueados
e A2-2026-003 intactos.

Correção do revisor na continuação pós-gitleaks do lote 73
(2026-12-18): sincronização em união sem reversão sobre a main
atual (fingerprints do PR #765 e merges seguintes preservados,
gitleaks não enfraquecido) e sondagem só com sintético reproduziu
variantes do mesmo mecanismo ainda escapando — campo composto
plural com `_id(s)`/`_value` ou sufixo numérico
(`auth_keys`, `session_key`, `private_key_ids`, `key_value`,
`key2`, `session_id2`), atribuição com sinônimo composto de
chave/`session` com valor opaco misto (`encryption_key=`,
`auth_key=`, `session=`), webhook com mais segmentos
intermediários antes do opaco, e-mail `at` com `(dot)`/`[dot]`,
telefone formatado sem `+` ou com `00`/parênteses no código do
país, valor opaco entre `{[ ]}`/`< >` e identificador válido com
separador `x`. Fechadas fail-closed no mesmo validador, sem
sobrebloquear contagem (inclusive `token_count2`), chave
pública/nome de chave, prosa de algoritmo/sessão ativa, versão
com `x`, placeholder de template nem webhook de configuração;
regressões sintéticas no mesmo teste, valores montados em tempo
de execução. Local: 2/2 testes de grafias/formatos; ruff
indisponível local (declarado), suíte completa e ruff no CI da
HEAD corrigida. Reaproveitados o mesmo validador, teste coringa,
evidência, INDEX e registro de frequência; nenhum validador
paralelo. ROADMAP sem diff esperado (status, título e
entregável inalterados), paridade no gate de qualidade, não
editado manualmente. VTX-300 segue parcial/em andamento, 10
bloqueados intactos e A2-2026-003 não executada.

Revisão pós-#751 do lote 73 (2026-12-18): sincronização em
união sem reversão sobre a main atual (merge do PR #751
preservado; mestre/diário/frequência em união, ids únicos) e
sondagem só com sintético reproduziu variantes do mesmo
mecanismo ainda escapando — campo composto com
`_value(s)`/`_code`, atribuição no plural, webhook com mais
de quatro segmentos intermediários, e-mail `<at>` e
`at ... ponto`, telefone formatado com ponto, valor opaco
entre `<< >>`, PIN/OTP entre aspas, formato `whsec_prod`/
`xoxe-` e identificador válido com separador `y`. Fechadas
fail-closed no mesmo validador, sem sobrebloquear contagem
(inclusive `api_keys_count`), chave pública com `_value`,
prosa de tokens no cofre, placeholder de template, versão
com `y` nem webhook de configuração; regressões sintéticas
no mesmo teste, valores montados em tempo de execução.
Local: 2/2 testes de grafias/formatos; ruff indisponível
local (declarado), suíte completa e ruff no CI da HEAD
corrigida. Reaproveitados o mesmo validador, teste coringa,
evidência, INDEX e registro de frequência; nenhum validador
paralelo. ROADMAP sem diff esperado (status, título e
entregável inalterados), paridade no gate de qualidade, não
editado manualmente. VTX-300 segue parcial/em andamento, 10
bloqueados intactos e A2-2026-003 não executada.

Revisão pós-#764 do lote 73 (18/12/2026): sincronização em união sem
reversão sobre a main atual (merge do PR #764 preservado;
mestre/diário/frequência em união, ids únicos) e variantes do mesmo
mecanismo ainda escapando — campo composto com
`_codes`/`_codigo`/`_number` e
`session_code`/`auth_code`/`otp_code`/`pin_code`, webhook com mais de
oito segmentos intermediários e telefone com o 9 separado do restante —
fechadas fail-closed no mesmo validador, sem sobrebloquear
`key_code`/`key_number` sozinhos, chave pública com `_code`, contagem,
pin de versão nem webhook de configuração; regressão sintética no teste
coringa (2/2 testes de grafias/formatos locais, ruff indisponível local
declarado), evidência com declaração de reuso, INDEX e frequência do
revisor atualizados. ROADMAP sem diff esperado, paridade no gate de
qualidade, não editado manualmente. Sem A2, custo, publicação, segredo,
dado real/pessoal ou mudança administrativa. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada.

## Lote 74 — follow-up do lote 73 mesclado (2026-12-18)

O lote 73 foi aprovado e mesclado por revisor independente no
PR #755 (merge `0f72302e`); nenhum PR VTX-300 aberto ao conferir
a main `594b7e08` (merge do PR #761), sem duplicar despacho.
Sondagem só com sintético reproduziu variantes do mesmo mecanismo
ainda escapando: campo `pin_id`/`pin_number`/`pin_value`,
`mfa_code`, `verification_code`, `recovery_code`, `backup_codes`,
`security_code`, `cvv`/`cvc`, `card_number`/
`credit_card_number`, `recovery_phrase`/`seed_phrase` e
`otp_id`/`auth_id`; atribuição equivalente com valor numérico ou
opaco misto longo e esquema `Authorization: ApiKey`; formato de
provedor `sbp_`/`sb_secret_`/`gsk_`/`xai-`/`r8_`/`pplx-`;
webhook com segmento opaco partido por ponto (duas partes
mistas); código de autorização opaco misto longo em query
(`?code=`); telefone brasileiro com DDD formatado sem parênteses
nem código do país; e-mail `(arroba)`/`(ponto)` e
`[arroba]`/`[ponto]`; identificador válido com separador `z`.
Fechadas fail-closed no mesmo validador, sem sobrebloquear
versão com `z`, prosa de código de verificação/recuperação sem
valor, CVV obrigatório, cartão mascarado, slug de webhook de
configuração com versão, código promocional curto, contagem
(`card_count`/`verification_count`), `client_id` nem chave
pública; regressões sintéticas no mesmo teste, valores montados
em tempo de execução. Local: 2/2 testes de grafias/formatos em
árvore simulada e `py_compile` ok; ruff indisponível local
(declarado), suíte completa e ruff no CI da HEAD deste PR.
Follow-up nomeado fora desta HEAD: identificador com outra letra
solta entre grupos (ex.: `a`) não foi generalizado, pelo risco de
sobrebloquear fragmentos hexadecimais/SHA por acúmulo de grupos;
telefone contínuo só com DDD, sem formatação nem país, idem pelo
risco de número comum de 11 dígitos. Reaproveitados o mesmo
validador, teste coringa, evidência, INDEX e registro de
frequência; nenhum validador paralelo, nenhuma skill/template
novo procurado e não encontrado além dos já declarados nos lotes
71/72/73. ROADMAP sem diff esperado (status, título e entregável
inalterados), paridade no gate de qualidade, não editado
manualmente. VTX-300 segue parcial/em andamento: 10 bloqueados
intactos (6 exclusões da matriz do lote 36, dono Samuel revogar,
A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285, dono
cada tarefa fechar com evidência). Sem A2 executada, custo,
publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético. Produtor deste lote não revisa nem
mescla o próprio PR.

Sincronização do produtor antes da abertura: a main avançou
com o merge do PR #757 (VTX-097) durante a produção; pacote
reaplicado em união sem reversão sobre a main `5b9dd48a`
(mestre só o acréscimo do lote 74, diário uma entrada
`em andamento`, INDEX só o acréscimo, frequência em união
347 registros ids únicos preservando linhas originais).

Continuação do produtor antes da abertura (rodada watchdog das
06:50, branch reaproveitada sem PR aberto): sondagem só com
sintético reproduziu escapes vizinhos do mesmo mecanismo —
rótulo espaçado `verification code` e `código de verificação`,
campo/atribuição `authenticator_code`/`one_time_code`/
`sms_code`, `cvv2`, frase de recuperação entre aspas, query
`?otp=` opaca longa, webhook com segmento opaco partido por
`~` e telefone com DDD e espaço no lugar do hífen — fechados
no mesmo validador, sem sobrebloquear prosa sem valor, frase
sem aspas, slug `assinatura~v2` nem código promocional em
query. Regressões sintéticas no mesmo teste (2/2 locais em
árvore simulada, `py_compile` ok, ruff indisponível local
declarado; suíte completa e ruff no CI). Pendências e
follow-ups nomeados inalterados; só sintético.

Sincronização do produtor antes da abertura sobre a main
pós-#771 (`8fab22f7`): união sem reversão (mestre só a linha
VTX-300, diário uma entrada `em andamento` ao lado da
VTX-081, frequência em união com ids únicos, arquivos do PR 771 preservados; ROADMAP fora do diff).

Revisão independente do lote 74 (2026-12-18, rodada watchdog das
06:50): a HEAD despachada tinha CI vermelho — `lint-markdown`
MD018 (linha da evidência começando com `#771`), `unittest` com
responsável do diário sem arquivo `agents/` correspondente
(`agente-produtor-vtx`; restaurado `agente-orquestrador`, o do
diário anterior da VTX-300) e registro de frequência do produtor
com `descricao` da lacuna acima do limite de 240 do esquema
(encurtada; campo `pr` também preenchido). Corrigidos no mesmo PR, sem tocar outros PRs/frentes.
Sondagem limitada de variantes do mesmo mecanismo só com
sintético reproduziu escapes vizinhos e fechou no mesmo
validador fail-closed: rótulo `código de acesso`, `one time code`
espaçado, campo/rótulo `2fa_code`, PIN composto
(`security_pin`/`access_pin`/`verification_pin`/`mfa_pin`/
`backup_pin`) em campo e rótulo, campo `recovery_key`, CVV entre
aspas, frase de recuperação em português entre aspas, código
opaco em query `auth_code` (e compostos de verificação/
recuperação/segurança/backup), webhook com segmento opaco
partido por `+` e telefone brasileiro com ponto ou hífen após o
DDD, sem sobrebloquear prosa sem valor, slug `assinatura+v2`,
contagem (`pin_count`/`security_pin_count`) nem versão.
Regressões sintéticas no mesmo teste (sondagem do revisor 18/18
recusadas e 9/9 legítimas aceitas; 2/2 testes de grafias/formatos
locais em árvore simulada, `py_compile` ok, ruff indisponível
local declarado; suíte completa e ruff no CI da HEAD final).
Reaproveitados o mesmo validador, teste coringa, evidência, INDEX
e registro de frequência; nenhum arquivo novo de mecanismo,
nenhuma skill/template novo procurado e não encontrado além dos
já declarados. ROADMAP fora do diff, paridade no gate de
qualidade, sem edição manual. VTX-300 segue parcial/em andamento:
10 bloqueados intactos (6 exclusões da matriz do lote 36, dono
Samuel revogar, A2-2026-003 não executada; VTX-251/VTX-147/
VTX-292/VTX-285, dono cada tarefa fechar com evidência). Sem A2
executada, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético.

Ressincronização do revisor sobre a main pós-PR 770
(`abd9eb0c`, VTX-147) durante a revisão: união sem reversão
(mestre só a linha VTX-300, diário uma entrada `em andamento` ao
lado da VTX-147, INDEX só o acréscimo do lote 74, frequência em
união 354 registros ids únicos preservando linhas da main,
arquivos do PR 770 preservados; ROADMAP fora do diff). A segunda
HEAD do revisor ainda tinha `unittest` vermelho só pelos dois
registros de frequência com `descricao` acima de 240, corrigidos
acima nesta ressincronização.

Correção do revisor na rodada watchdog das 07:20 (18/12/2026):
o CI vermelho da HEAD `cd241f9e` (`unittest`/`qualidade`,
`ci-required`) era um único link quebrado — a ressincronização
anterior tinha revertido arquivos do PR 770 já mesclado
(evidência VTX-147 apagada; `scripts/sandbox_agente.py`,
`tests/test_sandbox_agente.py` e
`knowledge/seguranca/sandbox-codigo-ia.md` revertidos).
Restaurados byte a byte da main `abd9eb0c`, sem tocar o escopo
da VTX-147. Sondagem limitada de variantes do mesmo mecanismo
só com sintético reproduziu escapes vizinhos e fechou no mesmo
validador fail-closed: campo `login_code`/`confirm_code`/
`confirmation_code`/`auth_pin`/`sms_pin`/`card_pin`/
`two_factor_code`/`seed_words`/`wallet_seed`/`pin_code_value`,
rótulo `passcode` numérico, `login code`/`confirmation code` e
`código de confirmação`, e código opaco em query `passcode`/
`login_code`/`confirm_code`, sem sobrebloquear prosa sem valor,
contagem nem `totp_enabled`. Regressões sintéticas no mesmo
teste (2/2 testes de grafias/formatos locais em árvore
simulada, `py_compile` ok, ruff indisponível local declarado;
suíte completa e ruff no CI da HEAD final). Reaproveitados o
mesmo validador, teste coringa, evidência, INDEX e registro de
frequência. ROADMAP fora do diff, paridade no gate de
qualidade, sem edição manual. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
sem A2/custo/publicação/segredo/dado real ou pessoal/mudança
administrativa; só sintético.

Correção do revisor na rodada watchdog das 08:05 pós-PR 756
(18/12/2026): a HEAD `fc8bb575` já tinha veredito favorável
7838718924 e CI 22/22 verde, mas a main avançou para `552aa35e`
(merge do PR 756, VTX-154) e a branch ficou atrás/divergente;
ressincronização em união sem reversão (arquivos do PR 756
preservados, mestre só a linha VTX-300, diário uma entrada
`em andamento`, INDEX só o acréscimo do lote 74, frequência em
união ids únicos; ROADMAP fora do diff, paridade no gate
qualidade). Sondagem limitada de variantes do mesmo mecanismo
só com sintético reproduziu escapes vizinhos e fechou no mesmo
validador fail-closed: campo `access_code`/`mnemonic`/
`recovery_words`/`backup_phrase`/`login_pin`/`confirm_pin`/
`two_factor_pin`/`wallet_seed_phrase`, rótulo `access code`/
`auth code`/`two-factor code` numérico ou opaco e
`recovery words`/`seed words` entre aspas, e código opaco em
query `access_code`/`two_factor_code`/`authcode`, sem
sobrebloquear prosa sem valor nem contagem
(`access_code_count`/`mnemonic_count`/`login_pin_count`).
Regressões sintéticas no mesmo teste (sondagem 16/16 recusadas
e 7/7 legítimas aceitas; 2/2 testes de grafias/formatos locais
em árvore simulada, `py_compile` ok, ruff indisponível local
declarado; suíte completa e ruff no CI da HEAD final).
Reaproveitados o mesmo validador, teste coringa, evidência,
INDEX e registro de frequência. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
sem A2/custo/publicação/segredo/dado real ou pessoal/mudança
administrativa; só sintético.

Ressincronização do revisor sobre a main `090ecc29` (merge do
PR 776, VTX-147), que avançou durante o CI verde 22/22 da HEAD
`742a6bb6`: união sem reversão (arquivos do PR 776 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento` ao
lado da VTX-147, INDEX só o acréscimo do lote 74, frequência em
união 376 registros ids únicos; ROADMAP fora do diff, paridade
no gate qualidade). Sem correção nova de mecanismo nesta
ressincronização. VTX-300 segue parcial/em andamento, 10
bloqueados intactos, A2-2026-003 não executada; só sintético.

Ressincronização do revisor sobre a main `1a473a3a` (merge do
PR 775, VTX-250), que avançou durante o CI verde 22/22 da HEAD
`f3bc9eb6`: união sem reversão (arquivos do PR 775 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento`,
frequência em união 380 registros ids únicos; ROADMAP fora do
diff, paridade no gate qualidade). Sem correção nova de
mecanismo nesta ressincronização. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
só sintético.

Ressincronização do revisor sobre a main `967a5304` (merge do
PR 781, VTX-302), que avançou durante o CI verde 22/22 da HEAD
`e9cca41f`: união sem reversão (arquivos do PR 781 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento`,
INDEX só o acréscimo do lote 74, frequência em união 382
registros ids únicos; ROADMAP fora do diff, paridade no gate
qualidade). Sem correção nova de mecanismo nesta
ressincronização. VTX-300 segue parcial/em andamento, 10
bloqueados intactos, A2-2026-003 não executada; só sintético.

Ressincronização do revisor sobre a main `50692bbe` (merge do
PR 774, VTX-162), que avançou durante o CI verde 22/22 da HEAD
`7cc8165a`: união sem reversão (arquivos do PR 774 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento`,
frequência em união 386 registros ids únicos; ROADMAP fora do
diff, paridade no gate qualidade). Sem correção nova de
mecanismo nesta ressincronização. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
só sintético.

Ressincronização do revisor sobre a main `00fa4f71` (merge do
PR 779, VTX-292), que avançou durante o CI verde 22/22 da HEAD
`52c9c19b`: união sem reversão (arquivos do PR 779 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento`,
frequência em união 389 registros ids únicos; ROADMAP fora do
diff, paridade no gate qualidade). Sem correção nova de
mecanismo nesta ressincronização. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
só sintético.

Ressincronização do revisor sobre a main `29a4b981` (merge do
PR 780, VTX-081), que avançou durante o CI verde 22/22 da HEAD
`b69f5204`: união sem reversão (arquivos do PR 780 preservados,
mestre só a linha VTX-300, diário uma entrada `em andamento`,
frequência em união 391 registros ids únicos; ROADMAP fora do
diff, paridade no gate qualidade). Sem correção nova de
mecanismo nesta ressincronização. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos, A2-2026-003 não executada;
só sintético.

Correção do revisor ao CI vermelho de `qualidade` na HEAD
`26e4646e`: o gitleaks (histórico completo, todas as refs)
achou 3 falsos positivos do commit `f21b9a02` do PR 785
(VTX-302, valores sintéticos após palavra de credencial
codificada em `tests/test_vtx302_auditor_superficies.py`,
linhas 1224/1225/1228, regra generic-api-key), sem relação com
o diff deste PR; fingerprints exatos acrescentados ao
`.gitleaksignore`, sem afrouxar regra alguma, seguindo o
precedente já registrado no arquivo. VTX-300 segue parcial/em
andamento, 10 bloqueados intactos; só sintético.

## Ressincronização do revisor corretor — rodada das 09:50 de 2026-12-18 (redespacho)

Branch ressincronizada em união sem reversão sobre a main atual pós-#783/#782 (arquivos e modos executáveis dos merges posteriores preservados; mestre só a nota da VTX-300; diário uma entrada `em andamento`; frequência em união, ids únicos; ROADMAP fora do diff, paridade no gate qualidade, sem edição manual). Declaração de reuso: reaproveitados `scripts/validar_catalogo.py`, `tests/test_catalogo_coringa.py`, esta evidência, `knowledge/INDEX.md`, `backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e `registro/frequencia-acesso/2026-12.jsonl`, todos úteis; nenhuma lacuna nova de skill/knowledge/script/template além das variantes do mesmo mecanismo sondadas nesta revisão. Parcial nomeada preservada: VTX-300 não concluída (`em andamento`), 10 bloqueados intactos (6 exclusões da matriz do lote 36, dono Samuel revogar, A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285, dono cada tarefa fechar com evidência). Sem A2 executada, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético.

Sondagem limitada do revisor corretor (rodada das 09:50, só sintético)
reproduziu escapes vizinhos do mesmo mecanismo e fechou no mesmo
validador fail-closed: campo `otp_pin`/`totp_pin`/`authenticator_pin`/
`wallet_pin`/`bank_pin`, `security_answer`/`recovery_answer` (e
`resposta_seguranca`/`resposta_recuperacao`), `login_passcode`/
`access_passcode`/`security_passcode`, rótulo PIN composto e passcode
composto, resposta de segurança entre aspas, `código MFA` e
`PIN de acesso` rotulados e código numérico de PIN/MFA/OTP/TOTP/
passcode em query, sem sobrebloquear contagem, `totp_enabled`, prosa
sem valor, versão nem query curta de etapa. Regressões sintéticas no
mesmo teste (2/2 testes de grafias/formatos locais em árvore
simulada, `py_compile` ok, ruff indisponível local declarado; suíte
completa e ruff no CI da HEAD final).

## Lote 75 — follow-up do lote 74 (PR 772 mesclado)

Produtor Devi, rodada watchdog das 09:50 de 2026-12-18, sobre a
main `4acde172` (merge do PR 772, lote 74 parcial nomeada), sem
PR VTX-300 aberto ao conferir pela API. Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu os
três escapes nomeados no follow-up do lote 74 e fechou no mesmo
validador fail-closed: identificador válido com outra letra
solta entre grupos (qualquer letra única, com espaço ou
pontuação ao redor; palavra inteira entre grupos não separa e o
dígito verificador/Luhn segue sendo o portão), telefone
contínuo só com DDD válido (celular com 9 ou fixo 2-5, inclusive
assinante contínuo após o DDD ou partido só no último grupo) e
resposta de segurança/recuperação sem aspas em prosa ou
atribuição (inclusive pergunta de segurança e campo
`security_question_answer`), sem sobrebloquear contagem
(inclusive `security_question_answer_count`/`phone_count`),
prosa sem valor (documentada/pendente/obrigatória/documented),
versão/dimensão com letra, epoch, DDD inválido nem query curta
de etapa. Regressões sintéticas no mesmo teste coringa (2/2
testes de grafias/formatos locais em árvore simulada,
`py_compile` ok, ruff indisponível local declarado; suíte
completa e ruff no CI da HEAD final). Declaração de reuso:
reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis;
nenhuma lacuna nova de skill/knowledge/script/template além das
variantes do mesmo mecanismo. ROADMAP fora do diff, paridade no
gate qualidade, sem edição manual. VTX-300 segue parcial
nomeada/em andamento (não concluída), 10 bloqueados intactos
(6 exclusões da matriz do lote 36, dono Samuel revogar,
A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285,
dono cada tarefa fechar com evidência). Sem A2 executada,
custo, publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético. Produtor não revisa nem mescla o
próprio PR.

### Correção do revisor independente do lote 75 (PR 797)

Revisor corretor independente, rodada watchdog das 09:50 de
2026-12-18, HEAD despachada `0cbb6f6c` sobre a main `4acde172`,
etiqueta `precisa do Samuel` já aplicada, 0 comentários/reviews
ao abrir. CI na HEAD despachada: `qualidade`, `unittest` e
`ci-required` vermelhos e `ifc-web` vermelho por timeout do
Chrome headless (fora deste diff). Causa do vermelho de
qualidade: a letra solta juntava grupos sem relação até fechar
dígito verificador/Luhn por acaso em entradas reais do catálogo
(versão/hash seguido de data e enumeração de PRs com "e"),
sobrebloqueando 5 registros. Correção no mesmo PR restringindo
só a letra nova, sem afrouxar o mecanismo: letra solta não cruza
espaço sem letra no caminho, `a`/`e`/`o` espaçado é palavra da
prosa, token com corrida de letras entre dígitos é hash/versão e
letra com espaço e pontuação no vão é fronteira de prosa;
identificador com letra solta colada, espaçada ou pontuada e
misturada a pontuação continua recusado. Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu e
fechou ainda telefone com o 9 separado após DDD espaçado ou
pontuado (inclusive assinante contínuo) e resposta de
segurança sem aspas com mais palavras ou dígito, sem
sobrebloquear contagem, prosa sem valor (inclusive "deve ser
guardada no cofre"), versão/dimensão, epoch, DDD inválido nem
query curta. Regressões sintéticas novas no mesmo teste coringa
(2/2 testes de grafias/formatos locais em árvore simulada,
`py_compile`/YAML/JSON ok, catálogo local sem achados, ruff
indisponível local declarado; suíte completa e ruff no CI da
HEAD final). Sincronização em união sem reversão sobre a main
pós-#785/#790 que avançou durante a revisão (arquivos e modos dos
merges preservados, mestre só a nota da VTX-300, diário uma
entrada `em andamento`, frequência em união com ids únicos,
`.gitleaksignore` em união, ROADMAP fora do diff/paridade no
gate qualidade, sem edição manual). Declaração de reuso:
reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis; nenhuma
lacuna nova de skill/knowledge/script/template além das
variantes do mesmo mecanismo. Follow-up nomeado fora da HEAD
final: identificador com letra solta misturada a grupos
espaçados sem letra (fechado no redespacho abaixo). VTX-300 segue parcial nomeada/em andamento
(não concluída), 10 bloqueados intactos (6 exclusões da matriz
do lote 36, dono Samuel revogar, A2-2026-003 não executada;
VTX-251/VTX-147/VTX-292/VTX-285). Sem A2 executada, custo,
publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético.

### Redespacho do revisor do lote 75 (PR 797, rodada das 11:35)

Revisor corretor independente, redespacho da rodada watchdog das
11:35 de 2026-12-18, HEAD despachada `aa215c85` atrás 0 da main
`52143742` (merge do PR 790) ao conferir, etiqueta `precisa do
Samuel`, 0 comentários/reviews, diff só 7 arquivos, ROADMAP fora
do diff. CI na HEAD despachada fechou com `unittest` e
`ci-required` vermelhos: a descrição da lacuna do registro de
frequência do revisor anterior passava de 240 caracteres
(`descricao_lacuna_invalida`, 1 registro inválido) — corrigido
encurtando a descrição sem apagar o registro, frequência em
união com ids únicos. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu e fechou no mesmo
validador fail-closed as três categorias restantes: letra solta
misturada a grupos espaçados sem letra (todos os vãos só espaço
ou letra solta espaçada/colada, sem pontuação — enumeração com
vírgula/`#` e versão/hash com data pontuada seguem fora, grupos
curtos e dígito verificador/Luhn como portão), telefone com
outro separador após o DDD (barra, sublinhado, dois-pontos,
vírgula, ponto e vírgula, barra vertical, til, asterisco,
cerquilha, mais, igual, inclusive com código do país ou DDD
entre parênteses) e assinante partido de outro modo (um corte
em qualquer posição, canônico ou dígito a dígito; DDD válido é
o portão no contínuo/partido e, com separador após o DDD e
assinante canônico, qualquer DDD pelo precedente do lote 74) e
resposta de segurança/recuperação sem aspas com outro separador
(seta, barra, ponto e vírgula, vírgula, hífen, parênteses/
colchetes, `is:` ou nenhum) ou formato de valor (hífen,
sublinhado, ponto, barra, arroba ou mais palavras), sem
sobrebloquear data/hora/versão com grupos, prosa sem valor
(inclusive com outro separador e `is required`), contagem,
epoch, DDD inválido contínuo nem query curta. Regressões
sintéticas novas no mesmo teste coringa (2/2 testes de
grafias/formatos locais em árvore simulada, `py_compile`/YAML/
JSON ok, frequência validada localmente sem inválidos, ruff
indisponível local declarado; suíte completa e ruff no CI da
HEAD final). Sincronização em união sem reversão sobre a main
pós-#794 que avançou durante a revisão (arquivos e modos do
merge preservados, mestre só a nota da VTX-300, diário uma
entrada `em andamento`, frequência em união com ids únicos,
ROADMAP fora do diff/paridade no gate qualidade, sem edição
manual). Declaração de reuso: reaproveitados
`scripts/validar_catalogo.py`, `tests/test_catalogo_coringa.py`,
esta evidência, `knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis; nenhuma
lacuna nova de skill/knowledge/script/template além das
variantes do mesmo mecanismo. Follow-up nomeado fora da HEAD
final: identificador com letra solta e pontuação espaçada
misturada a grupos espaçados. VTX-300 segue parcial
nomeada/em andamento (não concluída), 10 bloqueados intactos
(6 exclusões da matriz do lote 36, dono Samuel revogar,
A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285).
Sem A2 executada/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa; só sintético.

### Revisão corretora do lote 75 (PR 797, rodada das 12:05)

Revisor corretor independente, rodada watchdog das 12:05 de
2026-12-18, HEAD despachada `fa442b69` CI 22/22 verde, atrás
da main pós-#795, etiqueta `precisa do Samuel`, 0
comentários/reviews — nenhum veredito a reconciliar/duplicar.
Sincronização em união sem reversão sobre a main pós-#795
(arquivos do merge preservados, mestre só a nota da VTX-300,
diário uma entrada `em andamento`, frequência em união com ids
únicos, ROADMAP fora do diff/paridade no gate qualidade, sem
edição manual). Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu e fechou no mesmo
validador fail-closed o follow-up nomeado e variantes irmãs:
identificador com letra solta e pontuação espaçada misturada
a grupos espaçados (pontuação colada de enumeração com
vírgula/cerquilha segue fora), telefone com separador
espaçado após o DDD ou no assinante e espaço duplo após o DDD,
e resposta de segurança/recuperação sem aspas com maior, til,
asterisco ou reticências, sem sobrebloquear enumeração,
versão/data espaçadas, contagem, epoch, DDD inválido nem
prosa sem valor (22 recusadas/16 legítimas na sondagem;
regressões sintéticas novas no mesmo teste coringa, 2/2
testes de grafias/formatos locais em árvore simulada,
`py_compile`/YAML/JSON ok, varredura local dos arquivos
conhecidos sem achado novo, ruff indisponível local declarado;
suíte completa e ruff no CI da HEAD final). Declaração de
reuso: reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis;
nenhuma lacuna nova de skill/knowledge/script/template além
das variantes do mesmo mecanismo. VTX-300 segue parcial
nomeada/em andamento (não concluída), 10 bloqueados intactos
(6 exclusões da matriz do lote 36, dono Samuel revogar,
A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285).
Sem A2 executada/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa; só sintético.
Ressincronização em união sem reversão sobre a main
pós-#789 que avançou durante o CI (arquivos do merge
preservados, frequência em união com ids únicos).

### Revisão corretora independente do lote 75 (rodada das 12:35)

Revisor corretor independente, rodada watchdog das 12:35 de
2026-12-18, HEAD despachada `79281076` sobre a main `a253d106`
(merge do PR 789), CI integral 22/22 verde nessa HEAD, etiqueta
`precisa do Samuel`, 0 comentários/reviews — nenhum veredito a
reconciliar ou duplicar — mas `dirty` atrás da main atual
pós-#799. Sondagem limitada de variantes do mesmo mecanismo, só
com sintético, reproduziu escapes e fechou no mesmo validador
fail-closed: letra solta entre pontuação colada com espaços ao
redor (`(x)`, `_x_`, `~x~`, `*x*`) misturada a grupos espaçados,
telefone com separador repetido colado ou espaçado após o DDD
ou no assinante, DDD entre parênteses espaçados e assinante
entre parênteses/colchetes, e resposta de segurança sem aspas
com separador cerquilha/arroba/mais/sublinhado, repetido
(`--`, `::`) ou valor entre ângulos, sem sobrebloquear
enumeração, versão, data com separador repetido nem prosa sem
valor (18 recusadas/5 legítimas novas na regressão, 2/2 testes
de grafias/formatos locais em árvore simulada, `py_compile` ok,
ruff indisponível local declarado; suíte completa e ruff no CI
da HEAD final). Sincronização em união sem reversão sobre a main
pós-#799 (arquivos do merge preservados, mestre só a nota da
VTX-300, diário uma entrada `em andamento`, frequência em união
com ids únicos, ROADMAP fora do diff/paridade no gate
qualidade, sem edição manual). Declaração de reuso:
reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis; nenhuma
lacuna nova de skill/knowledge/script/template além das
variantes do mesmo mecanismo. VTX-300 segue parcial
nomeada/em andamento (não concluída), 10 bloqueados intactos
(6 exclusões da matriz do lote 36, dono Samuel revogar,
A2-2026-003 não executada; VTX-251/VTX-147/VTX-292/VTX-285).
Sem A2 executada, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.

### Revisão corretora independente do lote 75 (rodada das 13:50)

Revisor corretor independente, rodada watchdog das 13:50 de
2026-12-18, redespacho após revisores anteriores interrompidos;
HEAD despachada `4d2d44a8` sobre a main `26c864ac` (merge do
PR 802), atrás 0, etiqueta `precisa do Samuel`, 0
comentários/reviews — nenhum veredito a reconciliar ou
duplicar. CI na HEAD despachada: 20 verdes, `qualidade` e
`ci-required` vermelhos pelo gitleaks (1 achado no histórico
de todas as refs): falso positivo do PR 804, o SHA público da
main citado por extenso na evidência da VTX-187, regra
sourcegraph-access-token; corrigido em união no
`.gitleaksignore` com o fingerprint exato já usado nos PRs
804/788, sem afrouxar regra alguma (não é segredo, nada a
revogar). Sondagem limitada de variantes do mesmo mecanismo
(35 casos), só com sintético, reproduziu escapes e fechou no
mesmo validador fail-closed: telefone com DDD entre
colchetes/chaves, assinante entre chaves e separador
tipográfico (travessão, meia-risca, ponto médio) após o DDD
ou no assinante, e resposta de segurança sem aspas com barra
invertida, aspa simples, aspas angulares ou travessão, sem
sobrebloquear data/versão com separador tipográfico, contagem
entre colchetes/chaves, possessivo em inglês nem prosa sem
valor (13 recusadas/7 legítimas novas na regressão, 2/2
testes de grafias/formatos locais em árvore simulada,
`py_compile`/YAML/JSONL ok, ruff indisponível local declarado;
suíte completa e ruff no CI da HEAD final). Declaração de
reuso: reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml`,
`registro/frequencia-acesso/2026-12.jsonl` e `.gitleaksignore`,
todos úteis; nenhuma lacuna nova de
skill/knowledge/script/template além das variantes do mesmo
mecanismo. ROADMAP fora do diff/paridade no gate qualidade,
sem edição manual. VTX-300 segue parcial nomeada/em andamento
(não concluída), 10 bloqueados intactos (6 exclusões da matriz
do lote 36, dono Samuel revogar, A2-2026-003 não executada;
VTX-251/VTX-147/VTX-292/VTX-285). Sem A2 executada, custo,
publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético.

### Revisão corretora independente do lote 75 (rodada das 14:20)

Revisor corretor independente, rodada watchdog das 14:20 de
2026-12-18, redespacho após revisor anterior
cancelado/interrompido; HEAD despachada `907d4afa` sobre a
main `26c864ac` (merge do PR 802), atrás 0, etiqueta
`precisa do Samuel`, 0 comentários/reviews — nenhum
veredito/merge a reconciliar ou duplicar. CI na HEAD
despachada: 20 verdes incluindo `unittest`/`lint-python`/
`lint-markdown`, só `qualidade`/`ci-required` vermelhos
pelo gitleaks de histórico completo de todas as refs
(1 achado, fora deste diff, nenhum valor reproduzido);
nesta rodada `.gitleaksignore` não foi tocado nem outros
PRs, sem afrouxar regra. Sondagem limitada de variantes
do mesmo mecanismo (cerca de 40 casos), só com sintético,
reproduziu escapes e fechou no mesmo validador
fail-closed: letra solta com pontuação colada de um só
lado misturada a grupos espaçados, telefone com DDD ou
assinante entre ângulos e separador barra invertida,
circunflexo, interrogação, exclamação, comercial,
porcento, cifrão, aspas, hífen tipográfico ou marcador
após o DDD ou no assinante, e resposta de segurança sem
aspas com separador circunflexo/interrogação/exclamação/
comercial/porcento/cifrão/aspas duplas ou rótulo
`answer for`/`resposta à pergunta de`, sem sobrebloquear
enumeração, versão/placar com outro separador, contagem
entre ângulos nem prosa sem valor (26 recusadas/8
legítimas novas na regressão, 2/2 testes de
grafias/formatos locais em árvore simulada,
`py_compile`/YAML/JSONL ok, ruff indisponível local
declarado; suíte completa e ruff no CI da HEAD final).
Declaração de reuso: reaproveitados
`scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis;
nenhuma lacuna nova de skill/knowledge/script/template
além das variantes do mesmo mecanismo. ROADMAP fora do
diff/paridade no gate qualidade, sem edição manual.
VTX-300 segue parcial nomeada/em andamento (não
concluída), 10 bloqueados intactos (6 exclusões da matriz
do lote 36, dono Samuel revogar, A2-2026-003 não
executada; VTX-251/VTX-147/VTX-292/VTX-285). Sem A2
executada, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético. Se só o gitleaks
cross-branch restar na HEAD final, o PR fica corrigido e
pronto sem veredito/merge até o conserto entrar na main.

Ressincronização em união sem reversão sobre a main
`0eee229e` (merge do PR 805, conserto do gitleaks
cross-branch): fingerprints obsoletos da branch removidos
do `.gitleaksignore`, mantidos os da main, arquivos do
merge preservados, frequência em união com ids únicos,
ROADMAP fora do diff/paridade no gate qualidade.
VTX-300 segue parcial nomeada/em andamento.

Revisão corretora independente (rodada watchdog das 16:05,
drenagem sob teto WIP de Samuel): HEAD despachada
`06f2473d` com CI integral 22/22 verde, 0
comentários/reviews, etiqueta `precisa do Samuel` mantida,
atrás da main pós-#793/#787/#801. Sondagem sintética limitada
(35 casos) reproduziu escapes e fechou fail-closed no
mesmo validador: telefone com separador tipográfico
restante (crase, grau, seção, parágrafo, adaga, figura,
barra longa, menos, invertidos, permil, primo) após o DDD
ou no assinante, DDD/assinante entre aspas angulares,
tipográficas, simples, duplas ou crase, e resposta de
segurança sem aspas com separador restante (inclusive
hífen inquebrável) ou rótulo `resposta para pergunta de`,
sem sobrebloquear versão/contagem com separador ou aspas
nem prosa sem valor (28 recusadas/7 legítimas novas na
regressão, 2/2 testes de grafias/formatos locais em árvore
simulada, `py_compile` ok, ruff indisponível local
declarado; suíte completa e ruff no CI da HEAD final).
Ressincronização em união sem reversão sobre a main atual
pós-#793/#787/#801: arquivos dos merges preservados,
`.gitleaksignore` da main como está sem fingerprint
obsoleto da branch, frequência em união com 459 registros
e ids únicos, mestre só a nota da VTX-300, diário uma
entrada `em andamento`. Declaração de reuso:
reaproveitados `scripts/validar_catalogo.py`,
`tests/test_catalogo_coringa.py`, esta evidência,
`knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, todos úteis;
nenhuma lacuna nova de skill/knowledge/script/template
além das variantes do mesmo mecanismo. ROADMAP fora do
diff/paridade no gate qualidade, sem edição manual.
VTX-300 segue parcial nomeada/em andamento (não
concluída), 10 bloqueados intactos (6 exclusões da matriz
do lote 36, dono Samuel revogar, A2-2026-003 não
executada; VTX-251/VTX-147/VTX-292/VTX-285). Sem A2
executada, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.
