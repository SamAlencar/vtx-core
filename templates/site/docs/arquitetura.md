# Arquitetura — __NOME_DO_PROJETO__

Visão C4 e decisões (Arquiteto). ADRs em [0000-modelo.md](adr/0000-modelo.md).

## Stack

- Next.js 15 (App Router) com `output: "export"`: HTML estático em `out/`, sem servidor
- TypeScript strict + Tailwind; validação do formulário com Zod
- Testes: Vitest (unitário) e Lighthouse CI (≥ 90 em performance, acessibilidade, boas práticas e SEO)
- Formulário: `POST` JSON direto à API REST do Supabase, tabela `public.contato_mensagens` com RLS só de insert para o anônimo ([ADR 0001](adr/0001-destino-formulario-contato.md), [ADR 0002](adr/0002-envio-direto-api-rest-supabase.md))
- Hospedagem: estática, ver [runbook](runbook.md). Vercel Hobby não serve para uso comercial.

## Containers (C4)

Navegador → arquivos estáticos (hospedagem) e, no envio do formulário, → API REST do Supabase (`/rest/v1/contato_mensagens`, chave publicável, RLS só de insert). Leitura das mensagens só no servidor, com `service_role`.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: "Arquiteto"
evidencia: "Diagrama e decisões registrados neste documento e nos ADRs."
gate: "Revisão de arquitetura antes da primeira implementação."
-->
