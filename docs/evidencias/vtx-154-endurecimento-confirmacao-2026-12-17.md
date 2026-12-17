# VTX-154 — endurecimento fail-closed da confirmação confiável (parcial nomeada)

Data: 17/12/2026
Base: `main` em `fc6625ed6daefcc5f353584796b98df6c4f5085b`, sincronizada
em união sem reversão sobre `d378cab8` (merge do #695/VTX-252) e depois
sobre `e1820d47` (merges VTX-227/VTX-094), sempre preservando mestre,
diário, INDEX e frequência das tarefas mescladas. As primeiras HEADs do
PR ficaram vermelhas só no lint do template api
(`no-control-regex`/`preserve-caught-error`) e no inventário de
templates (versão 1.11.2 sem sincronizar), corrigidas pelo produtor
antes da revisão, sem mudar a semântica.
Produtor subagente de Devi, área disjunta VTX-154; sem duplicar os PRs
abertos #695 (VTX-252), #696 (VTX-187), #697 (VTX-227) e #698 (VTX-094),
os produtores VTX-302/VTX-147 desta rodada nem as frentes do ChatGPT
VTX-051/083/161/282/094/160/162/300. Reverificação pela API: mestre
`em andamento`, entregável `docs/operacao/armazenamento-arquivos-grandes.md`,
depende de VTX-100 (concluída), diário 2026-12-17 uma entrada
`em andamento`, ROADMAP lista a tarefa e a decisão A2-2026-002 liberou a
base técnica F13 (VTX-143–154). Samuel já autorizou a base gratuita e o
teto de upload de 2h e passará as contas Supabase/Cloudflare depois; nada
foi cobrado nem pedido nesta rodada, e nenhuma chave foi pedida ou usada.

## Restante executável encontrado (reproduzido só com sintético)

A confirmação confiável mesclada (`confirmacao-confiavel.ts`, o fluxo
servidor-servidor que baixa os bytes do bucket privado com a chave
`service_role`, recalcula SHA-256/tamanho e chama a RPC de confirmação)
tinha lacunas fail-open reproduzidas localmente em Node 24 sobre o módulo
da `main`, com fetcher falso e só dado sintético:

1. **Chave privilegiada para origem livre:** `supabaseUrl` era usado como
   prefixo sem validação — `http://host-qualquer/prefixo?x=1` e
   `https://user:pass@host/prefixo` recebiam os cabeçalhos `apikey` e
   `authorization: Bearer` com a chave `service_role`, em HTTP inclusive.
2. **Getter trocando valor entre validação e uso:** `objectKey`,
   `supabaseUrl` e `reservationId` eram relidos depois da validação;
   getter que devolve o valor válido na primeira leitura e outro depois
   fazia baixar/confirmar chave de outro namespace e chamar origem HTTP.
3. **Download sem teto:** o corpo era acumulado inteiro com
   `arrayBuffer()` sem limite; objeto de 50.000.001 bytes (acima do teto
   de 50.000.000 do bucket na migração) era medido e confirmado à RPC.
4. **Identificador e content-type frouxos:** a regex `[0-9a-f-]{36}`
   aceitava identificador só de hífens, e `contentType` vazio ou com
   CR/LF era enviado à RPC sem conferência.
5. **Resposta da RPC frouxa e erro ecoado:** array com duas linhas,
   `object_id` fora de UUID, campo extra e objeto fora de array eram
   aceitos (a RPC retorna `table (object_id uuid, duplicado boolean)`);
   exceção do fetcher propagava a mensagem crua, que pode conter URL ou
   credencial.

## Correção entregue neste pacote

- `templates/api/src/armazenamento/confirmacao-confiavel.ts` (template
  api 1.11.2): cada campo da entrada é lido uma única vez e copiado antes
  de qualquer chamada; a origem é validada com `URL` — HTTPS obrigatório
  (HTTP só em loopback, para o Supabase local de desenvolvimento), sem
  credencial embutida, caminho, query ou fragmento, e o caminho das
  chamadas é fixo no módulo; chave `service_role` sem espaço/controle e
  com teto de tamanho; chamadas com `redirect: "error"` para a chave não
  seguir redirecionamento; UUID estrito (versão/variante, como em
  `url-assinada.ts`) para reserva, solicitante e chave do objeto;
  content-type MIME tipo/subtipo com parâmetros simples, até 160
  caracteres (espelha a RPC), sem controle/CR/LF; corpo medido em fluxo
  com `getReader()` e teto `TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000`
  (limite do bucket), abortando sem chamar a RPC; estado da resposta
  lido uma única vez e conferido (`ok` coerente com `status`); erros do
  fetcher/provedor normalizados sem ecoar detalhe; resposta da RPC
  precisa ser exatamente uma linha `{object_id: uuid, duplicado:
  boolean}`, sem campo extra, e o resultado devolvido é objeto novo.
  Semântica anterior preservada: 404 vira "objeto não encontrado",
  objeto vazio é recusado, SHA-256 e tamanho são calculados sobre os
  bytes baixados e só então a RPC é chamada.
- Regressões sintéticas em
  `templates/api/tests/confirmacao-confiavel-vtx154.test.ts` (6 casos
  novos: origem HTTP/credencial/caminho sem chamada e loopback aceito,
  getter trocando a chave, UUID/content-type inválidos, teto do bucket
  sem RPC, resposta da RPC fora do contrato, erro normalizado sem eco) e
  contrato `tests/test_vtx154_confirmacao_confiavel.py`. A fixture do
  caso feliz passou a usar `object_id` em UUID, como a RPC retorna.
- `docs/operacao/armazenamento-arquivos-grandes.md` (§10), runbook e
  changelog do template api espelhando a regra; INDEX com esta
  evidência; mestre e diário 2026-12-17 com uma entrada `em andamento`
  estendida; registro de frequência do produtor. ROADMAP sem mudança de
  status ou contagem por esta tarefa; regeneração só pelo gerador
  oficial, paridade conferida no gate de qualidade do CI.

## Verificação local do produtor

- Sonda sintética em Node 24 sobre o módulo da `main` reproduziu as
  cinco lacunas; sobre o módulo corrigido, origem HTTP/com credencial é
  recusada sem nenhuma chamada, o getter não muda a chave usada, objeto
  acima do teto aborta com uma chamada só, resposta da RPC fora do
  contrato é recusada, o erro do fetcher sai normalizado e o fluxo
  legítimo (inclusive loopback local) continua confirmando com o mesmo
  corpo de RPC.
- Suíte completa do repositório, ruff (indisponível local), typecheck e
  Vitest completos **não** foram executados localmente nesta sessão; o CI
  integral na HEAD do PR e a revisão independente são o gate.

## Declaração de reuso

Reaproveitados: o próprio módulo e testes da confirmação confiável, o
limite de 50.000.000 bytes da migração
`20261215010000_vtx154_storage.sql` e do endurecimento da limpeza de
órfãos de 2026-12-17, o UUID estrito de `url-assinada.ts`, a disciplina
de leitura defensiva de respostas injetadas de
`expirar-reservas.ts`/`validar-envelope-rpc.ts` e o contrato da RPC
`vtx_storage_confirmar_upload` da migração. Nada foi duplicado: nenhum
cliente, bucket, conta ou agendamento novo.

## Pendências nomeadas (VTX-154 segue parcial nomeada, não concluída)

1. **Persistência real (dono Samuel):** nome/`project_ref` do projeto
   Supabase Free de desenvolvimento, que Samuel passará depois. Sem
   eles não há migração aplicada, pgTAP, RLS comportamental,
   concorrência real nem upload/download sintéticos. Nenhuma chave deve
   ser enviada no chat.
2. **Execução real da limpeza de órfãos:** depende do item 1 — listar o
   bucket, cruzar com metadados/reservas reais, revisar o plano
   (dry-run) e só então confirmar a remoção, com evidência sanitizada.
3. **Cloudflare Pages (dono Samuel):** só para validação hospedada
   posterior; não comprova persistência.

Sem A2 executada, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético. Produtor não mescla nem revisa o
próprio PR.

## Revisão independente (correção do gate de qualidade)

O CI da HEAD do produtor ficou 20/22: `qualidade` vermelho só no
Gitleaks, que varre todas as refs (`fetch-depth: 0`), e `ci-required`
dependente — a própria `main` tinha os mesmos dois vermelhos. Os
achados são falsos positivos sintéticos externos ao diff deste PR:
valores de teste da VTX-081 readicionados pelo commit de restauração
de árvore da branch do PR #696, cabeçalhos sintéticos da VTX-302 no
commit do revisor do PR #701 e valores sintéticos da VTX-187 no
commit do revisor final do PR #696 (este terceiro conjunto só
apareceu na réplica local do job, com a mesma versão do Gitleaks do
CI e relatório redigido). Nenhum segredo real.

