import { describe, expect, it } from "vitest";
import { saidaAssistente } from "@/src/agentes/contrato";
import {
  modeloFalsoSomar,
  modeloGravado,
} from "@/src/agentes/harness/modelo-falso";
import {
  jobDaLinha,
  processarProximo,
  repositorioJobsEmMemoria,
  type ExecutorJob,
} from "@/src/agentes/jobs";
import {
  criarGetJob,
  criarPostJob,
  criarPostProcessar,
} from "@/src/agentes/rotas/jobs";
import { executarExemplo } from "@/src/agentes/servicos/exemplo";
import { entradaAssistente } from "@/src/agentes/contrato";

const ANA = {
  id: "00000000-0000-4000-8000-0000000000a1",
  email: "ana@exemplo.com",
};
const BIA = {
  id: "00000000-0000-4000-8000-0000000000b2",
  email: "bia@exemplo.com",
};

const comModeloFalso: Record<string, ExecutorJob> = {
  exemplo: (e) =>
    executarExemplo({
      objetivo: entradaAssistente.parse(e).objetivo,
      modelo: modeloFalsoSomar(),
    }),
};

function montar(token = "tk-worker") {
  const repositorio = repositorioJobsEmMemoria();
  let quem: typeof ANA | null = ANA;
  const autenticar = async () => quem;
  return {
    repositorio,
    como: (u: typeof ANA | null) => {
      quem = u;
    },
    post: criarPostJob({ autenticar, repositorio }),
    get: criarGetJob({ autenticar, repositorio }),
    processar: criarPostProcessar({
      repositorio,
      executores: comModeloFalso,
      tokenWorker: token,
    }),
  };
}

const json = (b: unknown) =>
  new Request("http://x/api/agentes/jobs", {
    method: "POST",
    body: JSON.stringify(b),
  });
const ctx = (id: string) => ({ params: Promise.resolve({ id }) });
const worker = (token?: string) =>
  new Request("http://x/api/agentes/jobs/processar", {
    method: "POST",
    headers: token ? { authorization: `Bearer ${token}` } : {},
  });

