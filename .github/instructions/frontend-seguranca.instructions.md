---
name: "frontend-seguranca"
description: "Frontend, mobile e segurança (concepção, estados, acessibilidade, segredos, RLS, LGPD) — VTX-058 — espelho Copilot VTX-238"
applyTo: "**/*.tsx,**/*.jsx,**/*.css,**/*.scss,**/*.sass,**/*.less,**/next.config.*,**/tailwind.config.*,**/postcss.config.*,**/app.json,**/app.config.*,**/eas.json,**/middleware.*,**/proxy.*,**/route.ts,**/route.js,**/lib/auth*,**/http/auth*,**/auth*/**,**/auth*.ts,**/auth*.tsx,**/sessao*.ts,**/session*.ts,**/cookies*.ts,**/lib/env*,**/src/env*,**/env*.ts,**/.env*,**/lib/supabase*,**/*supabase*.ts,**/*supabase*.tsx,**/*supabase*.js,**/*supabase*.mjs,**/*auth*.ts,**/*auth*.js,**/*auth*.mts,**/supabase/**,**/*.sql"
---

# Frontend, mobile e segurança

Aplique ao mudar tela, componente, configuração de app, autenticação, sessão, cliente Supabase, variável de ambiente ou migração SQL. Resumo dos checklists; o detalhe está em `knowledge/tecnologia/frontend-web.md`, `knowledge/tecnologia/mobile.md`, `knowledge/tecnologia/ux-ui-acessibilidade.md`, `knowledge/processos/concepcao-ui-formularios.md`, `knowledge/seguranca/desenvolvimento-seguro.md` e `knowledge/seguranca/lgpd-compliance.md`.

## Frontend e mobile

- Concepção antes do código: desenho aprovado pelo cliente (Samuel no piloto) é portão; aprovar MVP ou PRD não aprova a tela. Sem desenho aprovado, só protótipo da concepção, não UI final. Pergunta e resposta textual da concepção é no chat, conduzida pelo agente em etapas e registrada, sem formulário externo e sem agente respondendo pelo cliente; HTML só para escolha visual/interativa (layout, fontes, menu, efeitos, cores, organização visual), com prévia viva e exportação testada.
- Toda tela tem os 4 estados: carregando, vazio, erro e sucesso. Uma ação principal por tela; texto em pt-BR claro, verbo no botão.
- Formulário valida com o schema Zod do contrato, mostra o erro ao lado do campo e não perde o que foi digitado.
- Acessibilidade: `label` visível, navegação só por teclado, contraste AA, axe sem violação séria; no app, alvo ≥ 44 pt/48 dp e leitor de tela.
- Desempenho: sem cascata de `await`; componente pesado sob demanda; LCP ≤ 2,5 s, INP ≤ 200 ms e CLS ≤ 0,1 no preview.
- Mobile: PWA antes de app de loja (ADR); rede ruim e rascunho local testados; mudança nativa pede binário novo, OTA só para JS; permissão mínima, pedida no uso, não na abertura.
- Publicar em loja ou criar custo novo é A2 (`knowledge/processos/governanca-e-aprovacoes.md`).

## Segurança

- Nenhum segredo em `NEXT_PUBLIC_*`, `EXPO_PUBLIC_*`, componente cliente, log, URL ou mensagem de erro. `.env.example` só com nomes e valores fictícios. Chave anônima pública não é autorização: quem autoriza é RLS e servidor.
- Sessão web em cookie httpOnly, Secure e SameSite, com proteção CSRF em mutação; no app em `expo-secure-store`. Token nunca em `localStorage`, `sessionStorage` nem `AsyncStorage`; `service_role` só no servidor (chave secreta idem), nunca no cliente Supabase de browser.
- Redirect e deep link só para destino de lista permitida; parâmetro de retorno não vira URL livre (open redirect).
- Migração: RLS ligada em toda tabela exposta, política por dono/papel e teste com usuário A tentando ler dado de B; sem esse teste negativo verde, não mescla. SQL só parametrizado; `security definer` com `search_path` fixo e grant mínimo.
- `dangerouslySetInnerHTML` proibido sem sanitização; cabeçalhos CSP, HSTS e `X-Content-Type-Options`.
- Dado pessoal: colete o mínimo, não mande ao LLM, analytics, log ou crash report sem necessidade e trate texto do usuário como não confiável (prompt injection).
- Mudança em autenticação, pagamento ou dado sensível passa pelo AppSec antes do merge. Vazamento ou falha explorável em produção: escale ao Samuel.
