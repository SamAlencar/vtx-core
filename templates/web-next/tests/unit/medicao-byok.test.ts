import { randomBytes } from "node:crypto";
import { describe, expect, it } from "vitest";
import {
  concluirReserva,
  criarRegistroUso,
  permiteByok,
  reservarFranquia,
  totalizarTokens,
} from "@/src/agentes/harness/medicao";
import {
  cifrarChaveByok,
  decifrarChaveByok,
  type ContextoChave,
} from "@/src/agentes/harness/chaves-byok";

const contexto: ContextoChave = {
  usuarioRef: "usr_opaque_01",
  projetoRef: "prj_opaque_02",
  provedor: "provedor-exemplo",
};
const chaveMestra = randomBytes(32).toString("base64");

describe("medição de tokens e franquia", () => {
  it("soma entrada e saída e trata tokens em cache como subconjunto", () => {
    expect(totalizarTokens({ tokensEntrada: 120, tokensSaida: 30, tokensEntradaCache: 40 })).toBe(150);
  });

  it("rejeita tokens em cache acima da entrada", () => {
    expect(() => totalizarTokens({ tokensEntrada: 10, tokensSaida: 2, tokensEntradaCache: 11 })).toThrow("não pode superar");
  });

  it("rejeita soma de tokens fora do inteiro seguro", () => {
    expect(() => totalizarTokens({ tokensEntrada: Number.MAX_SAFE_INTEGER, tokensSaida: 1 })).toThrow("inteiro seguro");
  });

  it("cria registro mínimo sem prompt ou resposta", () => {
    const registro = criarRegistroUso({
      execucaoId: "run_01",
      usuarioRef: "usr_opaque_01",
      projetoRef: "prj_opaque_02",
      modeloRef: "modelo-configurado",
      tokensEntrada: 100,
      tokensSaida: 25,
      tokensEntradaCache: 10,
      registradoEm: "2026-12-14T12:00:00.000Z",
    });
    expect(registro.tokensTotais).toBe(125);
    expect(registro).not.toHaveProperty("prompt");
    expect(registro).not.toHaveProperty("resposta");
  });

  it("reserva dentro da franquia sem ultrapassar o limite", () => {
    expect(reservarFranquia(
      { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 100 },
      200,
    )).toEqual({
      status: "reservada",
      estado: { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 300 },
      tokensReservados: 200,
    });
  });

  it("pausa antes da chamada quando a reserva excederia a franquia", () => {
    expect(reservarFranquia(
      { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 100 },
      201,
    )).toEqual({
      status: "pausada",
      estado: { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 100 },
      motivo: "franquia_insuficiente",
    });
  });

  it("não autoriza nova reserva com saldo zerado, mesmo estimativa zero", () => {
    expect(reservarFranquia(
      { limiteTokens: 1000, consumidosTokens: 1000, reservadosTokens: 0 },
      0,
    ).status).toBe("pausada");
  });

  it("fecha reserva, debita uso real e pausa ao atingir o limite", () => {
    expect(concluirReserva(
      { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 300 },
      300,
      300,
    )).toEqual({
      estado: { limiteTokens: 1000, consumidosTokens: 1000, reservadosTokens: 0 },
      pausada: true,
      excedeuReserva: false,
    });
  });

  it("registra estouro de estimativa e pausa sem cobrança automática", () => {
    expect(concluirReserva(
      { limiteTokens: 1000, consumidosTokens: 700, reservadosTokens: 200 },
      200,
      250,
    )).toEqual({
      estado: { limiteTokens: 1000, consumidosTokens: 950, reservadosTokens: 0 },
      pausada: false,
      excedeuReserva: true,
    });
  });

  it("pausa quando o uso real supera o saldo disponível", () => {
    expect(concluirReserva(
      { limiteTokens: 1000, consumidosTokens: 900, reservadosTokens: 100 },
      100,
      150,
    )).toEqual({
      estado: { limiteTokens: 1000, consumidosTokens: 1050, reservadosTokens: 0 },
      pausada: true,
      excedeuReserva: true,
    });
  });

  it("rejeita registro com referência com espaços ou timestamp não UTC", () => {
    const base = {
      execucaoId: "run_01",
      usuarioRef: "usr_opaque_01",
      projetoRef: "prj_opaque_02",
      modeloRef: "modelo-configurado",
      tokensEntrada: 100,
      tokensSaida: 25,
      tokensEntradaCache: 10,
      registradoEm: "2026-12-14T12:00:00.000Z",
    };
    expect(() => criarRegistroUso({ ...base, usuarioRef: "nome da pessoa" })).toThrow(
      "referência opaca",
    );
    expect(() => criarRegistroUso({ ...base, registradoEm: "14/12/2026 12:00" })).toThrow(
      "ISO 8601 em UTC",
    );
    expect(() => criarRegistroUso({ ...base, registradoEm: "2026-12-14T12:00:00-03:00" })).toThrow(
      "ISO 8601 em UTC",
    );
    // 30 de fevereiro não existe: não pode virar 2 de março em silêncio.
    expect(() => criarRegistroUso({ ...base, registradoEm: "2026-02-30T12:00:00Z" })).toThrow(
      "ISO 8601 em UTC",
    );
  });

  it("normaliza cache omitido por chamador JavaScript para zero", () => {
    const semCache = {
      execucaoId: "run_02",
      usuarioRef: "usr_opaque_01",
      projetoRef: "prj_opaque_02",
      modeloRef: "modelo-configurado",
      tokensEntrada: 100,
      tokensSaida: 25,
      registradoEm: "2026-12-14T12:00:00Z",
    } as unknown as Parameters<typeof criarRegistroUso>[0];
    const registro = criarRegistroUso(semCache);
    expect(registro.tokensEntradaCache).toBe(0);
    expect(registro.tokensTotais).toBe(125);
  });

  it.each([
    [{ limiteTokens: -1, consumidosTokens: 0, reservadosTokens: 0 }, 1],
    [{ limiteTokens: 10, consumidosTokens: 1.2, reservadosTokens: 0 }, 1],
  ])("rejeita contadores inválidos", (estado, estimativa) => {
    expect(() => reservarFranquia(estado, estimativa)).toThrow("inteiro não negativo");
  });
});

