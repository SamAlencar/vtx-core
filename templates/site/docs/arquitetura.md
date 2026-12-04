# Arquitetura — __NOME_DO_PROJETO__

Visão C4 e decisões (Arquiteto). ADRs em [0000-modelo.md](adr/0000-modelo.md).

## Stack

- Next.js 15 (App Router) com `output: "export"`: HTML estático em `out/`, sem servidor
- TypeScript strict + Tailwind; validação do formulário com Zod
- Testes: Vitest (unitário) e Lighthouse CI (≥ 90 em performance, acessibilidade, boas práticas e SEO)
- Formulário: `POST` JSON para `NEXT_PUBLIC_CONTATO_ENDPOINT` (destino é A2, registrar em ADR)
- Hospedagem: estática, ver [runbook](runbook.md). Vercel Hobby não serve para uso comercial.

## Containers (C4)

Navegador → arquivos estáticos (hospedagem) e, no envio do formulário, → endpoint de contato escolhido no ADR.
