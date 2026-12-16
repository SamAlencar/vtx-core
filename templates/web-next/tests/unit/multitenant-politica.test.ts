import { describe, expect, it } from "vitest";
import {
  pode,
  podeRemoverMembro,
  validarConvite,
  type Convite,
  type Membro,
  type Recurso,
} from "../../src/multitenant/politica";

// VTX-156: isolamento entre inquilinos e matriz papel × ação.
// Todos os dados são sintéticos; nenhum provedor é chamado.

const donoA: Membro = {
  usuarioId: "u-dono-a",
  organizacaoId: "org-a",
  papel: "dono",
  disciplinas: [],
  projetos: [],
};
const colegaA: Membro = {
  usuarioId: "u-colega-a",
  organizacaoId: "org-a",
  papel: "colega",
  disciplinas: ["estrutural"],
  projetos: ["proj-1"],
};
const contratanteA: Membro = {
  usuarioId: "u-contratante-a",
  organizacaoId: "org-a",
  papel: "contratante",
  disciplinas: [],
  projetos: ["proj-1"],
};
const donoB: Membro = { ...donoA, usuarioId: "u-dono-b", organizacaoId: "org-b" };

const modeloEstrutural: Recurso = {
  organizacaoId: "org-a",
  projetoId: "proj-1",
  disciplina: "estrutural",
};
const modeloEletrico: Recurso = {
  organizacaoId: "org-a",
  projetoId: "proj-1",
  disciplina: "eletrica",
};
const outroProjeto: Recurso = {
  organizacaoId: "org-a",
  projetoId: "proj-2",
  disciplina: "estrutural",
};

describe("isolamento entre inquilinos (VTX-156)", () => {
  it("dono de outra organização não lê, edita nem administra", () => {
    expect(pode(donoB, "projeto.ler", modeloEstrutural)).toBe(false);
    expect(pode(donoB, "projeto.editar", modeloEstrutural)).toBe(false);
    expect(pode(donoB, "organizacao.administrar", modeloEstrutural)).toBe(false);
    expect(pode(donoB, "membro.convidar", modeloEstrutural)).toBe(false);
  });

  it("membro sem o projeto na lista não acessa outro projeto da mesma organização", () => {
    expect(pode(colegaA, "projeto.ler", outroProjeto)).toBe(false);
    expect(pode(contratanteA, "projeto.ler", outroProjeto)).toBe(false);
  });
});

describe("matriz papel × ação (VTX-156)", () => {
  it("dono faz tudo na própria organização, inclusive projeto não listado", () => {
    expect(pode(donoA, "projeto.editar", outroProjeto)).toBe(true);
    expect(pode(donoA, "membro.convidar", modeloEstrutural)).toBe(true);
    expect(pode(donoA, "membro.remover", modeloEstrutural)).toBe(true);
    expect(pode(donoA, "organizacao.administrar", modeloEstrutural)).toBe(true);
  });

  it("colega edita só a própria disciplina, lê e comenta o projeto", () => {
    expect(pode(colegaA, "projeto.editar", modeloEstrutural)).toBe(true);
    expect(pode(colegaA, "projeto.editar", modeloEletrico)).toBe(false);
    expect(pode(colegaA, "projeto.ler", modeloEletrico)).toBe(true);
    expect(pode(colegaA, "projeto.comentar", modeloEletrico)).toBe(true);
    expect(pode(colegaA, "membro.convidar", modeloEstrutural)).toBe(false);
    expect(pode(colegaA, "organizacao.administrar", modeloEstrutural)).toBe(false);
  });

  it("contratante só lê e comenta; nunca edita", () => {
    expect(pode(contratanteA, "projeto.ler", modeloEstrutural)).toBe(true);
    expect(pode(contratanteA, "projeto.comentar", modeloEstrutural)).toBe(true);
    expect(pode(contratanteA, "projeto.editar", modeloEstrutural)).toBe(false);
    expect(pode(contratanteA, "membro.remover", modeloEstrutural)).toBe(false);
  });
});

