# Runbook — __NOME_DO_PROJETO__

Operação, preview e resposta a incidente (DevOps/SRE). Publicar preview ou produção é A2.

## Preview em hospedagem gratuita com uso comercial permitido

O site é estático (`npm run build` gera `out/`). O padrão é **Cloudflare Pages** (plano Free), que não tem a cláusula "não comercial" do Vercel Hobby.

1. Repositório no GitHub do cliente (não no vtx-core).
2. No painel da Cloudflare: Workers & Pages → criar projeto a partir do repositório (A2: conta e projeto são do cliente ou aprovados pelo Samuel).
3. Build: `npm ci && npm run build`. Diretório de saída: `out`. Variável `NODE_VERSION=24`.
4. Variáveis `NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_CONTATO_ENDPOINT` e `NEXT_PUBLIC_CONTATO_CHAVE_PUBLICA` no painel (são públicas; nunca a chave `service_role`).
5. Cada PR ganha uma URL de preview; produção é o branch `main` e é A2.

**Vercel:** o plano Hobby é só para uso não comercial; site de cliente exige Vercel Pro (A2). **GitHub Pages** também serve `out/` (sem preview por PR).

## Saúde e monitor

- **Health:** `GET /` deve responder 200.
- **Monitor gratuito:** UptimeRobot ou Better Stack Uptime (tier free), intervalo 5 min. **URL do monitor:** _preencher no go-live_.

## Formulário de contato

- Se o envio falhar, o visitante vê "Não foi possível enviar agora" e o e-mail de contato. Conferir o endpoint, a chave publicável e os logs da API no painel do Supabase (Logs → API).
- Limite: 30 mensagens por minuto e 200 por 24 horas no total, e 3 por e-mail por hora (gatilho na migração; o teto diário protege a cota do plano Free) e 1 minuto entre envios no mesmo navegador. Sinal para abrir o ADR da função com captcha: spam frequente, ou avisos de limite (HTTP 429 nos logs da API) sem pico real de visitas, que indicam alguém esgotando o limite global de propósito ([ADR 0002](adr/0002-envio-direto-api-rest-supabase.md)).
- Ler as mensagens: só no painel do Supabase (Table Editor) ou no servidor com `service_role`; nunca copiar dado pessoal para chat ou issue.

### Ativar o formulário (passo a passo do Samuel/Sys)

O template não faz estes passos sozinho. Em 12/12/2026 foram feitos para o preview do template (projeto Supabase `vtx-site-template-preview`, região `sa-east-1`, e o projeto Cloudflare Pages `vtx-site-template`, só preview); para um site de cliente, repetir com o projeto dele (A2).

