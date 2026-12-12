import type { Metadata } from "next";
import Link from "next/link";
import { site } from "@/lib/site";
import { Formulario } from "./formulario";

export const metadata: Metadata = {
  title: "Contato",
  description: `Fale com ${site.nome}: envie sua mensagem pelo formulário.`,
};

export default function ContatoPage() {
  return (
    <section className="flex max-w-xl flex-col gap-6 py-12">
      <h1 className="text-3xl font-bold">Contato</h1>
      <p className="text-zinc-700">
        Usamos seus dados só para responder a esta mensagem. Veja o{" "}
        <Link href="/privacidade/" className="underline underline-offset-4">
          aviso de privacidade
        </Link>
        .
      </p>
      <noscript>
        <p>
          O formulário precisa de JavaScript. Se preferir, escreva para{" "}
          <a href={`mailto:${site.email}`} className="underline">
            {site.email}
          </a>
          .
        </p>
      </noscript>
      <Formulario
        endpoint={process.env.NEXT_PUBLIC_CONTATO_ENDPOINT}
        chave={process.env.NEXT_PUBLIC_CONTATO_CHAVE_PUBLICA}
      />
    </section>
  );
}
