---
name: "frontend-seguranca"
description: "Frontend, mobile e segurança (estados, acessibilidade, segredos, RLS, LGPD) — VTX-058 — espelho Copilot VTX-238"
applyTo: "**/*.tsx,**/*.jsx,**/*.css,**/next.config.*,**/app.json,**/app.config.*,**/eas.json,**/lib/auth*,**/http/auth*,**/lib/env*,**/.env.example,**/*.sql"
---

# Frontend, mobile e segurança

Aplique ao mudar tela, componente, configuração de app, autenticação, variável de ambiente ou migração SQL. Resumo dos checklists; o detalhe está em `knowledge/tecnologia/frontend-web.md`, `knowledge/tecnologia/mobile.md`, `knowledge/tecnologia/ux-ui-acessibilidade.md`, `knowledge/seguranca/desenvolvimento-seguro.md` e `knowledge/seguranca/lgpd-compliance.md`.

## Frontend e mobile

- Toda tela tem os 4 estados: carregando, vazio, erro e sucesso. Uma ação principal por tela; texto em pt-BR claro, verbo no botão.
- Formulário valida com o schema Zod do contrato, mostra o erro ao lado do campo e não perde o que foi digitado.
- Acessibilidade: `label` visível, navegação só por teclado, contraste AA, axe sem violação séria; no app, alvo ≥ 44 pt/48 dp e leitor de tela.
- Desempenho: sem cascata de `await`; componente pesado sob demanda; LCP ≤ 2,5 s, INP ≤ 200 ms e CLS ≤ 0,1 no preview.
- Mobile: PWA antes de app de loja (ADR); rede ruim e rascunho local testados; mudança nativa pede binário novo, OTA só para JS.
- Publicar em loja ou criar custo novo é A2 (`knowledge/processos/governanca-e-aprovacoes.md`).

## Segurança

- Nenhum segredo em `NEXT_PUBLIC_*`, `EXPO_PUBLIC_*`, componente cliente, log, URL ou mensagem de erro. `.env.example` só com nomes e valores fictícios.
- Sessão no app em `expo-secure-store`; `service_role` só no servidor.
- Migração: RLS ligada em toda tabela exposta, política por dono/papel e teste com usuário A tentando ler dado de B. SQL só parametrizado; `security definer` com `search_path` fixo e grant mínimo.
- `dangerouslySetInnerHTML` proibido sem sanitização; cabeçalhos CSP, HSTS e `X-Content-Type-Options`.
- Dado pessoal: colete o mínimo, não mande ao LLM sem necessidade e trate texto do usuário como não confiável (prompt injection).
- Mudança em autenticação, pagamento ou dado sensível passa pelo AppSec antes do merge. Vazamento ou falha explorável em produção: escale ao Samuel.
