// VTX-220: Edge Function (Deno) que dispara o worker de jobs de agente.
// Agende com Supabase Cron (pg_cron + pg_net), por exemplo a cada minuto.
// O agente roda na rota do app (mesmo harness, modelo e tools); esta função
// só chama POST /api/agentes/jobs/processar com o token do worker.
// Segredos (no painel do Supabase, nunca no git): APP_URL, JOBS_WORKER_TOKEN.
// Fora do tsc e do eslint do Next (runtime Deno).

Deno.serve(async () => {
  const appUrl = Deno.env.get("APP_URL");
  const token = Deno.env.get("JOBS_WORKER_TOKEN");
  if (!appUrl || !token) {
    return new Response(
      JSON.stringify({ erro: "APP_URL ou JOBS_WORKER_TOKEN ausente" }),
      { status: 500 },
    );
  }
  const r = await fetch(new URL("/api/agentes/jobs/processar", appUrl), {
    method: "POST",
    headers: { authorization: `Bearer ${token}` },
    signal: AbortSignal.timeout(55_000),
  });
  return new Response(await r.text(), {
    status: r.status,
    headers: { "content-type": "application/json" },
  });
});
