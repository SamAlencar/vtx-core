# VTX-154 — limpeza física de órfãos implementada (parcial nomeada)

Data: 17/12/2026
Base: `main` em `cc2e37de848a0ae0b812f9a59bf5b6f2b2dbab8c`.
Frente ChatGPT da VTX-154 respondeu citando o PR antigo #500 sem avançar;
este pacote é do produtor subagente de Devi, em área disjunta, sem duplicar os PRs abertos
#621 a #623, em áreas disjuntas.

## O que faltava executável

A evidência `vtx-154-upload-2h-2026-12-15.md` nomeava três pendências:
persistência real (nome/`project_ref` do Supabase Free de desenvolvimento,
dono Samuel), limpeza física de órfãos (reconciliação executada ainda não
implementada) e nome do Cloudflare Pages (só para validação hospedada).
Dessas, só a limpeza tinha parte executável sem conta, custo ou dado real:
o planejador somente-leitura `scripts/vtx154_reconciliacao.py` identificava
o achado, mas não existia código que decidisse com segurança o que pode ser
removido nem executasse a remoção de forma fail-closed.

## Entregue neste pacote

- `templates/api/src/armazenamento/limpeza-orfaos.ts` (template api
  1.11.0): `planejarLimpezaOrfaos` cruza snapshots injetados de objetos
  físicos, chaves com metadado lógico e reservas, e só candidata objeto
  órfão quando **todas** as condições valem: chave no padrão
  `<uuid-projeto>/<uuid-objeto>`, sem metadado lógico, sem reserva
  `pending` ainda válida (URL de upload de 2h decidida por Samuel em
  2026-12-15 + 15 min de margem de confirmação) nem `committed`, e idade
  desde a última atualização maior ou igual à retenção (mínimo forçado de
  2h15, padrão de 24h; retenção menor é recusada, nunca ajustada). Lote
  limitado a 250 por padrão e 1.000 no máximo, como a expiração de
  reservas; excedente fica retido com motivo `limite_do_lote`. Snapshot
  malformado (chave duplicada, número inválido, estado de reserva
  desconhecido) aborta o plano inteiro.
- `executarLimpezaOrfaos`: remoção somente por dependência injetada do
  backend (`service_role`), somente com `confirmar: true` explícito —
  planejar é o dry-run padrão e não chama o provedor. Plano adulterado
  (chave fora do padrão, idade abaixo da retenção mínima, duplicidade,
  lote acima do máximo) é recusado antes de qualquer chamada. Objeto já
  ausente conta como sucesso idempotente; resposta com chave fora do
  plano, duplicada ou malformada é recusada inteira; erro do provedor é
  normalizado sem vazar detalhe. Resultado só com contagens e bytes,
  sem conteúdo, URL assinada ou credencial.
- Testes sintéticos `templates/api/tests/limpeza-orfaos-vtx154.test.ts`
  (12 casos: candidatura, retenções por metadado/reserva/chave/idade,
  retenção mínima exata, lote truncado, snapshot malformado, dry-run sem
  chamada, remoção idempotente, plano vazio, plano adulterado, erro
  normalizado, resposta inválida) e contrato
  `tests/test_vtx154_limpeza_orfaos.py`.
- `docs/operacao/armazenamento-arquivos-grandes.md` (§11) e runbook do
  template api atualizados; mestre e diário de 2026-12-17 reconciliados
  com uma entrada, status `em andamento` preservado; registro de
  frequência de acesso do produtor. ROADMAP sem mudança de status ou
  contagem por esta tarefa (VTX-154 segue pendente listada); regeneração
  pelo gerador oficial fica para conferência do revisor/CI, sem edição
  manual do arquivo gerado.

## Verificação local do produtor

- Harness descartável em Node 24 executando o módulo novo (sintaxe de
  tipos removível): 6 grupos de assertivas verdes (candidatura com bytes,
  retenção por reserva pendente/confirmada, recusa de retenção abaixo de
  2h15, truncamento de lote, dry-run sem chamada, execução confirmada
  idempotente e recusa de resposta fora do plano).
- Suíte do repositório, ruff, typecheck e Vitest completos **não** foram
  executados localmente nesta sessão; o CI integral na HEAD do PR e a
  revisão independente são o gate, como nos incrementos anteriores.

## Declaração de reuso

Reaproveitados: padrão de chave `<uuid>/<uuid>` e disciplina de erro
normalizado do adaptador `supabase-adapter.ts`; limites de lote e estilo
de dependência injetada de `expirar-reservas.ts`; semântica de órfão do
planejador `scripts/vtx154_reconciliacao.py`; teto de upload de 2h e
reserva de 2h15 da decisão de Samuel de 2026-12-15. Nada foi duplicado:
o planejador Python continua somente-leitura e este módulo é a camada de
decisão/execução no template api.

## Pendências nomeadas (VTX-154 segue parcial)

1. **Persistência real (dono Samuel):** nome e `project_ref` do Supabase
   Free de desenvolvimento ainda não informados. Sem eles não há
   migração aplicada, pgTAP executado, RLS comportamental, concorrência
   real, upload/download sintéticos nem a primeira execução real desta
   limpeza contra um bucket. Nenhuma chave deve ser enviada no chat.
2. **Execução real da limpeza:** depende do item 1 — listar o bucket,
   cruzar com metadados/reservas reais, revisar o plano (dry-run) e só
   então confirmar a remoção, registrando evidência sanitizada.
3. **Cloudflare Pages (dono Samuel):** nome exato ainda não informado;
   necessário apenas para validação hospedada posterior, não para
   comprovar persistência.

Sem conta nova, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa. Produtor não mescla nem revisa o próprio PR.
