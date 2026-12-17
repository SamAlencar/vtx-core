/**
 * Lógica pura do exemplo sintético do template.
 * Troque pelo primeiro domínio real do projeto, mantendo a regra fora da tela
 * para poder testar sem aparelho nem emulador.
 */
export function saudacao(nome: string): string {
  const limpo = nome.trim();
  return limpo ? `Olá, ${limpo}!` : "Olá!";
}

export function proximoContador(atual: number, limite: number): number {
  if (!Number.isInteger(atual) || !Number.isInteger(limite) || limite < 0) {
    throw new RangeError("contador e limite devem ser inteiros, com limite >= 0");
  }
  return atual >= limite ? 0 : atual + 1;
}
