import { describe, expect, it } from "vitest";
import type { SupabaseClient } from "@supabase/supabase-js";
import {
  ErroSessaoAlheia,
  repositorioSessoesEmMemoria,
  repositorioSessoesSupabase,
  type RepositorioSessoes,
} from "@/src/agentes/memoria";

const A = "11111111-1111-4111-8111-111111111111";
const B = "22222222-2222-4222-8222-222222222222";
const S = "55555555-5555-4555-8555-555555555555";

type Msg = { execucao_id: string; usuario_id: string; ordem: number; papel: string; texto: string };

/**
 * Cliente falso com o mesmo contrato do PostgREST para o que o repositório usa:
 * rpc("memoria_anexar") com a regra do dono, e from().select().eq().eq() com
 * maybeSingle() ou order().limit(). O RLS real é provado em
 * scripts/teste-rls-memoria.sh (cluster Postgres temporário).
 */
function clienteFalso() {
  const sessoes = new Map<string, { usuario_id: string; agente: string }>();
  const mensagens: Msg[] = [];
  const rpc = async (nome: string, a: Record<string, unknown>) => {
    if (nome !== "memoria_anexar") {
      return { data: null, error: { message: `rpc desconhecida ${nome}` } };
    }
    const id = a.p_execucao_id as string;
    const dono = a.p_usuario_id as string;
    if (!sessoes.has(id)) {
      sessoes.set(id, { usuario_id: dono, agente: a.p_agente as string });
    }
    if (sessoes.get(id)!.usuario_id !== dono) {
      return { data: null, error: { message: `sessão ${id} não pertence ao usuário` } };
    }
    let ultima = mensagens.filter((m) => m.execucao_id === id).length;
    for (const m of a.p_mensagens as Array<{ papel: string; texto: string }>) {
      ultima += 1;
      mensagens.push({ execucao_id: id, usuario_id: dono, ordem: ultima, ...m });
    }
    return { data: ultima, error: null };
  };
  const from = (tabela: string) => {
    const filtros: Record<string, string> = {};
    let desc = false;
    let lim = Infinity;
    const linhas = () =>
      tabela === "execucoes_agente"
        ? [...sessoes].map(([id, s]) => ({ id, ...s }))
        : mensagens.slice();
    const filtradas = () =>
      linhas().filter((l) =>
        Object.entries(filtros).every(([k, v]) => (l as Record<string, unknown>)[k] === v),
      );
    const q = {
      select: () => q,
      eq: (k: string, v: string) => {
        filtros[k] = v;
        return q;
      },
      order: (_k: string, o: { ascending: boolean }) => {
        desc = !o.ascending;
        return q;
      },
      limit: async (n: number) => {
        lim = n;
        const r = (filtradas() as Msg[]).sort((x, y) => (desc ? y.ordem - x.ordem : x.ordem - y.ordem));
        return { data: r.slice(0, lim), error: null };
      },
      maybeSingle: async () => ({ data: filtradas()[0] ?? null, error: null }),
    };
    return q;
  };
  return { rpc, from } as unknown as SupabaseClient;
}

const casos: Array<[string, () => RepositorioSessoes]> = [
  ["memória", () => repositorioSessoesEmMemoria()],
  ["supabase (cliente falso)", () => repositorioSessoesSupabase(clienteFalso())],
];

describe.each(casos)("memória de sessão: %s", (_nome, criar) => {
  it("retomar a sessão recupera as mensagens anteriores em ordem", async () => {
    const repo = criar();
    expect(
      await repo.anexar(S, A, "exemplo", [
        { papel: "usuario", texto: "oi" },
        { papel: "assistente", texto: "olá" },
      ]),
    ).toBe(2);
    expect(await repo.anexar(S, A, "exemplo", [{ papel: "usuario", texto: "e agora?" }])).toBe(3);
    const s = await repo.carregar(S, A);
    expect(s).toEqual({
      id: S,
      agente: "exemplo",
      mensagens: [
        { papel: "usuario", texto: "oi" },
        { papel: "assistente", texto: "olá" },
        { papel: "usuario", texto: "e agora?" },
      ],
    });
  });

  it("o usuário B não lê a sessão do A (null, sem vazar existência)", async () => {
    const repo = criar();
    await repo.anexar(S, A, "exemplo", [{ papel: "usuario", texto: "segredo" }]);
    expect(await repo.carregar(S, B)).toBeNull();
    expect(await repo.carregar("99999999-9999-4999-8999-999999999999", A)).toBeNull();
  });

  it("o usuário B não anexa na sessão do A", async () => {
    const repo = criar();
    await repo.anexar(S, A, "exemplo", [{ papel: "usuario", texto: "oi" }]);
    await expect(
      repo.anexar(S, B, "exemplo", [{ papel: "usuario", texto: "intruso" }]),
    ).rejects.toBeInstanceOf(ErroSessaoAlheia);
    expect((await repo.carregar(S, A))?.mensagens).toHaveLength(1);
  });

  it("carregar devolve só as últimas `limite` mensagens, em ordem", async () => {
    const repo = criar();
    await repo.anexar(
      S,
      A,
      "exemplo",
      Array.from({ length: 5 }, (_, i) => ({ papel: "usuario" as const, texto: `m${i + 1}` })),
    );
    const s = await repo.carregar(S, A, 2);
    expect(s?.mensagens.map((m) => m.texto)).toEqual(["m4", "m5"]);
  });
});
