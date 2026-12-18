# VTX-154 — endurecimento fail-closed da camada SQL (parcial nomeada)

Data: 17/12/2026
Base: `main` em `be3ee7c0f6dd96b9154eb67ec475c1f2c78d05af` ao despachar
(abertos #728/VTX-081 e #731/VTX-251, não tocados), avançando para
`c9b149b1a1b2dc335d060f3801e133eee81b708c` com o merge do #728 durante
a produção — mestre, diário e frequência em união sem reversão.
Produtor subagente de Devi, área disjunta armazenamento; sem tocar os
PRs #728/#731, os produtores VTX-300/172 nem as frentes do ChatGPT
VTX-091/147/187/302/162/118. Reverificação pela API do helper (sem
cartão): mestre `em andamento` com uma entrada, entregável
`docs/operacao/armazenamento-arquivos-grandes.md`, diário 2026-12-17
com uma entrada `em andamento`, ROADMAP listando a VTX-154 e nenhuma
decisão nova sobre a tarefa. Samuel passará o nome/`project_ref` do
Supabase Free depois; nada foi cobrado nem pedido nesta rodada, e
nenhuma chave foi pedida ou usada.

## Restante executável encontrado (reproduzido só com sintético)

Limpeza de órfãos, confirmação confiável, URL assinada e adaptador
Supabase já estavam endurecidos (PRs #625/#700/#720 mesclados) e o
adaptador de expiração já lia o envelope uma única vez. O módulo do
escopo ainda não endurecido era a camada SQL das migrações
`20261215010000` a `20261215040000`. Sondagem sintética sobre o texto
das migrações da `main` reproduziu fail-open:

1. **Reserva acima do teto do bucket pela RPC direta:** a RPC de
   reserva (executável por `authenticated`) só exigia tamanho
   positivo; reserva de 999.999.999 bytes passava e segurava cota com
   upload impossível de confirmar (bucket limita 50.000.000). O teto
   só existia no adaptador TypeScript, não no banco.
2. **Content-type só pelo comprimento:** a confirmação e a tabela de
   objetos aceitavam qualquer texto de 1 a 160 caracteres, inclusive
   CR/LF, divergindo do MIME exigido nos módulos TypeScript.
3. **`metadata.size` sem teto de dígitos:** a conversão para `bigint`
   recebia qualquer sequência de dígitos do catálogo do Storage;
   valor plantado gigante estourava a conversão em vez de ser
   recusado pelo contrato.
4. **`search_path` frouxo em `SECURITY DEFINER`:** as cinco funções
   rodavam com `public` (e `auth`/`storage`) no `search_path`, embora
   todo nome fora de `pg_catalog` já fosse qualificado no corpo.
5. **Vínculo sem trava de linha:** reserva, confirmação e liberação
   conferiam o vínculo sem travar a linha do membro; remoção
   concorrente do vínculo não era serializada com a autorização.
6. **Tabelas sem constraint de última linha:** tamanho, padrão de
   chave, content-type e validade da reserva só eram conferidos nas
   RPCs; escrita direta do backend contornava todas as regras.

## Correção entregue neste pacote

- Nova migração aditiva
  `templates/api/supabase/migrations/20261217230000_vtx154_endurecimento_sql.sql`
  (template api 1.11.4), sem editar as migrações anteriores:
  constraints de tabela para tamanho entre 1 e 50.000.000 bytes nas
  reservas e objetos, validade da reserva até `created_at + 2h15`,
  cronologia da conclusão, content-type MIME até 160 caracteres sem
  caractere de controle e chave no padrão UUID/UUID; reafirmação do
  bucket privado com teto; as cinco funções recriadas com o mesmo
  contrato e `search_path = pg_catalog`, reserva recusando tamanho
  acima do teto e projeto nulo, confirmação exigindo MIME sem
  controle, tamanho verificado dentro do teto e `metadata.size` com
  1 a 8 dígitos antes da conversão, e trava compartilhada (`for
  share`) na linha do vínculo em reserva, confirmação e liberação;
  privilégios reafirmados sem abrir papel cliente. A migração
  não foi aplicada e não cria conta, bucket ou chave.
- Regressões sintéticas em
  `templates/api/tests/endurecimento-sql-vtx154.test.ts` (contrato
  estrutural da migração) e `tests/test_vtx154_endurecimento_sql.py`
  (contrato, espelho sintético do padrão MIME recusando CR/LF,
  documentação e reconciliação).
- `docs/operacao/armazenamento-arquivos-grandes.md` (§10), changelog
  do template api, `templates/INVENTARIO.json` (api 1.11.4) e INDEX
  espelhando a regra; mestre e diário 2026-12-17 com uma entrada
  `em andamento` estendida; registro de frequência do produtor.
  ROADMAP sem mudança de status ou contagem por esta tarefa;
  regeneração só pelo gerador oficial, paridade conferida no gate de
  qualidade do CI.

## Verificação local do produtor

- Sonda sintética sobre as migrações da `main` reproduziu as seis
  lacunas; sobre a migração nova, os mesmos padrões de busca
  confirmam teto de tamanho, MIME sem controle, dígitos limitados,
  `search_path` fechado nas cinco funções, `for share` nas três
  autorizações e constraints de tabela.
- Contrato Python executado localmente sobre a árvore montada com os
  arquivos da `main` e os alterados; teste Vitest novo executado com
  stub local. PostgreSQL real, pgTAP, RLS comportamental, suíte
  completa, ruff (indisponível local), typecheck e Vitest completos
  **não** foram executados localmente nesta sessão; o CI integral na
  HEAD do PR e a revisão independente são o gate, e a execução
  PostgreSQL real segue pendente do ambiente dev autorizado.

## Declaração de reuso

Reaproveitados: as próprias migrações e o contrato textual já usados
nos testes da VTX-154, o teto de 50.000.000 bytes do bucket, o teto
de reserva de 2h15 decidido por Samuel, o padrão MIME da confirmação
confiável endurecida em 2026-12-17 e a disciplina de migração aditiva
da VTX-154. Nada foi duplicado: nenhum cliente, bucket, conta ou
agendamento novo.

## Correção do revisor independente (PR #735)

Veredito do Tzu na HEAD `ecab9983` (comentário 7827933437): restaurar
`decisoes_a2: [A2-2026-002]` da VTX-143 no mestre, encurtar
`lacunas[0].descricao` do registro de frequência do produtor para o
teto de 240 caracteres e sincronizar em união sem reversão sobre a
`main` atual (preservando VTX-147/VTX-172). Os três pontos foram
corrigidos pelo revisor; frequência em união com o registro do
revisor (259 registros, ids únicos).

Sondagem sintética adicional do revisor sobre a migração do produtor
reproduziu variantes do mesmo mecanismo, fechadas na mesma migração
sem aplicar nada: constraint homônima com definição fraca ou não
validada era aceita só pelo nome (`if not exists` sobre
`pg_constraint`) — agora cada constraint é removida se existir e
recriada com a definição exata, validando as linhas existentes; a
chave de objeto aceitava UUID/UUID de outro projeto em escrita direta
— o padrão da constraint agora prende a chave ao `project_id` da
linha; RLS desligado, grant de escrita para papel cliente ou
política homônima enfraquecida não eram reafirmados — RLS
habilitado/forçado, grants de tabela revogados com só `select` para
`authenticated`, as quatro políticas recriadas com a definição de
`20261215010000` e política inesperada abortando a migração; e o
bucket aceitava `file_size_limit` zero/negativo — agora exige limite
entre 1 e 50.000.000. Regressões estruturais nos mesmos testes
Python/Vitest; PostgreSQL real, pgTAP e RLS comportamental seguem
não executados (pendência nomeada abaixo), CI integral na HEAD final
exata é o gate.

## Follow-up nomeado do revisor (ambiente pré-criado divergente)

Sondagem sintética do revisor independente na revisão do PR #735
(HEAD mesclada `ccc85db8`, merge `25369cbd`) reproduziu variantes
do mesmo mecanismo fora daquela HEAD: as tabelas nascem com
`create table if not exists`, então ambiente onde já existiam
divergentes mantinha constraints inline fracas/ausentes (cota/uso,
papel do membro, status da reserva, cronologia, formato do
SHA-256), PK/FK/unique ausentes (a confirmação depende de
`on conflict (project_id,sha256)`), grant de coluna ou para papel
fora do contrato (o `revoke` de tabela não alcança grant de coluna
nem papel nomeado), trigger/view inesperados sobre as tabelas,
overload das funções `vtx_storage_*` com outra assinatura e
`proacl` nulo (padrão do PostgreSQL: execute para public). Correção
em migração aditiva `20261218001000_vtx154_ambiente_divergente.sql`
(template api 1.11.5), sem editar as anteriores: constraints
restantes recriadas com nome e definição exata validando as linhas
existentes; coluna do contrato com tipo/nulidade divergente,
PK/FK/unique ausente ou não validada, grant de tabela/coluna/
execução fora do contrato (dono, papéis administrativos da
plataforma e `service_role` amplos; `authenticated` só select e
execute em reservar/liberar; public/anon nada), trigger/view
inesperados e overload abortam a migração. Sem sobrebloquear o
ambiente do contrato: dono e `service_role` seguem amplos e
`authenticated` mantém select/reservar/liberar. Regressões
estruturais nos mesmos testes Python/Vitest; PostgreSQL real,
pgTAP e RLS comportamental seguem não executados (pendência
nomeada abaixo), CI integral na HEAD final exata é o gate.
Produtor do follow-up não revisa nem mescla o próprio PR.

## Follow-up do produtor (dono, defaults, FK e Storage direto)

Rodada watchdog de 2026-12-18 00:20 (produtor subagente de Devi,
área disjunta VTX-154; main `6319f409` com o PR #743 já mesclado,
abertos #745/#746/#747 de outras frentes não tocados).
Reverificação pela API do helper: mestre e diário 2026-12-17 com uma
entrada `em andamento`, ROADMAP listando a VTX-154 entre 37
pendentes, template api 1.11.5. Sondagem sintética sobre as
migrações mescladas reproduziu variantes do mesmo mecanismo do
ambiente pré-criado divergente que o PR #743 não alcançava:

1. **Dono cliente isento da conferência de grants:** a conferência
   de 20261218001000 isenta `relowner`/`proowner` sem conferir quem
   ele é; tabela ou função pertencente a `authenticated`/`anon`
   podia ser alterada por esse papel (desligar RLS, trocar o corpo
   da função `SECURITY DEFINER`, conceder execute a anon) por fora
   de todas as reafirmações. Tipo/persistência divergentes
   (particionada, estrangeira, unlogged) também passavam.
2. **Coluna fora do contrato exposta:** só as colunas do contrato
   eram conferidas; coluna extra era exposta pelo grant de select
   de `authenticated`, e coluna identity/generated mudava a escrita
   das RPCs.
3. **Default divergente:** a RPC confia nos defaults de
   status/id/created_at e no `used_bytes` inicial; reserva nascendo
   `committed` (fora da soma de cota), uso pré-carregado, id
   fixo/previsível ou `created_at` plantado passavam.
4. **FK com ação/referência/deferrable divergentes:** a FK só
   precisava existir validada; `on delete set null`, referência a
   outra coluna ou FK deferrable (integridade só no fim da
   transação) passavam.
5. **Papel cliente administrativo:** `anon`/`authenticated` com
   bypassrls/superuser ou membros de
   postgres/supabase_admin/`service_role` escapavam das políticas
   sem nenhum grant novo aparecer.
6. **Política direta do Storage nunca conferida:** política
   permissiva em `storage.objects` para papel cliente (inclusive
   papel herdado) permitia upload/download/delete sem reserva,
   cota nem URL assinada, contra o contrato de acesso só pelo
   backend; update/delete em `storage.buckets` podia tornar o
   bucket público depois da migração.

Correção em migração aditiva
`20261218004000_vtx154_dono_defaults_storage.sql` (template api
1.11.6), sem editar as anteriores: dono de tabela/função só
postgres/supabase_admin e tabela ordinária persistente; nenhuma
coluna fora do contrato nem identity/generated; defaults exatos de
20261215010000 (grafias equivalentes do deparse aceitas); FK com
coluna, referência `id`, ação de delete/update e imediatez exatas;
papel cliente sem atributo administrativo nem filiação a papel
administrativo/`service_role`; política permissiva em
`storage.objects` (e update/delete/all em `storage.buckets`) para
papel cliente ou herdado só passa se cada expressão for
provadamente restrita a outro bucket (`bucket_id = '<outro>'` ou
`id = '<outro>'`, sem `or`/`not` e sem citar `vtx-project-files`).
Sem sobrebloquear o ambiente do contrato nem política de outro
bucket ou restritiva. Regressões estruturais nos mesmos testes
Python/Vitest, documento §10, changelog, inventário e INDEX
atualizados, mestre/diário uma entrada `em andamento`, frequência
do produtor. PostgreSQL real, pgTAP, RLS comportamental, suíte
completa, ruff, typecheck e Vitest completos não rodados
localmente nesta sessão (declarado; CI integral na HEAD do PR e
revisão independente são o gate). Migração não aplicada. Produtor
não revisa nem mescla o próprio PR.

## Follow-up do revisor do PR #748 (expressão invertida, filiação transitiva, RLS do Storage e collation)

Rodada watchdog de 2026-12-18 00:50 (revisor corretor independente
de Devi; PR #748 aprovado e mesclado como parcial nomeada).
Sondagem sintética sobre a HEAD mesclada reproduziu variantes do
mesmo mecanismo do ambiente pré-criado divergente que o PR #748 não
alcançava:

1. **Expressão de política invertida/concatenada:** a conferência
   aceitava qualquer expressão contendo `bucket_id = '<outro>'`
   sem `or`/`not`; `(bucket_id = 'outro') = false` vale para todo
   bucket diferente de `outro`, inclusive este, e
   `bucket_id = 'vtx-' || 'project-files'` capturava só o primeiro
   pedaço do literal. Conjunção legítima com `is not null` era
   sobrebloqueada pelo `not`.
2. **Filiação transitiva:** só a filiação direta era conferida;
   papel cliente membro de papel intermediário que é membro de
   `service_role` herdava o backend, e política direta concedida ao
   papel alcançado transitivamente escapava.
3. **RLS/dono das tabelas do Storage:** `storage.objects` e
   `storage.buckets` nunca eram conferidas; RLS desligado ou dono
   cliente nelas torna a política irrelevante.
4. **Collation divergente:** coluna de texto com collation não
   determinística muda igualdade de status/papel/SHA-256/chave sem
   mudar tipo nem nulidade.

Correção em migração aditiva
`20261218011000_vtx154_storage_expr_transitiva.sql` (template api
1.11.7), sem editar as anteriores: política direta só passa com
igualdade exata a outro bucket ou essa igualdade como primeira
conjunção do `AND` de topo na forma deparseada, com o grupo de topo
fechando no fim da expressão; filiação conferida por fecho
transitivo; tabelas do Storage exigidas com RLS ligado e dono fora
do cliente; collation padrão exigida nas colunas de texto. Sem
sobrebloquear política de outro bucket, conjunção com
`is not null`, filiação comum nem o ambiente do contrato
(espelho sintético dos padrões: 8 formas conferidas localmente,
incluindo inversão do `AND` inteiro). Regressões estruturais nos
mesmos testes Python/Vitest, documento §10, changelog, inventário
e INDEX atualizados, mestre/diário uma entrada `em andamento`,
frequência do revisor. PostgreSQL real, pgTAP, RLS comportamental,
suíte completa, ruff, typecheck e Vitest completos não rodados
localmente nesta sessão (declarado; CI integral na HEAD do PR e
revisão independente são o gate). Migração não aplicada. Produtor
do follow-up não revisa nem mescla o próprio PR.

Correção da revisão independente deste PR em 2026-12-18, só com
sintético/espelho dos padrões: expressão ausente por comando
(política UPDATE/ALL sem `qual`, que vale `true`, com `with_check`
restrito passava), collation `default` não determinística e
collation não determinística nas colunas do Storage
(`bucket_id`/`id`) mudando a igualdade do bucket, e papel
alcançável transitivamente com atributo administrativo
(superuser/bypassrls/createrole/createdb/replication) ou dono das
tabelas do Storage, das tabelas `vtx_storage` ou das funções
`SECURITY DEFINER` escapavam. Fechados na mesma migração aditiva
ainda não mesclada/aplicada, sem sobrebloquear UPDATE/ALL com
`qual` restrito e `with_check` ausente (herda o `qual`), INSERT
com `with_check` restrito, SELECT com `qual` restrito nem
filiação comum; política de escrita direta em `storage.buckets`
passa a incluir INSERT. Regressões estruturais e espelho
sintético por comando nos mesmos testes Python/Vitest.

Segunda correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho: `bucket_id`/`id` com tipo
`citext` (ignora caixa) ou `bpchar` (ignora espaços finais)
mudava a igualdade do bucket sem collation não determinística,
então literal capturado diferente de `vtx-project-files` casava
este bucket; tabela do Storage particionada ou com filha por
herança escapava da conferência de políticas/RLS da filha; e
papel alcançável dono do schema `storage`/`public` ou do banco
podia remover/substituir os objetos conferidos. Fechados na
mesma migração aditiva ainda não mesclada/aplicada
(`relkind`/`relpersistence` de tabela comum, sem filha em
`pg_inherits`, `bucket_id`/`id` exatamente `text`, dono de
schema/banco fora dos papéis alcançáveis), sem sobrebloquear o
Storage do contrato. Regressões estruturais e espelho sintético
da igualdade por tipo nos mesmos testes Python/Vitest;
sincronização em união sem reversão sobre a main dos merges
765/758/759/760/753 nesta revisão.

Terceira correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho: tabela `vtx_storage` com
filha por herança (ou ela própria filha) e `storage.objects`/
`storage.buckets` como filha escapavam da conferência de
política/RLS da tabela nomeada; rule de escrita (`DO INSTEAD`)
nas tabelas `vtx_storage`/Storage reescrevia a escrita fora da
política; view/materialized view dependente do Storage lia com o
dono da view, fora do RLS; e papel alcançável dono da função de
trigger do Storage ou de event trigger podia alterar
linha/objeto fora do contrato. Fechados na mesma migração aditiva
ainda não mesclada/aplicada (herança, rule ou view
fora do contrato aborta; dono alcançável de função de trigger/event
trigger aborta), sem sobrebloquear tabela comum sem
filha/rule/view nem trigger do Storage com dono fora do cliente.
Regressões estruturais e espelho sintético herança/rule/view nos
mesmos testes Python/Vitest; sincronização em união sem reversão
sobre a main do merge do PR #751 nesta revisão.

Quarta correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho: view/materialized view
dependente das tabelas `vtx_storage` (não só do Storage) lia com o
dono da view fora do RLS; função `SECURITY DEFINER` fora das
`vtx_storage_*` em `public`, citando `storage.objects`/`buckets`
ou `vtx_storage_*` e executável pelo cliente (inclusive `proacl`
nulo, execute para public), lia com o dono da função; tabela
estrangeira em `public`/`storage` lia fora das políticas
conferidas; `bucket_id`/`id` generated/identity derivava a
igualdade do bucket; e papel alcançável dono da função de trigger
das tabelas `vtx_storage` alterava linha fora do contrato.
Fechados na mesma migração aditiva ainda não mesclada/aplicada,
sem sobrebloquear as funções `vtx_storage_*` do contrato, função
`SECURITY DEFINER` sem citação ao Storage/`vtx_storage` ou sem
execute para o cliente, nem coluna comum. Regressões estruturais
e espelho sintético nos mesmos testes Python/Vitest; `knowledge/INDEX.md`
corrigido (três linhas repetidas da limpeza de órfãos substituíam
confirmação confiável, URL assinada e camada SQL) e sincronização
em união sem reversão sobre a main do merge do PR #764 nesta
revisão (mestre só com a linha VTX-154 sobre a main nova, diário
uma entrada `em andamento`, frequência em união). Bloqueio do
revisor dedicado do ChatGPT (comentário 7833463532, HEAD
`42ba0b46`) reconciliado nesta mesma revisão: trigger não
interno nas tabelas `vtx_storage` cuja função é
`SECURITY DEFINER`, com nome arbitrário e dono privilegiado ou
não, aborta explicitamente nesta migração (a migração
`20261218001000` já abortava qualquer trigger de usuário nessas
tabelas; trigger `SECURITY INVOKER` passa nesta conferência, sem
afrouxar aquela), com regressão sintética nos mesmos testes.

Quinta correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho, reconciliando o bloqueio
do revisor dedicado do ChatGPT (comentário 7834542578, HEAD
`d2d9710c`): função `SECURITY DEFINER` em `public` executável
pelo cliente escapava da busca textual contígua em `prosrc`
citando `"storage"."objects"` com identificador entre aspas ou
resolvendo `objects`/`buckets` sem qualificação pelo
`search_path`. Fechado na mesma migração aditiva ainda não
mesclada/aplicada: corpo normalizado (caixa e aspas de
identificador removidas), referência não qualificada a
`objects`/`buckets` aborta, `search_path` da função apontando
ao Storage com `objects`/`buckets` no corpo aborta e a
dependência catalogada em `pg_depend` (função SQL) aborta, sem
sobrebloquear função legítima sem dependência do
Storage/`vtx_storage` nem função sem execute para o cliente.
Regressões estruturais e espelho sintético nos mesmos testes
Python/Vitest.

Sexta correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho, sondando variantes do
mesmo mecanismo de inspeção textual de funções
`SECURITY DEFINER`: comentário SQL entre os tokens
(`storage/**/.objects`, `from /*x*/ objects`), tabela entre
parênteses (`from (objects)`), concatenação dinâmica
(`'storage' || '.objects'`, `'vtx_' || 'storage_objects'`) e
identificador com escape Unicode (`U&"stor\0061ge"`) escapavam
da normalização da quinta correção. Fechado na mesma migração
aditiva ainda não mesclada/aplicada: corpo também sem
comentários e com pontuação colapsada em espaço, e abortos
fail-closed para escape Unicode, comentário aninhado/não
fechado citando o Storage e SQL dinâmico opaco (`execute` com
`chr`/`encode`/`decode`/`convert_from`, string `E'...'` ou
`storage` e `objects`/`buckets` separados), sem sobrebloquear
função legítima sem dependência do Storage, comentário comum
nem `execute` comum. Regressões estruturais e espelho
sintético nos mesmos testes Python/Vitest.

Sétima correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho, reconciliando o bloqueio
do revisor dedicado do ChatGPT (comentário 7836384566, HEAD
`3bc6c2d1`): fragmentação do nome em SQL dinâmico
(`'stor' || 'age.objects'`) escapava porque nenhum fragmento
contém a palavra completa e a normalização não recompõe a
concatenação. Fechado na mesma migração aditiva ainda não
mesclada/aplicada tratando SQL dinâmico composto como opaco:
`execute` com concatenação `||` ou com
`concat`/`concat_ws`/`format`/`array_to_string`/`string_agg`/
`reverse` aborta fail-closed, sem sobrebloquear `execute` de
literal simples nem concatenação sem `execute`. Regressões
estruturais e espelho sintético (fragmentação em schema,
tabela e `vtx_storage_`, `concat`, `format` e variável montada
antes do `execute`) nos mesmos testes Python/Vitest;
sincronização em união sem reversão sobre a main pós-#761.

Oitava correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho, reconciliando o bloqueio
do revisor dedicado do ChatGPT (comentário 7837100244, HEAD
`2020d1aa`): SQL dinâmico parametrizado (`EXECUTE p_sql`) em
função `SECURITY DEFINER` executável pelo cliente escapava,
pois nenhum marcador enumerado aparece e o chamador controla o
texto executado sob o dono. Reproduzido no espelho sintético
(parâmetro, variável atribuída, `$1`, parênteses, função,
`FOR ... IN EXECUTE` e `RETURN QUERY EXECUTE`) e fechado na
mesma migração aditiva ainda não mesclada/aplicada: só
`execute` de literal estático (aspas simples ou dollar-quote,
com `into`/`using`/`loop`) passa; `execute` de variável,
parâmetro ou expressão e `dblink`/`dblink_exec` abortam
fail-closed, e função alcançável por chamada a partir de
`SECURITY DEFINER` executável pelo cliente (auxiliar
`SECURITY DEFINER` ou `INVOKER`, que roda sob o dono da
chamadora) entra na mesma conferência. Sem sobrebloquear
literal estático com `using`, citação de `execute` em literal
nem função comum sem chamada privilegiada. Regressões
estruturais e espelho sintético nos mesmos testes
Python/Vitest; sincronização em união sem reversão sobre a
main pós-#771/#770 (mestre só a linha VTX-154, nota da VTX-172 da
main restaurada, diário uma entrada, frequência em união).

Nona correção da revisão independente deste PR em
2026-12-18, só com sintético/espelho, sondagem limitada de
variantes do mesmo mecanismo sobre a HEAD `b17da940` (oitava
correção já aplicada; bloqueio 7837100244 reconciliado sem
duplicar): a remoção de literais e comentários por regex em
sequência confundia delimitador dentro de outro literal ou
comentário e escondia o `execute` parametrizado — aspas
simples dentro de dollar-quote
(`x := $$'$$; execute p_sql; y := $$'$$`), `/*`/`*/` ou
`--` dentro de literal simples na mesma linha e escape de
aspas em linguagem procedural — e executor dinâmico sem a
palavra execute (`spi_exec_query`/`spi_exec`, `eval`/`exec`,
`copy ... to program`) também escapava. Fechado na mesma
migração aditiva ainda não mesclada/aplicada com varredura
lexical de verdade (função temporária `pg_temp`, removida ao
fim da migração): comentário de linha/bloco aninhado, literal
simples/E/B/X, dollar-quote com ou sem tag e identificador
entre aspas são consumidos na ordem em que aparecem, literal
vira marcador e só `execute` de literal estático passa no
código restante; `spi_*`, `dblink*`, `eval`/`exec` e
`copy ... program` abortam fail-closed. Sem sobrebloquear
literal estático com `into`/`using`/`loop`, citação de
execute/eval em literal, comentário comum, literal contendo
delimitador sem execute parametrizado nem `copy ... to
stdout`. Regressões estruturais e espelho sintético (12
variantes recusadas, 11 legítimas aceitas) nos mesmos testes
Python/Vitest. PostgreSQL real e ruff indisponíveis local
declarados; CI integral é o gate na HEAD final exata.

Follow-up do PR #756 em 2026-12-18 (produtor Devi, rodada
watchdog das 08:05, parcial nomeada), só com sintético/espelho,
sondando variantes restantes do mesmo mecanismo sobre a main
do merge do PR #756: função `SECURITY DEFINER` executável pelo
cliente com nome forjado `vtx_storage_*` fora das cinco do
contrato ou em schema fora de `public` nem entrava nas
candidatas, auxiliar chamado a partir de função do contrato ou
de trigger também não; executor dinâmico restante
(`plpy.execute_plan`/`prepare`/`cursor`, `pg.spi.*`,
`execute_plan`) e executor citado como identificador entre
aspas escapavam; barra antes da aspa em literal SQL comum e
tag de dollar-quote com letra não ASCII escondiam o `execute`
parametrizado da varredura, assim como comentário `#`, aspas
triplas procedurais e f-string com expressão dinâmica;
filiação concedida a `PUBLIC` alcançava todo papel; e trigger
`SECURITY DEFINER` em `storage.objects`/`buckets` com função
fora do schema `storage` disparava sob o dono. Fechado em
migração aditiva nova
`20261218084000_vtx154_secdef_restante.sql` (template api
1.11.8), sem editar as anteriores: candidatas em qualquer
schema não sistema com qualquer nome, só as cinco do contrato
isentas e servindo de semente de alcance junto de trigger/event
trigger, varredura lexical v2 ciente da linguagem (barra só em
literal `E`/procedural, tag dollar não ASCII sem dígito
inicial, identificador entre aspas preservado, `#`/aspas
triplas procedurais), executores restantes e f-string
dinâmica abortando fail-closed, filiação a `PUBLIC` e trigger
`SECURITY DEFINER` do Storage fora do schema `storage`
abortando. Sem sobrebloquear função limpa em outro schema,
literal comum com barra, `execute` de literal estático,
f-string sem expressão dinâmica, comentário comum nem trigger
interno/do schema `storage`. Regressões estruturais e espelho
sintético nos mesmos testes Python/Vitest. PostgreSQL real e
ruff indisponíveis local declarados; CI integral é o gate na
HEAD final exata.

Revisão do PR #782 (revisor corretor independente, sondagem
limitada de variantes do mesmo mecanismo só com sintético):
overload com nome do contrato e assinatura diversa era isento
só pelo nome nesta migração (assinatura exata via
`regprocedure` agora), trigger em tabela fora das conferidas
com EXECUTE revogado não era semente (trigger dispara sem
EXECUTE do cliente; qualquer trigger não interno agora é
semente), f-string com aspas duplas/triplas ou prefixo rf/fr,
comentário `#` do PL/R, comentário `//`, template literal e
template aninhado do PL/V8, long string/comentário longo do
Lua e executor por indireção (`getattr(plpy, ...)` com nome
partido/dinâmico, `__import__`, `loadstring`/`dofile`,
`uplevel`, crase de comando do PL/Perl) escapavam do espelho
sintético e fecham na mesma migração ainda não aplicada, sem
sobrebloquear f-string/template sem expressão dinâmica,
comentário comum, long string comum nem `getattr` de objeto
comum. A correção também anota a linguagem PL/Python do caso
`cursor.execute` do espelho, que a varredura v2 (barra só em
procedural/E) escondia ao ser chamado como plpgsql.
Follow-up nomeado fora desta HEAD: função referenciada só por
policy/view/rule/default sem trigger nem EXECUTE do cliente, e
strings/comentários das demais linguagens procedurais
(PL/Perl `q{}`, PL/Tcl chaves, PL/R raw string).

Follow-up do PR #782 em 2026-12-18 (produtor Devi, rodada
watchdog das 09:50, parcial nomeada), só com sintético/espelho,
sondando os escapes nomeados acima sobre a main do merge do
PR #782: função fora do contrato sem EXECUTE do cliente e sem
trigger, mas referenciada só pela expressão de policy,
view/rule, default de coluna, constraint ou índice, não era
semente da inspeção; e a varredura v2 não conhecia
`q{}`/`qq{}`/`qw{}`/`qx{}`/`qr{}`/`m//`/`s///`/`tr///`, POD
e heredoc do PL/Perl, chaves/comentário `#` em posição de
comando/substituição `[comando]` do PL/Tcl (aspa simples não é
string em Tcl), raw string `r"(...)"` e crase do PL/R,
`%q{}`/`%Q{}`, `=begin`/`=end` e heredoc do PL/Ruby e regex
literal do PL/V8, então aspa dentro dessas strings escondia o
executor seguinte; executor sem parênteses do
PL/Perl/PL/Ruby/PL/Tcl (`eval`/`exec`/`system`/`subst`),
`system`/`shell` do PL/R, `os.execute`/`io.popen` do Lua,
`os.system`/`subprocess` do PL/Python e `new Function`/
`require` do PL/V8 também escapavam. Fechado em migração
aditiva nova `20261218103000_vtx154_referencia_restante.sql`
(template api 1.11.9), sem editar as anteriores: referência
catalogada em `pg_depend` (policy, rewrite/view/rule, attrdef/
default, constraint, classe/índice, cast e operador) vira
semente da mesma inspeção fail-closed e a varredura lexical v3
consome as strings/comentários acima na ordem (heredoc consome
o corpo após a quebra de linha e o código da mesma linha
continua visível; `qx{}` e heredoc de crase contam como
execução), com os executores restantes abortando. Sem
sobrebloquear função limpa referenciada por
policy/view/rule/default, `q{}`/`%q{}`/raw string/heredoc/POD/
comentário comuns, chave do PL/Tcl com texto comum, regex
literal comum, divisão do PL/V8, deslocamento `<<` de variável
nem `execute` de literal estático. Regressões estruturais e
espelho sintético (24 variantes recusadas, 13 legítimas
aceitas) nos mesmos testes Python/Vitest. PostgreSQL real e
ruff indisponíveis local declarados; CI integral é o gate na
HEAD final exata.