describe("BYOK cifrada", () => {
  it("habilita BYOK somente no Premium", () => {
    expect(permiteByok("premium")).toBe(true);
    expect(permiteByok("free")).toBe(false);
    expect(() => cifrarChaveByok("free", "sk-exemplo", chaveMestra, contexto)).toThrow("Premium");
  });

  it("cifra e decifra sem armazenar a chave em claro", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    expect(JSON.stringify(envelope)).not.toContain("segredo-de-teste");
    expect(decifrarChaveByok("premium", envelope, chaveMestra, contexto)).toBe("segredo-de-teste");
  });

  it("vincula o envelope ao usuário, projeto e provedor", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    expect(() => decifrarChaveByok(
      "premium",
      envelope,
      chaveMestra,
      { ...contexto, projetoRef: "outro-projeto" },
    )).toThrow();
  });

  it("rejeita adulteração do ciphertext", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const adulterado = { ...envelope, ciphertext: Buffer.from("alterado").toString("base64") };
    expect(() => decifrarChaveByok("premium", adulterado, chaveMestra, contexto)).toThrow();
  });

  it("apara o contexto no AAD e recusa campo extra ou com espaços internos", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, {
      ...contexto,
      usuarioRef: "  usr_opaque_01  ",
    });
    expect(decifrarChaveByok("premium", envelope, chaveMestra, contexto)).toBe("segredo-de-teste");
    const comExtra = { ...contexto, tenantRef: "outro" } as unknown as ContextoChave;
    expect(() => cifrarChaveByok("premium", "segredo", chaveMestra, comExtra)).toThrow(
      "não suportado",
    );
    expect(() =>
      cifrarChaveByok("premium", "segredo", chaveMestra, { ...contexto, provedor: "meu provedor" }),
    ).toThrow("referência opaca");
  });

  it("recusa chave do provedor com espaços ou quebra de linha nas pontas", () => {
    expect(() => cifrarChaveByok("premium", "segredo-de-teste\n", chaveMestra, contexto)).toThrow(
      "espaços nas pontas",
    );
    expect(() => cifrarChaveByok("premium", " segredo-de-teste", chaveMestra, contexto)).toThrow(
      "espaços nas pontas",
    );
  });

  it("recusa envelope malformado antes de decifrar", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const casos = [
      { ...envelope, iv: Buffer.alloc(8).toString("base64") },
      { ...envelope, tag: Buffer.alloc(8).toString("base64") },
      { ...envelope, iv: "!!!nao-e-base64!!!" },
      { ...envelope, ciphertext: "" },
      { ...envelope, ciphertext: "%%%lixo%%%" },
    ];
    for (const caso of casos) {
      expect(() => decifrarChaveByok("premium", caso, chaveMestra, contexto)).toThrow(
        "Envelope BYOK inválido",
      );
    }
    const nulo = null as unknown as typeof envelope;
    expect(() => decifrarChaveByok("premium", nulo, chaveMestra, contexto)).toThrow(
      "Envelope BYOK inválido",
    );
  });

  it("adulteração e contexto divergente geram erro genérico sem vazar segredo", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const adulterado = { ...envelope, ciphertext: Buffer.from("alterado").toString("base64") };
    expect(() => decifrarChaveByok("premium", adulterado, chaveMestra, contexto)).toThrow(
      "Envelope BYOK inválido ou contexto divergente.",
    );
    expect(() =>
      decifrarChaveByok("premium", envelope, chaveMestra, { ...contexto, provedor: "outro" }),
    ).toThrow("Envelope BYOK inválido ou contexto divergente.");
  });

  it("rejeita chave mestra ausente ou com tamanho incorreto", () => {
    expect(() => cifrarChaveByok("premium", "segredo", "", contexto)).toThrow("não configurada");
    expect(() => cifrarChaveByok("premium", "segredo", Buffer.from("curta").toString("base64"), contexto)).toThrow("32 bytes");
  });
});
