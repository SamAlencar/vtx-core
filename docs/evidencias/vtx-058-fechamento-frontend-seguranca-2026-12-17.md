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

- Ressincronização da regra em repositórios de cliente já criados: VTX-236 (bootstrap e fonte única). A cópia do template sai atualizada neste pacote; repositórios já gerados só recebem na ressincronização.
- Uso real da regra no Cursor e no VS Code do Samuel: piloto VTX-279. O contrato prova globs e paridade, não o carregamento no editor.
- `fnmatch` do teste deixa `*` atravessar `/`: é fumaça de cobertura, não reproduz o glob exato do Cursor.

Sem A2 executada, custo, publicação, segredo, dado real ou pessoal ou mudança administrativa; sondagem e exemplos só sintéticos ou nomes de arquivos dos templates.

## Revisão independente (2026-12-17)

- HEAD despachada `b8cdcd82` sem nenhum check nem workflow run (0/0), embora as HEADs anteriores do PR tenham CI (a penúltima vermelha só em `unittest`, pela paridade da cópia do cliente ainda não sincronizada) e a `main` vigente tenha CI verde: ausência de disparo nessa HEAD, não verde fabricado. A sincronização em união sobre a `main` do merge do PR #707 (VTX-034), preservando VTX-034 e VTX-084 em mestre, diário e frequência, é o commit que deve disparar o CI integral; veredito só na HEAD final exata com CI verde.
- Sondagem sintética e sobre a árvore real do revisor encontrou variantes do mesmo mecanismo ainda fora dos globs: adaptador e clientes `*supabase*.ts` fora de `lib/` (`templates/api/src/armazenamento/supabase-adapter.ts`, `jobs-supabase.ts`, `acoes-supabase.ts`, `sessao-supabase.ts`), sessão (`sessao.ts`), route handler (`app/api/**/route.ts`), arquivo de ambiente real (`.env.local`, não só o exemplo) e `auth`/`session`/`cookies` fora de `lib/`. Globs ampliados nas quatro superfícies em paridade, sem alcançar documentação sobre Supabase nem configuração genérica; `sessionStorage` e chave secreta entram na mesma linha de sessão e `service_role`.
- Contrato reforçado pelo revisor: casamento de glob segmento a segmento (`*` não atravessa `/`, como no editor, em vez de `fnmatch`), conteúdo crítico exigido também na cópia do cliente e reconciliação com unicidade no mestre e status ancorado na linha, não citado em nota. Frequência do revisor registrada; ROADMAP sem diff esperado, paridade pelo gerador no gate `qualidade`.

- Continuação da revisão (rodada das 20:20): sondagem sobre a árvore real e sintética encontrou variantes do mesmo mecanismo ainda fora dos globs — testes reais `tests/unit/env.test.ts` e `modulos-auth.test.ts`, apoio `apoio-auth.ts`, cliente `supabase.js`/`.mjs`, route handler `.js`, `auth.mts` e estilos `.sass`/`.less`. Globs ampliados nas quatro superfícies em paridade (`env*.ts`, `*auth*.ts/js/mts`, `*supabase*.js/mjs`, `route.js`, `*.sass`, `*.less`), sem alcançar documentação `.md` sobre os temas; regressões no mesmo contrato.
