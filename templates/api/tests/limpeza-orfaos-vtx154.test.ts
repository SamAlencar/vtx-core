import { describe, expect, it, vi } from "vitest";
import {
  executarLimpezaOrfaos,
  LIMITE_MAXIMO_LIMPEZA_ORFAOS,
  planejarLimpezaOrfaos,
  RETENCAO_MINIMA_ORFAO_MS,
  RETENCAO_PADRAO_ORFAO_MS,
  TAMANHO_MAXIMO_OBJETO_BYTES,
  type DependenciasLimpezaOrfaos,
  type ObjetoFisicoInventario,
  type ReservaInventario,
} from "../src/armazenamento/limpeza-orfaos.ts";

const PROJETO = "11111111-1111-4111-8111-111111111111";
const AGORA = 1_800_000_000_000;
const DIA = 24 * 60 * 60 * 1_000;

function chave(n: number): string {
  return `${PROJETO}/22222222-2222-4222-8222-${String(n).padStart(12, "0")}`;
}

function fisico(
  n: number,
  idadeMs: number,
  tamanhoBytes = 10,
): ObjetoFisicoInventario {
  return { chave: chave(n), atualizadoEmMs: AGORA - idadeMs, tamanhoBytes };
}

function reserva(
  n: number,
  status: ReservaInventario["status"],
  expiraEmMs: number,
): ReservaInventario {
  return { chave: chave(n), status, expiraEmMs };
}

describe("planejamento de limpeza de órfãos VTX-154", () => {
  it("candidata só órfão vencido, sem metadado e sem reserva viva", () => {
    const plano = planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA, 30), fisico(2, 2 * DIA), fisico(3, 2 * DIA)],
      [chave(2)],
      [reserva(3, "released", AGORA - DIA)],
      { agoraMs: AGORA },
    );
    expect(plano.candidatos.map((c) => c.chave)).toEqual([chave(1), chave(3)]);
    expect(plano.bytesCandidatos).toBe(40);
    expect(plano.retidos).toEqual([
      { chave: chave(2), motivo: "metadado_logico_presente" },
    ]);
    expect(plano.truncado).toBe(false);
  });

  it("retém reserva pendente válida e reserva confirmada", () => {
    const plano = planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA), fisico(2, 2 * DIA), fisico(3, 2 * DIA)],
      [],
      [
        reserva(1, "pending", AGORA + 60_000),
        reserva(2, "committed", AGORA - DIA),
        reserva(3, "pending", AGORA - 1),
      ],
      { agoraMs: AGORA },
    );
    expect(plano.candidatos.map((c) => c.chave)).toEqual([chave(3)]);
    expect(plano.retidos).toEqual([
      { chave: chave(1), motivo: "reserva_pendente_valida" },
      { chave: chave(2), motivo: "reserva_confirmada" },
    ]);
  });

  it("nunca candidata chave fora do padrão nem objeto dentro da retenção", () => {
    const plano = planejarLimpezaOrfaos(
      [
        {
          chave: "pasta/arquivo.txt",
          atualizadoEmMs: AGORA - 30 * DIA,
          tamanhoBytes: 1,
        },
        fisico(1, RETENCAO_PADRAO_ORFAO_MS - 1),
        fisico(2, RETENCAO_PADRAO_ORFAO_MS),
      ],
      [],
      [],
      { agoraMs: AGORA },
    );
    expect(plano.candidatos.map((c) => c.chave)).toEqual([chave(2)]);
    expect(plano.retidos).toEqual([
      { chave: chave(1), motivo: "retencao_nao_vencida" },
      { chave: "pasta/arquivo.txt", motivo: "chave_fora_do_padrao" },
    ]);
  });

  it("recusa retenção abaixo de 2h15 e aceita exatamente o mínimo", () => {
    expect(() =>
      planejarLimpezaOrfaos([], [], [], {
        agoraMs: AGORA,
        retencaoMs: RETENCAO_MINIMA_ORFAO_MS - 1,
      }),
    ).toThrow("pelo menos 2h15");
    const plano = planejarLimpezaOrfaos(
      [fisico(1, RETENCAO_MINIMA_ORFAO_MS)],
      [],
      [],
      { agoraMs: AGORA, retencaoMs: RETENCAO_MINIMA_ORFAO_MS },
    );
    expect(plano.candidatos).toHaveLength(1);
  });

  it("limita o lote e retém o excedente para o próximo", () => {
    const plano = planejarLimpezaOrfaos(
      [fisico(3, 2 * DIA), fisico(1, 2 * DIA), fisico(2, 2 * DIA)],
      [],
      [],
      { agoraMs: AGORA, limite: 2 },
    );
    expect(plano.candidatos.map((c) => c.chave)).toEqual([chave(1), chave(2)]);
    expect(plano.retidos).toEqual([
      { chave: chave(3), motivo: "limite_do_lote" },
    ]);
    expect(plano.truncado).toBe(true);
    expect(() =>
      planejarLimpezaOrfaos([], [], [], {
        agoraMs: AGORA,
        limite: LIMITE_MAXIMO_LIMPEZA_ORFAOS + 1,
      }),
    ).toThrow("inteiro entre 1 e 1000");
  });

  it("aborta o plano inteiro com snapshot malformado", () => {
    const casos: Array<() => unknown> = [
      () =>
        planejarLimpezaOrfaos([fisico(1, DIA), fisico(1, DIA)], [], [], {
          agoraMs: AGORA,
        }),
      () =>
        planejarLimpezaOrfaos(
          [{ chave: chave(1), atualizadoEmMs: -1, tamanhoBytes: 1 }],
          [],
          [],
          { agoraMs: AGORA },
        ),
      () =>
        planejarLimpezaOrfaos([], [chave(1), chave(1)], [], {
          agoraMs: AGORA,
        }),
      () =>
        planejarLimpezaOrfaos(
          [],
          [],
          [reserva(1, "desconhecido" as never, AGORA)],
          { agoraMs: AGORA },
        ),
      () => planejarLimpezaOrfaos([], [], [], { agoraMs: 0 }),
    ];
    for (const caso of casos) {
      expect(caso).toThrow();
    }
  });
});

