# Runbook — __NOME_DO_PROJETO__

Operação, preview e resposta a incidente (DevOps/SRE). Publicar preview ou produção é A2.

## Preview em hospedagem gratuita com uso comercial permitido

O site é estático (`npm run build` gera `out/`). O padrão é **Cloudflare Pages** (plano Free), que não tem a cláusula "não comercial" do Vercel Hobby.

1. Repositório no GitHub do cliente (não no vtx-core).
2. No painel da Cloudflare: Workers & Pages → criar projeto a partir do repositório (A2: conta e projeto são do cliente ou aprovados pelo Samuel).
3. Build: `npm ci && npm run build`. Diretório de saída: `out`. Variável `NODE_VERSION=24`.
4. Variáveis `NEXT_PUBLIC_SITE_URL` e `NEXT_PUBLIC_CONTATO_ENDPOINT` no painel (são públicas; nunca token).
5. Cada PR ganha uma URL de preview; produção é o branch `main` e é A2.

**Vercel:** o plano Hobby é só para uso não comercial; site de cliente exige Vercel Pro (A2). **GitHub Pages** também serve `out/` (sem preview por PR).

## Saúde e monitor

- **Health:** `GET /` deve responder 200.
- **Monitor gratuito:** UptimeRobot ou Better Stack Uptime (tier free), intervalo 5 min. **URL do monitor:** _preencher no go-live_.

## Formulário de contato

- Se o envio falhar, o visitante vê "Não foi possível enviar agora" e o e-mail de contato. Conferir o endpoint e os logs do destino escolhido no ADR.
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

- **Criar o projeto no Cloudflare Pages** (conta da Cloudflare do Samuel; o deploy do preview depende do login dele). Nenhum projeto de hospedagem é criado pelo template nem pelo CI. Produção continua A2.
- **Criar o projeto Supabase** e implementar a tabela, a migração com RLS e o endpoint que recebe o formulário (`NEXT_PUBLIC_CONTATO_ENDPOINT`). Nada disso existe ainda.
- **Prazo de retenção** das mensagens: não definido (TODO no ADR 0001 e no aviso de privacidade).
