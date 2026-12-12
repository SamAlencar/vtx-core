# Versões e documentação oficial pinadas por stack

Versão flutuante quebra sem avisar. Template, skill e MCP usam pin; projeto registra a versão no lockfile.

| Stack | Documentação oficial | Regra de pin |
|---|---|---|
| TypeScript e React | typescriptlang.org e react.dev | versão exata no package.json do template |
| Next.js | nextjs.org/docs | versão exata, upgrade em tarefa própria |
| Supabase | supabase.com/docs | cliente pinado, migração versionada |
| Expo e React Native | docs.expo.dev | SDK pinado por projeto |
| Python | docs.python.org | versão mínima declarada, dependência pinada |
| Playwright e Vitest | playwright.dev e vitest.dev | versão exata no template de teste |

Upgrade é tarefa com teste, não efeito colateral de outra entrega. Documentação de versão diferente da pinada não vale como evidência.
