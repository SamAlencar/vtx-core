# VTX-154 — endurecimento fail-closed da URL assinada e do adaptador Supabase (parcial nomeada)

Data: 17/12/2026
Base: `main` em `7dce8b7a960871195304a5fc05cd584a23063144` (merges
PRs #712/VTX-058 e #715/VTX-061 durante a produção, sincronização em união
sem reversão de mestre/diário/frequência; despachada sobre
`80b55f31dde0a1995771866877d091aa9b0835f9`,
ROADMAP com 37 pendentes e VTX-154 listada).
Produtor subagente de Devi, área disjunta armazenamento; sem tocar os
PRs #712/#713/#715, os produtores VTX-250/VTX-172 nem as frentes do
ChatGPT VTX-251/261/285/300/081/097/162/091. Reverificação pela API do
helper (sem cartão): mestre `em andamento`, entregável
`docs/operacao/armazenamento-arquivos-grandes.md`, diário 2026-12-17 com
uma entrada `em andamento`, decisão A2-2026-002 liberando a base técnica
F13 (VTX-143–154) e nenhuma decisão nova sobre a tarefa. Samuel já
autorizou a base gratuita e o teto de upload de 2h e passará as contas
Supabase/Cloudflare depois; nada foi cobrado nem pedido nesta rodada, e
nenhuma chave foi pedida ou usada.

## Restante executável encontrado (reproduzido só com sintético)

A parcial já estava entregue e endurecida na limpeza de órfãos e na
confirmação confiável (PRs #625/#700 mesclados). Sondagem adversarial
sintética em Node 24 sobre os módulos da `main` ainda não endurecidos
(`url-assinada.ts` e `supabase-adapter.ts`, com dependências falsas e só
dado sintético) reproduziu fail-open do mesmo mecanismo:

1. **Getter trocando valor entre validação e uso:** no upload, getter de
   `projectId` autorizava o projeto A e reservava/cunhava a chave no
   projeto B; no download, getter de `objectKey` validava a chave do
   projeto autorizado e cunhava URL para outro projeto; no adaptador,
   getter de `role` devolvia `viewer` na conferência e `owner` no uso
   (upload autorizado), getter de `object_key` devolvia chave de outro
   projeto no retorno e getter de `sizeBytes` reservava 999.999.999
   bytes após conferir 10.
2. **URL assinada só por prefixo:** `https://` sem host,
   `https://usuario:senha@host/...`, espaço e controle (CR/LF) eram
   aceitos como URL assinada entregue ao cliente, na orquestração e no
   adaptador (credencial embutida).
3. **Relógio malformado desligando a validade:** `agora()` devolvendo
   `NaN` fazia qualquer `expiresAt` passar (comparações com `NaN` são
   falsas), inclusive validade absurda acima do teto de 2h.
4. **Content-type frouxo e bucket livre:** `contentType` com CR/LF
   chegava ao provedor; nome de bucket como `../x` era passado ao
   cliente privilegiado sem conferência; reserva acima do teto de
   50.000.000 bytes do bucket não era recusada no adaptador.

## Correção entregue neste pacote

- `templates/api/src/armazenamento/url-assinada.ts` e
  `templates/api/src/armazenamento/supabase-adapter.ts` (template api
  1.11.3): cada campo da entrada, das opções, das dependências e das
  respostas é lido uma única vez e copiado antes do uso; URL assinada só
  é aceita como URL HTTPS completa (host presente, sem credencial
  embutida, fragmento, espaço ou controle, com teto de tamanho);
  relógio injetado malformado falha fechado antes de reservar ou cunhar;
  content-type MIME tipo/subtipo com parâmetros simples até 160
  caracteres (espelha a confirmação confiável); nome de bucket em padrão
  fechado; reserva recusada acima do teto do bucket; envelope do
  provedor lido uma única vez. Semântica anterior preservada: autorizar
  antes de reservar/consultar, reserva de 2h15, URL de upload de 2h sem
  upsert pelo cliente privilegiado, download de até 5 minutos, liberação
  da reserva em falha de emissão e erros do provedor normalizados.
- Regressões sintéticas em
  `templates/api/tests/url-assinada-vtx154.test.ts` e
  `templates/api/tests/supabase-adapter-vtx154.test.ts` (getter que
  troca valor, URL fora do formato HTTPS completo, relógio malformado,
  content-type com CR/LF, papel/chave/tamanho por getter, bucket fora
  do padrão) e contrato `tests/test_vtx154_url_assinada.py`.
- `docs/operacao/armazenamento-arquivos-grandes.md` (§10), changelog do
  template api, `templates/INVENTARIO.json` (api 1.11.3) e INDEX
  espelhando a regra; mestre e diário 2026-12-17 com uma entrada
  `em andamento` estendida; registro de frequência do produtor. ROADMAP
  sem mudança de status ou contagem por esta tarefa; regeneração só
  pelo gerador oficial, paridade conferida no gate de qualidade do CI.

## Verificação local do produtor

- Sonda sintética em Node 24 sobre os módulos da `main` reproduziu as
  quatro lacunas; sobre os módulos corrigidos, o getter não muda
  projeto/papel/chave/tamanho usados, URL fora do formato é recusada
  com liberação da reserva, relógio `NaN` falha antes de reservar,
  content-type com CR/LF e bucket `../x` são recusados e o fluxo
  legítimo continua autorizando, reservando 2h15 e emitindo URL de 2h.
- Testes sintéticos dos dois arquivos executados localmente em Node 24
  com stub de Vitest: 46/46 verdes. Suíte completa do repositório, ruff
  (indisponível local), typecheck e Vitest completos **não** foram
  executados localmente nesta sessão; o CI integral na HEAD do PR e a
  revisão independente são o gate.

## Declaração de reuso

Reaproveitados: os próprios módulos e testes da URL assinada e do
adaptador Supabase, a disciplina de leitura única e o content-type MIME
da confirmação confiável endurecida em 2026-12-17, o teto de
50.000.000 bytes do bucket da migração `20261215010000_vtx154_storage.sql`
e da limpeza de órfãos, e o UUID estrito já usado nos módulos. Nada foi
duplicado: nenhum cliente, bucket, conta ou agendamento novo.

## Pendências nomeadas (VTX-154 segue parcial nomeada, não concluída)

1. **Persistência real (dono Samuel):** nome/`project_ref` do projeto
   Supabase Free de desenvolvimento, que Samuel passará depois. Sem
   eles não há migração aplicada, pgTAP, RLS comportamental,
   concorrência real nem upload/download sintéticos. Nenhuma chave deve
   ser enviada no chat.
2. **Execução real da limpeza de órfãos:** depende do item 1 — listar o
   bucket, cruzar com metadados/reservas reais, revisar o plano
   (dry-run) e só então confirmar a remoção, com evidência sanitizada.
3. **Cloudflare Pages:** só para validação hospedada posterior; não é
   necessário para provar persistência no Supabase.

Sem A2 executada, custo novo, publicação, segredo, dado real ou pessoal
nem mudança administrativa; só sintético. Produtor não revisa nem
mescla o próprio PR.
