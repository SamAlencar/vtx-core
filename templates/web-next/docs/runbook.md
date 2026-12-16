# Runbook — __NOME_DO_PROJETO__

Operação, preview e resposta a incidente (DevOps/SRE).

## SLA técnico

Valores iniciais da VTX; o contrato do cliente pode apertar, nunca afrouxar sem A2. Horas são de *esforço de agente + revisão*, não de relógio corrido 24×7. A 1ª resposta confirma recebimento, severidade e próximo passo; não é o prazo de correção.

| Nível | Tempo de 1ª resposta (compromisso com o cliente) | Horas incluídas / mês |
|---|---|---|
| **Essencial** | SEV1: 4 h úteis · SEV2: 1 dia útil · SEV3: 3 dias úteis | 4 h |
| **Evolução** | Mesmos tempos do Essencial | 12 h |

**Nível deste projeto:** Essencial (4 h/mês) / Evolução (12 h/mês) — _marcar um_.

Esses prazos são o **compromisso contratual de 1ª resposta**. A **meta interna de mitigação** da equipe (DevOps/SRE) é outra e mais apertada: SEV1 imediato, SEV2 em ≤ 1 h, SEV3 no próximo ciclo. A equipe tenta a meta interna primeiro; o compromisso com o cliente nunca é mais folgado que o contratado.

Fonte da VTX (opcional; está no repositório `SamAlencar/vtx-core`, não neste repo): `knowledge/operacao/suporte-e-sla.md` (compromisso contratual) e `knowledge/operacao/devops-sre.md` (meta interna e aviso ao Samuel).

## Preview em hospedagem gratuita com uso comercial permitido

O padrão para site ou app de cliente é **Cloudflare Pages** (plano Free). A Cloudflare não tem a cláusula "não comercial" do Vercel Hobby. Limites do Free (conferidos na base VTX em 31/10/2026): 500 builds/mês, 1 build por vez, 20 min por build. Cliente crítico avalia o Pro (A2).

Como publicar um preview:

1. Repositório no GitHub do cliente (não no vtx-core).
2. No painel da Cloudflare: Workers & Pages → criar projeto a partir do repositório.
3. Build: `npm ci && npm run build`. Diretório de saída: `.next` se usar o adaptador OpenNext / `@cloudflare/next-on-pages`; siga o guia atual do adaptador no primeiro deploy (A1, registrar no ADR).
4. Variáveis de ambiente (URL e chave anônima do Supabase) só no painel, nunca no git.
5. Publicar produção é A2.

**Vercel:** o stack Next.js roda bem lá, mas o plano Hobby é só para uso interno não comercial. Site de cliente ou qualquer uso ligado a receita exige Vercel Pro, que é A2. Até essa aprovação, não use Vercel para este projeto.

GitHub Pages serve página estática; este template é Next.js, então não é o padrão.

## Dependências e npm audit

- Antes de cada entrega: `npm audit --omit=dev` sem alerta, ou alerta registrado aqui com motivo e prazo.
- **Override do postcss (VTX-208):** o Next 15 fixa `postcss@8.4.31` (GHSA-qx2v-qp2m-jg93 e correlatos). O `package.json` tem `"overrides": {"next": {"postcss": "$postcss"}}`, que faz o Next usar o `postcss` de topo (mesma major 8). Retirar quando `npm view next@<versão em uso> dependencies.postcss` for ≥ 8.5.23; ao retirar, apagar `node_modules/next/node_modules/postcss` do lock antes do `npm install`.
- Subir o Next de major (ex.: 16) é decisão do Arquiteto com ADR, não correção de audit.

## Saúde, monitor e logs

- **Health:** `GET /api/health` responde **200** com `{"status":"ok"}`, sem autenticação e sem cache (`app/api/health/route.ts`). É liveness: não consulta o Supabase. O monitor aponta para essa rota.
- **Monitor gratuito:** um monitor HTTP só, em `/api/health`, alerta por e-mail (sem SMS, que é pago). Padrão: UptimeRobot Free (50 monitores, intervalo de 5 min, uso comercial permitido segundo [a página de preços](https://uptimerobot.com/pricing/), conferida em 06/12/2026). Alternativa: Better Stack Free (10 monitores, checagem a cada 3 min, [doc](https://betterstack.com/docs/uptime/check-frequency/)). Plano pago é A2.
- **Registro versionado:** [`ops/monitor.json`](../ops/monitor.json). O teste `tests/unit/monitor.test.ts` barra intervalo abaixo do free, alerta que não seja e-mail e monitor registrado sem URL pública, e-mail e data.
- **Configurar no go-live** (junto com o deploy de produção, que é A2):
  1. Entrar no provedor com a conta da VTX ou do cliente (plano free, sem cartão).
  2. Criar monitor HTTP(s) para `<url_publica>/api/health`, esperando 200, no intervalo de `intervalo_minutos`.
  3. Alerta: só o e-mail do canal de suporte abaixo.
  4. Abrir `<url_publica>/api/health` e conferir `{"status":"ok"}`; no painel, o monitor fica "Up".
  5. Preencher em `ops/monitor.json`: `url_publica`, `alerta.destino`, `url_do_monitor` (página do monitor ou status page) e `configurado_em` (AAAA-MM-DD); rodar `npm test` e commitar.
- Logs do preview Cloudflare: painel Pages/Workers (retenção curta no Free).

## Canal de suporte

- **Entrada:** e-mail `suporte+__NOME_DO_PROJETO__@…` *ou* formulário do projeto (um canal só).
- **Triagem:** agente classifica Sev e tipo; 1ª resposta no prazo da tabela de SLA acima.

## Rollback

Republicar o deploy anterior no painel da Cloudflare (ou o commit anterior no branch de produção).

## Incidentes

| Sev | Ação imediata | Avisar Samuel | A2? |
|---|---|---|---|
| SEV1 | Rollback ou desligar flag | na hora | Depois do mitigar, se envolver dados/cobrança/cliente |
| SEV2 | Corrigir ou workaround; registrar no ticket | no mesmo dia | Comunicação externa e gasto |
| SEV3 | Backlog ou resposta no canal | relatório semanal | — |

SEV1 e SEV2 geram postmortem curto em até 5 dias úteis em `docs/postmortems/AAAA-MM-DD-titulo.md` neste repositório (modelo: [0000-modelo.md](postmortems/0000-modelo.md)). Apagar dados, cobrança, falar com o cliente ou plano pago continuam A2.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
justificativa: "Operação ainda não iniciada; instruções serão revistas antes do go-live."
responsavel: "DevOps/SRE"
evidencia: "Critérios de ativação e operação serão conferidos no primeiro go-live."
gate: "Revisar e aprovar o runbook antes de habilitar ambiente operacional."
-->
