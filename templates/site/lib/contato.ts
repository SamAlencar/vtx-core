import { z } from "zod";

// Formulário de contato: validação no navegador e envio para a tabela
// public.contato_mensagens do Supabase pela API REST (ADR 0001 e 0002), ou para
// outro endpoint que aceite o mesmo JSON. A chave é a publicável (anon): a RLS
// só deixa inserir. A chave service_role nunca vem para o navegador.
export const esquemaContato = z.object({
  nome: z.string().trim().min(2, "Informe seu nome.").max(100, "Nome longo demais."),
  email: z
    .string()
    .trim()
    .toLowerCase()
    .max(254, "E-mail longo demais.")
    .pipe(z.email("Informe um e-mail válido.")),
  mensagem: z
    .string()
    .trim()
    .min(10, "Escreva pelo menos 10 caracteres.")
    .max(2000, "Mensagem longa demais (até 2000 caracteres)."),
  aceite: z.literal(true, "É preciso aceitar o aviso de privacidade."),
  // Honeypot: campo escondido que pessoas não preenchem.
  site: z.string().optional(),
});

export type Contato = z.infer<typeof esquemaContato>;

export type ResultadoValidacao =
  | { ok: true; dados: Contato }
  | { ok: false; erros: Record<string, string> };

export function validarContato(entrada: unknown): ResultadoValidacao {
  const r = esquemaContato.safeParse(entrada);
  if (r.success) return { ok: true, dados: r.data };
  const erros: Record<string, string> = {};
  for (const issue of r.error.issues) {
    const campo = String(issue.path[0] ?? "formulario");
    erros[campo] ??= issue.message;
  }
  return { ok: false, erros };
}

export type ResultadoEnvio = "enviado" | "descartado" | "nao-configurado" | "limite" | "falhou";

// Intervalo mínimo entre envios no mesmo navegador (limite básico; o banco
// tem o próprio limite por gatilho).
export const INTERVALO_MINIMO_MS = 60_000;

// Corpo com os nomes das colunas da tabela; o honeypot nunca sai do navegador.
export function corpoContato(dados: Contato) {
  return {
    nome: dados.nome,
    email: dados.email,
    mensagem: dados.mensagem,
    aceite_privacidade: dados.aceite,
  };
}

function papelDoJwt(chave: string): string | undefined {
  try {
    const parte = chave.split(".")[1] ?? "";
    const json = atob(parte.replace(/-/g, "+").replace(/_/g, "/"));
    const papel: unknown = JSON.parse(json).role;
    return typeof papel === "string" ? papel : undefined;
  } catch {
    return undefined;
  }
}

// Recusa chave secreta (sb_secret_... ou JWT com role service_role): melhor
// não enviar do que expor a chave que ignora a RLS.
export function chavePublicaValida(chave: string): boolean {
  if (chave.startsWith("sb_secret_")) return false;
  if (chave.startsWith("eyJ")) return papelDoJwt(chave) === "anon";
  return true;
}

export function cabecalhosContato(chave?: string): Record<string, string> {
  const h: Record<string, string> = {
    "Content-Type": "application/json",
    // Sem return=representation: devolver a linha exigiria SELECT, que o anon não tem.
    Prefer: "return=minimal",
  };
  if (chave) {
    h.apikey = chave;
    // Chave anon antiga é JWT e vai também no Authorization; a publicável nova
    // (sb_publishable_...) não é JWT e vai só no apikey.
    if (chave.startsWith("eyJ")) h.Authorization = `Bearer ${chave}`;
  }
  return h;
}

export async function enviarContato(
  dados: Contato,
  opcoes: {
    endpoint?: string;
    chave?: string;
    fetch?: typeof fetch;
    ultimoEnvio?: number | null;
    agora?: number;
  } = {},
): Promise<ResultadoEnvio> {
  if (dados.site) return "descartado";
  const endpoint = opcoes.endpoint?.trim();
  if (!endpoint) return "nao-configurado";
  const chave = opcoes.chave?.trim() || undefined;
  if (chave && !chavePublicaValida(chave)) return "nao-configurado";
  const agora = opcoes.agora ?? Date.now();
  if (opcoes.ultimoEnvio != null && agora - opcoes.ultimoEnvio < INTERVALO_MINIMO_MS) return "limite";
  const f = opcoes.fetch ?? fetch;
  try {
    const resp = await f(endpoint, {
      method: "POST",
      headers: cabecalhosContato(chave),
      body: JSON.stringify(corpoContato(dados)),
    });
    if (resp.ok) return "enviado";
    // O gatilho do banco levanta PT429, que o PostgREST devolve como HTTP 429.
    return resp.status === 429 ? "limite" : "falhou";
  } catch {
    return "falhou";
  }
}