describe("jobs de agente (VTX-220)", () => {
  it("aceite: cria o job, o worker processa com modelo falso e o status vai de pendente a concluido", async () => {
    const t = montar();
    const criado = await t.post(
      json({ agente: "exemplo", objetivo: "some 1 e 2" }),
    );
    expect(criado.status).toBe(202);
    const { job_id, status } = (await criado.json()) as {
      job_id: string;
      status: string;
    };
    expect(status).toBe("pendente");

    const antes = (await (
      await t.get(new Request("http://x"), ctx(job_id))
    ).json()) as { status: string };
    expect(antes.status).toBe("pendente");

    const r = await t.processar(worker("tk-worker"));
    expect(r.status).toBe(200);
    expect(await r.json()).toEqual({
      processados: [{ job_id, status: "concluido" }],
    });

    const depois = (await (
      await t.get(new Request("http://x"), ctx(job_id))
    ).json()) as {
      status: string;
      resultado: unknown;
    };
    expect(depois.status).toBe("concluido");
    const resultado = saidaAssistente.parse(depois.resultado);
    expect(resultado.dados).toEqual({ total: 3 });
    expect(resultado.toolsChamadas).toContain("somar");
  });

  it("outro usuário não vê o job (404) e sem sessão é 401", async () => {
    const t = montar();
    const { job_id } = (await (
      await t.post(json({ agente: "exemplo", objetivo: "x" }))
    ).json()) as {
      job_id: string;
    };
    t.como(BIA);
    expect((await t.get(new Request("http://x"), ctx(job_id))).status).toBe(
      404,
    );
    t.como(null);
    expect((await t.get(new Request("http://x"), ctx(job_id))).status).toBe(
      401,
    );
    expect(
      (await t.post(json({ agente: "exemplo", objetivo: "x" }))).status,
    ).toBe(401);
  });

  it("entrada fora do contrato é 422 e não enfileira", async () => {
    const t = montar();
    expect(
      (await t.post(json({ agente: "desconhecido", objetivo: "x" }))).status,
    ).toBe(422);
    expect((await t.post(json({ agente: "exemplo" }))).status).toBe(422);
    expect(
      await t.repositorio.reivindicar(new Date().toISOString()),
    ).toBeNull();
  });

  it("rota do worker exige o token e fica desligada sem ele", async () => {
    const t = montar();
    expect((await t.processar(worker())).status).toBe(401);
    expect((await t.processar(worker("errado"))).status).toBe(401);
    const desligado = criarPostProcessar({
      repositorio: t.repositorio,
      tokenWorker: "",
    });
    expect((await desligado(worker("tk-worker"))).status).toBe(503);
  });

  it("orçamento de tempo: não reivindica job novo que não caberia antes do corte", async () => {
    const repositorio = repositorioJobsEmMemoria();
    for (const id of ["o1", "o2", "o3"]) {
      await repositorio.criar({
        id,
        usuario_id: ANA.id,
        agente: "exemplo",
        entrada: { objetivo: "some 1 e 2" },
      });
    }
    let relogio = 0;
    const lento: Record<string, ExecutorJob> = {
      exemplo: async (e) => {
        relogio += 20_000; // cada job leva 20 s
        return comModeloFalso.exemplo(e);
      },
    };
    const processar = criarPostProcessar({
      repositorio,
      executores: lento,
      tokenWorker: "tk",
      orcamentoMs: 45_000,
      timeoutJobMs: 30_000,
      agoraMs: () => relogio,
    });
    const r = (await (await processar(worker("tk"))).json()) as {
      processados: unknown[];
    };
    // 0 + 30 s cabe; depois de 20 s, 20 + 30 > 45: para e deixa o resto pendente.
    expect(r.processados).toHaveLength(1);
    expect((await repositorio.buscar("o2", ANA.id))?.status).toBe("pendente");
    expect((await repositorio.buscar("o3", ANA.id))?.status).toBe("pendente");
  });

  it("orçamento de tempo: jobs rápidos seguem até o teto de 5 por chamada", async () => {
    const repositorio = repositorioJobsEmMemoria();
    for (let i = 0; i < 7; i += 1) {
      await repositorio.criar({
        id: `r${i}`,
        usuario_id: ANA.id,
        agente: "exemplo",
        entrada: { objetivo: "some 1 e 2" },
      });
    }
    const processar = criarPostProcessar({
      repositorio,
      executores: comModeloFalso,
      tokenWorker: "tk",
      orcamentoMs: 45_000,
      timeoutJobMs: 30_000,
      agoraMs: () => 0,
    });
    const r = (await (await processar(worker("tk"))).json()) as {
      processados: unknown[];
    };
    expect(r.processados).toHaveLength(5);
  });

  it("AGENT_TIMEOUT_MS maior que o orçamento: 503 e nenhum job fica em processando", async () => {
    const repositorio = repositorioJobsEmMemoria();
    await repositorio.criar({
      id: "x1",
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: { objetivo: "some 1 e 2" },
    });
    const processar = criarPostProcessar({
      repositorio,
      executores: comModeloFalso,
      tokenWorker: "tk",
      orcamentoMs: 45_000,
      timeoutJobMs: 60_000,
    });
    expect((await processar(worker("tk"))).status).toBe(503);
    expect((await repositorio.buscar("x1", ANA.id))?.status).toBe("pendente");
  });

  it("a rota do worker exporta maxDuration acima do orçamento e do corte da Edge Function", async () => {
    const rota = await import("@/app/api/agentes/jobs/processar/route");
    const { ORCAMENTO_WORKER_MS } = await import("@/src/agentes/rotas/jobs");
    expect(rota.maxDuration * 1000).toBeGreaterThan(55_000);
    expect(ORCAMENTO_WORKER_MS).toBeLessThan(55_000);
  });

  it("resultado fora do schema vira falhou, sem gravar o resultado", async () => {
    const repositorio = repositorioJobsEmMemoria();
    await repositorio.criar({
      id: "j1",
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: { objetivo: "x" },
    });
    const job = await processarProximo({
      repositorio,
      executores: {
        exemplo: (e) =>
          executarExemplo({
            objetivo: entradaAssistente.parse(e).objetivo,
            modelo: modeloGravado([
              { tipo: "texto", texto: '{"total":"três"}' },
            ]),
          }),
      },
    });
    expect(job?.status).toBe("falhou");
    expect(job?.resultado).toBeUndefined();
    expect(job?.erro).toBe("ERRO_INTERNO: falha ao executar o job");
  });

  it("erro inesperado não vaza detalhe interno no job", async () => {
    const repositorio = repositorioJobsEmMemoria();
    await repositorio.criar({
      id: "j2",
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: { objetivo: "x" },
    });
    const job = await processarProximo({
      repositorio,
      executores: {
        exemplo: async () => {
          throw new Error("senha=123 conexão recusada");
        },
      },
    });
    expect(job?.status).toBe("falhou");
    expect(job?.erro).toBe("ERRO_INTERNO: falha ao executar o job");
  });

  it("um job reivindicado não é pego de novo e a fila segue a ordem de criação", async () => {
    let n = 0;
    const repositorio = repositorioJobsEmMemoria(
      () => new Date(Date.UTC(2026, 11, 4, 12, 0, n++)),
    );
    await repositorio.criar({
      id: "a",
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: {},
    });
    await repositorio.criar({
      id: "b",
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: {},
    });
    const em = new Date().toISOString();
    expect((await repositorio.reivindicar(em))?.id).toBe("a");
    expect((await repositorio.reivindicar(em))?.id).toBe("b");
    expect(await repositorio.reivindicar(em)).toBeNull();
    await expect(
      repositorio.concluir("x", { status: "concluido", resultado: {} }),
    ).rejects.toThrow();
  });

  it("jobDaLinha trata o composto nulo da RPC como fila vazia", () => {
    expect(jobDaLinha(null)).toBeNull();
    expect(jobDaLinha({ id: null, status: null })).toBeNull();
    expect(
      jobDaLinha({
        id: "j",
        usuario_id: ANA.id,
        agente: "exemplo",
        entrada: {},
        status: "pendente",
        tentativas: 0,
        criado_em: "t",
      })?.id,
    ).toBe("j");
  });
});