Declaração de reuso deste follow-up: reaproveitados a migração e o
contrato textual dos PRs #748/#782, os mesmos testes
Python/Vitest, a disciplina de migração aditiva e a evidência
acima; nenhuma conta, bucket, chave ou agendamento novo.
Lacuna: o deparse real do `pg_get_expr`, a dependência
catalogada real em `pg_depend` e o comportamento RLS só se
provam no projeto Supabase de desenvolvimento (pendência
abaixo).

Revisão do PR #794 (revisor corretor independente, sondagem
limitada de variantes do mesmo mecanismo só com sintético):
referência catalogada restante também escapava das sementes —
tipo/domínio (`pg_type`), estatística estendida, filtro de
publicação, suporte de índice/opfamily (`pg_amproc`/`pg_opclass`),
transform, conversão, dicionário/parser de busca textual,
aggregate/corpo SQL (`pg_proc`) e validador de FDW chamam a
função sem EXECUTE do cliente nem trigger; e a varredura v3
ainda escondia executor atrás de `q {}`/`qx {}` com espaço
antes do delimitador e heredoc após `puts`/`.=`/append
(PL/Perl e PL/Ruby), `%x{}` e crase de comando e interpolação
`#{...}` (PL/Ruby), interpolação `${\...}` (PL/Perl),
comando qualificado `::eval`/`::spi_*` e aspa dupla dentro de
chaves (PL/Tcl — aspa dupla é citação com substituição, não
identificador), `Function(...)` sem `new` e `require` em
template literal (PL/V8), `load(...)` (Lua) e
`os.exec*`/`os.spawn*` (PL/Python). Fechados na mesma migração
aditiva ainda não aplicada, sem sobrebloquear função anônima
`function(){}`, interpolação comum, `%q{}` com crase literal,
aspa dupla comum do PL/Tcl, `load` em literal, `os.path` comum
nem função limpa referenciada pelas novas classes. Regressões
estruturais e espelho sintético (18 variantes recusadas, 10
legítimas aceitas, 11 classes de referência) nos mesmos testes
Python/Vitest; suíte `test_vtx154_endurecimento_sql` 8/8 local
em árvore simulada, `py_compile` ok, ruff e PostgreSQL real
indisponíveis local declarados, CI integral na HEAD final
exata. Sincronização em união sem reversão sobre a main dos
merges dos PRs #792/#784/#786/#772/#785/#790 (frequência em união com 418
registros, ids únicos, mestre só a nota da
VTX-154, diário uma entrada `em andamento`, ROADMAP fora do
diff/paridade no gate qualidade). Declaração de reuso da
revisão: reaproveitados migração, espelho e contrato textual
deste follow-up e dos PRs #748/#782; nenhuma conta, bucket,
chave ou agendamento novo.

