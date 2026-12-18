# Índice da Base de Conhecimento

Formato padrão de cada documento: **Conceitos → Metodologia → Exemplos → Checklist → Fontes**.
Um tema por arquivo, curto e autocontido. Próximos temas: ver [ROADMAP.md](ROADMAP.md).

## Catálogo e maturidade documental

O [catálogo documental](catalogo.yaml) registra tipo, maturidade, proprietário, data e intervalo de revisão, evidência e referências verificáveis. O validador identifica documentos ainda sem registro, campos ausentes, referências quebradas e revisões vencidas. Registros com `curadoria: pendente` documentam somente tipo, proveniência e referências verificáveis; não atribuem maturidade, proprietário ou data de revisão e não contam como metadados completos. A ausência de metadados não é preenchida por inferência: cada documento só recebe classificação completa após revisão e evidência. Execute `python scripts/validar_catalogo.py`. A cobertura é incremental; documentos sem registro e registros em curadoria pendente permanecem explicitamente identificados. Segundo lote de proveniência pendente: atualização de dependências (PR #244), cartão de partida (PR #254), memória de projeto (PR #191), versionamento de templates (PR #179) e pontos de aprovação (PR #245). Os PRs confirmam alterações nos documentos e referências relacionadas; não constituem avaliação de maturidade nem justificam atribuir responsável ou data de revisão. Terceiro lote: onboarding de agente (PR #149), métricas da software house e redução de aprovações (PR #150), handoff (PR #271) e triagem de projetos (PR #27). A proveniência foi registrada como pendente; os PRs não comprovam maturidade, proprietário ou data de revisão. Quarto lote: operação de agentes, orientações de agentes de IA e topologia de agentes (PR #29); suporte e SLA (PR #45); backup e restauração (PR #188). Proveniência pendente, sem inferência de maturidade, proprietário ou revisão. Quinto lote: hospedagem por cliente (PR #26), DevOps/SRE (PR #45; ajuste complementar PR #75), fluxo de agente de IA (PR #27), fluxo de manutenção e evolução (PR #45) e supply chain (PR #127). Os PRs de origem foram conferidos como alterações dos respectivos arquivos; registros permanecem em curadoria pendente, sem inferir maturidade, proprietário ou revisão. Sexto lote: quatro fluxos de projeto (MVP/PoC, SaaS, site/landing page e entrevista) com alterações de referência confirmadas no PR #3 (merge 21647ba), e política de isolamento por cliente (PR #22, merge 4eea6e9). Os registros permanecem em curadoria pendente; commits históricos de criação foram anotados como apoio, sem inferir maturidade, proprietário ou revisão. Sétimo lote: fluxo de API e integrações (PR #3, merge 21647ba), fluxo de app mobile (PR #1, merge 6c7bf77), guia LGPD e compliance técnico (PR #63, merge b1a28d2), gestão de projetos (PR #64, merge a1306c4) e estimativas e planejamento (PR #65, merge 64d518d). Cada PR foi conferido como alteração do documento correspondente; os cinco registros seguem em curadoria pendente, sem inferir maturidade, proprietário ou revisão.

Oitavo lote de proveniência pendente: Scrum/Kanban para agentes (PR #217, merge 81c9d7d), engenharia de requisitos (PR #216, merge fb33ac2), stack de referência (PR #52, merge d1e5c49), LGPD por projeto (PR #148, merge fe1f443) e inventário de contas e acessos (PR #246, merge 7ef67af). Os cinco PRs foram conferidos como alterações dos respectivos arquivos; referências locais verificadas. Os registros permanecem em curadoria pendente, sem inferir maturidade, proprietário ou revisão.

Nono lote de classificação estrutural (VTX-300, lote 18): auditoria periódica, roteador de papel, busca de repositórios, capacidade e escalação, fluxo entre agentes, métricas da software house, redução de aprovações, suporte e SLA, hospedagem por cliente e DevOps/SRE. Os dez registros receberam somente classe de uso, carga sob demanda, critério, gatilho e exclusão do contexto padrão. As referências e a proveniência existentes foram preservadas; registros já completos mantêm seus metadados e os demais continuam em curadoria pendente. A classificação não comprova maturidade, operação real ou aceite da VTX-300.

Décimo lote de classificação estrutural (VTX-300, lote 20): gestão de projetos, estimativas, Scrum/Kanban, LGPD por projeto, contas e acessos, medição de tokens/BYOK, sandbox local e desenvolvimento seguro classificados como operacional/sob demanda; engenharia de requisitos, orquestração de LLM e catálogo de ferramentas como desenvolvimento/sob demanda. Os onze registros existentes receberam critério, gatilho e exclusão do contexto padrão; referências e proveniência foram preservadas. Curadoria permanece pendente nos onze; não houve inferência de maturidade, proprietário ou revisão. A classificação estrutural atinge 71/71 registros, mas não conclui a VTX-300 nem promove curadoria.

Lote 21 de registro documental (VTX-300): dez documentos anteriormente sem registro — padrões de código, padrões de projeto/DDD, testes e qualidade, Git/CI/CD, design de APIs, modelagem de dados, frontend web, mobile, UX/UI/acessibilidade e princípios de UX. Cada entrada registra proveniência por identificador curto do commit de origem no histórico do arquivo, referências locais verificáveis e classificação desenvolvimento/sob demanda; curadoria permanece pendente. A evidência de origem não comprova maturidade, proprietário ou revisão. Nenhum desses metadados foi inferido.

Lote 22 de registro documental (VTX-300): dez fichas de ferramentas sem registro — Appwrite, Firebase, Supabase, Cloudflare, Docker, GitHub Actions, Google Workspace, Figma, Vercel e Cursor. A proveniência foi conferida no histórico de cada arquivo e as referências locais foram registradas; nove itens classificados como desenvolvimento/sob demanda e Google Workspace como operacional/sob demanda. Todos permanecem com curadoria pendente, sem inferir maturidade, proprietário ou revisão.

### VTX-300 — Parte 2/3: auditoria documental e reconciliação final

A Parte 2 reconcilia a matriz do lote 36 com o catálogo e a árvore atual: 104/104 registros pendentes, 97 auditorias anteriores, um documento auditado no lote 36 e seis exclusões explícitas (F13/IFC/competências especializadas, pilotos Graphify/Trail-Code e F11). O teste dedicado confere igualdade do conjunto pendente, existência de documentos e relatórios, distribuição 97/1/6 e ausência de documentos sem registro. Nenhum registro foi promovido; a Parte 3/3 de curadoria e maturidade permanece aberta. Evidência: [Parte 2 — reconciliação final](../docs/evidencias/vtx-300-parte-2-reconciliacao-final-2026-12-15.md).

### VTX-300 — Parte 3/3: curadoria final e decisão de metadados

A Parte 3 examinou a cobertura elegível reconciliada: 97 auditorias individuais anteriores (lotes 25–35), um registro novo auditado no lote 36 e seis exclusões explícitas. Nenhum dos 98 registros elegíveis dispõe da evidência conjunta exigida para responsável formal, aceite de maturidade e revisão datada/intervalo; por isso, 104 registros permanecem pendentes e nenhum metadado foi inferido. A VTX-300 mestre continua parcial até que essa evidência seja produzida por processo autorizado. Teste: `tests/test_vtx300_parte3_curadoria.py`. Evidência: [Parte 3 — curadoria final](../docs/evidencias/vtx-300-parte-3-curadoria-final-2026-12-15.md).

### VTX-300 — lote 53: curadoria com evidência formal

O lote 53 (16/12/2026, base `31236d19`) curou 20 registros somente com evidência formal por registro: 6 promovidos da fila pendente cujas tarefas já estavam concluídas com evidência (pontos de aprovação VTX-064, orquestração de LLM VTX-148, medição/BYOK VTX-149, cofre VTX-289, rotação VTX-290 e LGPD por projeto VTX-291) e 14 registrados da fila sem registro (VTX-062 parcial nomeada, VTX-063, VTX-150, VTX-153, VTX-155, VTX-156, VTX-157, VTX-163 e os seis da VTX-268). Cada um recebeu proprietário `agente-orquestrador`, maturidade `experimental` com limite nomeado, revisão em 2026-12-16 com intervalo de 30/90 dias, evidência citando tarefa/testes/arquivo de evidência e referências locais. Contagem na base: 129 registros, 31 completos, 98 pendentes e 0 sem registro; ressincronizado contra a main `b6207329` com as 4 receitas da VTX-274/#561, contagem combinada recalculada: 133 registros, 35 completos, 98 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 98 pendentes + 6 promovidos. Os 98 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 53 — curadoria com evidência formal](../docs/evidencias/vtx-300-lote-53-curadoria-evidencia-formal-2026-12-16.md). Teste: `tests/test_vtx300_lote53.py`.

### VTX-300 — lote 54: curadoria com evidência formal

O lote 54 (16/12/2026, base `f143a7a6`) promoveu 7 registros da fila pendente somente com evidência formal por registro, cujas tarefas já estavam concluídas com evidência no mestre (documento, testes e arquivo de evidência): DevOps/SRE (VTX-231), estimativas (VTX-248), contas e acessos (VTX-281), auditoria de acessos (VTX-293), padrões de projeto/DDD (VTX-016), ficha GitHub Actions (VTX-101) e evals de agentes (VTX-254). Cada um recebeu proprietário `agente-orquestrador`, maturidade `experimental` com limite nomeado, revisão em 2026-12-16 com intervalo de 30/90 dias e referências locais. As exclusões de escopo F13/IFC da matriz (VTX-151/VTX-146) não foram promovidas. Contagem: 133 registros, 42 completos, 91 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 91 pendentes + 6 promovidos no lote 53 + 7 no lote 54. Os 91 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 54 — curadoria com evidência formal](../docs/evidencias/vtx-300-lote-54-curadoria-evidencia-formal-2026-12-16.md). Teste: `tests/test_vtx300_lote54.py`.

### VTX-300 — lote 55: curadoria com evidência formal

O lote 55 (16/12/2026, base `81eacf06`) promoveu 9 registros da fila pendente somente com evidência formal por registro, cujas tarefas já estavam concluídas com evidência no mestre ou no diário (documento, testes e arquivo de evidência): handoff (VTX-253), operação de agentes (VTX-013), suporte e SLA (VTX-199 com fechamento VTX-232), Scrum/Kanban para agentes (VTX-012), engenharia de requisitos (VTX-011), arquitetura de software (VTX-015), Git e CI/CD (VTX-019), incidentes (VTX-258) e versões pinadas (VTX-276). Cada um recebeu proprietário `agente-orquestrador`, maturidade `experimental` com limite nomeado, revisão em 2026-12-16 com intervalo de 30/90 dias e referências locais. As seis exclusões de escopo da matriz do lote 36 (incluindo piloto Trail-code VTX-186 e as F13/IFC VTX-151/VTX-146) não foram promovidas. Contagem: 133 registros, 51 completos, 82 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 82 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55. Os 82 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 55 — curadoria com evidência formal](../docs/evidencias/vtx-300-lote-55-curadoria-evidencia-formal-2026-12-16.md). Teste: `tests/test_vtx300_lote55.py`.

