import { describe, expect, it, vi } from "vitest";
import {
  INTERVALO_MINIMO_MS,
  cabecalhosContato,
  chavePublicaValida,
  enviarContato,
  validarContato,
  type Contato,
} from "@/lib/contato";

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

  it("envia POST JSON com as colunas da tabela, sem o honeypot", async () => {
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
      aceite_privacidade: true,
    });
    expect(corpo).not.toHaveProperty("site");
    expect((init.headers as Record<string, string>).Prefer).toBe("return=minimal");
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

// Chaves sintéticas (não são de projeto nenhum).
function jwt(papel: string): string {
  const b64 = (o: object) => btoa(JSON.stringify(o)).replace(/=+$/, "");
  return `${b64({ alg: "HS256", typ: "JWT" })}.${b64({ role: papel })}.assinatura`;
}

describe("envio para a API REST do Supabase", () => {
  const endpoint = "https://ref-ficticio.supabase.co/rest/v1/contato_mensagens";

  it("chave publicável vai só no apikey", async () => {
    const f = vi.fn(async () => new Response(null, { status: 201 }));
    const r = await enviarContato(dados(), { endpoint, chave: "sb_publishable_ficticia", fetch: f });
    expect(r).toBe("enviado");
    const [, init] = f.mock.calls[0] as unknown as [string, RequestInit];
    const h = init.headers as Record<string, string>;
    expect(h.apikey).toBe("sb_publishable_ficticia");
    expect(h.Authorization).toBeUndefined();
  });

  it("chave anon antiga (JWT) vai também no Authorization", () => {
    const chave = jwt("anon");
    expect(chavePublicaValida(chave)).toBe(true);
    expect(cabecalhosContato(chave).Authorization).toBe(`Bearer ${chave}`);
  });

  it("recusa chave secreta sem chamar a rede", async () => {
    const f = vi.fn();
    for (const chave of ["sb_secret_ficticia", jwt("service_role"), "eyJ-invalido"]) {
      expect(chavePublicaValida(chave)).toBe(false);
      expect(await enviarContato(dados(), { endpoint, chave, fetch: f })).toBe("nao-configurado");
    }
    expect(f).not.toHaveBeenCalled();
  });

  it("intervalo mínimo entre envios no navegador", async () => {
    const f = vi.fn(async () => new Response(null, { status: 201 }));
    const agora = 1_000_000;
    expect(
      await enviarContato(dados(), { endpoint, fetch: f, ultimoEnvio: agora - 1000, agora }),
    ).toBe("limite");
    expect(f).not.toHaveBeenCalled();
    expect(
      await enviarContato(dados(), {
        endpoint,
        fetch: f,
        ultimoEnvio: agora - INTERVALO_MINIMO_MS,
        agora,
      }),
    ).toBe("enviado");
  });

  it("limite do banco (PT429 → HTTP 429) vira limite; outro erro vira falhou", async () => {
    const p0001 = vi.fn(async () => Response.json({ code: "P0001", message: "outro" }, { status: 400 }));
    expect(await enviarContato(dados(), { endpoint, fetch: p0001 })).toBe("falhou");
    const r429 = vi.fn(async () => new Response(null, { status: 429 }));
    expect(await enviarContato(dados(), { endpoint, fetch: r429 })).toBe("limite");
    const rls = vi.fn(async () => Response.json({ code: "42501" }, { status: 401 }));
    expect(await enviarContato(dados(), { endpoint, fetch: rls })).toBe("falhou");
  });
});
