import Link from "next/link";
import { site } from "@/lib/site";

// Landing de exemplo: troque os textos pelos do cliente (PRD).
const beneficios = [
  { titulo: "Benefício 1", texto: "Uma frase sobre o principal resultado para o cliente." },
  { titulo: "Benefício 2", texto: "Uma frase sobre como o serviço funciona." },
  { titulo: "Benefício 3", texto: "Uma frase sobre prazo, garantia ou atendimento." },
];

export default function HomePage() {
  return (
    <>
      <section className="flex flex-col gap-6 py-16">
        <h1 className="text-4xl font-bold tracking-tight">{site.nome}</h1>
        <p className="max-w-2xl text-lg text-zinc-700">{site.descricao}</p>
        <p>
          <Link
            href="/contato/"
            className="inline-block rounded-md bg-zinc-900 px-5 py-3 font-medium text-white hover:bg-zinc-700"
          >
            Fale conosco
          </Link>
        </p>
      </section>
      <section aria-labelledby="beneficios" className="py-8">
        <h2 id="beneficios" className="mb-6 text-2xl font-semibold">
          Por que nos escolher
        </h2>
        <ul className="grid gap-6 sm:grid-cols-3">
          {beneficios.map((b) => (
            <li key={b.titulo} className="rounded-lg border border-zinc-200 p-5">
              <h3 className="mb-2 font-semibold">{b.titulo}</h3>
              <p className="text-zinc-700">{b.texto}</p>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