Correção do revisor, sem ampliar escopo e sem `gitleaks:allow`: união
dos fingerprints exatos dos três conjuntos no `.gitleaksignore`
(mesma união já registrada na branch do PR #696), fonte do teste da
VTX-081 montando os dois valores em tempo de execução (valor final
idêntico, conferido localmente), frequência do revisor registrada.
VTX-154 segue parcial nomeada; pendência do Supabase Free inalterada,
dono Samuel, sem cobrança nem pedido de chaves.

Correção adicional do revisor da continuação (2026-12-17, mesma revisão,
sem ampliar escopo): sondagem adversarial sintética sobre a HEAD com o
gate verde reproduziu variantes do mesmo mecanismo — getter de
`getReader` ou de `message` lançando ecoava detalhe do provedor,
`message` não textual derrubava a normalização, `arrayBuffer()`
injetado devolvendo string numérica fabricava bytes, `byteLength`
próprio mentiroso dessincronizava tamanho e SHA-256 enviados à RPC e
invisível na URL configurada era normalizado para outro host.
Correção no mesmo módulo: `getReader` lido uma única vez dentro da
normalização, mensagem conhecida lida com tipo conferido e relançada
como erro novo, `arrayBuffer()` só aceito como `ArrayBuffer` de
verdade, trecho copiado antes de medir/hashear e origem/chave só em
ASCII imprimível; regressão sintética nova no Vitest e sonda local em
Node 24 verde, com o fluxo legítimo (inclusive loopback) preservado.
VTX-154 segue parcial nomeada; pendência do Supabase Free inalterada,
dono Samuel, sem cobrança nem pedido de chaves.
