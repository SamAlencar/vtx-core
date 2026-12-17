import { describe, expect, it, vi } from "vitest";
import {
  executarLimpezaOrfaos,
  LIMITE_MAXIMO_LIMPEZA_ORFAOS,
  planejarLimpezaOrfaos,
  RETENCAO_MINIMA_ORFAO_MS,
  RETENCAO_PADRAO_ORFAO_MS,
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
