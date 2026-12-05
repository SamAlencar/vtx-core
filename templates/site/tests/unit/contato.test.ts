import { describe, expect, it, vi } from "vitest";
import { enviarContato, validarContato, type Contato } from "@/lib/contato";

const valido = {
  nome: "Pessoa Teste",
  email: "pessoa@example.com",
  mensagem: "Quero um orçamento para o site.",
  aceite: true,
};

function dados(extra: Partial<Contato> = {}): Contato {
  const r = validarContato({ ...valido, ...extra });
  if (!r.ok) throw new Error(JSON.stringify(r.erros));
  return r.dados;
}

describe("validarContato", () => {
  it("aceita entrada válida e apara o e-mail", () => {
    const r = validarContato({ ...valido, email: "  Pessoa@Example.com " });
    expect(r.ok).toBe(true);
    if (r.ok) expect(r.dados.email).toBe("pessoa@example.com");
  });

  it("devolve erro por campo", () => {
    const r = validarContato({ nome: "A", email: "x", mensagem: "curta", aceite: false });
    expect(r.ok).toBe(false);
    if (!r.ok) {
      expect(Object.keys(r.erros).sort()).toEqual(["aceite", "email", "mensagem", "nome"]);
    }
  });

  it("recusa mensagem longa demais", () => {
    const r = validarContato({ ...valido, mensagem: "a".repeat(2001) });
    expect(r.ok).toBe(false);
  });
});

describe("enviarContato", () => {
  it("honeypot preenchido descarta sem rede", async () => {
    const f = vi.fn();
    const r = await enviarContato(dados({ site: "http://spam" }), {
      endpoint: "https://exemplo.invalid/contato",
      fetch: f,
    });
    expect(r).toBe("descartado");
    expect(f).not.toHaveBeenCalled();
  });

  it("sem endpoint não envia", async () => {
    const f = vi.fn();
    expect(await enviarContato(dados(), { endpoint: "", fetch: f })).toBe("nao-configurado");
    expect(await enviarContato(dados(), { fetch: f })).toBe("nao-configurado");
    expect(f).not.toHaveBeenCalled();
  });

  it("envia POST JSON sem o honeypot", async () => {
    const f = vi.fn(async () => new Response(null, { status: 204 }));
    const r = await enviarContato(dados(), { endpoint: "https://exemplo.invalid/contato", fetch: f });
    expect(r).toBe("enviado");
    expect(f).toHaveBeenCalledTimes(1);
    const [url, init] = f.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe("https://exemplo.invalid/contato");
    expect(init.method).toBe("POST");
    const corpo = JSON.parse(String(init.body));
    expect(corpo).toEqual({
      nome: valido.nome,
      email: valido.email,
      mensagem: valido.mensagem,
      aceite: true,
    });
  });

  it("resposta de erro ou falha de rede vira falhou", async () => {
    const erro500 = vi.fn(async () => new Response(null, { status: 500 }));
    expect(
      await enviarContato(dados(), { endpoint: "https://exemplo.invalid/c", fetch: erro500 }),
    ).toBe("falhou");
    const rede = vi.fn(async () => {
      throw new TypeError("rede");
    });
    expect(
      await enviarContato(dados(), { endpoint: "https://exemplo.invalid/c", fetch: rede }),
    ).toBe("falhou");
  });
});
