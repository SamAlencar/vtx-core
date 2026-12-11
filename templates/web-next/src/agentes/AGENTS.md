# AGENTS.md — agentes

Orquestração de agente: prompts, tools, harness e memória.

## Pode

- `src/agentes/prompts/`: texto de prompt, nunca regra de negócio.
- `src/agentes/tools/`: schema Zod e chamada a `src/dominio/`.
- `src/agentes/harness/`: único lugar que importa o SDK de modelo.
- `src/agentes/memoria/`: sessão e histórico (VTX-216). `RepositorioSessoes` em `sessao.ts` (memória) e `sessao-supabase.ts` (service_role, RPC `memoria_anexar`); tabelas `execucoes_agente` e `mensagens_agente` com RLS de leitura por usuário em `supabase/migrations/20261204000000_memoria_sessao.sql`. `carregar` devolve só as últimas 50 mensagens por padrão. Prova ao vivo: `scripts/teste-rls-memoria.sh`.
- `src/agentes/memoria/acoes.ts`: ações pendentes de tool crítica (`critica: true`), aprovadas ou rejeitadas em `app/api/agentes/acoes/[id]/aprovar/` e `.../rejeitar/` (VTX-213). Escrita no banco só no servidor; a leitura autenticada é SELECT por coluna (sem `contexto_retomada`), com a view `acoes_pendentes_leitura` como superfície. O repositório Supabase é `acoes-supabase.ts` (VTX-230), ligado em `acoes-padrao.ts` via service_role; sem a chave, o padrão cai em memória (falha segura). Quem cria a ação (harness/`executarAgente`) precisa usar o mesmo repositório das rotas de aprovar/rejeitar (`repositorioAcoesPadrao` ou a mesma instância injetada); senão a aprovação responde 404.
- `src/agentes/jobs/`: execução longa assíncrona (VTX-220). `POST /api/agentes/jobs` enfileira e responde 202 com `job_id`; a UI consulta `GET /api/agentes/jobs/[id]` (ou lê `jobs_agente` pelo Supabase, RLS só do dono). A Edge Function `supabase/functions/disparar-worker-agente` (Supabase Cron) chama `POST /api/agentes/jobs/processar` com `JOBS_WORKER_TOKEN`; o agente roda no app, com o mesmo harness. Job que pede tool crítica falha: aprovação continua síncrona. Erro interno não vai para o job, só para o log.
- `src/agentes/jobs/` (VTX-235): job preso em `processando` (worker caiu) é retomado pela próxima chamada de `jobs_reivindicar` quando `iniciado_em` tem mais de 2 × `AGENT_TIMEOUT_MS`; na 3ª tentativa abandonada vira `falhou` com `TIMEOUT: job abandonado`. `jobs_concluir` recebe a tentativa e recusa conclusão atrasada de tentativa antiga. `POST /api/agentes/jobs` responde 429 (`LIMITE_JOBS_PENDENTES`) quando o usuário já tem 5 jobs `pendente` ou `processando`. Migração: `supabase/migrations/20261211000000_jobs_recuperar_presos.sql`.

## Não pode

- Importar o SDK de modelo fora de `src/agentes/harness/`.
- Colocar regra de negócio no prompt ou na tool; a tool delega a `src/dominio/`.
- `src/dominio/` importar esta pasta (veja `src/dominio/AGENTS.md`).

A fronteira é imposta pelo ESLint (`eslint.config.mjs`).

A referência em `/assistente` só responde com `AGENT_MODELO_FALSO=1` (nunca em produção). A rota `POST /api/agentes/[agente]` exige usuário autenticado e limita 20 chamadas por usuário por minuto (VTX-226); sem token só passa no modo demo local (modelo falso, fora de produção), usado pela tela `/assistente`. O provedor real entra em `servicos/exemplo.ts`, com o SDK só neste `harness/`.
