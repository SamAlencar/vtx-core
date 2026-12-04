import { z } from "zod";

const PADRAO = "http://localhost:3000";

function urlBase(valor: string | undefined): string {
  const r = z.url({ protocol: /^https?$/ }).safeParse(valor?.trim());
  return (r.success ? r.data : PADRAO).replace(/\/+$/, "");
}

export const site = {
  nome: "__NOME_DO_PROJETO__",
  descricao: "Site de __NOME_DO_PROJETO__: quem somos, o que fazemos e como falar conosco.",
  url: urlBase(process.env.NEXT_PUBLIC_SITE_URL),
  // E-mail público de contato do cliente (aparece sem JavaScript). Preencher.
  email: "contato@example.com",
};

export const rotas = ["/", "/contato/", "/privacidade/"] as const;
