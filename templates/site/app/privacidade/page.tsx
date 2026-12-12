import type { Metadata } from "next";
import { site } from "@/lib/site";

export const metadata: Metadata = {
  title: "Aviso de privacidade",
  description: `Como ${site.nome} trata os dados pessoais enviados por este site (LGPD).`,
};

// Controlador, encarregado e data vêm de variáveis opcionais, só para o preview de
// demonstração (valores fictícios da VTX, sem dado pessoal de ninguém). Em site de
// cliente, deixe as variáveis vazias e troque as lacunas pelos dados reais no go-live.
const controlador =
  process.env.NEXT_PUBLIC_PRIVACIDADE_CONTROLADOR?.trim() || "[Razão social, CNPJ e endereço do controlador.]";
const encarregado = process.env.NEXT_PUBLIC_PRIVACIDADE_DPO?.trim() || "[nome e e-mail]";
const atualizacao = process.env.NEXT_PUBLIC_PRIVACIDADE_ATUALIZACAO?.trim() || "[data]";

// Modelo com lacunas [entre colchetes]. O texto final é do cliente e do jurídico
// dele; não publique o site com lacunas abertas.
export default function PrivacidadePage() {
  return (
    <article className="flex max-w-3xl flex-col gap-4 py-12 leading-relaxed">
      <h1 className="text-3xl font-bold">Aviso de privacidade</h1>
      <p>
        Este aviso explica como {site.nome} trata os dados pessoais enviados por este site, nos
        termos da Lei Geral de Proteção de Dados (LGPD, Lei nº 13.709/2018).
      </p>
      <h2 className="text-xl font-semibold">Quem é o controlador</h2>
      <p>
        {controlador} Encarregado (DPO): {encarregado}.
      </p>
      <h2 className="text-xl font-semibold">Quais dados coletamos</h2>
      <p>
        Só o que você digita no formulário de contato: nome, e-mail e mensagem. O site não usa
        cookies de rastreamento nem ferramentas de análise.
      </p>
      <h2 className="text-xl font-semibold">Para que usamos</h2>
      <p>
        Para responder ao seu contato (base legal: consentimento e procedimentos preliminares a
        contrato, art. 7º, I e V). Não vendemos nem compartilhamos seus dados para marketing.
      </p>
      <h2 className="text-xl font-semibold">Com quem compartilhamos</h2>
      {/* Decisão do Samuel em 11/12/2026 (ADR 0001): mensagens numa tabela no Supabase;
          preview no Cloudflare Pages. País e retenção definidos em 12/12/2026 (ADR 0001):
          banco em sa-east-1 (São Paulo). Ao usar o template num cliente, confirme a região. */}
      <p>
        As mensagens do formulário ficam guardadas no Supabase, em banco de dados localizado no
        Brasil (região de São Paulo). O site em si, que é estático e não guarda seus dados, é
        servido pelo Cloudflare Pages, que usa servidores em vários países.
      </p>
      <h2 className="text-xl font-semibold">Por quanto tempo guardamos</h2>
      {/* Retenção definida em 12/12/2026 (ADR 0001): 12 meses a partir do recebimento. */}
      <p>
        Guardamos cada mensagem por 12 meses a partir do recebimento e depois a apagamos. Se você
        pedir a exclusão antes disso, apagamos antes.
      </p>
      <h2 className="text-xl font-semibold">Seus direitos</h2>
      <p>
        Você pode pedir confirmação, acesso, correção, anonimização, portabilidade ou exclusão dos
        seus dados e revogar o consentimento a qualquer momento, escrevendo para{" "}
        <a href={`mailto:${site.email}`} className="underline underline-offset-4">
          {site.email}
        </a>
        . Também pode reclamar à ANPD.
      </p>
      <p className="text-sm text-zinc-700">Última atualização: {atualizacao}.</p>
    </article>
  );
}
