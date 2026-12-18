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