1. **Criar o projeto Supabase** (plano Free, região mais próxima do público; anotar a região, que responde ao país no aviso de privacidade). Conta do Samuel ou do cliente, aprovada por ele (A2).
2. **Aplicar a migração** `supabase/migrations/20261212010000_contato.sql`: `npx supabase login`, `npx supabase link --project-ref <ref>` e `npx supabase db push`; ou colar o arquivo no SQL Editor do painel. Conferir no Table Editor que `contato_mensagens` aparece com RLS ligada e uma só policy (insert, `anon`).
3. **Pegar as chaves** em Project Settings → API Keys: a **publicável** (`sb_publishable_...` ou a anon antiga) vai para o site; a secreta/`service_role` fica fora do repositório e do navegador.
4. **Variáveis no Cloudflare Pages** (Settings → Environment variables, em Preview e Production): `NEXT_PUBLIC_CONTATO_ENDPOINT=https://<ref>.supabase.co/rest/v1/contato_mensagens` e `NEXT_PUBLIC_CONTATO_CHAVE_PUBLICA=<chave publicável>`. São embutidas no build: refazer o deploy depois de mudar.
5. **Testar no preview**: enviar uma mensagem sintética, ver a linha no Table Editor e conferir que `GET` na mesma URL com a chave publicável devolve erro de permissão (anon não lê). Apagar a linha de teste.
6. **Antes de publicar**: país (Brasil, `sa-east-1`) e retenção (12 meses a partir do recebimento) já estão no aviso de privacidade, conforme o [ADR 0001](adr/0001-destino-formulario-contato.md). A limpeza das mensagens com mais de 12 meses roda por `pg_cron` (Free): aplicar `supabase/opcional/20261212020000_retencao_pg_cron.sql` no projeto (SQL Editor ou `execute_sql`) e conferir em `select * from cron.job`. No site de um cliente, confirmar a região e o prazo com ele. Produção é A2.
7. **Preview de demonstração**: o preview tem formulário ativo, e o aviso de privacidade do template ainda tem as lacunas do controlador. Por isso o preview define `NEXT_PUBLIC_AVISO_DEMONSTRACAO` ("Site de demonstração: não envie dados pessoais reais..."), que exibe um aviso acima do formulário, e o Cloudflare serve o preview com `noindex`. Além disso, o preview preenche o aviso de privacidade com valores fictícios da VTX (`NEXT_PUBLIC_PRIVACIDADE_CONTROLADOR`, `NEXT_PUBLIC_PRIVACIDADE_DPO` e `NEXT_PUBLIC_PRIVACIDADE_ATUALIZACAO`: controlador "VTX, site de demonstração, sem razão social, CNPJ nem endereço reais" e e-mail `contato@example.com`; nenhum dado pessoal do Samuel). **Cada cliente troca esses valores pelos dados reais no go-live** (deixa as variáveis vazias e preenche controlador, DPO, e-mail e data no aviso) e remove o aviso de demonstração. Site de cliente não usa a variável do aviso de demonstração e preenche o controlador antes de abrir ao público. O formulário do preview fica aberto, sem login (decisão do Tzu, com o aviso de demonstração no lugar).
- Mensagens são dado pessoal: retenção e acesso conforme o [aviso de privacidade](../app/privacidade/page.tsx).

## Rollback

Republicar o deploy anterior no painel da hospedagem (ou o commit anterior no branch de produção).

## Incidentes

| Sev | Ação imediata | Avisar Samuel |
|---|---|---|
| SEV1 (site fora ou vazamento) | Rollback; desligar o endpoint do formulário | na hora |
| SEV2 (formulário quebrado) | Corrigir ou mostrar só o e-mail | no mesmo dia |
| SEV3 | Backlog | relatório semanal |

## Dependências e npm audit

- O CI roda `npm audit --omit=dev`; antes de cada entrega, nenhum alerta de produção (ou alerta registrado aqui com motivo e prazo).
- **Override do postcss (VTX-208/VTX-201):** o Next 15 fixa `postcss@8.4.31` (GHSA-qx2v-qp2m-jg93 e correlatos). O `package.json` tem `"overrides": {"next": {"postcss": "$postcss"}}`, que faz o Next usar o `postcss` de topo. Retirar quando `npm view next@<versão em uso> dependencies.postcss` for ≥ 8.5.23; ao retirar, apagar `node_modules/next/node_modules/postcss` do lock antes do `npm install`.

## Pendências que ficam com o Samuel (A2)

Decidido pelo Samuel em 11/12/2026 ([registro](../../../docs/decisoes/2026-12-11-decisoes-samuel.md)):

- **Destino do formulário de contato: decidido.** As mensagens vão para uma tabela no Supabase: o visitante anônimo só insere (RLS), a leitura é só por `service_role`, e o aviso ao Samuel sai pelas mensagens da rotina, só com a quantidade de mensagens novas e um link, sem dado pessoal no chat ([ADR 0001](adr/0001-destino-formulario-contato.md)).
- **Hospedagem do preview: decidida.** Cloudflare Pages, plano Free (o padrão deste runbook).

Ainda falta:

- **Preview do template: feito em 12/12/2026** no Cloudflare Pages (plano Free, projeto `vtx-site-template`, deploy direto de `out/`, branch `preview`) com o projeto Supabase `vtx-site-template-preview` (Free, `sa-east-1`, migração aplicada, advisors de segurança sem alertas). Nenhum projeto de hospedagem é criado pelo template nem pelo CI. Produção continua A2.
- **Retenção e país: decididos em 12/12/2026** (12 meses a partir do recebimento; dados no Brasil). A limpeza automática (`pg_cron`, diária às 06:17 UTC) já roda no projeto de preview; em cada cliente, aplicar o SQL opcional antes do go-live.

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
