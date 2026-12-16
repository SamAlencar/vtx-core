# VTX-154 — adaptador Supabase parcial e bloqueio de upload

Data: 15/12/2026

## Entrega

Adicionado `templates/api/src/armazenamento/supabase-adapter.ts`, adaptador para clientes Supabase já construídos:

- Cliente autenticado: consulta membership e metadados sob RLS; reserva e libera cota pelas RPCs autenticadas.
- Cliente privilegiado: emite URLs assinadas de download somente após autorização e consulta dos metadados pelo cliente autenticado.
- Chave física validada como UUID de projeto + UUID de objeto; URL HTTPS; download limitado a cinco minutos.
- Erros do provedor normalizados, sem propagar mensagens/corpos.
- Clientes injetados; sem leitura de ambiente, criação de cliente ou chamada externa na construção.

## Bloqueio de upload assinado

O contrato de upload já existente limita a validade da URL a 10 minutos e a reserva transacional segue esse prazo. A documentação oficial do Supabase informa que `createSignedUploadUrl` emite URL válida por **2 horas**. A FAQ também esclarece que não é possível revogar individualmente uma URL assinada. Fontes consultadas:

- https://supabase.com/docs/reference/javascript/storage-from-createsigneduploadurl
- https://supabase.com/docs/guides/storage/uploads/faq

Aumentar a validade para duas horas amplia a janela de exposição do bearer token e exige alinhar a reserva, expiração e limpeza de objetos. Esse relaxamento não foi feito implicitamente. O adaptador falha fechado, não chama o provedor para upload e a orquestração existente libera a reserva após a falha. O download continua implementado com validade configurável de até cinco minutos.

## Testes e limites

A suíte `templates/api/tests/supabase-adapter-vtx154.test.ts` cobre papéis, separação dos clientes, reserva/liberação, consulta sob RLS, download assinado e bloqueio fail-closed do upload incompatível. A revisão independente endureceu o adaptador: reserva com tamanho/TTL inválidos é rejeitada antes da RPC, liberação só é declarada com confirmação `true` da RPC e metadado de objeto fora do namespace do projeto é rejeitado, cada um com teste sintético.

Testes adicionados; execução local não alegada nesta sessão via API. Aguardar CI integral na HEAD exata. Não houve conexão Supabase/PostgreSQL, migração aplicada, pgTAP executado, upload/download real ou prova de persistência. Sem chaves, credenciais, conta, bucket remoto, custo, deploy, produção ou dado pessoal.

## Bloqueios nomeados

1. **Decisão técnica de Samuel sobre upload:** manter o teto de 10 minutos e adotar fluxo de upload server-proxy/alternativa compatível, ou aceitar a validade fixa de 2 horas do Supabase e revisar reserva, expiração e limpeza. Nenhuma das opções foi escolhida automaticamente.
2. **Projeto Supabase Free de desenvolvimento:** nome e `project_ref` ainda não informados. Necessários para aplicar migrações e executar pgTAP, RLS comportamental, concorrência e upload/download sintéticos reais.
3. **Projeto Cloudflare Pages:** nome exato ainda não informado; necessário apenas para validação hospedada posterior, não para comprovar persistência Supabase.

VTX-154 permanece parcial até resolver o bloqueio de upload e comprovar persistência real em ambiente dev autorizado.
