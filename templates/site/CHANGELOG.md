# Changelog — template site

## 1.4.0 — 2026-12-19

- Método de integração 1 PR por vez no `AGENTS.md` do esqueleto: produção em paralelo em áreas disjuntas, pacotes
  inteiros prontos sem abrir PR, só 1 PR aberto por vez por
  repositório sobre a branch principal atual, orquestrador
  controlando a vaga, revisão independente e CI verde na HEAD
  exata (decisões de Samuel em 2026-12-19; fonte canônica: SOP
  entre agentes, §4.1, no `vtx-core`).
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar a seção nova para o `AGENTS.md` do
  projeto manualmente na próxima sincronização de regras.

## 1.3.0 — 2026-12-15

- Ciclo de vida do cliente (VTX-256): `docs/suporte.md` completo (canal, SLA, severidade, manutenção técnica) e novo `docs/checklist-encerramento.md` cobrindo acessos, dados e código; ambos obrigatórios para perfil cliente no validador de contratos.
- Para projetos existentes, copiar e adaptar os documentos manualmente; nenhum projeto gerado é atualizado automaticamente.

## 1.2.0 — 2026-12-15

- Adicionado `docs/suporte.md` com contrato condicional para perfil cliente, critérios de canal, escopo, SLA e encerramento.
- Para projetos existentes, copiar e adaptar o documento manualmente; nenhum projeto gerado é atualizado automaticamente.
