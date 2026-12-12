"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { enviarContato, validarContato, type ResultadoEnvio } from "@/lib/contato";

const mensagens: Record<ResultadoEnvio, string> = {
  enviado: "Mensagem enviada. Obrigado! Responderemos em breve.",
  descartado: "Mensagem enviada. Obrigado! Responderemos em breve.",
  "nao-configurado":
    "O envio ainda não está configurado neste site. Use o e-mail de contato.",
  limite: "Você acabou de enviar uma mensagem. Aguarde alguns minutos para enviar outra.",
  falhou: "Não foi possível enviar agora. Tente de novo em alguns minutos.",
};

// Limite básico no navegador: guarda só a hora do último envio, sem dado pessoal.
const CHAVE_ULTIMO_ENVIO = "contato:ultimo-envio";

function lerUltimoEnvio(): number | null {
  try {
    const v = Number(window.sessionStorage.getItem(CHAVE_ULTIMO_ENVIO));
    return Number.isFinite(v) && v > 0 ? v : null;
  } catch {
    return null;
  }
}

function gravarUltimoEnvio(): void {
  try {
    window.sessionStorage.setItem(CHAVE_ULTIMO_ENVIO, String(Date.now()));
  } catch {
    // Sem sessionStorage (modo privado restrito): o banco ainda limita.
  }
}

const campo =
  "w-full rounded-md border border-zinc-400 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-zinc-900";

export function Formulario({ endpoint, chave }: { endpoint?: string; chave?: string }) {
  const [erros, setErros] = useState<Record<string, string>>({});
  const [estado, setEstado] = useState<ResultadoEnvio | "enviando" | null>(null);

  async function aoEnviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    // Guarda o form antes do await: depois dele o React zera e.currentTarget.
    const form = e.currentTarget;
    const fd = new FormData(form);
    const r = validarContato({
      nome: fd.get("nome") ?? "",
      email: fd.get("email") ?? "",
      mensagem: fd.get("mensagem") ?? "",
      aceite: fd.get("aceite") === "on",
      site: String(fd.get("site") ?? ""),
    });
    if (!r.ok) {
      setErros(r.erros);
      setEstado(null);
      return;
    }
    setErros({});
    setEstado("enviando");
    const resultado = await enviarContato(r.dados, {
      endpoint,
      chave,
      ultimoEnvio: lerUltimoEnvio(),
    });
    setEstado(resultado);
    if (resultado === "enviado") gravarUltimoEnvio();
    if (resultado === "enviado" || resultado === "descartado") form.reset();
  }

  const erro = (nome: string) =>
    erros[nome] ? (
      <p id={`erro-${nome}`} className="text-sm text-red-700">
        {erros[nome]}
      </p>
    ) : null;

  return (
    <form onSubmit={aoEnviar} noValidate className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <label htmlFor="nome" className="font-medium">
          Nome
        </label>
        <input
          id="nome"
          name="nome"
          autoComplete="name"
          className={campo}
          aria-invalid={Boolean(erros.nome)}
          aria-describedby={erros.nome ? "erro-nome" : undefined}
        />
        {erro("nome")}
      </div>
      <div className="flex flex-col gap-1">
        <label htmlFor="email" className="font-medium">
          E-mail
        </label>
        <input
          id="email"
          name="email"
          type="email"
          autoComplete="email"
          className={campo}
          aria-invalid={Boolean(erros.email)}
          aria-describedby={erros.email ? "erro-email" : undefined}
        />
        {erro("email")}
      </div>
      <div className="flex flex-col gap-1">
        <label htmlFor="mensagem" className="font-medium">
          Mensagem
        </label>
        <textarea
          id="mensagem"
          name="mensagem"
          rows={5}
          maxLength={2000}
          className={campo}
          aria-invalid={Boolean(erros.mensagem)}
          aria-describedby={erros.mensagem ? "erro-mensagem" : undefined}
        />
        {erro("mensagem")}
      </div>
      {/* Honeypot: escondido de pessoas e de leitores de tela. */}
      <div aria-hidden="true" className="hidden">
        <label htmlFor="site">Não preencha</label>
        <input id="site" name="site" tabIndex={-1} autoComplete="off" />
      </div>
      <div className="flex flex-col gap-1">
        <div className="flex items-start gap-2">
          <input
            id="aceite"
            name="aceite"
            type="checkbox"
            className="mt-1 h-4 w-4"
            aria-invalid={Boolean(erros.aceite)}
            aria-describedby={erros.aceite ? "erro-aceite" : undefined}
          />
          <label htmlFor="aceite">
            Li o{" "}
            <Link href="/privacidade/" className="underline underline-offset-4">
              aviso de privacidade
            </Link>{" "}
            e aceito o uso dos meus dados para receber resposta.
          </label>
        </div>
        {erro("aceite")}
      </div>
      <button
        type="submit"
        disabled={estado === "enviando"}
        className="self-start rounded-md bg-zinc-900 px-5 py-3 font-medium text-white hover:bg-zinc-700 disabled:opacity-60"
      >
        {estado === "enviando" ? "Enviando…" : "Enviar"}
      </button>
      <p role="status" aria-live="polite" className="text-zinc-800">
        {estado && estado !== "enviando" ? mensagens[estado] : ""}
      </p>
    </form>
  );
}