Follow-up do PR #794 (produtor Devi, rodada watchdog das
11:35 de 2026-12-18, sobre a main do merge do PR #794):
sondagem só com sintético reproduziu escapes restantes do
mesmo mecanismo — função fora do contrato referenciada só
por aggregate, método de acesso, collation, event trigger,
servidor estrangeiro, linguagem, opfamily, tipo range,
estatística comum, trigger ou configuração/mapa de busca
textual não era semente da inspeção; e executor por
indireção escapava da varredura v3 (`instance_eval`/
`class_eval`/`module_eval`, `spawn`, `IO.popen` e
`load`/`require` sem parênteses do PL/Ruby, `open` com
pipe, `do` e `require` de arquivo do PL/Perl,
`getattr(os/subprocess/pty, ...)` do PL/Python,
`import(...)` dinâmico e `apply(eval, ...)` do PL/V8,
`interp`/`namespace eval` e `apply` em posição de comando
do PL/Tcl, `source`, `pipe` e `.Call`/`.External` do PL/R,
`require`/`loadlib` do Lua). Fechados em migração aditiva
nova `20261218120000_vtx154_indirecao_restante.sql`
(template api 1.11.10), sem editar as anteriores e sem
sobrebloquear função limpa referenciada pelas novas
classes, bloco `do { }` e `open` de leitura do PL/Perl,
`getattr` de objeto comum, import estático e
`Reflect.apply` de função comum do PL/V8, `namespace
current` do PL/Tcl nem literal comum com o nome do
executor. Regressões estruturais e espelho sintético (21
variantes recusadas, 10 legítimas aceitas, 12 classes de
referência) nos mesmos testes Python/Vitest; evidência com
declaração de reuso: reaproveitados migração, espelho e
contrato textual do PR #794 e dos anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket,
chave ou agendamento novo. Lacuna: dependência catalogada
real em `pg_depend` e comportamento RLS só se provam no
projeto Supabase de desenvolvimento (pendência abaixo).

