import { z } from "zod";

// Formulário de contato: validação no navegador e envio para um endpoint
// configurável. Quem recebe o dado pessoal do lead é decisão A2 do projeto.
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

export type ResultadoEnvio = "enviado" | "descartado" | "nao-configurado" | "falhou";

export async function enviarContato(
  dados: Contato,
  opcoes: { endpoint?: string; fetch?: typeof fetch } = {},
): Promise<ResultadoEnvio> {
  const { site, ...corpo } = dados;
  if (site) return "descartado";
  const endpoint = opcoes.endpoint?.trim();
  if (!endpoint) return "nao-configurado";
  const f = opcoes.fetch ?? fetch;
  try {
    const resp = await f(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    return resp.ok ? "enviado" : "falhou";
  } catch {
    return "falhou";
  }
}
