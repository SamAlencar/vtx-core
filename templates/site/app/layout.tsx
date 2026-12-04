import type { Metadata } from "next";
import Link from "next/link";
import { site } from "@/lib/site";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: { default: site.nome, template: `%s | ${site.nome}` },
  description: site.descricao,
  openGraph: { title: site.nome, description: site.descricao, locale: "pt_BR", type: "website" },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="pt-BR">
      <body className="flex min-h-screen flex-col bg-white text-zinc-900 antialiased">
        <header className="border-b border-zinc-200">
          <nav
            aria-label="Principal"
            className="mx-auto flex max-w-5xl items-center justify-between gap-4 p-4"
          >
            <Link href="/" className="text-lg font-semibold">
              {site.nome}
            </Link>
            <ul className="flex gap-4 text-sm">
              <li>
                <Link href="/contato/" className="underline-offset-4 hover:underline">
                  Contato
                </Link>
              </li>
              <li>
                <Link href="/privacidade/" className="underline-offset-4 hover:underline">
                  Privacidade
                </Link>
              </li>
            </ul>
          </nav>
        </header>
        <main id="conteudo" className="mx-auto w-full max-w-5xl flex-1 p-4">
          {children}
        </main>
        <footer className="border-t border-zinc-200">
          <div className="mx-auto flex max-w-5xl flex-wrap justify-between gap-2 p-4 text-sm text-zinc-700">
            <p>
              © {new Date().getFullYear()} {site.nome}
            </p>
            <Link href="/privacidade/" className="underline underline-offset-4">
              Aviso de privacidade
            </Link>
          </div>
        </footer>
      </body>
    </html>
  );
}