Revisão corretora independente do PR #800 (rodada watchdog
das 12:05 de 2026-12-18, sincronizada em união sem reversão
sobre a main pós-#795): o CI vermelho era real —
`unittest`/`ci-required` falhavam porque a migração nova não
estava inventariada em `templates/INVENTARIO.json`
(classificação de versionamento individual divergente);
corrigido no mesmo PR sem afrouxar regra. Sondagem limitada
de variantes do mesmo mecanismo, só com sintético, reproduziu
escapes restantes e fechou na mesma migração fail-closed:
template de busca textual (`pg_ts_template`) como semente;
`instance_eval { }`, `load(...)` sem espaço,
`send(:system, ...)`, `Open3.capture3` e `fork { }` do
PL/Ruby; `do 'arquivo'` e `require Modulo::Exemplo` do
PL/Perl; `getattr(__builtins__, ...)`, `vars(os)` e
`globals()[...]` do PL/Python; `plv8.execute`/
`plv8.find_function` do PL/V8; `$interp eval`, `load`,
`source` e `open |cmd` do PL/Tcl; `dyn.load`, `sys.source`
e `library(...)` do PL/R; `require 'modulo'` e
`dofile 'arquivo'` sem parênteses do Lua — sem sobrebloquear
`send(:upcase, ...)`, literal com o nome do executor,
`vars(obj)`, `re.compile`, `plv8.elog`, `open` de leitura
do PL/Tcl nem literal comum (21 variantes novas recusadas,
7 legítimas novas aceitas, 1 classe nova). Declaração de
reuso da revisão: reaproveitados migração, espelho sintético
e contrato textual do produtor e dos PRs anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket, chave
ou agendamento novo. Parcial nomeada preservada, pendência
dono Samuel inalterada.

