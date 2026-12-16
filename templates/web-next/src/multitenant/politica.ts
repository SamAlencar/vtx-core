/**
 * Política de permissões multi-inquilino (VTX-156).
 *
 * Modelo puro, sem provedor: a mesma decisão que o RLS do banco deve
 * impor (ver knowledge/engenharia/saas-multitenant-auth.md). Negar por
 * padrão: qualquer combinação fora da matriz papel × ação é recusada,
 * e nenhum papel atravessa a fronteira da organização (inquilino).
 */

export type Papel = "dono" | "colega" | "contratante";

export type Acao =
  | "projeto.ler"
  | "projeto.editar"
  | "projeto.comentar"
  | "membro.convidar"
  | "membro.remover"
  | "organizacao.administrar";

export interface Membro {
  usuarioId: string;
  organizacaoId: string;
  papel: Papel;
  /** Disciplinas do colega (ex.: "estrutural"); vazio = nenhuma. */
  disciplinas: readonly string[];
  /** Projetos aos quais o membro tem acesso; dono acessa todos da organização. */
  projetos: readonly string[];
}

export interface Recurso {
  organizacaoId: string;
  projetoId: string;
  /** Disciplina do recurso, quando aplicável (ex.: modelo estrutural). */
  disciplina?: string;
}

const MATRIZ: Readonly<Record<Papel, ReadonlySet<Acao>>> = {
  dono: new Set([
    "projeto.ler",
    "projeto.editar",
    "projeto.comentar",
    "membro.convidar",
    "membro.remover",
    "organizacao.administrar",
  ]),
  colega: new Set(["projeto.ler", "projeto.editar", "projeto.comentar"]),
  contratante: new Set(["projeto.ler", "projeto.comentar"]),
};

/**
 * Decide se o membro pode executar a ação sobre o recurso.
 * Isolamento entre inquilinos é a primeira regra: organização diferente
 * nega tudo, inclusive para o dono da outra organização.
 */
export function pode(membro: Membro, acao: Acao, recurso: Recurso): boolean {
  // Negar por padrão também para entrada inválida em tempo de execução:
  // identificador vazio não casa com outro vazio, e papel/ação fora da
  // matriz não concede nada (nem lança exceção).
  if (!membro.organizacaoId || !recurso.organizacaoId || !recurso.projetoId) {
    return false;
  }
  if (membro.organizacaoId !== recurso.organizacaoId) return false;
  if (!MATRIZ[membro.papel]?.has(acao)) return false;
  if (membro.papel === "dono") return true;
  if (!membro.projetos.includes(recurso.projetoId)) return false;
  // Colega só edita dentro da própria disciplina; leitura e comentário
  // valem para o projeto inteiro ao qual foi convidado.
  if (
    membro.papel === "colega" &&
    acao === "projeto.editar" &&
    (recurso.disciplina === undefined ||
      !membro.disciplinas.includes(recurso.disciplina))
  ) {
    return false;
  }
  return true;
}

export interface Convite {
  organizacaoId: string;
  papel: Papel;
  /** E-mail convidado; o aceite só vale para esse e-mail. */
  emailConvidado: string;
  /** Hash do token enviado por e-mail; o token puro nunca é guardado. */
  tokenHash: string;
  expiraEm: Date;
  usadoEm: Date | null;
  revogadoEm: Date | null;
}

export type ResultadoConvite =
  | { ok: true }
  | {
      ok: false;
      motivo:
        | "expirado"
        | "usado"
        | "revogado"
        | "papel_excede_convidante"
        | "email_divergente"
        | "token_invalido";
    };

export interface AceiteConvite {
  /** E-mail da conta que aceita (já autenticada pelo provedor). */
  email: string;
  /** Hash do token apresentado no link, conferido contra o guardado. */
  tokenHash: string;
}

const NIVEL: Readonly<Record<Papel, number>> = {
  contratante: 1,
  colega: 2,
  dono: 3,
};

/**
 * Valida um convite no aceite: uso único, expiração, revogação, teto
 * de papel, e-mail convidado e hash do token apresentado. Pela matriz,
 * só o dono convida — colega e contratante não convidam nem papel
 * igual ou menor que o próprio.
 */
export function validarConvite(
  convite: Convite,
  convidante: Membro,
  agora: Date,
  aceite: AceiteConvite,
): ResultadoConvite {
  if (convite.revogadoEm !== null) return { ok: false, motivo: "revogado" };
  if (convite.usadoEm !== null) return { ok: false, motivo: "usado" };
  if (agora.getTime() >= convite.expiraEm.getTime()) {
    return { ok: false, motivo: "expirado" };
  }
  if (
    !convite.organizacaoId ||
    convidante.organizacaoId !== convite.organizacaoId ||
    convidante.papel !== "dono" ||
    !(convite.papel in NIVEL) ||
    NIVEL[convite.papel] > NIVEL[convidante.papel]
  ) {
    return { ok: false, motivo: "papel_excede_convidante" };
  }
  if (
    !convite.emailConvidado.trim() ||
    aceite.email.trim().toLowerCase() !==
      convite.emailConvidado.trim().toLowerCase()
  ) {
    return { ok: false, motivo: "email_divergente" };
  }
  if (!convite.tokenHash || aceite.tokenHash !== convite.tokenHash) {
    return { ok: false, motivo: "token_invalido" };
  }
  return { ok: true };
}

/** O último dono de uma organização não pode ser removido nem rebaixado. */
export function podeRemoverMembro(
  membros: readonly Membro[],
  alvo: Membro,
): boolean {
  // Alvo precisa existir na lista (mesmo usuário, organização e papel);
  // duplicidade de linhas não conta como segundo dono.
  const existe = membros.some(
    (m) =>
      m.usuarioId === alvo.usuarioId &&
      m.organizacaoId === alvo.organizacaoId &&
      m.papel === alvo.papel,
  );
  if (!existe || !alvo.organizacaoId) return false;
  if (alvo.papel !== "dono") return true;
  const donos = new Set(
    membros
      .filter(
        (m) => m.organizacaoId === alvo.organizacaoId && m.papel === "dono",
      )
      .map((m) => m.usuarioId),
  );
  return donos.size > 1;
}