### VTX-300 — lote 56: curadoria com evidência formal

O lote 56 (16/12/2026, base `e176b447`) promoveu 2 registros da fila pendente somente com evidência formal por registro, cujas tarefas já estavam concluídas com evidência no mestre (documento, testes e arquivo de evidência existentes na árvore): governança e aprovações (VTX-286) e atualização de dependências (VTX-259). Cada um recebeu proprietário `agente-orquestrador`, maturidade `experimental` com limite nomeado, revisão em 2026-12-16 com intervalo de 30 dias e referências locais. As seis exclusões de escopo da matriz do lote 36 (incluindo piloto Trail-code VTX-186 e as F13/IFC VTX-151/VTX-146) não foram promovidas. Contagem: 133 registros, 53 completos, 80 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 80 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56. Os 80 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 56 — curadoria com evidência formal](../docs/evidencias/vtx-300-lote-56-curadoria-evidencia-formal-2026-12-16.md). Teste: `tests/test_vtx300_lote56.py`.

### VTX-300 — lote 57: evidência retrospectiva verificável

O lote 57 (16/12/2026, base `acefd8eb`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: cartão de partida (VTX-263), métricas da software house (VTX-288), redução de aprovações (PR #150), topologia de agentes (VTX-221), isolamento por cliente (VTX-175), stack de referência (VTX-023/VTX-218), retrospectiva (VTX-205), desenvolvimento seguro (VTX-020), auditoria de skills (VTX-223) e supply chain (PR #127). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 64 completos, 70 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 70 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57. Os 70 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 57 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-57-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote57.py`.

### VTX-300 — lote 58: evidência retrospectiva verificável

O lote 58 (16/12/2026, base `afde1b46`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: memória de projeto (VTX-272), versionamento de templates (PR #179), onboarding de agente (PR #149), história de usuário (VTX-034), relatórios (VTX-038), guia Cursor (PR #101), template de projeto (VTX-170), evals de ambiente (PR #126), observabilidade (VTX-022) e modelos de memória de projeto (VTX-132). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 74 completos, 60 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 60 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58. Os 60 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 58 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-58-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote58.py`.

### VTX-300 — lote 59: evidência retrospectiva verificável

O lote 59 (16/12/2026, base `e54eb7c`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: modelos de memória de projeto contexto ativo, decisões, observações, padrões e troubleshooting (VTX-132/VTX-272), gestão de projetos (VTX-029), verificação rápida (VTX-269), porta para produção (VTX-222), pacote de contexto (VTX-264) e design de APIs (VTX-024). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 84 completos, 50 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 50 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59. Os 50 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 59 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-59-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote59.py`.

### VTX-300 — lote 60: evidência retrospectiva verificável

O lote 60 (16/12/2026, base `565bbfd`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: padrões de código (VTX-017), testes e qualidade (VTX-018), modelagem de dados (VTX-025), frontend web (VTX-026), mobile (VTX-027), UX/UI e acessibilidade (VTX-028), hospedagem por cliente (VTX-195), fluxo agente de IA (VTX-198), fluxo site/landing page (VTX-070), fluxo app mobile (VTX-068). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 94 completos, 40 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 40 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60. Os 40 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 60 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-60-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote60.py`.

### VTX-300 — lote 61: evidência retrospectiva verificável

O lote 61 (16/12/2026, base `7812617`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: triagem (VTX-066), manutenção e evolução (VTX-071), MVP/PoC (VTX-072), sistema web/SaaS (VTX-067), entrevista com cliente (VTX-084), API e integrações (VTX-069), orientações de agentes de IA (VTX-221), mapa de codebase (VTX-131), bibliotecas e recursos (VTX-119) e princípios de UX (commit ec1179b). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 104 completos, 30 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 30 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61. Os 30 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 61 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-61-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote61.py`.

### VTX-300 — lote 62: evidência retrospectiva verificável

O lote 62 (16/12/2026, base `9f5e435`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu 10 registros com documento, origem PR/merge ou commit já registrada no catálogo, teste existente referenciado e arquivo de evidência do lote: catálogo de ferramentas (PR #3), Appwrite (commit f7c94d9), Firebase (commit 36b5bb1), Supabase (commit d721845), Cloudflare (commit 6e178a8), Docker (commit 6e178a8), Google Workspace (commit 4391123), Figma (commit 4391123), Vercel (commit 8b67e78), Cursor (commit 16d411d). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. As seis exclusões de escopo da matriz do lote 36 e registros de tarefas não concluídas não foram promovidos. Contagem: 134 registros, 114 completos, 20 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 20 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62. Os 20 restantes seguem pendentes sem metadado inferido e a VTX-300 permanece parcial. Evidência: [lote 62 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-62-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote62.py`.

### VTX-300 — lote 63: evidência retrospectiva verificável

O lote 63 (16/12/2026, base `1328068`) aplica a decisão A2-2026-003 de Samuel: evidência retrospectiva verificável em lotes, sem inventar metadado e sem critério frouxo. Promoveu os 8 registros restantes com origem registrada: pagamentos (decisão de Samuel de 23/10/2026), Expo (VTX-105), Sentry (VTX-107), Stripe/Mercado Pago (ficha revisada em 31/10/2026), radar de ferramentas (princípios de Samuel), revisão periódica do catálogo (VTX-113 e VTX-129), papéis de agentes (commit 1980883) e pesquisa de domínio (commit 26563d0). Cada um recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. Contagem: 134 registros, 122 completos, 12 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 12 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62 + 8 no lote 63. Após este lote, só restam os 12 bloqueados (6 exclusões de escopo da matriz do lote 36 e 6 registros de tarefas não concluídas), preservados intactos, e a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas fecharem. Evidência: [lote 63 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-63-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote63.py`.

### VTX-300 — lote 64: evidência retrospectiva verificável

O lote 64 (16/12/2026, base `72ce2872`) aplica a decisão A2-2026-003 de Samuel e promove o único registro que se tornou executável após o lote 63: `knowledge/processos/fluxo-entre-agentes.md`, porque a VTX-010 fechou com evidência no PR #611 (merge `bc0ce56c`), somando-se à origem já registrada no catálogo (PR #220, merge `661e96a`) e ao teste existente `tests/test_fluxo_entre_agentes.py`. Recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-16 com intervalo de 30 dias. Contagem: 135 registros, 124 completos, 11 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 11 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62 + 8 no lote 63 + 1 no lote 64. Restam 11 bloqueados preservados intactos (6 exclusões de escopo da matriz do lote 36 e 5 registros de tarefas não concluídas: VTX-251, VTX-147, VTX-292, VTX-285 e VTX-031), e a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas fecharem com evidência. Evidência: [lote 64 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-64-evidencia-retrospectiva-2026-12-16.md). Teste: `tests/test_vtx300_lote64.py`.

### VTX-300 — lote 65: evidência retrospectiva verificável

O lote 66 (17/12/2026, base `f482dd2c`) reverificou os 10 bloqueados do lote 65 sem mudança (144 registros, 134 completos, 10 pendentes e 0 sem registro; 6 exclusões de escopo da matriz do lote 36 com dono Samuel e 4 registros de tarefas não concluídas VTX-251/VTX-147/VTX-292/VTX-285) e endureceu o validador fail-closed: `revisado_em` só canônico `AAAA-MM-DD` e nunca no futuro, `revisar_em_dias` entre 1 e 365 sem estourar, registro completo sem referências verificáveis vira achado e a descoberta cobre `.MD`/`.markdown` e `INDEX.md`/`ROADMAP.md` em subdiretório (só os da raiz são estruturais). O revisor independente fechou ainda link simbólico na `knowledge/` (quebrado, para diretório/fora ou subdiretório), `.mdx`/`.mdown` fora da descoberta e referência ao próprio documento como evidência. Nenhum registro foi promovido ou alterado e a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas fecharem com evidência. Evidência: [lote 66 — endurecimento do validador](../docs/evidencias/vtx-300-lote-66-endurecimento-validador-2026-12-17.md). Teste: `tests/test_vtx300_lote66.py`.

O lote 67 (17/12/2026, base `be5eecb5`) reverificou os 10 bloqueados sem mudança (144 registros, 134 completos, 10 pendentes e 0 sem registro) e endureceu o validador fail-closed: chave YAML duplicada na raiz, num registro ou num recurso é recusada sem ecoar chave ou valor, campo extra em registro/`uso`/raiz vira achado, segredo, e-mail ou controle em metadado livre é recusado e valor inválido de enum não é mais ecoado no achado, referência ao próprio `catalogo.yaml` ou a arquivo de segredo não conta como evidência e recurso adotado (inclusive com restrições) exige licença declarada e status exato. Nenhum registro foi promovido ou alterado e a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas donas fecharem com evidência. Evidência: [lote 67 — metadado sensível e YAML duplicado](../docs/evidencias/vtx-300-lote-67-metadado-sensivel-2026-12-17.md). Teste: `tests/test_vtx300_lote67.py`.

O lote 68 (17/12/2026, base `60927225`) reverificou o catálogo vigente sem alterar seus registros: 144 documentos, 134 completos, 10 pendentes e 0 sem registro; os 10 bloqueados permanecem intactos (6 exclusões da matriz do lote 36 sob responsabilidade de Samuel e 4 dependências VTX-251/VTX-147/VTX-292/VTX-285 sob responsabilidade de cada tarefa). Sondagem adversarial exclusivamente sintética reproduziu `RecursionError` em `contem_sensivel_recursivo()` diante de YAML autorreferente por alias. Correção no mesmo validador: inspeção de contêineres por identidade, com encerramento de ramo já visitado e preservação da detecção de conteúdo sensível em outros ramos; regressão em `tests/test_catalogo_coringa.py` cobre mapa/lista cíclicos, compartilhamento de referência e texto sintético sensível. Nenhum metadado foi inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lote 68 — recursão em YAML cíclico](../docs/evidencias/vtx-300-lote-68-recursao-yaml-ciclico-2026-12-17.md). ROADMAP permanece sem diff esperado porque status, título e entregável mestre/diário não mudaram; qualquer geração permanece exclusiva de `scripts/gerar_roadmap.py`. VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 69 (17/12/2026, base `01c66b97`) reverificou os 10 bloqueados sem mudança (144 registros, 134 completos, 10 pendentes e 0 sem registro; 6 exclusões da matriz do lote 36 sob responsabilidade de Samuel e 4 dependências VTX-251/VTX-147/VTX-292/VTX-285 sob responsabilidade de cada tarefa) e fechou a lacuna sondada pela frente do ChatGPT: identificador sintético válido sem aspas vira inteiro no YAML e escapava de `contem_sensivel_recursivo()`, que só olhava texto/bytes. Correção no mesmo validador: inteiro (não booleano) e `float` integral aninhados passam pela mesma conferência de dígito verificador do texto, incluindo um zero à esquerda perdido, sem sobrebloquear número comum/pequeno nem 11 dígitos sem dígito verificador; regressão sintética em `tests/test_catalogo_coringa.py`. Nenhum metadado foi inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lote 69 — inteiro aninhado no validador](../docs/evidencias/vtx-300-lote-69-inteiro-aninhado-2026-12-17.md). ROADMAP pelo gerador oficial, sem diff (status, título e entregável inalterados). VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 70 (17/12/2026, base `be3ee7c0`, sincronizado sobre a main `c9b149b1`) reverificou os 10 bloqueados sem mudança (144 registros, 134 completos, 10 pendentes e 0 sem registro; 6 exclusões da matriz do lote 36 sob responsabilidade de Samuel e 4 dependências VTX-251/VTX-147/VTX-292/VTX-285 sob responsabilidade de cada tarefa) e fechou variantes sintéticas dos mecanismos dos lotes 67/69 que ainda escapavam só pela grafia: identificador válido agrupado com separador não canônico ou com três zeros à esquerda como número, campo de credencial aninhado ou em outra grafia do nome, atribuição com chave entre aspas/seta, `Authorization` opaco, webhook/URL com senha embutida, marca combinante ou separador de linha partindo o padrão e e-mail ofuscado, acentuado ou percent-encoded. Correção fail-closed no mesmo validador, sem sobrebloquear versão, data, agrupado sem dígito verificador, prosa sobre token/senha no cofre nem número comum; regressão sintética em `tests/test_catalogo_coringa.py`. Nenhum metadado foi inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lote 70 — grafias que escondiam dado sensível](../docs/evidencias/vtx-300-lote-70-grafias-sensivel-2026-12-17.md). ROADMAP pelo gerador oficial, sem diff (status, título e entregável inalterados). VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 71 (17/12/2026, base `387cbe70`, sincronizado sobre a main `0cad30e9`) reverificou os 10 bloqueados sem mudança (144 registros, 134 completos, 10 pendentes e 0 sem registro; 6 exclusões da matriz do lote 36 sob responsabilidade de Samuel e 4 dependências VTX-251/VTX-147/VTX-292/VTX-285 sob responsabilidade de cada tarefa) e fechou variantes sintéticas dos mecanismos dos lotes 67/69/70 que ainda escapavam só pela grafia ou pelo formato: identificador válido agrupado com separador qualquer, agrupamento alternativo, dígito a dígito ou notação científica textual, cartão com Luhn válido e telefone brasileiro formatado, campo de credencial sinônimo/composto aninhado ou em largura cheia, atribuição com sinônimo/código numérico/token sem separador, segredo em query genérica e webhook genérico, formato conhecido de provedor e e-mail ofuscado com chaves, palavra at/dot, ponto ideográfico ou underscore no domínio. Correção fail-closed no mesmo validador, sem sobrebloquear versão, data, cartão sem Luhn, prosa de autenticação/chave, campo `pin` de versão fixada nem número comum; regressão sintética em `tests/test_catalogo_coringa.py`. Nenhum metadado foi inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lote 71 — grafias e formatos que escondiam dado sensível](../docs/evidencias/vtx-300-lote-71-grafias-formatos-2026-12-17.md). ROADMAP pelo gerador oficial, sem diff (status, título e entregável inalterados). VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 72 (18/12/2026, follow-up da revisão independente do PR #745 lote 71, já mesclado pelo revisor dedicado) fechou variantes sintéticas do mesmo mecanismo fora da HEAD mesclada: identificador válido com separador triplo ou espaçado, cartão de 13 dígitos com Luhn válido, telefone brasileiro contínuo, campo `key`/`db_pass`/`access_key_id`, webhook no plural ou `hook`, formato de provedor de teste ou de outro provedor, e-mail com `[.]`, atribuição "senha é", valor entre parênteses e PIN/OTP agrupado. Correção fail-closed no mesmo validador, sem sobrebloquear versão, data, cartão sem Luhn, prosa de senha/token no cofre, contagem nem webhook de configuração; regressão sintética em `tests/test_catalogo_coringa.py`. Nenhum metadado inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lotes 71/72 — grafias e formatos que escondiam dado sensível](../docs/evidencias/vtx-300-lote-71-grafias-formatos-2026-12-17.md). ROADMAP sem diff (status, título e entregável inalterados). VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 73 (18/12/2026, follow-up da revisão independente do PR #750 lote 72, aprovado e mesclado por este revisor) fechou variantes sintéticas do mesmo mecanismo fora da HEAD mesclada: identificador válido com separador quádruplo ou espaçado em trio, cartão de 12/14/17/18/19 dígitos com Luhn válido, telefone fixo contínuo com código do país, campo `keys`/`key_id`/`private_key_id`/`apikey_id`, webhook com segmento de versão, formato de provedor `shpca`/`shpss`/`whsec` de teste, e-mail ofuscado com espaços, atribuição com valor entre colchetes e PIN/OTP agrupado em pares ou sem separador. Correção fail-closed no mesmo validador, sem sobrebloquear versão, data, cartão sem Luhn, prosa de senha/token no cofre, contagem, pin de versão fixada nem webhook de configuração com versão; regressão sintética em `tests/test_catalogo_coringa.py`. Nenhum metadado inferido, nenhuma promoção executada e nenhum dado real/pessoal usado. Evidência: [lotes 71/72/73 — grafias e formatos que escondiam dado sensível](../docs/evidencias/vtx-300-lote-71-grafias-formatos-2026-12-17.md). ROADMAP sem diff (status, título e entregável inalterados). Correção do revisor do lote 73 fechou ainda separador repetido além do quádruplo, e-mail `at` com ponto literal, campo `key_ids`/`private_keys`/`api_keys`/`keys_id`, webhook com segmento intermediário qualquer, formato `whsec_live`/`shpca_test`, telefone contínuo sem `+` ou com `00`, cartão de 12/13/14 seguido de CVV e PIN/valor entre colchetes/parênteses/chaves, sem sobrebloquear versão, placeholder, contagem nem webhook de configuração. VTX-300 segue parcial/em andamento até os 10 bloqueios serem liberados por seus donos.

O lote 65 (17/12/2026, base `862f79ad`) aplica a decisão A2-2026-003 de Samuel e promove o único registro que se tornou executável após o lote 64: `knowledge/seguranca/lgpd-compliance.md`, porque a VTX-031 fechou com evidência no PR #650 (merge `b3f349da`), somando-se à origem já registrada no catálogo (PR #63, merge `b1a28d2`) e ao teste existente `tests/test_lgpd_compliance.py`. Recebeu proprietário `agente-orquestrador` como ato de curadoria datado, maturidade `experimental` com limite nomeado e revisão em 2026-12-17 com intervalo de 30 dias. Contagem: 143 registros, 133 completos, 10 pendentes e 0 sem registro; a matriz histórica do lote 36 (104) é preservada como 10 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55 + 2 no lote 56 + 10 no lote 57 + 10 no lote 58 + 10 no lote 59 + 10 no lote 60 + 10 no lote 61 + 10 no lote 62 + 8 no lote 63 + 1 no lote 64 + 1 no lote 65. Restam 10 bloqueados preservados intactos (6 exclusões de escopo da matriz do lote 36 e 4 registros de tarefas não concluídas: VTX-251, VTX-147, VTX-292 e VTX-285), e a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas fecharem com evidência. Evidência: [lote 65 — evidência retrospectiva verificável](../docs/evidencias/vtx-300-lote-65-evidencia-retrospectiva-2026-12-17.md). Teste: `tests/test_vtx300_lote65.py`.

### VTX-300 — Parte 1/3: descoberta e integridade automatizadas

A Parte 1 consolida o contrato automatizado de descoberta e integridade: o validador identifica documentos sem registro, registros órfãos/duplicados, metadados ausentes ou mal tipados, uso inválido, referências ausentes/quebradas/fora do repositório, aliases equivalentes e ciclos de resolução, além de revisão vencida. O contrato não infere maturidade, proprietário ou revisão para registros pendentes. Evidência e regressões integradas: [Parte 1 — integridade e descoberta](../docs/evidencias/vtx-300-parte-1-integridade-descoberta-2026-12-15.md). A base em aa1dad3 contém 110 registros (104 pendentes, 6 completos) e a matriz do lote 36 reconcilia 104 entradas, incluindo seis exclusões de escopo. A Parte 1 não promove curadoria. Partes restantes: Parte 2 — auditoria documental e reconciliação final da cobertura elegível; Parte 3 — curadoria e metadados de maturidade/revisão somente quando houver evidência suficiente.

## Busca por intenção (roteamento)

A descoberta por intenção usa o registro estruturado [roteamento.json](roteamento.json). Cada documento roteável declara gatilhos, palavras-chave, papel recomendado, stack, pré-requisitos, tamanho estimado, última revisão, exemplo canônico e quando não usar.

| Quero... | Documento inicial |
|---|---|
| verificar alterações por área e rodar checks rápidos | [Verificador rápido](../scripts/verificar.py), [capacidade e escalação](processos/capacidade-e-escalacao.md) |
| começar uma tarefa e carregar contexto | [Cartão de partida](processos/cartao-de-partida.md) |
| montar pacote de contexto e reduzir tokens | [Pacote de contexto](processos/pacote-de-contexto.md) |
| escolher papel/agente | [Roteador de papel](processos/roteador-de-papel.md) e `scripts/roteador_papel.py` |
| orquestrar issues, PRs e agentes de nuvem por tipo de projeto | [Orquestração com issues, PRs e agentes de nuvem](processos/orquestracao-cursor.md) |
| configurar o ambiente de nuvem do agente (environment.json, segredos, permissões) | [Ambiente dos agentes de nuvem](processos/ambiente-agentes-nuvem.md) |
| definir escopo e critérios de aceite | [Engenharia de requisitos](processos/engenharia-de-requisitos.md) |
| desenhar arquitetura e ADR | [Arquitetura de software](engenharia/arquitetura-de-software.md) |
| projetar API e endpoints | [Design de APIs](tecnologia/design-de-apis.md) |
| modelar banco e dados | [Modelagem de dados](tecnologia/modelagem-de-dados.md) |
| implementar interface web | [Frontend web](tecnologia/frontend-web.md) |
| desenvolver aplicativo mobile | [Mobile](tecnologia/mobile.md) |
| planejar testes e QA | [Testes e qualidade](engenharia/testes-e-qualidade.md) |
| provar a operação ponta a ponta em CI | [Testes ponta a ponta](engenharia/testes-ponta-a-ponta.md) e `tests/integration/` |
| configurar Git e CI/CD | [Git e CI/CD](engenharia/git-e-ci-cd.md) |
| revisar segurança | [Desenvolvimento seguro](seguranca/desenvolvimento-seguro.md), [auditoria de uso de acessos](seguranca/auditoria-de-acessos.md), [sandbox local para código de IA](seguranca/sandbox-codigo-ia.md) (VTX-147) e [relatório Gitleaks do núcleo](seguranca/relatorio-gitleaks-vtx-core-2026-12-13.md) |
| instrumentar observabilidade | [Observabilidade](operacao/observabilidade.md) |
| medir pagantes, churn e custo de IA por projeto | [Métricas de produto SaaS](operacao/metricas-produto-saas.md) (VTX-165) |
| responder a incidente operacional | [Runbook de incidentes](operacao/incidentes.md) |
| medir tokens, controlar franquia e BYOK | [Medição de tokens, franquia e BYOK](engenharia/ia/medicao-tokens-byok.md) (VTX-149) |
| mandar dado pessoal para um provedor de IA sem vazar | [Privacidade em IA](conformidade/ia-privacidade.md) (VTX-150) e [LGPD e compliance](seguranca/lgpd-compliance.md) |
| SaaS multi-inquilino, papéis e convites | [SaaS multi-inquilino: login Google, papéis por disciplina e convites](engenharia/saas-multitenant-auth.md) (VTX-156) |
| importar DWG/DXF/PDF/DOCX/XLSX e extrair texto | [Importação de arquivos](engenharia/importacao-arquivos.md) (VTX-153) |
| avaliar a qualidade da IA que modela IFC e detectar regressão | [Evals de modelagem IFC](engenharia/ia/evals.md) (VTX-163) |
| fazer backup e restaurar | [Backup e restauração](operacao/backup-e-restauracao.md) |
| versionar templates | [Versionamento de templates](processos/versionamento-templates.md) |
| saber se posso decidir sozinho | [Governança e aprovações](processos/governanca-e-aprovacoes.md) |
| passar trabalho para outro agente | [Fluxo entre agentes](processos/fluxo-entre-agentes.md) |
| conceber a interface com o cliente (formulário de concepção de UI) | [Concepção de UI com formulários dinâmicos](processos/concepcao-ui-formularios.md) |
| coordenar tarefas concorrentes, filas e locks | [Concorrência e filas](processos/concorrencia-e-filas.md) (VTX-297) |
| saber meu limite de contexto | [Capacidade e escalação](processos/capacidade-e-escalacao.md) |
| retomar tarefa pausada | [Memória de projeto](processos/memoria-de-projeto.md) |
| usar biblioteca ou repositório externo | [Protocolo search-first](processos/busca-de-repositorios.md), [simulações VTX-267](../docs/auditorias/vtx-267-simulacoes-search-first.md) e [Bibliotecas e recursos](ferramentas/bibliotecas-e-recursos.md) |
| entregar e mesclar | [Porta para produção](processos/porta-para-producao.md) |
| preparar comercial, financeiro, jurídico ou LGPD da software house | [Papéis administrativos](papeis/administrativos/README.md): [comercial](papeis/administrativos/comercial.md), [financeiro](papeis/administrativos/financeiro.md), [jurídico](papeis/administrativos/juridico.md) e [LGPD/encarregado](papeis/administrativos/lgpd-encarregado.md) (VTX-083, aguardando gatilho comercial) |
| chamar os scripts do arsenal por receita curta (skill) | [Skills do arsenal](../skills/README.md) (VTX-081, parcial: receitas dos scripts existentes) |
| preparar validação alpha com projetistas | [Programa alpha com 5 a 10 projetistas](processos/programa-alpha.md) (VTX-161, aguardando validação comercial) |
| preparar página pública de portfólio com SEO | [Páginas públicas de portfólio com SEO](engenharia/paginas-publicas-seo.md) (VTX-158, aguardando validação comercial) |
| preparar captura de pares pedido → ação no IFC para fine-tuning futuro | [Dataset de fine-tuning: pedido → ação no IFC](engenharia/ia/dataset-fine-tuning.md) (VTX-162, aguardando lançamento) |

**Contrato para novos documentos roteáveis:** incluir entrada em roteamento.json com todos os metadados obrigatórios e uma intenção simulada que encontre o documento no top 3. Validar com `python scripts/validar_index.py` e `python -m unittest tests.test_validar_index`. Documentos fora da descoberta por intenção permanecem no catálogo geral, sem serem anunciados como roteáveis.

## Roteiro por intenção

| Quero... | Comece por |
|---|---|
| começar uma tarefa | [Cartão de partida](processos/cartao-de-partida.md), [pacote de contexto](processos/pacote-de-contexto.md) e `scripts/pacote_contexto.py` |
| consultar conceitos BIM/IFC/openBIM | [Domínio BIM/IFC — plataforma-projetos](../projects/plataforma-projetos/conhecimento/bim-ifc.md) (VTX-143) |
| saber o que a Tekto já tem para a v1 (Calc, Docs, Model) | [Inventário das ferramentas Tekto](../projects/plataforma-projetos/conhecimento/tekto-ferramentas.md) (VTX-164) |
| definir o piloto plataforma-projetos (triagem e PRD) | [PRD da plataforma-projetos](../projects/plataforma-projetos/docs/produto/PRD.md) (VTX-050 concluída; escopo/MVP aprovados em 2026-12-16, A2-2026-009; migração para o repositório do produto na VTX-187, aguardando destino privado) |
| saber se posso decidir sozinho | [Governança e aprovações](processos/governanca-e-aprovacoes.md) |
| passar trabalho para outro agente | [Fluxo entre agentes](processos/fluxo-entre-agentes.md) |
| saber meu limite de contexto | [Capacidade e escalação](processos/capacidade-e-escalacao.md) |
| retomar tarefa pausada | [Memória de projeto](processos/memoria-de-projeto.md) |
| usar biblioteca ou repositório externo | [Bibliotecas e recursos](ferramentas/bibliotecas-e-recursos.md) |
| acessar ferramenta externa por conta de serviço | [Contas de serviço](operacao/contas-de-servico.md) e [cofre de segredos](seguranca/cofre-de-segredos.md) |
| entregar e mesclar | [Porta para produção](processos/porta-para-producao.md) |

| # | Documento | Área | Status | Data |
|---|---|---|---|---|
| 1 | [Papéis de agentes da VTX](organizacao/papeis-de-agentes.md) | Organização | v1 | 2026-10-10 |
| 2 | [Fluxo de trabalho entre agentes (SOP)](processos/fluxo-entre-agentes.md) | Processos | v1 | 2026-10-10 |
| 3 | [Guia de classificação e triagem de projetos](processos/fluxos/triagem.md) | Processos | v1 | 2026-10-11 |
| 4 | [Fluxo de projeto: sistema web / plataforma SaaS](processos/fluxos/sistema-web-saas.md) | Processos | v1 | 2026-10-12 |
| 5 | [Fluxo de projeto: app mobile](processos/fluxos/app-mobile.md) | Processos | v1 | 2026-10-13 |
| 6 | [Fluxo de projeto: API e integrações](processos/fluxos/api-integracoes.md) | Processos | v1 | 2026-10-14 |
| 7 | [Fluxo de projeto: site / landing page](processos/fluxos/site-landing-page.md) | Processos | v1 | 2026-10-15 |
| 8 | [Fluxo de projeto: manutenção e evolução de sistema existente](processos/fluxos/manutencao-evolucao.md) | Processos | v1 | 2026-10-16 |
| 9 | [Fluxo de entrevista com o cliente (descoberta)](processos/fluxos/entrevista-cliente.md) | Processos | v1 | 2026-10-16 |
| 10 | [Fluxo de projeto: MVP / prova de conceito](processos/fluxos/mvp-poc.md) | Processos | v1 | 2026-10-17 |
| 58 | [Fluxo de projeto: agente de IA ou IA embutida](processos/fluxos/agente-ia.md) | Processos | v1 | 2026-11-24 |
| 11 | [Projeto interno: plataforma de acompanhamento](projetos-internos/plataforma-acompanhamento.md) | Projetos internos | v1 | 2026-12-12 |
| 12 | [Catálogo de ferramentas](ferramentas/README.md) | Ferramentas | v1 | 2026-11-24 |
| 13 | [Bibliotecas e recursos para agentes](ferramentas/bibliotecas-e-recursos.md) | Ferramentas | v1 | 2026-11-24 |
| 117 | [Receita de domínio — Auth (VTX-274)](ferramentas/receitas/auth.md) | Ferramentas | v1 | 2026-12-16 |
| 118 | [Receita de domínio — Pagamentos BR (VTX-274)](ferramentas/receitas/pagamentos-br.md) | Ferramentas | v1 | 2026-12-16 |
| 119 | [Receita de domínio — IFC/BIM (VTX-274)](ferramentas/receitas/ifc.md) | Ferramentas | v1 | 2026-12-16 |
| 120 | [Receita de domínio — Diagramas (VTX-274)](ferramentas/receitas/diagramas.md) | Ferramentas | v1 | 2026-12-16 |
| 123 | [Programa alpha com 5 a 10 projetistas](processos/programa-alpha.md) | Processos | parcial | 2026-12-17 |
| 124 | [Páginas públicas de portfólio com SEO](engenharia/paginas-publicas-seo.md) | Engenharia | parcial | 2026-12-17 |
| 125 | [Dataset de fine-tuning: pedido → ação no IFC](engenharia/ia/dataset-fine-tuning.md) | Engenharia | parcial | 2026-12-17 |
| 121 | [Métricas de produto SaaS (pagantes, churn, custo de IA por projeto)](operacao/metricas-produto-saas.md) | Operação | v1 | 2026-12-16 |
| 122 | [Concepção de UI com formulários dinâmicos](processos/concepcao-ui-formularios.md) | Processos | v1 | 2026-12-16 |
| 14 | [Engenharia de requisitos](processos/engenharia-de-requisitos.md) | Processos | v1 | 2026-10-18 |
| 15 | [Scrum e Kanban adaptados a agentes](processos/scrum-kanban-agentes.md) | Processos | v1 | 2026-10-18 |
| 16 | [Operação de agentes: prompts, contexto e memória](processos/operacao-de-agentes.md) | Processos | v1 | 2026-10-19 |
| 17 | [Governança e aprovações (humano no circuito)](processos/governanca-e-aprovacoes.md) | Processos | v1 | 2026-10-19 |
| 126 | [Canal de decisões por registro estruturado](processos/canal-decisoes.md) | Processos | v1 | 2026-12-17 |
| 18 | [Arquitetura de software (estilos, C4, ADRs)](engenharia/arquitetura-de-software.md) | Engenharia | v1 | 2026-10-20 |
| 19 | [Padrões de projeto e DDD](engenharia/padroes-de-projeto-ddd.md) | Engenharia | v1 | 2026-10-20 |
| 20 | [Pesquisa de domínio e base de conhecimento do projeto do cliente](processos/pesquisa-de-dominio.md) | Processos | v1 | 2026-10-21 |
| 21 | [Padrões de código, Clean Code e code review](engenharia/padroes-de-codigo.md) | Engenharia | v1 | 2026-10-21 |
| 22 | [Estratégia de testes e qualidade](engenharia/testes-e-qualidade.md) | Engenharia | v1 | 2026-10-22 |
| 23 | [Git e CI/CD](engenharia/git-e-ci-cd.md) | Engenharia | v1 | 2026-10-22 |
| 24 | [Segurança no desenvolvimento (OWASP, SSDF)](seguranca/desenvolvimento-seguro.md) | Segurança | v1 | 2026-10-23 |
| 62 | [Auditoria de skills, regras e MCPs de terceiros](seguranca/auditoria-de-skills.md) | Segurança | v1 | 2026-11-26 |
| 25 | [DevOps e SRE (IaC, SLOs, incidentes)](operacao/devops-sre.md) | Operação | v1 | 2026-10-23 |
| 26 | [Observabilidade (logs, métricas, traces)](operacao/observabilidade.md) | Operação | v1 | 2026-10-24 |
| 63 | [Pacote técnico de manutenção, SLA e suporte](operacao/suporte-e-sla.md) | Operação | v1 | 2026-11-27 |
| 27 | [Stack de referência da VTX](tecnologia/stack-de-referencia.md) | Tecnologia | v1 | 2026-10-24 |
| 28 | [Design de APIs](tecnologia/design-de-apis.md) | Tecnologia | v1 | 2026-10-25 |
| 29 | [Modelagem de dados e bancos de dados](tecnologia/modelagem-de-dados.md) | Tecnologia | v1 | 2026-10-25 |
| 30 | [Desenvolvimento frontend web](tecnologia/frontend-web.md) | Tecnologia | v1 | 2026-10-26 |
| 31 | [Desenvolvimento mobile](tecnologia/mobile.md) | Tecnologia | v1 | 2026-10-26 |
| 32 | [UX/UI e acessibilidade](tecnologia/ux-ui-acessibilidade.md) | Tecnologia | v1 | 2026-10-27 |
| 33 | [Vercel](ferramentas/hospedagem/vercel.md) | Ferramentas | v1 | 2026-10-27 |
| 34 | [Supabase](ferramentas/backend/supabase.md) | Ferramentas | v1 | 2026-10-28 |
| 35 | [GitHub e GitHub Actions](ferramentas/ci-cd/github-actions.md) | Ferramentas | v1 | 2026-12-16 |
| 36 | [Cursor](ferramentas/ia-dev/cursor.md) | Ferramentas | v1 | 2026-10-29 |
| 37 | [Appwrite](ferramentas/backend/appwrite.md) | Ferramentas | v1 | 2026-10-29 |
| 38 | [Firebase](ferramentas/backend/firebase.md) | Ferramentas | v1 | 2026-10-30 |
| 39 | [Expo e EAS](ferramentas/mobile/expo.md) | Ferramentas | v1 | 2026-10-30 |
| 40 | [Stripe e Mercado Pago](ferramentas/pagamentos/stripe-mercado-pago.md) | Ferramentas | v1 | 2026-10-31 |
| 41 | [Sentry](ferramentas/observabilidade/sentry.md) | Ferramentas | v1 | 2026-10-31 |
| 42 | [Cloudflare](ferramentas/ci-cd/cloudflare.md) | Ferramentas | v1 | 2026-10-31 |
| 43 | [Docker](ferramentas/ci-cd/docker.md) | Ferramentas | v1 | 2026-10-31 |
| 44 | [Figma](ferramentas/design/figma.md) | Ferramentas | v1 | 2026-11-01 |
| 45 | [Google e Grok Bot (comunicação)](ferramentas/comunicacao/google-workspace.md) | Ferramentas | v1 | 2026-11-01 |
| 46 | [Processo periódico de revisão de ferramentas](ferramentas/revisao-periodica.md) | Ferramentas | v1 | 2026-11-24 |
| 47 | [Mapa de codebase por projeto](engenharia/mapa-de-codebase.md) | Engenharia | v1 | 2026-11-24 |
| 48 | [Memory bank do projeto (arquivos)](templates/memoria-projeto/README.md) | Templates | v1 | 2026-11-24 |
| 54 | [Template de repositório de cliente](templates/projeto.md) | Templates | v1 | 2026-12-05 |
| 55 | [Isolamento por cliente](seguranca/isolamento-clientes.md) | Segurança | v1 | 2026-11-24 |
| 56 | [Piloto local do Trail-code](ferramentas/piloto-trail-code.md) | Ferramentas | v1 | 2026-11-24 |
| 57 | [Hospedagem por cliente](operacao/hospedagem-por-cliente.md) | Operação | v1 | 2026-11-24 |
| 59 | [Orientações de agentes de IA: mapeamento no vtx-core](processos/orientacoes-agentes-ia.md) | Processos | v1 | 2026-11-26 |
| 60 | [Topologia de agentes: orquestrador, subagentes e modelos por perfil](processos/topologia-de-agentes.md) | Processos | v1 | 2026-11-26 |
| 61 | [Porta para produção: CI com autofix e revisão por risco](processos/porta-para-producao.md) | Processos | v1 | 2026-11-26 |
| 49 | [Versionamento de modelos IFC](engenharia/bim/versionamento-ifc.md) | Engenharia | v1 | 2026-10-31 |
| 50 | [Funções de domínio para tool-calling](engenharia/ia/funcoes-de-dominio.md) | Engenharia | v1 | 2026-10-31 |
| 51 | [Padrão de pagamentos](engenharia/pagamentos.md) | Engenharia | v1 | 2026-10-23 |
| 52 | [Avaliação: Graphify](ferramentas/avaliacoes/graphify.md) | Ferramentas | v1 | 2026-10-18 |
| 53 | [Radar de ferramentas](ferramentas/radar.md) | Ferramentas | v1 | 2026-10-24 |
| 64 | [Modelo de retrospectiva de entrega](templates/retrospectiva.md) | Templates | v1 | 2026-12-05 |
| 65 | [LGPD e compliance técnico](seguranca/lgpd-compliance.md) | Segurança | v1 | 2026-12-05 |
| 66 | [Gestão de projetos, riscos e comunicação com cliente](gestao/gestao-de-projetos.md) | Gestão | v1 | 2026-12-05 |
| 67 | [Estimativas e planejamento](gestao/estimativas.md) | Gestão | v1 | 2026-12-05 |
| 68 | [Modelo de história de usuário e critérios de aceite](templates/historia-de-usuario.md) | Templates | v1 | 2026-12-05 |
| 69 | [Modelo de relatório diário e de sprint](templates/relatorios.md) | Templates | v1 | 2026-12-11 |
| 70 | [Orquestração de LLM: roteamento, streaming e fallback](engenharia/ia/orquestracao-llm.md) | Engenharia | v1 | 2026-12-11 |
| 71 | [VS Code e Copilot: fonte única e mapa Cursor para Copilot](templates/vscode/README.md) | Templates | v1 | 2026-12-12 |
| 72 | [Cartão de partida do agente](processos/cartao-de-partida.md) | Processos | v1 | 2026-12-12 |
| 73 | [Capacidade e escalação](processos/capacidade-e-escalacao.md) | Processos | v1 | 2026-12-12 |
| 74 | [Memória de projeto: frescor e compactação](processos/memoria-de-projeto.md) | Processos | v1 | 2026-12-12 |
| 75 | [Protocolo search-first de repositórios](processos/busca-de-repositorios.md) | Processos | v1 | 2026-12-12 |
| 76 | [Versões e documentação oficial pinadas](ferramentas/versoes-pinadas.md) | Ferramentas | v1 | 2026-12-12 |
| 77 | [Golden paths anotados](engenharia/golden-paths.md) | Engenharia | v1 | 2026-12-12 |
| 78 | [Verificação rápida por área](engenharia/verificacao-rapida.md) | Engenharia | v1 | 2026-12-12 |
| 79 | [Evals de ambiente com agente limitado](engenharia/evals-de-ambiente.md) | Engenharia | v1 | 2026-12-12 |
| 80 | [Supply chain de dependências](seguranca/supply-chain.md) | Segurança | v1 | 2026-12-12 |
| 81 | [Pontos de aprovação e portões do GitHub](processos/pontos-de-aprovacao.md) | Processos | v1 | 2026-12-12 |
| 82 | [Backup e restauração](operacao/backup-e-restauracao.md) | Operação | v1 | 2026-12-13 |
| 83 | [Runbook de incidentes](operacao/incidentes.md) | Operação | v1 | 2026-12-12 |
| 84 | [Handoff entre agentes](processos/handoff.md) | Processos | v1 | 2026-12-12 |
| 85 | [Evals da operação de agentes](processos/evals-agentes.md) | Processos | v1 | 2026-12-12 |
| 86 | [Auditoria periódica do repositório](processos/auditoria-periodica.md) | Processos | v3 | 2026-12-15 |
| 87 | [Roteador de papel por intenção](processos/roteador-de-papel.md) | Processos | v1 | 2026-12-12 |
| 88 | [Mapa de contas e acessos](operacao/contas-e-acessos.md) | Operação | v3 | 2026-12-15 |
| 89 | [Cofre de segredos para agentes](seguranca/cofre-de-segredos.md) | Segurança | v1 | 2026-12-12 |
| 90 | [Rotação e revogação de segredos](seguranca/rotacao-de-segredos.md) | Segurança | v2 | 2026-12-15 |
| 91 | [Dado pessoal e LGPD por projeto](seguranca/lgpd-por-projeto.md) | Segurança | v3 | 2026-12-15 |
| 92 | [Contas de serviço](operacao/contas-de-servico.md) | Operação | v1 | 2026-12-12 |
| 93 | [Auditoria de uso de acessos](seguranca/auditoria-de-acessos.md) | Segurança | v1 | 2026-12-12 |
| 94 | [Onboarding de agente novo](processos/onboarding-agente.md) | Processos | v1 | 2026-12-12 |
| 95 | [Métricas da software house](processos/metricas-software-house.md) | Processos | v2 | 2026-12-15 |
| 96 | [Redução de aprovações repetidas](processos/reducao-de-aprovacoes.md) | Processos | v1 | 2026-12-12 |
| 97 | [Auditoria de maturidade do VTX-core](../docs/auditorias/auditoria-maturidade-vtx-core-2026-12-13.md) | Processos | v1 | 2026-12-13 |
| 98 | [Atualização de dependências com Dependabot](processos/atualizacao-dependencias.md) | Processos | v1 | 2026-12-13 |
| 99 | [Pacote de contexto por tarefa](processos/pacote-de-contexto.md) | Processos | v1 | 2026-12-13 |
| 100 | [Versionamento dos templates](processos/versionamento-templates.md) | Processos | v1 | 2026-12-13 |
| 101 | [Padrões locais do projeto](templates/memoria-projeto/padroes.md) | Templates | v1 | 2026-12-13 |
| 102 | [Troubleshooting do projeto](templates/memoria-projeto/troubleshooting.md) | Templates | v1 | 2026-12-13 |
| 103 | [Armazenamento de arquivos grandes](../docs/operacao/armazenamento-arquivos-grandes.md) | Operação | parcial | 2026-12-14 |
| 104 | [Contrato de execução e ciclo de vida de tarefas entre agentes](processos/contrato-execucao-agentes.md) | Processos | v1 | 2026-12-15 |
| 105 | [Evals de ambiente com agente e contexto limitados](processos/evals-ambiente-agente.md) | Processos | v1 | 2026-12-15 |
| 106 | [Testes de integração ponta a ponta da operação reproduzível](engenharia/testes-ponta-a-ponta.md) | Engenharia | v1 | 2026-12-15 |
| 107 | [Hooks locais do Cursor](templates/cursor/hooks.md) | Templates | v1 | 2026-12-15 |
| 108 | [Orquestração com issues, PRs e agentes de nuvem por papel e tipo de projeto](processos/orquestracao-cursor.md) | Processos | v1 | 2026-12-16 |
| 109 | [SaaS multi-inquilino: login Google, papéis por disciplina e convites](engenharia/saas-multitenant-auth.md) | Engenharia | v1 | 2026-12-16 |
| 110 | [Ambiente dos agentes de nuvem](processos/ambiente-agentes-nuvem.md) | Processos | parcial | 2026-12-16 |
| 111 | [Golden paths anotados por padrão](exemplos/README.md) | Engenharia | v1 | 2026-12-16 |
| 112 | [Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX](engenharia/importacao-arquivos.md) | Engenharia | v1 | 2026-12-16 |
| 113 | [Avaliação de qualidade da IA: evals de modelagem IFC](engenharia/ia/evals.md) | Engenharia | v1 | 2026-12-16 |
| 114 | [Comentários no modelo 3D (BCF) e notificações de andamento](engenharia/bim/comentarios-notificacoes.md) | Engenharia | v1 | 2026-12-16 |
| 115 | [Privacidade em IA: retenção zero, não treino e LGPD nos prompts](conformidade/ia-privacidade.md) | Conformidade | v1 | 2026-12-16 |
| 116 | [Assinaturas SaaS no Brasil: planos, créditos pré-pagos, Pix e webhooks](engenharia/assinaturas-saas-br.md) | Engenharia | v1 | 2026-12-16 |
- [Golden paths por padrão](exemplos/README.md) — cinco exemplos autocontidos (VTX-268): [endpoint autorizado e RLS](exemplos/01-endpoint-autorizado-rls.md), [formulário acessível](exemplos/02-formulario-acessivel.md), [webhook idempotente e job com retry](exemplos/03-webhook-idempotente-job-retry.md), [migração e rollback](exemplos/04-migracao-e-rollback.md) e [validação IFC](exemplos/05-validacao-ifc.md); contrato em `tests/test_golden_paths_exemplos.py`. Registros no catálogo documental curados no lote 53 da VTX-300 (sem registro: 0).
- [Regras do Cursor (padrão VTX)](templates/cursor/README.md)
- [Memory bank do projeto (modelos)](templates/memoria-projeto/README.md) — modelos de padrões, decisões, troubleshooting, contexto ativo e observações tipadas.
- [Princípios de UX](design/principios-de-ux.md) — leis de Hick, Miller, Jakob, Tesler, Postel, Pareto e Pico-Fim; checklist de revisão.
- [Competências especializadas](tecnologia/competencias-especializadas.md) — OpenBIM/IFC, WebGL, automação CAD/BIM, Web3, L2, contêineres, armazenamento imutável, segurança e rastreabilidade; ativadas por projeto. Lote 9: modelo de retrospectiva (PR #60, merge 44ed0da), modelo de história de usuário (PR #69, merge 1a3ffd2), modelo de relatórios diário/sprint (PR #79, merge a477e22), guia de orquestração de LLM (PR #94, merge d9dd24d) e verificação rápida por área (PR #126, merge ab42b92). Os cinco PRs foram confirmados como integrados e alteraram os documentos correspondentes; registros permanecem em curadoria pendente, sem inferir maturidade, proprietário ou revisão.

Lote 10: cinco registros de proveniência dos templates Cursor e memory bank, integrados pelo PR #310 (merge a2ce993), todos ainda em curadoria pendente. Lote 11: padrões locais e troubleshooting (PR #13, merge 3e036c4; atualização de validade no PR #191, merge e5420b3), mapa de codebase, arquitetura de software e bibliotecas/recursos (PR #13, merge 3e036c4); os cinco registros permanecem em curadoria pendente. Lote 12: desenvolvimento seguro (PR #22, merge 4eea6e9) e catálogo de ferramentas (PR #3, merge 21647ba); ambos os documentos já constam do índice e entram no catálogo apenas com proveniência pendente, sem atribuição de maturidade, proprietário ou revisão. Lote 13: sete registros em três grupos de proveniência — contas de serviço, auditoria de acessos, cofre e rotação de segredos (PR #148, merge fe1f443; quatro itens); template de repositório de cliente (PR #101, merge 575bb16; um item); evals de ambiente e golden paths (PR #126, merge ab42b92; dois itens). Referências locais conferidas individualmente; todos permanecem em curadoria pendente. Nenhum valor de segredo foi consultado ou incluído.

## Mapa de uso e carga do catálogo (VTX-300, lotes 14–17)

A classificação orienta descoberta e montagem de contexto; não avalia qualidade, maturidade ou aceite de curadoria. O campo opcional `uso` em `knowledge/catalogo.yaml` é aditivo e retrocompatível. Registros antigos sem esse campo continuam válidos.

- **Operacional (12):** contas de serviço, auditoria de acessos e cofre de segredos são candidatos à carga prioritária enxuta no contexto operacional pertinente; rotação de segredos, porta para produção, governança e aprovações, handoff, backup/restauração, pontos de aprovação, atualização de dependências, operação de agentes e triagem são sob demanda, acionados pelo procedimento pertinente. Não carregar valores de credenciais, arquivos .env ou dados de outros projetos.
- **Desenvolvimento (27):** template de projeto, evals de ambiente, golden paths, verificação rápida, modelo de retrospectiva, os dez itens do lote 15, os seis itens de desenvolvimento do lote 16 e os seis itens de desenvolvimento do lote 17 (onboarding, cartão de partida, memória de projeto, topologia de agentes, fluxo de projeto de IA e mapa de orientações de agentes). Carregar somente no gatilho de bootstrap, trabalho em evals, fluxo semelhante, preparação de PR, retrospectiva, configuração do editor/memória, manutenção de templates, mapeamento ou decisão técnica; não ingerir o grupo inteiro por padrão.
- **Histórico/referência (1):** relatório Gitleaks de 2026-12-13, carregar apenas para consultar a execução histórica e seus limites; nunca tratá-lo como evidência do estado atual.

Em todos os itens, `quando` define o gatilho e `nao_carregar_por_padrao` explicita a exclusão. A ausência de `uso` não implica classe presumida: permanece sem classificação até lote com evidência.

### Lote 15 — modelos e guias de desenvolvimento (10 registros)

- **PR #69 / merge `1a3ffd2`:** `templates/historia-de-usuario.md`.
- **PR #79 / merge `a477e22`:** `templates/relatorios.md`.
- **PR #101 / merge `575bb16`:** `templates/cursor/README.md`.
- **PRs #13 / #191 / merges `3e036c4` / `e5420b3`:** `templates/memoria-projeto/padroes.md` e `troubleshooting.md`; os demais modelos `README.md`, `contexto-ativo.md`, `decisions.md` e `observacoes.md` têm origem verificável no PR #191 / merge `e5420b3`.
- **PRs #103, #104, #111, #112, #115, #116, #118 e #119:** `templates/vscode/README.md`, guia de referência para a adoção e operação das customizações VS Code/Copilot; o catálogo mantém as referências de backlog, teste e plano já registradas.

Os dez itens são classificados como desenvolvimento e carga sob demanda, com gatilho e exclusão por registro. Nove continuam com curadoria pendente; `templates/vscode/README.md` conserva seus metadados existentes. Não houve promoção de curadoria, maturidade ou proprietário.

### Lote 16 — processos operacionais e referências de desenvolvimento (10 registros)

- **Operacional / sob demanda:** `processos/porta-para-producao.md` (PR #220, merge `661e96a`), `processos/governanca-e-aprovacoes.md` (PR #242, merge `620a501`), `processos/handoff.md` (PR #271, merge `9cca00b`) e `operacao/backup-e-restauracao.md` (PR #188, merge `b3ad2bf`). Cada registro define o gatilho operacional específico e a exclusão do contexto padrão.
- **Desenvolvimento / sob demanda:** `processos/versionamento-templates.md` (PR #179, merge `18f8e02`), `processos/pacote-de-contexto.md` (PR #177, merge `504fc34`), `engenharia/mapa-de-codebase.md`, `engenharia/arquitetura-de-software.md` e `ferramentas/bibliotecas-e-recursos.md` (PR #13, merge `3e036c4`), e `tecnologia/stack-de-referencia.md` (PR #52, merge `d1e5c49`). Proveniência e referências locais existentes foram mantidas; todos os dez registros permanecem com curadoria pendente, sem atribuição de maturidade, proprietário ou datas.

A classificação do lote 16 descreve estrutura de uso e carga, não qualidade nem aceite de curadoria.

### Lote 17 — processos operacionais e referências de desenvolvimento (10 registros)

- **Operacional / sob demanda:** `processos/pontos-de-aprovacao.md` (PR #245, merge `bd8d2da`), `processos/atualizacao-dependencias.md` (PR #244, merge `7595fd3`), `processos/operacao-de-agentes.md` (PR #29, merge `dbc4a92`) e `processos/fluxos/triagem.md` (PR #27, merge `7fc6c8e`).
- **Desenvolvimento / sob demanda:** `processos/onboarding-agente.md` (PR #149, merge `3dbd10a`), `processos/cartao-de-partida.md` (PR #254, merge `7084565`), `processos/memoria-de-projeto.md` (PR #191, merge `e5420b3`), `processos/topologia-de-agentes.md` e `processos/orientacoes-agentes-ia.md` (PR #29, merge `dbc4a92`), e `processos/fluxos/agente-ia.md` (PR #27, merge `7fc6c8e`).

Os dez registros já existiam no catálogo e no índice. PRs de origem foram conferidos como mesclados; referências locais de cada registro foram verificadas na árvore da main. Todos permanecem com `curadoria: pendente`; maturidade, proprietário e datas não foram inferidos. Nenhum conteúdo técnico dos documentos foi alterado. A classificação descreve apenas descoberta e carga, sem avaliar qualidade ou aceite.

### Contagem consolidada após o lote 17

- Catálogo: 71 registros; 6 completos, 65 com curadoria pendente e 39 documentos sem registro.
- Classe: 12 operacionais, 27 de desenvolvimento, 1 histórico/referência e 31 sem classificação.
- Carga: 3 prioritários enxutos e 37 sob demanda.
- A classificação cobre 40 registros; a curadoria segue independente e VTX-300 permanece parcial.

### Lote 19 — fluxos de projeto e políticas operacionais (10 registros)

- **Operacional / sob demanda:** `processos/fluxos/manutencao-evolucao.md`, `seguranca/supply-chain.md`, `seguranca/isolamento-clientes.md` e `seguranca/lgpd-compliance.md`.
- **Desenvolvimento / sob demanda:** `processos/fluxos/mvp-poc.md`, `processos/fluxos/sistema-web-saas.md`, `processos/fluxos/site-landing-page.md`, `processos/fluxos/entrevista-cliente.md`, `processos/fluxos/api-integracoes.md` e `processos/fluxos/app-mobile.md`.

Os dez registros já existiam no catálogo. As referências locais registradas foram preservadas e são verificadas pelo teste de contrato. Todos permanecem com `curadoria: pendente`; não foram inferidos maturidade, proprietário ou datas de revisão. A classificação descreve somente uso e carga, sem avaliar qualidade, operação real ou aceite da VTX-300.

### Contagem consolidada após o lote 19

- Catálogo: 71 registros; 6 completos, 65 com curadoria pendente e 39 documentos sem registro.
- Classe: 25 operacionais, 34 de desenvolvimento, 1 histórico/referência e 11 sem classificação.
- Carga: 3 prioritários enxutos e 57 sob demanda.
- A classificação cobre 60 registros; a curadoria segue independente e VTX-300 permanece parcial.
### VTX-300 — auditoria de curadoria, lote 25

O lote 25 verificou individualmente dez registros operacionais com curadoria pendente, priorizando carga prioritária e operacional: contas de serviço, auditoria de acessos, cofre de segredos, porta para produção, governança e aprovações, atualização de dependências, pontos de aprovação, operação de agentes, backup/restauração e suporte/SLA. A evidência disponível comprova conteúdo, finalidade, proveniência ou papéis do processo, mas não comprova em conjunto proprietário documental, aceite de maturidade e data efetiva de revisão. Por isso, nenhum registro foi promovido; os dez permanecem explicitamente pendentes. Relatório: [auditoria do lote 25](../docs/evidencias/vtx-300-lote-25-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 26

O lote 26 verificou individualmente dez registros operacionais ainda pendentes após o lote 25: fluxo entre agentes, métricas da software house, redução de aprovações, handoff, triagem, hospedagem por cliente, DevOps/SRE, manutenção e evolução, supply chain e isolamento por cliente. Foram registradas evidências observadas de conteúdo e proveniência e, para cada item, a lacuna que impede promoção. Nenhum registro foi promovido; os dez permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 26](../docs/evidencias/vtx-300-lote-26-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 27

O lote 27 verificou individualmente dez registros operacionais ainda pendentes após os lotes 25 e 26: LGPD/compliance técnico, gestão de projetos, estimativas, Scrum/Kanban para agentes, LGPD por projeto, contas e acessos, medição de tokens/franquia/BYOK, sandbox local para código de IA, desenvolvimento seguro e radar de ferramentas. Conteúdo, limites declarados, proveniência e referências locais foram conferidos por registro. Nenhum foi promovido; os dez permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 27](../docs/evidencias/vtx-300-lote-27-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 28

O lote 28 verificou os sete registros operacionais restantes com curadoria pendente fora dos lotes 25–27: comunicação/Google Workspace, pagamentos, revisão periódica de ferramentas, incidentes, observabilidade, evals de agentes e auditoria de skills/regras/MCP. Conteúdo, limites, proveniência e referências locais foram conferidos individualmente. Nenhum registro foi promovido; os sete permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. Não se completou artificialmente o lote com registros de desenvolvimento. Relatório: [auditoria do lote 28](../docs/evidencias/vtx-300-lote-28-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 29

O lote 29 verificou individualmente dez registros de desenvolvimento ainda com curadoria pendente: pacote de contexto, cartão de partida, memória de projeto, versionamento de templates, onboarding de agente, orientações de agentes de IA, topologia de agentes, fluxo de projeto de agente/IA, MVP/PoC e sistema web/SaaS. Conteúdo, limites, proveniência e referências locais foram conferidos por registro. Nenhum foi promovido; os dez permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 29](../docs/evidencias/vtx-300-lote-29-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

Undécimo lote de auditoria de curadoria (VTX-300, lote 30): cinco registros de desenvolvimento — fluxo de site/landing page (PR #3), entrevista de descoberta (PR #3), API e integrações (PR #3), app mobile (PR #1 e PR #3) e engenharia de requisitos (PR #216). Conteúdo, limites, proveniência e referências locais foram verificados individualmente. Nenhum registro foi promovido; os cinco permanecem em curadoria pendente, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 30](../docs/evidencias/vtx-300-lote-30-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 31

O lote 31 verificou individualmente dez registros de desenvolvimento ainda pendentes após o lote 30: stack de referência, modelo de retrospectiva, história de usuário, relatórios, orquestração de LLM, verificação rápida, regras do Cursor e três artefatos do memory bank (README, contexto ativo e decisões). Proveniência foi confrontada com os PRs de origem; conteúdo, limites e referências locais foram verificados individualmente. Nenhum registro foi promovido; os dez permanecem em curadoria pendente, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 31](../docs/evidencias/vtx-300-lote-31-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 32

O lote 32 verificou individualmente os dez próximos registros de desenvolvimento pendentes após o lote 31: observações tipadas, padrões locais, troubleshooting, mapa de codebase, arquitetura de software, bibliotecas e recursos, catálogo de ferramentas, template de projeto, evals de ambiente e golden paths. Proveniência confrontada com os PRs #191, #13, #3, #101 e #126; conteúdo e referências locais verificados individualmente. Nenhum registro foi promovido; os dez permanecem em curadoria pendente, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 32](../docs/evidencias/vtx-300-lote-32-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 33

O lote 33 verificou individualmente os dez próximos registros de desenvolvimento pendentes após o lote 32: padrões de código, padrões de projeto/DDD, testes e qualidade, Git/CI-CD, design de APIs, modelagem de dados, frontend web, mobile, UX/UI e acessibilidade, e princípios de UX. Proveniência confrontada com os commits 26563d0, 3a1b182, 1ba8e88, 3d88030, 07dd88f, cd16906 e ec1179b; conteúdo, limites e referências locais verificados individualmente. Nenhum registro foi promovido; os dez permanecem em curadoria pendente, sem inferir maturidade, proprietário ou datas de revisão. Relatório: [auditoria do lote 33](../docs/evidencias/vtx-300-lote-33-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 34

O lote 34 verificou individualmente os nove próximos registros de desenvolvimento pendentes relativos às fichas de ferramentas: Appwrite, Firebase, Supabase, Cloudflare, Docker, GitHub Actions, Figma, Vercel e Cursor. Proveniência confrontada com os commits de origem e seus arquivos alterados; conteúdo, limites e referências locais verificados individualmente. Nenhum registro foi promovido; os nove permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. O item BIM/IFC vinculado à frente F13/piloto não foi incorporado ao lote. Relatório: [auditoria do lote 34](../docs/evidencias/vtx-300-lote-34-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — auditoria de curadoria, lote 35

O lote 35 verificou individualmente os seis próximos registros de desenvolvimento elegíveis após o lote 34: Expo/EAS, Sentry, Stripe/Mercado Pago, papéis de agentes, pesquisa de domínio e versões pinadas. Proveniência, conteúdo, limites e referências locais foram verificados individualmente. Nenhum registro foi promovido; os seis permanecem em `curadoria: pendente`, sem inferir maturidade, proprietário ou datas de revisão. Registros vinculados à frente IFC/F13, pilotos, F11 e classe operacional ficaram fora do escopo. Foi identificada divergência entre a proveniência declarada no catálogo para versões pinadas e o histórico real do arquivo; a divergência foi registrada sem alteração do catálogo. Relatório: [auditoria do lote 35](../docs/evidencias/vtx-300-lote-35-auditoria-curadoria-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — reconciliação da fila de curadoria, lote 36

O lote 36 reconciliou os 104 registros pendentes com os relatórios dos lotes 25–35: 97 têm auditoria individual anterior referenciada; um novo registro elegível, rotação de segredos, foi auditado neste lote e permanece pendente; seis foram excluídos por escopo explícito (F13/IFC/competências especializadas, pilotos Graphify/Trail-Code e F11). A matriz individual de 104 linhas e o teste de cobertura integral estão no relatório [reconciliação do lote 36](../docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md) e no CSV vinculado. Nenhum registro foi promovido; catálogo preservado em 110 registros, 104 pendentes, 6 completos e nenhum sem registro. VTX-300 permanece parcial; VTX-010 permanece parcial e fora do escopo.

### VTX-300 — retificação de proveniência, lote 37

O lote 37 corrigiu a referência de origem de `knowledge/ferramentas/versoes-pinadas.md`: o histórico confirma a criação no commit `02162b3`, a ampliação de baseline/fontes no `ae6adbd` e a atualização Python/uv.lock no `8341b60`. O SHA anteriormente citado (`f897301`, VTX-303) não altera o documento. A evidência do catálogo foi corrigida sem alterar o conteúdo-fonte ou promover curadoria; o registro permanece pendente. Relatório: [retificação do lote 37](../docs/evidencias/vtx-300-lote-37-proveniencia-versoes-pinadas-2026-12-15.md). Contagem inalterada: 110 registros, 104 pendentes, 6 completos e nenhum sem registro.

### VTX-300 — reconciliação pós-lote 37, lote 38

O lote 38 conferiu a cobertura do catálogo após a retificação do lote 37: os 104 registros pendentes continuam cobertos pela matriz do lote 36 (97 auditorias anteriores, 1 registro auditado no lote 36 e 6 exclusões explícitas), sem duplicidades ou lacunas. Nenhum novo registro elegível disjunto foi identificado; não se repetiram auditorias nem se reintroduziram itens F13/IFC, pilotos ou F11. Nenhum metadado foi promovido ou inferido; VTX-300 permanece parcial. Relatório: [reconciliação pós-lote 37](../docs/evidencias/vtx-300-lote-38-reconciliacao-pos-lote37-2026-12-15.md). ROADMAP e catálogo não alterados; produtor não mescla.

### VTX-251 — redação de origem em falhas do backup

O relatório do backup redige a URL de origem (e a variante com/sem sufixo `.git`) quando o Git falha, mantendo o resultado como falha. Regressão sintética em `tests/test_backup.py`; evidência e limites operacionais em [VTX-251 — redação de origem](../docs/evidencias/vtx-251-redacao-origem-2026-12-16.md). Ensaio local de restauração em repositório descartável executado em 2026-12-16 (perda simulada, restauração só do bundle com `-b main`, HEAD/arquivos/branch/tag conferidos, bundle corrompido recusado): evidência em [VTX-251 — ensaio de restauração](../docs/evidencias/vtx-251-ensaio-restauracao-2026-12-16.md). O ensaio externo com manifesto real, destino externo e metas de RPO/RTO (custo é A2) e o aceite operacional permanecem pendentes; VTX-251 segue parcial. Monitoramento de falhas/defasagem e inventário fora do Git em [VTX-251 — monitoramento e inventário](../docs/evidencias/vtx-251-monitoramento-inventario-2026-12-17.md); endurecimento fail-closed (SHA-256 do bundle no relatório e no `--verificar`, consistência carimbo do nome × campos, JSON estrito sem chave duplicada, link simbólico não conta como snapshot na retenção/monitoramento, manifesto sem duplicidade por caixa nem opção disfarçada) em [VTX-251 — endurecimento do monitoramento](../docs/evidencias/vtx-251-endurecimento-monitoramento-2026-12-17.md), parcial nomeada. Segundo endurecimento (bundle datado no futuro não autoriza apagar os reais na retenção, relatório gravado por temporário `O_EXCL` sem seguir link nem sobrescrever, bundle forjado com hash certo sem formato Git/refs/métricas não declara saúde) em [VTX-251 — endurecimento da evidência](../docs/evidencias/vtx-251-endurecimento-evidencia-2026-12-17.md), parcial nomeada. Terceiro endurecimento (bundle corrompido recente não autoriza apagar os reais na retenção, link aninhado/config executável/redirecionamento no espelho recusados, cronologia e RPO do relatório conferidos) em [VTX-251 — endurecimento do destino](../docs/evidencias/vtx-251-endurecimento-destino-2026-12-17.md), parcial nomeada. Follow-up da revisão do PR #731 (bundle válido de outro repositório não autoriza apagar o real na retenção, hook/`shallow`/`info/grafts` plantados no espelho recusados, duração/RTO do relatório conferidos contra o intervalo que os contém), mesma evidência, parcial nomeada. Follow-up da revisão do PR #742 (fork compartilhando um commit real não conta como snapshot; último dado recuperável posterior ao snapshot com RPO zero alerta), mesma evidência, parcial nomeada.

## Evidências de tarefas

- [VTX-202 — evidência do template de API](../docs/evidencias/vtx-202-template-api-2026-12-16.md): mapeamento dos critérios do backlog para bootstrap, OpenAPI/Zod, teste de contrato e jobs de CI.
- [VTX-203 — evidência do template de app Expo](../docs/evidencias/vtx-203-template-app-expo-2026-12-17.md): preparação parcial nomeada do esqueleto `templates/app-expo/`; demanda real de cliente e build de preview EAS em conta real seguem com Samuel/comercial.
- [VTX-203 — endurecimento do `.gitignore` do app-expo](../docs/evidencias/vtx-203-endurecimento-credenciais-2026-12-17.md): credenciais de assinatura/serviços do build de preview EAS ignoradas mecanicamente (esqueleto 1.0.1); parcial nomeada inalterada.
- [VTX-252 — endurecimento do sanitizador da varredura](../docs/evidencias/vtx-252-endurecimento-sanitizador-2026-12-17.md): relatório inválido, alvo não amarrado ao repositório declarado, clone shallow ou regra/commit fora do formato saem como erro, nunca como histórico limpo; escopo de clientes e rotação seguem com Samuel.
- [VTX-252 — supressão controlada pelo alvo na varredura](../docs/evidencias/vtx-252-supressao-alvo-2026-12-17.md): configuração só padrão fora do alvo, ignore vazio e `gitleaks:allow` ignorado; zero achados anterior só revalidado após redisparo pós-merge, escopo de clientes e rotação seguem com Samuel.
- [VTX-158 — endurecimento do contrato da página-modelo SEO](../docs/evidencias/vtx-158-endurecimento-contrato-2026-12-17.md): validador fail-closed do modelo sintético (duplicatas, URL fora de `exemplo.invalid`, dado pessoal, promessa e JSON-LD escapado recusados); parcial nomeada inalterada, nenhuma página publicada.
- [VTX-261 — endurecimento do contrato do template de proposta](../docs/evidencias/vtx-261-endurecimento-contrato-2026-12-17.md): contrato fail-closed (valor monetário/placeholder em qualquer formato, correspondência escopo/estimativa/marcos, hora pt-BR positiva); parcial nomeada, revisão do Samuel pendente.
- [VTX-154 — endurecimento da limpeza de órfãos](../docs/evidencias/vtx-154-endurecimento-limpeza-orfaos-2026-12-17.md): leitura única/cópia de snapshot e plano, comparação de chaves sem caixa, teto de 50.000.000 bytes e conjunto solicitado fixado antes da remoção; parcial nomeada, persistência/execução reais pendentes do projeto Supabase Free (Samuel).
- [VTX-154 — endurecimento da confirmação confiável](../docs/evidencias/vtx-154-endurecimento-confirmacao-2026-12-17.md): chave `service_role` só para a origem HTTPS configurada, leitura única da entrada, corpo em fluxo com teto do bucket e resposta da RPC em contrato exato; parcial nomeada, persistência/execução reais pendentes do projeto Supabase Free (Samuel).
- [VTX-154 — endurecimento da URL assinada e do adaptador Supabase](../docs/evidencias/vtx-154-endurecimento-url-assinada-2026-12-17.md): leitura única de entrada/respostas, URL HTTPS completa, relógio malformado fail-closed, bucket em padrão fechado; parcial nomeada, persistência/execução reais pendentes do projeto Supabase Free (Samuel).
- [VTX-154 — endurecimento da camada SQL](../docs/evidencias/vtx-154-endurecimento-sql-2026-12-17.md): migração aditiva com constraints de teto/MIME/chave, `search_path` fechado nas funções `SECURITY DEFINER`, trava no vínculo e follow-ups contra ambiente pré-criado divergente (constraints/grants/overload e dono/defaults/FK/política direta do Storage); parcial nomeada, migrações não aplicadas, persistência/execução reais pendentes do projeto Supabase Free (Samuel).
- [VTX-076 — segundo endurecimento fail-closed do instrumento de frequência](../docs/evidencias/vtx-076/endurecimento2-fail-closed-2026-12-17.md): tipo malformado não derruba o validador, data futura/tetos/controle/percent/NFD recusados, diretório sem `.jsonl` falha e fonte de eventos ausente sinalizada; parcial nomeada, coleta até 2027-01-13 e VTX-078/079/080 bloqueadas.
- [VTX-062 — endurecimento do validador do ambiente de nuvem](../docs/evidencias/vtx-062-endurecimento-validador-2026-12-17.md): leitura JSON estrita sem chave duplicada nem constante não JSON, teto de 64 KiB, erro sem ecoar caminho, tipos exatos e documento sem cláusula contraditória; parcial nomeada, ambiente real na conta Cursor e prova no med-hub seguem de Samuel.
- [VTX-292 — endurecimento do contrato de contas de serviço](../docs/evidencias/vtx-292-endurecimento-contrato-2026-12-17.md): varredura normalizada de cláusulas contraditórias por sentença sem sobre-bloquear prosa negada, checklist da seção 8 sem item pré-marcado e entrada/status únicos no backlog; parcial nomeada, aprovação A2 de ferramenta concreta e provisionamento/teste autorizado seguem com Samuel.
- [VTX-285 — contagem de aprovações por ato válido](../docs/evidencias/vtx-285-contagem-aprovacoes-2026-12-17.md): merge/`merged=true`, CI verde, comentário do autor e silêncio não contam; ato exige tipo permitido, quem, o_que e quando ISO 8601 UTC, veredito de quem não produziu; parcial nomeada, walkthroughs reais Cursor/VS Code seguem de Samuel (VTX-279).
- [VTX-097 — diário, symlink interno e rótulos no catálogo](../docs/evidencias/vtx-097-diario-symlink-catalogo-2026-12-17.md): diário do snapshot com data do arquivo e status válido obrigatório, link simbólico interno recusado, apelido sem domínio nu e campo curto sem controle; parcial nomeada, inclusão operacional bloqueada pela VTX-094 (Samuel).
- [VTX-147 — raiz da cópia como ponto de montagem](../docs/evidencias/vtx-147-raiz-montagem-2026-12-17.md): raiz da cópia descartável ela própria como ponto de montagem (bind mount ou outro sistema de arquivos) recusada fail-closed, cópia comum dentro de ponto de montagem permitida; parcial nomeada, imagem aprovada, agente real e VTX-279 seguem com Samuel.

### VTX-308 — ensaio sintético e rotação do token do canal de decisões

Harness de regressão sintético: `tests/test_vtx308_ensaio_canal.py`.
Runbook operacional controlado: `docs/runbooks/rotacao-token-canal-decisoes.md`.
A evidência delimita o ensaio offline e os bloqueios do E2E integrado
(VTX-305/VTX-306). O validador canônico permanece
`scripts/validar_decisoes_canal.py`; não duplicar validação.
