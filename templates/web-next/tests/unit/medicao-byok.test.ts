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

describe("endurecimento VTX-149 (2026-12-17)", () => {
  const base = {
    execucaoId: "run_01",
    usuarioRef: "usr_opaque_01",
    projetoRef: "prj_opaque_02",
    modeloRef: "modelo-configurado",
    tokensEntrada: 100,
    tokensSaida: 25,
    tokensEntradaCache: 10,
    registradoEm: "2026-12-17T12:00:00Z",
  };

  it("recusa referência com e-mail, documento, controle, bidi, invisível ou sem teto", () => {
    // CPF/CNPJ sintéticos com dígito verificador válido, gerados para o teste.
    for (const referencia of [
      "pessoa@exemplo.com",
      "12345678909",
      "123.456.789-09",
      "11222333000181",
      "usr\u000001",
      "usr\u001B[31m",
      "usr\u202Etxt",
      "usr\u200B01",
      "u".repeat(129),
    ]) {
      expect(() => criarRegistroUso({ ...base, usuarioRef: referencia })).toThrow(
        "referência opaca",
      );
    }
    // Código de configuração com barra e pontos segue aceito.
    expect(
      criarRegistroUso({ ...base, modeloRef: "provedor/modelo.v2:2026-12-17" }).modeloRef,
    ).toBe("provedor/modelo.v2:2026-12-17");
  });

  it("lê cada contador uma única vez: getter que muda não inconsiste o registro", () => {
    let leituras = 0;
    const entrada = { ...base } as typeof base;
    Object.defineProperty(entrada, "tokensEntrada", {
      get() {
        leituras += 1;
        return leituras === 1 ? 100 : 999999;
      },
    });
    const registro = criarRegistroUso(entrada);
    expect(registro.tokensEntrada).toBe(100);
    expect(registro.tokensTotais).toBe(125);
    let leiturasSaida = 0;
    const entradaSaida = { ...base } as typeof base;
    Object.defineProperty(entradaSaida, "tokensSaida", {
      get() {
        leiturasSaida += 1;
        return leiturasSaida === 1 ? 25 : -50;
      },
    });
    expect(criarRegistroUso(entradaSaida).tokensSaida).toBe(25);
  });

  it("recusa campo extra, registro nulo e cache null (omissão é undefined)", () => {
    const comPrompt = { ...base, prompt: "texto livre" } as unknown as typeof base;
    expect(() => criarRegistroUso(comPrompt)).toThrow("campo não suportado");
    const nulo = null as unknown as typeof base;
    expect(() => criarRegistroUso(nulo)).toThrow("registro de uso é obrigatório");
    const cacheNulo = { ...base, tokensEntradaCache: null } as unknown as typeof base;
    expect(() => criarRegistroUso(cacheNulo)).toThrow("inteiro não negativo");
  });

  it("confere timestamp no ano literal, inclusive bissexto anterior a 0100", () => {
    expect(
      criarRegistroUso({ ...base, registradoEm: "0024-02-29T12:00:00Z" }).registradoEm,
    ).toBe("0024-02-29T12:00:00Z");
    expect(() => criarRegistroUso({ ...base, registradoEm: "0026-02-29T12:00:00Z" })).toThrow(
      "ISO 8601 em UTC",
    );
  });

  it("normaliza -0 e recusa estado nulo", () => {
    const registro = criarRegistroUso({ ...base, tokensSaida: -0 });
    expect(1 / registro.tokensSaida).toBe(Number.POSITIVE_INFINITY);
    const estadoNulo = null as unknown as Parameters<typeof reservarFranquia>[0];
    expect(() => reservarFranquia(estadoNulo, 1)).toThrow("estado da franquia é obrigatório");
    expect(() => concluirReserva(estadoNulo, 0, 0)).toThrow("estado da franquia é obrigatório");
  });

  it("NUL no contexto não torna o AAD ambíguo entre contextos distintos", () => {
    // Antes, ("a\0b", "c") e ("a", "b\0c") geravam o mesmo AAD e o
    // envelope de um contexto decifrava no outro.
    expect(() =>
      cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, {
        usuarioRef: "a\u0000b",
        projetoRef: "c",
        provedor: "p",
      }),
    ).toThrow("referência opaca");
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    expect(() =>
      decifrarChaveByok("premium", envelope, chaveMestra, {
        usuarioRef: "usr_opaque_01\u0000prj_opaque_02",
        projetoRef: "provedor-exemplo",
        provedor: "provedor-exemplo",
      }),
    ).toThrow("referência opaca");
  });

  it("recusa envelope com campo extra e contexto extra sem ecoar o nome", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const comExtra = { ...envelope, chaveClara: "segredo-de-teste" } as typeof envelope;
    expect(() => decifrarChaveByok("premium", comExtra, chaveMestra, contexto)).toThrow(
      "Envelope BYOK inválido: campo não suportado.",
    );
    const contextoOculto = { ...contexto };
    Object.defineProperty(contextoOculto, "tenantRef", { value: "outro", enumerable: false });
    expect(() => cifrarChaveByok("premium", "segredo", chaveMestra, contextoOculto)).toThrow(
      "campo não suportado",
    );
    const nomeColado = "sk-sintetico-1234567890";
    const contextoColado = { ...contexto, [nomeColado]: "x" } as unknown as ContextoChave;
    try {
      cifrarChaveByok("premium", "segredo", chaveMestra, contextoColado);
      expect.unreachable("contexto com campo extra deveria ser recusado");
    } catch (erro) {
      expect(erro).toBeInstanceOf(Error);
      expect((erro as Error).message).not.toContain(nomeColado);
    }
  });

  it("base64 canônica aceita sem padding e recusa padding excessivo", () => {
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const semPadding = {
      ...envelope,
      iv: envelope.iv.replace(/=+$/, ""),
      tag: envelope.tag.replace(/=+$/, ""),
      ciphertext: envelope.ciphertext.replace(/=+$/, ""),
    };
    expect(decifrarChaveByok("premium", semPadding, chaveMestra, contexto)).toBe(
      "segredo-de-teste",
    );
    expect(
      decifrarChaveByok("premium", envelope, chaveMestra.replace(/=+$/, ""), contexto),
    ).toBe("segredo-de-teste");
    for (const caso of [
      { ...envelope, iv: envelope.iv + "====" },
      { ...envelope, tag: envelope.tag + "===" },
      { ...envelope, ciphertext: envelope.ciphertext + "===" },
      { ...envelope, ciphertext: "A".repeat(40000) },
    ]) {
      expect(() => decifrarChaveByok("premium", caso, chaveMestra, contexto)).toThrow(
        "Envelope BYOK inválido",
      );
    }
    expect(() =>
      decifrarChaveByok("premium", envelope, chaveMestra + "===", contexto),
    ).toThrow("32 bytes");
  });

  it("recusa chave do provedor com controle interno e aceita multilinha", () => {
    expect(() =>
      cifrarChaveByok("premium", "abc\u001B[31mdef", chaveMestra, contexto),
    ).toThrow("caracteres de controle");
    expect(() => cifrarChaveByok("premium", "abc\uFFFDdef", chaveMestra, contexto)).toThrow(
      "caracteres de controle",
    );
    const multilinha = "linha-sintetica-1\nlinha-sintetica-2";
    const envelope = cifrarChaveByok("premium", multilinha, chaveMestra, contexto);
    expect(decifrarChaveByok("premium", envelope, chaveMestra, contexto)).toBe(multilinha);
  });

  it("revisão: documento em outra grafia/embutido, extra em uso/estado/herdado e chave invisível", () => {
    // Documento sintético com dígito verificador válido em separadores
    // permitidos além de ponto/hífen, ou embutido com prefixo/sufixo.
    for (const referencia of [
      "123:456:789:09",
      "123_456_789_09",
      "123+456+789+09",
      "ref-12345678909",
      "usr.123.456.789.09",
      "https://exemplo.invalid/usuario",
    ]) {
      expect(() => criarRegistroUso({ ...base, usuarioRef: referencia })).toThrow(
        "referência opaca",
      );
    }
    const usoExtra = { tokensEntrada: 10, tokensSaida: 5, prompt: "texto" } as never;
    expect(() => totalizarTokens(usoExtra)).toThrow("campo não suportado");
    const estadoExtra = {
      limiteTokens: 100,
      consumidosTokens: 0,
      reservadosTokens: 0,
      chave: "sintetica",
    } as never;
    expect(() => reservarFranquia(estadoExtra, 10)).toThrow("campo não suportado");
    expect(() => concluirReserva(estadoExtra, 0, 0)).toThrow("campo não suportado");
    const herdado = Object.assign(Object.create({ prompt: "texto" }), base);
    expect(() => criarRegistroUso(herdado)).toThrow("campo não suportado");
    for (const chave of ["abc\u200Bdef", "abc\u202Edef", "abc\uFEFFdef", "abc\u00A0def"]) {
      expect(() => cifrarChaveByok("premium", chave, chaveMestra, contexto)).toThrow(
        "caracteres de controle",
      );
    }
  });

  it("revisão complementar: extra herdado oculto, getter que lança sem eco, URL sem esquema e invisível novo", () => {
    const proto = {};
    Object.defineProperty(proto, "prompt", { value: "texto", enumerable: false });
    expect(() => criarRegistroUso(Object.assign(Object.create(proto), base))).toThrow(
      "campo não suportado",
    );
    const protoSimbolo = {};
    Object.defineProperty(protoSimbolo, Symbol("x"), { value: "texto" });
    expect(() => criarRegistroUso(Object.assign(Object.create(protoSimbolo), base))).toThrow(
      "campo não suportado",
    );
    const comGetter = { ...base };
    Object.defineProperty(comGetter, "usuarioRef", {
      get() {
        throw new Error("ECO-SINTETICO-NAO-DEVE-VAZAR");
      },
    });
    try {
      criarRegistroUso(comGetter);
      expect.unreachable("getter que lança deveria ser recusado");
    } catch (erro) {
      expect((erro as Error).message).not.toContain("ECO-SINTETICO");
      expect((erro as Error).message).toContain("campo ilegível");
    }
    const envelope = cifrarChaveByok("premium", "segredo-de-teste", chaveMestra, contexto);
    const envelopeGetter = { ...envelope };
    Object.defineProperty(envelopeGetter, "versao", {
      get() {
        throw new Error("ECO-SINTETICO-NAO-DEVE-VAZAR");
      },
    });
    try {
      decifrarChaveByok("premium", envelopeGetter, chaveMestra, contexto);
      expect.unreachable("getter do envelope deveria ser recusado");
    } catch (erro) {
      expect((erro as Error).message).not.toContain("ECO-SINTETICO");
    }
    for (const referencia of ["exemplo.com/caminho", "www.exemplo.com"]) {
      expect(() => criarRegistroUso({ ...base, usuarioRef: referencia })).toThrow(
        "referência opaca",
      );
    }
    for (const chave of ["abc\uFE0Fdef", "abc\u034Fdef", "abc\u180Bdef", "abc\u{E0100}def"]) {
      expect(() => cifrarChaveByok("premium", chave, chaveMestra, contexto)).toThrow(
        "caracteres de controle",
      );
    }
    // Sem sobrebloqueio: referência de configuração e chave multilinha.
    expect(
      criarRegistroUso({ ...base, modeloRef: "provedor/modelo.v2:2026-12-17" }).modeloRef,
    ).toBe("provedor/modelo.v2:2026-12-17");
  });
});