Segunda revisão corretora independente do PR #800 (rodada
watchdog das 12:35 de 2026-12-18, sincronizada em união sem
reversão sobre a main pós-#799/#802; HEAD despachada com CI
integral verde mas `dirty` pelo avanço da main, 0
comentários/reviews — nenhum veredito a reconciliar ou
duplicar): sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes restantes e
fechou na mesma migração fail-closed:
`send("system", ...)`/`method(:system)`/
`send(:instance_eval, ...)`/`open("|cmd")` do PL/Ruby;
`use Modulo` e `open` com modo opaco em variável do
PL/Perl; `compile(...)` solto, `__builtins__[...]`,
`locals()[...]`, `vars(__builtins__)` e `ctypes` do
PL/Python; `constructor.constructor`, `eval.call(...)` e
`Reflect.construct(Function, ...)` do PL/V8; interpretador
escravo sem `$` (`slave eval`), `namespace inscope` e
`package require` do PL/Tcl; `match.fun(...)`,
`loadNamespace` e `.Internal` do PL/R; `require[[...]]`
sem espaço e `load` como valor (`xpcall(load, ...)`) do
Lua — sem sobrebloquear `method(:upcase)`,
`send("upcase", ...)`, `open('arquivo')`, `use strict`/
`use warnings`, `obj.compile`, `locals()` comum,
`obj.constructor.name`, `Reflect.construct(Date, ...)`,
`fn.call` comum, `package present`, `rbind` comum
nem literal comum (23 variantes novas recusadas, 13
legítimas novas aceitas). Declaração de reuso da revisão:
reaproveitados migração, espelho sintético e contrato
textual do produtor e das revisões anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket,
chave ou agendamento novo. Parcial nomeada preservada,
pendência dono Samuel inalterada.

