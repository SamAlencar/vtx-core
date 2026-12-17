# VTX-154 — endurecimento fail-closed da limpeza de órfãos (parcial nomeada)

Data: 17/12/2026
Base: `main` em `9446168042692706a3dba18b8369f768df4b861e`.
Produtor subagente de Devi, área disjunta VTX-154; sem duplicar os PRs
abertos #679 (VTX-252), #680 (VTX-187), #681 (VTX-158) e #682 (VTX-227),
as frentes do ChatGPT VTX-172/250/091 nem os produtores VTX-147/302
desta rodada. Reverificação pela API: mestre `em andamento`, entregável
`docs/operacao/armazenamento-arquivos-grandes.md`, depende de VTX-100,
diário 2026-12-17 uma entrada `em andamento`, ROADMAP lista a tarefa e a
decisão A2-2026-002 liberou a base técnica F13 (VTX-143–154). Samuel já
autorizou a base gratuita e o teto de upload de 2h e passará as contas
Supabase/Cloudflare depois; nada foi cobrado nem pedido nesta rodada.

## Restante executável encontrado (reproduzido só com sintético)

A limpeza de órfãos mesclada em 2026-12-17 (`limpeza-orfaos.ts`, template
api 1.11.0) tinha lacunas fail-open reproduzidas localmente em Node 24
sobre o módulo da `main`, sem conta, custo ou dado real:

1. **Getter trocando a chave do plano:** candidato cuja propriedade
   `chave` devolve a chave validada nas leituras da validação e outra
   chave na leitura da remoção fazia `executarLimpezaOrfaos` remover
   chave fora do plano revisado.
2. **Mutação do array de chaves:** dependência que acrescenta uma chave
   ao array recebido e a declara removida na resposta era aceita,
   porque o conjunto solicitado era montado depois da chamada, a partir
   do array já mutado (solicitados inflado, removida nunca solicitada).
3. **Caixa divergente:** objeto físico com chave em maiúsculas e
   metadado lógico (ou reserva `committed`) em minúsculas — a forma
   canônica do UUID no banco — era candidatado a remoção apesar do
   metadado/reserva presentes; duplicidade só por caixa no snapshot
   também passava como dois objetos.
4. **Tamanho absurdo:** objeto com `tamanhoBytes` no limite do inteiro
   seguro passava no snapshot e no plano, e a soma de bytes candidatos
   saía do inteiro seguro, embora o bucket da migração limite cada
   arquivo a 50.000.000 bytes.

## Correção entregue neste pacote

- `templates/api/src/armazenamento/limpeza-orfaos.ts` (template api
  1.11.1): leitura única e cópia de cada propriedade de snapshot, plano
  e opções para objetos simples (getter/proxy que troca valor ou lança
  vira snapshot/plano/opções inválidos, sem vazar detalhe); comparação
  de chaves sem caixa entre físico, metadado e reservas, com duplicidade
  só por caixa abortando snapshot/plano; teto
  `TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000` (limite do bucket
  `vtx-project-files` na migração) no snapshot e no plano; conjunto
  solicitado fixado antes da chamada e cópia do array entregue à
  dependência, de modo que mutação não amplia a resposta aceita.
  Semântica anterior preservada: retenção mínima de 2h15 (URL de 2h +
  margem de 15 min), padrão de 24h, lote até 1.000, dry-run por padrão,
  confirmação explícita, idempotência de já ausente e erro normalizado.
- Regressões sintéticas em
  `templates/api/tests/limpeza-orfaos-vtx154.test.ts` (5 casos novos:
  metadado/reserva em outra caixa, duplicidade por caixa e teto do
  bucket, getter trocando idade/chave, mutação do array pela
  dependência, plano acima do teto ou duplicado por caixa) e contrato
  `tests/test_vtx154_limpeza_orfaos.py` estendido.
- `docs/operacao/armazenamento-arquivos-grandes.md` (§11), runbook e
  changelog do template api espelhando a regra; INDEX com esta
  evidência; mestre e diário 2026-12-17 com uma entrada `em andamento`
  estendida; registro de frequência do produtor. ROADMAP sem mudança de
  status ou contagem por esta tarefa; regeneração só pelo gerador
  oficial, paridade conferida no gate de qualidade do CI.

## Verificação local do produtor

- Sonda sintética em Node 24 sobre o módulo da `main` reproduziu as
  quatro lacunas; sobre o módulo corrigido, a remoção usa a chave
  validada, a resposta mutada é recusada, metadado em outra caixa retém,
  duplicidade por caixa e tamanho absurdo abortam o snapshot.
- Suíte completa do repositório, ruff, typecheck e Vitest completos
  **não** foram executados localmente nesta sessão; o CI integral na
  HEAD do PR e a revisão independente são o gate. A primeira HEAD do PR
  ficou vermelha só no lint do template api (`preserve-caught-error` e
  `no-useless-assignment`), corrigida pelo produtor antes da revisão
  sem mudar a semântica.

## Correção do revisor independente (2026-12-17)

Sondagem adversarial sintética do revisor reproduziu variante do mesmo
mecanismo ainda fail-open: array com iterador customizado divergente do
`length` escondia metadado lógico e reserva `committed` (o objeto virava
candidato à remoção) e um plano com `length` 1 cujo iterador entregava
1.001 candidatos removia lote acima do máximo de 1.000. Correção no
mesmo módulo: snapshot, plano e resposta da dependência são lidos por
índice com o `length` lido uma única vez (`lerItensArray`), nunca pelo
iterador, com teto de comprimento conferido antes da leitura dos itens
no plano (1.000) e na resposta (quantidade solicitada). Regressão
sintética nova no Vitest (iterador divergente do length); sonda do
revisor em Node 24 reproduziu as três variantes antes e a retenção/lote
declarado depois. Sem ampliar escopo: VTX-154 segue parcial nomeada.

## Declaração de reuso

Reaproveitados: o próprio módulo e testes da limpeza de órfãos de
2026-12-17, o limite de 50.000.000 bytes da migração
`20261215010000_vtx154_storage.sql`, a disciplina de leitura defensiva
de respostas injetadas de `expirar-reservas.ts`/`validar-envelope-rpc.ts`
e a comparação sem caixa de UUID já usada no `supabase-adapter.ts`.
Nada foi duplicado: nenhum cliente, bucket, conta ou agendamento novo.

## Pendências nomeadas (VTX-154 segue parcial nomeada, não concluída)

1. **Persistência real (dono Samuel):** nome/`project_ref` do projeto
   Supabase Free de desenvolvimento, que Samuel passará depois. Sem
   eles não há migração aplicada, pgTAP, RLS comportamental,
   concorrência real nem upload/download sintéticos. Nenhuma chave deve
   ser enviada no chat.
2. **Execução real da limpeza:** depende do item 1 — listar o bucket,
   cruzar com metadados/reservas reais, revisar o plano (dry-run) e só
   então confirmar a remoção, com evidência sanitizada.
3. **Cloudflare Pages (dono Samuel):** só para validação hospedada
   posterior; não comprova persistência.

Sem A2 executada, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético. Produtor não mescla nem revisa o
próprio PR.
