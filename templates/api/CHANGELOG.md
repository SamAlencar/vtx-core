# Changelog — template api

## 1.9.0 — 2026-12-15

- Ciclo de vida do cliente (VTX-256): `docs/suporte.md` completo (canal, SLA, severidade, manutenção técnica) e novo `docs/checklist-encerramento.md` cobrindo acessos, dados e código; ambos obrigatórios para perfil cliente no validador de contratos.
- Para projetos existentes, copiar e adaptar os documentos manualmente; nenhum projeto gerado é atualizado automaticamente.

## 1.8.0 — 2026-12-15

- Adicionado adaptador Supabase Storage para membership/RLS, reserva/liberação e download assinado com cliente privilegiado isolado. Upload assinado permanece fail-closed: a validade fixa de 2 horas do Supabase excede o teto de 10 minutos da orquestração; testes sintéticos e evidência registram o bloqueio. Conexão e persistência reais permanecem pendentes.

## 1.7.0 — 2026-12-15

- Adicionada configuração Supabase local e ensaio pgTAP para o contrato de armazenamento VTX-154: tabelas, RLS forçada, bucket privado, políticas e privilégios das RPCs. A execução PostgreSQL real permanece pendente.

## 1.6.0 — 2026-12-15

- Normalizada a falha ao ler propriedades `error`/`data` de envelopes RPC não-JSON (getters/proxies), com testes mockados e sem expor exceções internas.

## 1.5.0 — 2026-12-15

- Rejeitada resposta RPC nula ou não-objeto no adaptador de expiração, com erro controlado e testes mockados.

## 1.4.0 — 2026-12-15

- Adicionado adaptador server-side injetável para chamar a RPC de expiração limitada de reservas, com validação de limite e resposta. Sem cliente Supabase, agendamento ou execução automática.

## 1.3.0 — 2026-12-15

- Adicionada migração preparatória para expiração limitada de reservas pendentes em lotes, com teste estrutural dedicado. Aplicação e validação PostgreSQL permanecem pendentes em ambiente dev autorizado.

## 1.2.0 — 2026-12-15

- Adicionado `docs/suporte.md` com contrato condicional para perfil cliente, critérios de canal, escopo, SLA e encerramento.
- Para projetos existentes, copiar e adaptar o documento manualmente; nenhum projeto gerado é atualizado automaticamente.