describe("convites (VTX-156)", () => {
  const agora = new Date("2026-12-16T12:00:00Z");
  const base: Convite = {
    organizacaoId: "org-a",
    papel: "colega",
    emailConvidado: "convidada@exemplo.invalid",
    tokenHash: "hash-sintetico",
    expiraEm: new Date("2026-12-23T12:00:00Z"),
    usadoEm: null,
    revogadoEm: null,
  };

  const aceite = {
    email: "Convidada@exemplo.invalid",
    tokenHash: "hash-sintetico",
  };

  it("convite válido do dono é aceito", () => {
    expect(validarConvite(base, donoA, agora, aceite)).toEqual({ ok: true });
  });

  it("expirado, usado e revogado são recusados com motivo", () => {
    expect(
      validarConvite(
        { ...base, expiraEm: new Date("2026-12-16T12:00:00Z") },
        donoA,
        agora,
        aceite,
      ),
    ).toEqual({ ok: false, motivo: "expirado" });
    expect(validarConvite({ ...base, usadoEm: agora }, donoA, agora, aceite)).toEqual({
      ok: false,
      motivo: "usado",
    });
    expect(validarConvite({ ...base, revogadoEm: agora }, donoA, agora, aceite)).toEqual({
      ok: false,
      motivo: "revogado",
    });
  });

  it("ninguém concede papel acima do próprio nem convida para outra organização", () => {
    expect(
      validarConvite({ ...base, papel: "dono" }, colegaA, agora, aceite),
    ).toEqual({ ok: false, motivo: "papel_excede_convidante" });
    expect(validarConvite(base, donoB, agora, aceite)).toEqual({
      ok: false,
      motivo: "papel_excede_convidante",
    });
  });

  it("só o dono convida: colega e contratante não convidam nem papel menor", () => {
    expect(validarConvite(base, colegaA, agora, aceite)).toEqual({
      ok: false,
      motivo: "papel_excede_convidante",
    });
    expect(
      validarConvite(
        { ...base, papel: "contratante" },
        contratanteA,
        agora,
        aceite,
      ),
    ).toEqual({ ok: false, motivo: "papel_excede_convidante" });
  });

  it("aceite exige o e-mail convidado e o hash do token apresentado", () => {
    expect(
      validarConvite(base, donoA, agora, {
        ...aceite,
        email: "outra@exemplo.invalid",
      }),
    ).toEqual({ ok: false, motivo: "email_divergente" });
    expect(
      validarConvite(base, donoA, agora, { ...aceite, tokenHash: "outro" }),
    ).toEqual({ ok: false, motivo: "token_invalido" });
  });
});

describe("último dono (VTX-156)", () => {
  it("último dono não é removível; com dois donos, é", () => {
    expect(podeRemoverMembro([donoA, colegaA], donoA)).toBe(false);
    const segundoDono: Membro = { ...donoA, usuarioId: "u-dono-a2" };
    expect(podeRemoverMembro([donoA, segundoDono], donoA)).toBe(true);
    expect(podeRemoverMembro([donoA, colegaA], colegaA)).toBe(true);
  });

  it("linha duplicada não vira segundo dono e alvo inexistente não remove", () => {
    expect(podeRemoverMembro([donoA, donoA, colegaA], donoA)).toBe(false);
    expect(podeRemoverMembro([colegaA], donoA)).toBe(false);
  });

  it("identificador vazio e papel inválido negam sem lançar", () => {
    expect(
      pode({ ...donoA, organizacaoId: "" }, "projeto.ler", {
        ...modeloEstrutural,
        organizacaoId: "",
      }),
    ).toBe(false);
    expect(
      pode(
        { ...donoA, papel: "admin" as Membro["papel"] },
        "projeto.ler",
        modeloEstrutural,
      ),
    ).toBe(false);
  });
});
