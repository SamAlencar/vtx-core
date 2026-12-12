# ADR 0001 — Destino do formulário de contato: tabela no Supabase

- Status: aceito
- Data: 2026-12-11
- Decisor: Samuel (A2, decisão no chat do Sys em 11/12/2026; registro em [docs/decisoes/2026-12-11-decisoes-samuel.md](../../../../docs/decisoes/2026-12-11-decisoes-samuel.md))

## Contexto

O template de site (VTX-201) envia o formulário de contato por `POST` JSON para `NEXT_PUBLIC_CONTATO_ENDPOINT`. Quem recebe o dado pessoal do lead (nome, e-mail e mensagem) era pendência A2 do Samuel. A hospedagem do preview foi decidida no mesmo dia: Cloudflare Pages, plano Free ([runbook](../runbook.md)).

## Opções

1. Função da hospedagem que grava ou repassa a mensagem.
2. Tabela no Supabase.
3. Serviço de formulário de terceiro.

## Decisão

Opção 2: as mensagens são gravadas numa **tabela no Supabase**.

- O visitante anônimo só consegue **inserir** uma mensagem (RLS ligada; nenhuma política de leitura, alteração ou exclusão para `anon`).
- A leitura acontece só pelo `service_role`, no servidor. A chave `service_role` nunca vai para o navegador nem para variável `NEXT_PUBLIC_*`.
- O Samuel é avisado pelas mensagens da rotina, só com a **quantidade** de mensagens novas e um **link**; nenhum dado pessoal vai para o chat.
- Como o site é estático (`output: export`), o navegador não deve falar com o banco com permissão de leitura. O endpoint que recebe o `POST` (por exemplo, uma função) e a forma de inserção ficam para o trabalho seguinte.

## Consequências

- O [aviso de privacidade](../../app/privacidade/page.tsx) passa a citar o Supabase como quem guarda as mensagens e o Cloudflare Pages como hospedagem; o país onde os dados ficam continua lacuna.
- **TODO retenção:** o prazo de guarda das mensagens não foi definido. Não inventar prazo; decidir antes de publicar e preencher a lacuna do aviso.
- Ainda falta criar o projeto Supabase (conta do Samuel ou aprovada por ele). A migração com RLS e o envio direto à API REST ficaram prontos no template em 12/12/2026 ([ADR 0002](0002-envio-direto-api-rest-supabase.md)); o passo a passo está no [runbook](../runbook.md).
- Só planos gratuitos; qualquer custo é A2.
