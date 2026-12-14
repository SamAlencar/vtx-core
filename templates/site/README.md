# __NOME_DO_PROJETO__

Site/landing de cliente da VTX, gerado por `scripts/bootstrap_projeto.sh --tipo site`. Next.js 16 em modo estático (`output: "export"`): o build gera `out/`, que qualquer hospedagem estática serve.

## Começar

1. Leia o [AGENTS.md](AGENTS.md).
2. Node 24 (`.nvmrc`), `npm ci` e `npm run dev`.
3. Preencha o [PRD](docs/produto/PRD.md), os textos de `app/page.tsx` e `lib/site.ts` e as lacunas `[entre colchetes]` do [aviso de privacidade](app/privacidade/page.tsx).
4. Copie [`.env.example`](.env.example) para `.env` (não commite o `.env`).
5. O CI em [`.github/workflows/ci.yml`](.github/workflows/ci.yml) roda gitleaks, `lint` (ESLint CLI com flat config nativa do Next.js 16), `typecheck`, `test`, `build` e Lighthouse, com `permissions: contents: read`.

## Scripts

```bash
npm ci
npm run lint
npm run typecheck
npm test
npm run build       # gera out/
npm run lighthouse  # @lhci/cli sobre out/; falha abaixo de 90 em qualquer categoria
```

O Lighthouse usa o Chrome instalado (no CI, o do runner; local, defina `CHROME_PATH` se ele não achar). Os relatórios ficam em `.lighthouseci/` (ignorado pelo git); nada é enviado para fora.

## Páginas

- `/` — landing com chamada para o contato
- `/contato/` — formulário (nome, e-mail, mensagem, aceite do aviso de privacidade e honeypot anti-spam)
- `/privacidade/` — aviso de privacidade (LGPD), modelo com lacunas
- `/robots.txt` e `/sitemap.xml` — a partir de `NEXT_PUBLIC_SITE_URL`

## Formulário de contato

Validação com Zod em [`lib/contato.ts`](lib/contato.ts) e envio por `POST` JSON para a tabela `public.contato_mensagens` do Supabase pela API REST (`NEXT_PUBLIC_CONTATO_ENDPOINT` e `NEXT_PUBLIC_CONTATO_CHAVE_PUBLICA`), com honeypot e intervalo mínimo entre envios. Migração com RLS em [`supabase/migrations/`](supabase/migrations/): o anônimo só insere; a leitura é só pelo `service_role` ([ADR 0001](docs/adr/0001-destino-formulario-contato.md) e [ADR 0002](docs/adr/0002-envio-direto-api-rest-supabase.md)). Sem o endpoint, o formulário avisa que o envio não está configurado e não manda nada. Nunca coloque a chave `service_role` em `NEXT_PUBLIC_*`: o site a recusa. Prova local da migração: `bash scripts/teste-postgres.sh` (Postgres local).

## Preview e hospedagem

Ver [docs/runbook.md](docs/runbook.md). Publicar (preview ou produção) é A2.

## Hook de segredos

Instale uma vez: `pip install pre-commit && pre-commit install`. O hook roda [gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 antes de cada commit (`.pre-commit-config.yaml`). Não use `--no-verify`.
