# Runbook — __NOME_DO_PROJETO__

Operação da API (DevOps/SRE).

## Rodar

- Local: `npm run dev` (porta `PORT`, padrão 3000). Produção: `npm run build && npm start`.
- Exige `SUPABASE_URL` (ver `.env.example`); sem ela o processo sai com código 1 (`src/config.ts`). `AUTH_DESATIVADA=1` só vale com `HOST` em loopback e fora de `NODE_ENV=production`. `PORT` e `LIMITE_POR_MINUTO` inválidos também impedem a subida (falha fechada).
- Falha ao baixar o JWKS do Supabase vira 500 com `traceId` (não 401); conferir rede e se o projeto usa chaves assimétricas (o JWKS vem vazio com o segredo legado).
- Saúde: `GET /v1/saude` → 200 `{"status":"ok"}` sem autenticação. Contrato: `GET /openapi.json`.

## Contrato

- Mudou rota ou schema: `npm run openapi:gerar` e commitar o `openapi.json` no mesmo PR. O CI roda `openapi:check` e o teste de contrato.
- Só mudança aditiva (campo novo opcional). Quebra → `/v2` com prazo de desativação.

## Publicar

Preview e produção são A2 (Samuel): hospedagem, custo e quem recebe dado pessoal. Nada é publicado por este template.

## Proteção

- CORS: só as origens de `CORS_ORIGENS`. Rate limit: `LIMITE_POR_MINUTO` por usuário, em memória e por instância; 429 traz `Retry-After`.
- Com mais de uma instância ou em serverless, o contador não é global: ligue a regra de rate limit gratuita do WAF da hospedagem (por IP, inclusive no login).

## Incidentes

500 traz `traceId` na resposta; toda resposta traz `x-trace-id`. Procurar o mesmo valor em `trace_id` no log (JSON do pino em stdout, uma linha por requisição). O log não leva corpo de requisição, query string nem Authorization.
- Banco: aplique `supabase/migrations/*.sql` no projeto (SQL editor ou CLI do Supabase) antes de ligar `DATABASE_URL`. Erro de conexão ou de permissão no banco vira 500 com `traceId`; confira `DATABASE_URL`, se o papel é membro de `authenticated` e se a migração foi aplicada. `permission denied for table itens` indica papel de login sem `grant authenticated`. SEV1/SEV2 geram postmortem curto em `docs/postmortems/AAAA-MM-DD-titulo.md` (criar a pasta no primeiro).

## Armazenamento de objetos — VTX-154 (preparatório)

- O adaptador `src/armazenamento/supabase-adapter.ts` recebe dois clientes Supabase já construídos: cliente do usuário com o JWT da sessão e cliente privilegiado `service_role`, exclusivamente server-side.
- O cliente do usuário consulta membership/metadados sob RLS e executa as RPCs de reserva/liberação. O cliente privilegiado emite as URLs assinadas de upload e de download após autorização. Nunca o exponha ao navegador. Não conceder INSERT em `storage.objects` a `authenticated`: upload direto furaria a reserva de cota.
- `requestedBy` deve ser derivado da sessão validada, nunca do corpo da requisição. Não registrar nem persistir URLs assinadas; elas são segredos bearer temporários.
- O cliente que envia o arquivo deve usar o `Content-Type` validado pela aplicação. A confirmação confiável recalcula SHA-256 e tamanho no backend. A confirmação confiável (`src/armazenamento/confirmacao-confiavel.ts`) lê cada campo da entrada uma única vez, só envia a chave `service_role` para a origem HTTPS configurada (HTTP apenas em loopback local; sem credencial embutida, caminho ou query na URL e sem seguir redirecionamento), exige UUID estrito e content-type MIME até 160 caracteres, mede o corpo em fluxo com o teto de 50.000.000 bytes do bucket abortando sem chamar a RPC, normaliza erros do provedor sem ecoar detalhe e só aceita resposta da RPC com exatamente uma linha `{object_id: uuid, duplicado: boolean}`.
- Teto de upload de 2 horas (decisão de Samuel em 2026-12-15): é a validade fixa da URL assinada do Supabase, sem prazo menor nem revogação individual. A reserva de cota vive 2h15 (2h da URL + 15 min para a confirmação); a expiração em lote só libera a cota depois disso. Quem vaza a URL entrega upload de até 50 MB naquela chave por até 2h, sem upsert; tamanho divergente do reservado é recusado na confirmação e o objeto vira órfão para a reconciliação física.
- Limpeza de órfãos: `src/armazenamento/limpeza-orfaos.ts` planeja candidatos a partir de snapshots (dry-run por padrão) e só remove com confirmação explícita pela dependência do backend `service_role`. Nunca candidata objeto com metadado, reserva pendente válida ou confirmada, chave fora do padrão `<uuid>/<uuid>` ou idade abaixo da retenção (mínimo 2h15, padrão 24h). Revisar o plano e os retidos antes de confirmar; objeto já ausente é sucesso idempotente. A comparação de chaves ignora a caixa, cada propriedade do snapshot/plano é lida uma única vez e copiada, objeto acima de 50.000.000 bytes (limite do bucket) aborta o snapshot/invalida o plano o conjunto solicitado é fixado antes da chamada à dependência e arrays são lidos por índice com o `length` lido uma única vez, nunca pelo iterador.
- Não habilitar o fluxo até identificar e validar um projeto Supabase de desenvolvimento, aplicar as migrações e executar pgTAP, RLS comportamental, concorrência e upload/download sintéticos. Não usar projeto de produção.
- O adaptador não cria clientes, agenda expiração ou faz chamadas durante a construção. Sem configuração autorizada, manter a integração desligada.

## Dependências

`npm audit --omit=dev` sem alerta antes de cada entrega, ou alerta registrado aqui com motivo e prazo.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
justificativa: "Operação ainda não iniciada; instruções serão revistas antes do go-live."
responsavel: "DevOps/SRE"
evidencia: "Critérios de ativação e operação serão conferidos no primeiro go-live."
gate: "Revisar e aprovar o runbook antes de habilitar ambiente operacional."
-->
