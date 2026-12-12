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

- O [aviso de privacidade](../../app/privacidade/page.tsx) cita o Supabase como quem guarda as mensagens e o Cloudflare Pages como hospedagem.
- A migração com RLS e o envio direto à API REST ficaram prontos no template em 12/12/2026 ([ADR 0002](0002-envio-direto-api-rest-supabase.md)); o passo a passo está no [runbook](../runbook.md).

## Atualização de 12/12/2026: país, retenção e projeto de preview

Decisão conservadora tomada pelo agente (o Samuel prefere não decidir o que é reversível; ele pode trocar):

- **País dos dados: Brasil.** O projeto Supabase do preview foi criado no plano Free na região `sa-east-1` (São Paulo). Motivo: o público é brasileiro, a latência é menor e evita transferência internacional de dados (LGPD, arts. 33 a 36). O Cloudflare Pages só serve o site estático (sem dado pessoal), e o aviso diz isso.
- **Retenção: 12 meses a partir do recebimento da mensagem**, com exclusão antes disso a pedido do titular (LGPD, art. 18, VI) e exclusão automática depois (job `pg_cron` diário, `supabase/opcional/20261212020000_retencao_pg_cron.sql`, já ativo no projeto de preview e a aplicar em cada cliente antes do go-live). Motivo: prazo curto o bastante para o princípio da necessidade (art. 6º, III) e longo o bastante para dar sequência comercial a um contato. O cliente que usar o template pode encurtar ou alongar, ajustando o aviso e a limpeza juntos.
- **Projeto de preview:** `vtx-site-template-preview` (ref `uymbtowrxeqqvcpkwcor`), organização PersonalProjects do Samuel, Free (custo US$ 0 confirmado antes de criar), migração `contato` aplicada, advisors de segurança sem alertas. Cada site de cliente ganha o próprio projeto (A2); este serve só de preview do template.
- A lacuna que resta nesse aviso é o que é do cliente: controlador, DPO, e-mail e data. No preview, controlador, encarregado e data usam valores fictícios da VTX (variáveis `NEXT_PUBLIC_PRIVACIDADE_*`; sem dado pessoal do Samuel), e um aviso de demonstração acima do formulário (`NEXT_PUBLIC_AVISO_DEMONSTRACAO`) pede para não enviar dado pessoal real. Cada cliente troca esses valores pelos reais no go-live.
- Só planos gratuitos; qualquer custo é A2.
