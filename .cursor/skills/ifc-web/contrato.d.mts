// Declarações do contrato puro (contrato.mjs) para o visualizador.ts.
export declare function validarBytesIFC(bytes: unknown): Uint8Array;
export declare function validarCaminhoLocal(
  caminho: unknown,
  rotulo?: string,
): string;
export declare function validarTipoIFC(tipo: unknown): string;
export declare function validarIdInteiro(
  valor: unknown,
  rotulo: string,
  opcoes?: { permitirZero?: boolean },
): number;
export declare function validarGuids(guids: unknown): string[];
export declare function validarCor(cor: unknown): string;
export declare function validarNomeModelo(nome: unknown): string;
export declare function nomeObrigatorio(valor: unknown, rotulo: string): string;
