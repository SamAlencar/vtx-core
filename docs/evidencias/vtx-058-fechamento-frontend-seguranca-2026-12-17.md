# VTX-058 — fechamento com evidência: regra frontend/mobile e segurança

Data: 2026-12-17. Base verificada pela API do helper: `main` em `fea5d8a1bc5ee784541324106dbc95c021ef23ce` (reverificação inicial em `9d3781a9ec51b8bda58c559f7a2bcb673f9465fd`; sincronização em união antes de abrir, sem reversão de mestre, diário e frequência). Produtor não revisa nem mescla o próprio PR; o fechamento vale com CI verde e veredito independente na HEAD final exata.

## Reverificação do status efetivo

- Mestre `backlog/projeto.yaml`: VTX-058 em `a fazer`, defasado.
- Entregável `.cursor/rules/assuntos/frontend-seguranca.mdc` presente na `main`, com contrato em `tests/test_regras_assunto_frontend_seguranca.py` e espelho Copilot em `.github/instructions/frontend-seguranca.instructions.md`.
- Diário `backlog/2026-12-11.yaml`: VTX-058 `concluído`; PR #90 reverificado mesclado (`merged=true`, merge `a4b4c3cc4c38bd7cf417be9a4c6b630f441a26bf`).
- `knowledge/ROADMAP.md` de pendentes sem a VTX-058: status efetivo já `concluído`. Nenhuma menção à tarefa em `backlog/decisoes.yaml`.
- Abertos ao fechar a produção, não tocados: #707 (VTX-034), #709 (VTX-014), #710 (VTX-060) e #711 (VTX-057); #708 (VTX-084) mesclou durante a produção. Produtores VTX-057/060 e frentes ChatGPT fora desta área.

## Lacunas reais encontradas (sondagem sintética sobre a árvore)

Os globs vigentes não alcançavam arquivos sensíveis reais dos templates, justamente os que a regra deveria proteger:

- `templates/web-next/lib/supabase-admin.ts` (cliente `service_role` só de servidor) e `templates/web-next/lib/supabase.ts` (cliente de browser): fora de `lib/auth*` e `lib/env*`.
- `templates/web-next/modulos/auth-supabase/src/conta.ts`: módulo de autenticação fora dos globs.
- `templates/web-next/supabase/functions/disparar-worker-agente/index.ts` e `templates/api/supabase/config.toml`: só migrações `.sql` disparavam a regra.
- `templates/site/tailwind.config.ts` e `templates/web-next/postcss.config.mjs`: configuração de frontend fora; `middleware`/`proxy` (fronteira de autenticação e cabeçalhos no Next) idem.

O texto, de 2026-12-11, também não cobria decisões e riscos posteriores:

- Portão de concepção de UI: desenho aprovado pelo cliente antes do código; aprovar MVP ou PRD não aprova a tela.
- Sessão web (cookie httpOnly, Secure e SameSite, CSRF em mutação) e proibição de token em `localStorage`/`AsyncStorage`; só havia `expo-secure-store`.
- Redirect e deep link por lista permitida (open redirect).
- Chave anônima pública não é autorização; quem autoriza é RLS e servidor.
- Teste negativo A×B como portão: sem ele verde, não mescla.
- Dado pessoal fora de analytics, log e crash report, não só do LLM.

## Entrega neste pacote

- `.cursor/rules/assuntos/frontend-seguranca.mdc`: globs ampliados (`*.scss`, `tailwind`/`postcss`, `middleware`/`proxy`, `auth*/`, `src/env*`, variantes `.env.example`, `lib/supabase*`, `supabase/**`) e conteúdo acima, mantendo opt-in (`alwaysApply: false`) e 29 linhas (limite do contrato: 40).
- `.github/instructions/frontend-seguranca.instructions.md`: espelho Copilot com os mesmos globs em `applyTo` e o mesmo corpo, para o agente no VS Code receber a mesma regra.
- `tests/test_regras_assunto_frontend_seguranca.py`: contrato reforçado — globs alcançam os arquivos reais acima e exemplos sintéticos de fronteira, não alcançam documentação, backlog, teste Python nem helper de erro de API; globs sem duplicado; conteúdo crítico presente; paridade regra/espelho; reconciliação mestre/diário/ROADMAP.
- `backlog/projeto.yaml` reconciliado para `concluído` sem apagar histórico; `backlog/2026-12-17.yaml` com uma entrada `concluído`; frequência do produtor registrada (213 registros, ids únicos).
- ROADMAP só pelo gerador: sem diff, porque status efetivo, título e entregável não mudam; paridade do gerador conferida localmente sobre mestre e diários e de novo no gate `qualidade` do CI.

## Declaração de reuso

Reutilizados diretamente: a regra e o contrato existentes da VTX-058, o mapa de espelhos e a igualdade `applyTo` = globs de `tests/test_vscode_instrucoes.py` (VTX-238), o helper `caminhos_de` de `tests/test_agents_md.py` e as fontes já citadas pela regra (`knowledge/tecnologia/frontend-web.md`, `mobile.md`, `ux-ui-acessibilidade.md`, `knowledge/seguranca/desenvolvimento-seguro.md`, `lgpd-compliance.md`), somando `knowledge/processos/concepcao-ui-formularios.md` como fonte do portão de concepção. Nenhuma segunda regra, checklist ou validador foi criado; a regra continua resumo curto que aponta para as fontes.

## Limites fora do aceite, com dono

- Cópia da regra no repositório do cliente (`templates/projeto/.cursor/rules/assuntos/frontend-seguranca.mdc`) e ressincronização: VTX-236, com o template da VTX-060. Não tocada nesta área disjunta; até lá a cópia do cliente segue com os globs antigos.
- Uso real da regra no Cursor e no VS Code do Samuel: piloto VTX-279. O contrato prova globs e paridade, não o carregamento no editor.
- `fnmatch` do teste deixa `*` atravessar `/`: é fumaça de cobertura, não reproduz o glob exato do Cursor.

Sem A2 executada, custo, publicação, segredo, dado real ou pessoal ou mudança administrativa; sondagem e exemplos só sintéticos ou nomes de arquivos dos templates.