Terceira revisão corretora do PR #800 (rodada watchdog das
14:20 de 2026-12-18, drenagem pós-gitleaks do PR #805,
sincronizada em união sem reversão sobre a main atual com
os 2 fingerprints da main mantidos e nenhum fingerprint
obsoleto da branch): sondagem limitada de variantes do
mesmo mecanismo só com sintético reproduziu escapes da
HEAD despachada e fechou na mesma migração fail-closed —
`instance_exec`/`class_exec`/`module_exec`,
`load`/`require` com literal, `require_relative` e
`autoload` do PL/Ruby; `use` de módulo minúsculo fora dos
pragmas do PL/Perl; `os.fork` e
`__dict__`/`__getattribute__` de módulo executor do
PL/Python; `WebAssembly.compile`/`instantiate` do PL/V8;
`getFunction`/`library.dynam` do PL/R;
`getfenv`/`setfenv` e `debug.getregistry` e afins do Lua
— sem sobrebloquear `instance_variable_get`,
`attr_accessor`, `use strict`/`warnings`/`feature`,
`__dict__`/`__getattribute__` de objeto comum,
`WebAssembly.validate`, `get` comum do PL/R nem
`debug.traceback` (16 variantes novas recusadas, 9
legítimas novas aceitas). Declaração de reuso da revisão:
reaproveitados migração, espelho sintético e contrato
textual do produtor e das revisões anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket,
chave ou agendamento novo. Parcial nomeada preservada,
pendência dono Samuel inalterada.