describe("execução confirmada de limpeza de órfãos VTX-154", () => {
  function planoComCandidatos() {
    return planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA, 30), fisico(2, 2 * DIA, 20)],
      [],
      [],
      { agoraMs: AGORA },
    );
  }

  it("sem confirmação explícita não chama a dependência (dry-run)", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => ({ data: [], error: null })),
    };
    await expect(
      executarLimpezaOrfaos(deps, planoComCandidatos(), { confirmar: false }),
    ).rejects.toThrow("confirmação explícita");
    expect(deps.removerObjetos).not.toHaveBeenCalled();
  });

  it("remove o lote confirmado e conta já ausentes como idempotente", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => ({ data: [chave(1)], error: null })),
    };
    await expect(
      executarLimpezaOrfaos(deps, planoComCandidatos(), { confirmar: true }),
    ).resolves.toEqual({
      solicitados: 2,
      removidos: 1,
      jaAusentes: 1,
      bytesSolicitados: 50,
    });
    expect(deps.removerObjetos).toHaveBeenCalledWith([chave(1), chave(2)]);
  });

  it("plano vazio confirmado não chama o provedor", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => ({ data: [], error: null })),
    };
    const vazio = planejarLimpezaOrfaos([], [], [], { agoraMs: AGORA });
    await expect(
      executarLimpezaOrfaos(deps, vazio, { confirmar: true }),
    ).resolves.toEqual({
      solicitados: 0,
      removidos: 0,
      jaAusentes: 0,
      bytesSolicitados: 0,
    });
    expect(deps.removerObjetos).not.toHaveBeenCalled();
  });

  it("recusa plano adulterado antes de chamar a dependência", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => ({ data: [], error: null })),
    };
    const adulterado = {
      candidatos: [
        { chave: "pasta/arquivo.txt", tamanhoBytes: 1, idadeMs: 2 * DIA },
      ],
      retidos: [],
      bytesCandidatos: 1,
      truncado: false,
    };
    await expect(
      executarLimpezaOrfaos(deps, adulterado, { confirmar: true }),
    ).rejects.toThrow("plano de limpeza de órfãos inválido");
    expect(deps.removerObjetos).not.toHaveBeenCalled();
  });

  it("normaliza erro do provedor sem vazar detalhe", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => {
        throw new Error("detalhe interno simulado");
      }),
    };
    const erro = await executarLimpezaOrfaos(deps, planoComCandidatos(), {
      confirmar: true,
    }).catch((rejeicao: unknown) => rejeicao);
    expect(erro).toBeInstanceOf(Error);
    expect((erro as Error).message).toBe(
      "remoção de objetos órfãos indisponível",
    );
    expect((erro as Error).message).not.toContain("detalhe interno");
  });

  it("recusa resposta com chave fora do plano ou duplicada", async () => {
    for (const data of [[chave(9)], [chave(1), chave(1)], "ok", null]) {
      const deps: DependenciasLimpezaOrfaos = {
        removerObjetos: vi.fn(async () => ({ data, error: null })),
      };
      await expect(
        executarLimpezaOrfaos(deps, planoComCandidatos(), {
          confirmar: true,
        }),
      ).rejects.toThrow("resposta inválida da remoção");
    }
  });
});