describe("jobs presos em processando (VTX-235)", () => {
  const T0 = Date.UTC(2026, 11, 11, 12, 0, 0);
  const iso = (ms: number) => new Date(ms).toISOString();

  async function preso(
    repositorio: ReturnType<typeof repositorioJobsEmMemoria>,
    id: string,
    vezes = 1,
  ) {
    await repositorio.criar({
      id,
      usuario_id: ANA.id,
      agente: "exemplo",
      entrada: { objetivo: "some 1 e 2" },
    });
    // Cada tentativa começa 120 s depois da anterior, então a anterior já está abandonada.
    for (let i = 0; i < vezes; i += 1) {
      const t = T0 + i * 120_000;
      await repositorio.reivindicar(iso(t), {
        abandonadoAntes: iso(t - 60_000),
        maxTentativas: 3,
      });
    }
  }

  it("aceite: job em processando com iniciado_em velho volta a ser processado", async () => {
    const repositorio = repositorioJobsEmMemoria(() => new Date(T0));
    await preso(repositorio, "p1");
    expect((await repositorio.buscar("p1", ANA.id))?.status).toBe(
      "processando",
    );

    // 2 × AGENT_TIMEOUT_MS (30 s) depois, o worker seguinte retoma o job.
    const depois = T0 + 2 * 30_000 + 1_000;
    const job = await processarProximo({
      repositorio,
      executores: comModeloFalso,
      agora: () => new Date(depois),
      timeoutJobMs: 30_000,
    });
    expect(job?.id).toBe("p1");
    expect(job?.status).toBe("concluido");
    expect(job?.tentativas).toBe(2);
  });

  it("job em processando ainda dentro do prazo não é retomado", async () => {
    const repositorio = repositorioJobsEmMemoria(() => new Date(T0));
    await preso(repositorio, "p2");
    const job = await processarProximo({
      repositorio,
      executores: comModeloFalso,
      agora: () => new Date(T0 + 50_000),
      timeoutJobMs: 30_000,
    });
    expect(job).toBeNull();
    expect((await repositorio.buscar("p2", ANA.id))?.tentativas).toBe(1);
  });

  it("aceite: job abandonado acima do teto de tentativas vira falhou", async () => {
    const repositorio = repositorioJobsEmMemoria(() => new Date(T0));
    await preso(repositorio, "p3", 3);
    expect((await repositorio.buscar("p3", ANA.id))?.tentativas).toBe(3);
    const job = await processarProximo({
      repositorio,
      executores: comModeloFalso,
      agora: () => new Date(T0 + 2 * 120_000 + 120_000),
      timeoutJobMs: 30_000,
    });
    expect(job).toBeNull();
    const fim = await repositorio.buscar("p3", ANA.id);
    expect(fim?.status).toBe("falhou");
    expect(fim?.erro).toBe("TIMEOUT: job abandonado");
  });

  it("conclusão de uma tentativa antiga não sobrescreve a retomada", async () => {
    const repositorio = repositorioJobsEmMemoria(() => new Date(T0));
    await preso(repositorio, "p4");
    const retomado = await repositorio.reivindicar(iso(T0 + 120_000), {
      abandonadoAntes: iso(T0 + 60_000),
      maxTentativas: 3,
    });
    expect(retomado?.tentativas).toBe(2);
    await expect(
      repositorio.concluir("p4", { status: "concluido", resultado: {} }, 1),
    ).rejects.toThrow();
    expect((await repositorio.buscar("p4", ANA.id))?.status).toBe(
      "processando",
    );
    const fim = await repositorio.concluir(
      "p4",
      { status: "concluido", resultado: { ok: true } },
      2,
    );
    expect(fim.status).toBe("concluido");
  });

  it("aceite: usuário acima do teto de jobs em aberto recebe 429; outro usuário segue", async () => {
    const t = montar();
    for (let i = 0; i < 5; i += 1) {
      expect(
        (await t.post(json({ agente: "exemplo", objetivo: "x" }))).status,
      ).toBe(202);
    }
    const sexto = await t.post(json({ agente: "exemplo", objetivo: "x" }));
    expect(sexto.status).toBe(429);
    const corpo = (await sexto.json()) as { codigo?: string; status: number };
    expect(corpo.codigo).toBe("LIMITE_JOBS_PENDENTES");
    expect(corpo.status).toBe(429);

    t.como(BIA);
    expect(
      (await t.post(json({ agente: "exemplo", objetivo: "x" }))).status,
    ).toBe(202);

    // Um job concluído libera vaga para a Ana.
    t.como(ANA);
    await t.processar(worker("tk-worker"));
    expect(
      (await t.post(json({ agente: "exemplo", objetivo: "x" }))).status,
    ).toBe(202);
  });
});