Quarta revisão corretora do PR #800 (rodada watchdog das
16:05 de 2026-12-18, drenagem sob teto WIP de Samuel,
sincronizada em união sem reversão sobre a main atual
pós-#805/#793/#787/#801, com o `.gitleaksignore` da main como
está e frequência em união de ids únicos; HEAD despachada
0 comentários/reviews, CI vermelho só em
`unittest`/`ci-required` pelas suítes de
sandbox/mountinfo do runner, fora do escopo VTX-154, 20
verdes): sondagem limitada de variantes do mesmo
mecanismo só com sintético reproduziu escapes da HEAD
despachada e fechou na mesma migração fail-closed —
`IO.read`/`File.read` com pipe do PL/Ruby;
`pty.fork`, `runpy` e `code.interact`/`compile_command`
do PL/Python; `(eval)(...)` e `(0, eval)(...)` do PL/V8;
`after ... eval` e `coroutine ... eval` do PL/Tcl;
`.External2` e `.Call.graphics` do PL/R; `require` como
valor (`pcall(require, ...)`) do Lua — sem sobrebloquear
`Kernel.puts`, `Process.pid`, `IO.read` de arquivo comum,
`obj.run_path`, chamada comum entre parênteses,
`after 0 puts`, lista comum do PL/R, `pcall` comum nem
literal comum (12 variantes novas recusadas, 9 legítimas
novas aceitas). Declaração de reuso da revisão:
reaproveitados migração, espelho sintético e contrato
textual do produtor e das revisões anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket,
chave ou agendamento novo. Parcial nomeada preservada,
pendência dono Samuel inalterada.

Quinta revisão corretora do PR #800 (rodada watchdog das
16:35 de 2026-12-18, drenagem sob teto WIP de Samuel,
HEAD despachada atrás 0 sobre a main atual, CI integral
verde, 0 comentários/reviews, etiqueta `precisa do
Samuel` mantida): sondagem limitada de variantes do
mesmo mecanismo só com sintético reproduziu escapes da
HEAD despachada e fechou na mesma migração fail-closed
— `RubyVM`/`ERB.new`/`Fiddle` do PL/Ruby; coderef opaco
`&$p`/`$p->()` do PL/Perl; `vars()[...]`, `sys.modules`,
`operator.attrgetter`/`methodcaller` e
`pickle`/`marshal.loads` do PL/Python;
`globalThis[...]`/`Reflect.get(globalThis, ...)`,
`__proto__.constructor` e `.constructor(...)` do PL/V8;
`time`/`catch`/`try`/`if` com script em variável e
`{*}$p` em posição de comando do PL/Tcl;
`requireNamespace`/`attachNamespace`/
`getExportedValue`/`.Primitive` do PL/R;
`rawget(_G/_ENV, ...)` e `_G[...]`/`_ENV[...]` do Lua
— sem sobrebloquear sub nomeada/método comum, `vars(obj)`,
`sys.version`, `itemgetter`, `json.loads`,
`globalThis.nome`, `Reflect.get` de objeto comum,
`constructor.name`, script entre chaves, expansão de
lista fora de posição de comando, `get` comum, `rawget`
de objeto comum nem literal comum (28 variantes novas
recusadas, 21 legítimas novas aceitas; suíte
`test_vtx154_endurecimento_sql` 8/8 local em árvore
simulada, `py_compile`/YAML/JSONL ok, ruff e PostgreSQL
real indisponíveis local declarados, lint/suíte no CI).
Declaração de reuso da revisão: reaproveitados migração,
espelho sintético e contrato textual do produtor e das
revisões anteriores, mesma disciplina de migração
aditiva; nenhuma conta, bucket, chave ou agendamento
novo. Parcial nomeada preservada, pendência dono Samuel
inalterada.

Sexta revisão corretora do PR #800 (rodada watchdog das
17:05 de 2026-12-18, drenagem sob teto WIP de Samuel,
HEAD despachada atrás 0 sobre a main atual, CI 19/22
verdes com vermelhos só em `api`, `npm audit
(templates/web-next)` e `ci-required` — logs mostram
falha de rede no checkout do runner, git 128 ao
conectar em github.com, sem vulnerabilidade nem erro
de código; 0 comentários/reviews, etiqueta `precisa
do Samuel` mantida): sondagem limitada de variantes
do mesmo mecanismo só com sintético reproduziu
escapes da HEAD despachada e fechou na mesma
migração fail-closed — `Kernel`/`Object.const_get` e
`send`/`method` com nome opaco do PL/Ruby; `&{$p}`,
`$$p()` (com dollar-quote restrito a SQL/plpgsql no
scanner) e `fork` do PL/Perl;
`__subclasses__`/`__globals__`, `FunctionType`,
`multiprocessing` e `create_subprocess` do
PL/Python; `this[...]`,
`getOwnPropertyDescriptor(globalThis/this)` e
`Reflect.get(this, ...)` do PL/V8;
`after`/`foreach`/`while`/`for`/`proc`/`tailcall`/
`dict for` com corpo em variável do PL/Tcl;
`get`/`get0` com literal executor do PL/R;
`getmetatable(_G/_ENV)`, `package.loaded`/`preload`
`[...]` e `debug.getmetatable`/`setmetatable` do
Lua — sem sobrebloquear `const_get` de objeto comum,
`send(:upcase)`, variável `$fork`,
`__class__.__name__`, `asyncio.sleep`, `this.nome`,
descritor de objeto comum, corpo entre chaves do
PL/Tcl, `get(nome)`/`get0('nome')`, `getmetatable`
de objeto comum nem literal comum (29 variantes
novas recusadas, 21 legítimas novas aceitas).
Declaração de reuso da revisão: reaproveitados
migração, espelho sintético e contrato textual do
produtor e das revisões anteriores, mesma disciplina
de migração aditiva; nenhuma conta, bucket, chave ou
agendamento novo. Parcial nomeada preservada,
pendência dono Samuel inalterada.