describe("endurecimento fail-closed da limpeza de órfãos VTX-154", () => {
  const COM_LETRA = `${PROJETO}/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa`;

  it("metadado ou reserva em outra caixa retém o objeto", () => {
    const fisicoMaiusculo = {
      chave: COM_LETRA.toUpperCase(),
      atualizadoEmMs: AGORA - 2 * DIA,
      tamanhoBytes: 10,
    };
    const porMetadado = planejarLimpezaOrfaos(
      [fisicoMaiusculo],
      [COM_LETRA],
      [],
      { agoraMs: AGORA },
    );
    expect(porMetadado.candidatos).toEqual([]);
    expect(porMetadado.retidos).toEqual([
      { chave: COM_LETRA.toUpperCase(), motivo: "metadado_logico_presente" },
    ]);
    const porReserva = planejarLimpezaOrfaos(
      [fisicoMaiusculo],
      [],
      [{ chave: COM_LETRA, status: "committed", expiraEmMs: AGORA - DIA }],
      { agoraMs: AGORA },
    );
    expect(porReserva.candidatos).toEqual([]);
    expect(porReserva.retidos[0]?.motivo).toBe("reserva_confirmada");
  });

  it("aborta snapshot com duplicidade só por caixa ou objeto acima do bucket", () => {
    expect(() =>
      planejarLimpezaOrfaos(
        [
          { chave: COM_LETRA, atualizadoEmMs: AGORA - 2 * DIA, tamanhoBytes: 1 },
          {
            chave: COM_LETRA.toUpperCase(),
            atualizadoEmMs: AGORA - 2 * DIA,
            tamanhoBytes: 1,
          },
        ],
        [],
        [],
        { agoraMs: AGORA },
      ),
    ).toThrow("snapshot de inventário inválido");
    expect(() =>
      planejarLimpezaOrfaos(
        [fisico(1, 2 * DIA, TAMANHO_MAXIMO_OBJETO_BYTES + 1)],
        [],
        [],
        { agoraMs: AGORA },
      ),
    ).toThrow("snapshot de inventário inválido");
    const noLimite = planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA, TAMANHO_MAXIMO_OBJETO_BYTES)],
      [],
      [],
      { agoraMs: AGORA },
    );
    expect(noLimite.bytesCandidatos).toBe(TAMANHO_MAXIMO_OBJETO_BYTES);
  });

  it("getter que troca valores entre validação e uso não muda plano nem remoção", async () => {
    let leiturasIdade = 0;
    const item = { chave: chave(1), tamanhoBytes: 10 } as Record<
      string,
      unknown
    >;
    Object.defineProperty(item, "atualizadoEmMs", {
      get() {
        leiturasIdade += 1;
        return leiturasIdade === 1 ? AGORA : AGORA - 30 * DIA;
      },
    });
    const plano = planejarLimpezaOrfaos(
      [item as never],
      [],
      [],
      { agoraMs: AGORA },
    );
    expect(plano.candidatos).toEqual([]);

    let leiturasChave = 0;
    const candidato = { tamanhoBytes: 10, idadeMs: 2 * DIA } as Record<
      string,
      unknown
    >;
    Object.defineProperty(candidato, "chave", {
      get() {
        leiturasChave += 1;
        return leiturasChave <= 3 ? chave(1) : chave(99);
      },
    });
    const removidas: string[][] = [];
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async (chaves: string[]) => {
        removidas.push([...chaves]);
        return { data: [...chaves], error: null };
      }),
    };
    await executarLimpezaOrfaos(
      deps,
      {
        candidatos: [candidato as never],
        retidos: [],
        bytesCandidatos: 10,
        truncado: false,
      },
      { confirmar: true },
    );
    expect(removidas).toEqual([[chave(1)]]);
  });

  it("mutação do array de chaves pela dependência não amplia a resposta", async () => {
    const plano = planejarLimpezaOrfaos([fisico(1, 2 * DIA)], [], [], {
      agoraMs: AGORA,
    });
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async (chaves: string[]) => {
        chaves.push(chave(99));
        return { data: [chave(99)], error: null };
      }),
    };
    await expect(
      executarLimpezaOrfaos(deps, plano, { confirmar: true }),
    ).rejects.toThrow("resposta inválida da remoção");
  });

  it("recusa plano com candidato acima do limite do bucket ou duplicado por caixa", async () => {
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async () => ({ data: [], error: null })),
    };
    for (const candidatos of [
      [
        {
          chave: chave(1),
          tamanhoBytes: TAMANHO_MAXIMO_OBJETO_BYTES + 1,
          idadeMs: 2 * DIA,
        },
      ],
      [
        { chave: COM_LETRA, tamanhoBytes: 1, idadeMs: 2 * DIA },
        { chave: COM_LETRA.toUpperCase(), tamanhoBytes: 1, idadeMs: 2 * DIA },
      ],
    ]) {
      await expect(
        executarLimpezaOrfaos(
          deps,
          { candidatos, retidos: [], bytesCandidatos: 1, truncado: false },
          { confirmar: true },
        ),
      ).rejects.toThrow("plano de limpeza de órfãos inválido");
    }
    expect(deps.removerObjetos).not.toHaveBeenCalled();
  });

  it("iterador divergente do length não esconde retenção nem amplia o lote", async () => {
    // Metadado lógico escondido por iterador vazio (length 1) retém.
    const logicas = [chave(1)];
    Object.defineProperty(logicas, Symbol.iterator, {
      value: function* () {},
    });
    const porMetadado = planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA)],
      logicas,
      [],
      { agoraMs: AGORA },
    );
    expect(porMetadado.candidatos).toEqual([]);
    expect(porMetadado.retidos[0]?.motivo).toBe("metadado_logico_presente");
    // Reserva committed escondida por iterador vazio (length 1) retém.
    const reservas = [
      { chave: chave(1), status: "committed" as const, expiraEmMs: AGORA },
    ];
    Object.defineProperty(reservas, Symbol.iterator, {
      value: function* () {},
    });
    const porReserva = planejarLimpezaOrfaos(
      [fisico(1, 2 * DIA)],
      [],
      reservas,
      { agoraMs: AGORA },
    );
    expect(porReserva.candidatos).toEqual([]);
    expect(porReserva.retidos[0]?.motivo).toBe("reserva_confirmada");
    // Plano com length 1 e iterador entregando 1.001 remove só o declarado.
    const muitos = Array.from({ length: 1_001 }, (_, indice) => ({
      chave: chave(indice + 1),
      tamanhoBytes: 1,
      idadeMs: 2 * DIA,
    }));
    const candidatos = [muitos[0] as (typeof muitos)[number]];
    Object.defineProperty(candidatos, "length", { value: 1 });
    Object.defineProperty(candidatos, Symbol.iterator, {
      value: function* () {
        yield* muitos;
      },
    });
    const removidas: string[][] = [];
    const deps: DependenciasLimpezaOrfaos = {
      removerObjetos: vi.fn(async (chaves: string[]) => {
        removidas.push([...chaves]);
        return { data: [...chaves], error: null };
      }),
    };
    const resultado = await executarLimpezaOrfaos(
      deps,
      { candidatos, retidos: [], bytesCandidatos: 1, truncado: false },
      { confirmar: true },
    );
    expect(resultado.solicitados).toBe(1);
    expect(removidas).toEqual([[chave(1)]]);
  });
});
