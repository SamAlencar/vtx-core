# Evidência VTX-232 — rota GET /api/health no template web-next (2026-12-16)

## Aceite do mestre

> GET /api/health responde 200 no template e no projeto gerado pelo
> bootstrap; o runbook deixa de dizer que a rota não existe. Rota de
> health no template, sem autenticação, com teste no CI.

Base do produtor: `main` em `025e7a14ac569f8dc908ac7854ff098c3b60895a`
(74 pendentes), conferida pela API; revisão ressincronizada com a main
vigente. A rota, o teste e o runbook já estavam na main e o status
efetivo já era `concluído` pelo diário de 2026-12-06 (PR #73 mesclado),
mas o mestre seguia defasado em `a fazer` e
`knowledge/operacao/suporte-e-sla.md` contradizia o runbook, afirmando
que o template ainda não tinha a rota e mandando o monitor apontar
para `/`. Este PR reconcilia o mestre e alinha o documento.

## O que já estava na main (verificado pela API)

- `templates/web-next/app/api/health/route.ts`: `GET` público que
  responde `{"status":"ok"}` com `Cache-Control: no-store` e
  `dynamic = "force-dynamic"`, sem ler credencial nem ambiente.
- `templates/web-next/tests/unit/api-health.test.ts`: Vitest conferindo
  200 com `status: ok`, `no-store` e `force-dynamic` (roda no CI do
  template/projeto gerado).
- `templates/web-next/docs/runbook.md`: health documentado como
  liveness que não consulta o Supabase, monitor apontando para
  `/api/health`, sem dizer que a rota não existe.

## Fechamento neste PR

- `knowledge/operacao/suporte-e-sla.md` alinhado: tabela do monitor,
  parágrafo da seção 4, exemplo da seção 6 e checklist da seção 7
  passam a tratar `GET /api/health` como a rota existente do template,
  recebida pelo projeto gerado; o monitor não aponta mais para `/`.
- `tests/test_suporte_sla.py`: novo teste de contrato da VTX-232 (rota
  pública sem credencial/ambiente, teste Vitest presente, runbook e
  suporte-e-sla coerentes e nenhum dos dois afirmando que a rota não
  existe) e o teste de projeto web gerado passa a exigir
  `app/api/health/route.ts` e `tests/unit/api-health.test.ts` no
  projeto do bootstrap.
- VTX-232 `concluído` no mestre e no diário `backlog/2026-12-16.yaml`
  (uma entrada).

## Verificação

- Produtor operou só pela API (sem executar código de clone local);
  ruff, suíte Python e Vitest rodam no CI do PR, na HEAD exata.
- ROADMAP conferido pelo gerador oficial `scripts/gerar_roadmap.py` a
  partir de arquivos obtidos pela API (mestre + diários da branch):
  saída idêntica à versionada (74 pendentes, VTX-232 fora pelo status
  efetivo), sem edição manual.

## Limites nomeados

- É liveness: não consulta o Supabase nem prova saúde de dependências;
  prontidão mais profunda é decisão do projeto.
- Monitor real em produção (conta UptimeRobot/Better Stack, URL
  registrada) é configuração de go-live do projeto, tratada na
  VTX-233; nenhum monitor, conta ou custo foi criado aqui.
- Sem A2, custo, conta, segredo, dado pessoal ou publicação.