Sétima revisão corretora do PR #800 (rodada watchdog das
18:20 de 2026-12-18, drenagem sob teto WIP de Samuel,
sincronizada em união sem reversão sobre a main atual
pós-#796, com o `.gitleaksignore` da main como está —
os 10 fingerprints exatos dos falsos positivos
cross-branch agora na main — e frequência em união de
ids únicos; HEAD despachada CI 20/22 verdes, só
`qualidade`/`ci-required` vermelhos pelo gitleaks
cross-branch `leaks found: 10`, 0 comentários/reviews,
etiqueta `precisa do Samuel` mantida): sondagem
limitada de variantes do mesmo mecanismo só com
sintético reproduziu escapes da HEAD despachada e
fechou na mesma migração fail-closed —
`instance_eval`/`class_eval`/`spawn` com literal e
`Module`/`Class.const_get` do PL/Ruby; `fork` após
atribuição/`return` do PL/Perl;
`os.posix_spawn`, `globals()`/`locals().get`,
`vars(sys)`/`getattr(sys, ...)`/`sys.__dict__`,
`exec_module` e `operator.call` do PL/Python;
`[eval]`/`[Function]`/`{f: eval}` como valor,
`fn['constructor'] (...)`, `Object.values(globalThis)`/
`Reflect.ownKeys(globalThis)` e
`WebAssembly.Module` do PL/V8; corpo em variável em
`coroutine`/`try ... finally`/`fileevent`/
`trace add`/`dict map`/`lmap` e
`interp invokehidden` do PL/Tcl; `.C`/`.Fortran`,
`eval.parent`, `unserialize`/`readRDS`/
`getAnywhere` do PL/R; `package.searchers`/`loaders`,
`rawget(package.loaded, ...)` e
`debug.getlocal`/`setlocal` do Lua — sem
sobre-bloquear literal comum, `obj.const_get`,
variável `$fork`, chave `fork =>`, `sys.version`,
`globals().keys()`, função comum em array/objeto,
`constructor.name` por colchetes sem chamada,
`Object.values(obj)`, `WebAssembly.validate`, corpo
entre chaves do PL/Tcl, `interp exists`, `c(...)`,
`serialize`/`saveRDS` nem `package.path` (41
variantes novas recusadas, 24 legítimas novas
aceitas). Declaração de reuso da revisão:
reaproveitados migração, espelho sintético e contrato
textual do produtor e das revisões anteriores, mesma
disciplina de migração aditiva; nenhuma conta, bucket,
chave ou agendamento novo. Parcial nomeada preservada,
pendência dono Samuel inalterada.

Oitava revisão corretora do PR #800 (rodada watchdog das
18:50 de 2026-12-18, drenagem sob teto WIP de Samuel,
ressincronizada em união sem reversão sobre a main atual
pós-#806/#788, com o `.gitleaksignore` da main como está —
idêntico ao da branch, fingerprints cross-branch já na
main via #796/#806 —, evidência/INDEX do #806 preservados
em união e frequência em união de 503 registros de ids
únicos; HEAD despachada dirty atrás 5 da main, 0 checks,
0 comentários/reviews reconciliados sem duplicar,
etiqueta `precisa do Samuel` mantida): sondagem limitada
de variantes do mesmo mecanismo só com sintético
reproduziu escapes da HEAD despachada e fechou na mesma
migração fail-closed — `ObjectSpace.each_object`,
`TracePoint.new` e `define_method` com nome opaco do
PL/Ruby; `tie` com classe opaca do PL/Perl;
`breakpoint`, `code.InteractiveInterpreter`/
`InteractiveConsole`, `CodeType`, `ProcessPoolExecutor`
e `subprocess_exec` do PL/Python;
`setTimeout`/`setInterval` com string do PL/V8; `bind`
com script em variável do PL/Tcl; `mget` com executor
literal ou nome opaco e `getS3method` opaco do PL/R;
`string.dump` do Lua — sem sobre-bloquear
`define_method(:nome)`, contagem do `ObjectSpace`,
referência a `TracePoint`, `tie` com classe literal,
`breakpoint` de objeto sem chamada, referência ao
`InteractiveInterpreter`, `SimpleNamespace`,
`ThreadPoolExecutor`, `create_task`, `setTimeout` com
função, `bind` com corpo entre chaves, `mget('nome')`,
`getS3method` literal nem `string.format` (18 variantes
novas recusadas, 15 legítimas novas aceitas; suíte do
arquivo 8/8 local em árvore simulada, corrigido também
trecho estrutural obsoleto `(attrgetter|methodcaller)`
da HEAD despachada, que quebraria o `unittest`, já
coberto por `(attrgetter|methodcaller|call)`).
Declaração
de reuso da revisão: reaproveitados migração, espelho
sintético e contrato textual do produtor e das revisões
anteriores, mesma disciplina de migração aditiva;
nenhuma conta, bucket, chave ou agendamento novo.
Parcial nomeada preservada, pendência dono Samuel
inalterada.

## Pendências nomeadas (VTX-154 segue parcial nomeada, não concluída)

1. **Persistência real (dono Samuel):** nome/`project_ref` do projeto
   Supabase Free de desenvolvimento, que Samuel passará depois. Sem
   eles não há migração aplicada, pgTAP, RLS comportamental,
   concorrência real nem upload/download sintéticos. Nenhuma chave
   deve ser enviada no chat.
2. **Execução real da limpeza de órfãos:** depende do item 1 — listar
   o bucket, cruzar com metadados/reservas reais, revisar o plano
   (dry-run) e só então confirmar a remoção, com evidência sanitizada.
3. **Cloudflare Pages:** só para validação hospedada posterior; não é
   necessário para provar persistência no Supabase.

Sem A2 executada, custo novo, publicação, segredo, dado real ou
pessoal nem mudança administrativa; só sintético. Produtor não revisa
nem mescla o próprio PR.
