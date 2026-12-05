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

- **Destino do formulário de contato:** quem recebe o dado pessoal do lead (`NEXT_PUBLIC_CONTATO_ENDPOINT`) não está configurado no template. Escolha é A2: registrar em ADR e no aviso de privacidade antes de ligar.
- **Deploy de preview:** nenhum projeto de hospedagem é criado pelo template nem pelo CI. Subir preview ou produção é A2 (ver a seção de preview acima).
