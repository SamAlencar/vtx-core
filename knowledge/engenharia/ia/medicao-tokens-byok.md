# Medição de tokens, franquia e BYOK

> VTX-149 · F13 · IA aplicada. Domínio independente de provedor; integração de persistência e de provedores é uma etapa separada.

## 1. Modelo de dados

O registro por execução contém somente metadados mínimos:

| Campo | Tipo | Regra |
|---|---|---|
| execucao_id | UUID/string opaca | Único por execução |
| usuario_ref / projeto_ref | UUID/string opaca | Escopo de consumo |
| modelo_ref | string de configuração | Nunca guardar prompt ou resposta |
| tokens_entrada / tokens_saida | inteiro >= 0 | Uso informado pelo adaptador do provedor |
| tokens_entrada_cache | inteiro >= 0 | Subconjunto de tokens de entrada, não somar novamente |
| tokens_totais | inteiro | Entrada + saída |
| registrado_em | timestamp UTC | Auditoria de consumo |

A franquia é uma linha lógica por usuário/projeto e período: limite_tokens, consumidos_tokens, reservados_tokens, periodo_inicio, periodo_fim e estado derivado (ativa/pausada). A chave BYOK é separada: usuario_ref, projeto_ref, provedor, versao, algoritmo, iv, tag e ciphertext. Não persistir chave em claro, prompt, resposta ou conteúdo de erro.

## 2. Fluxo de franquia

1. O servidor autentica o usuário e resolve o projeto e o plano a partir de fonte confiável; não aceita plano Premium informado pelo cliente.
2. Antes da chamada, estima um teto de tokens e reserva atomicamente a quantidade na franquia do usuário/projeto.
3. Se consumidos + reservados + estimativa superar o limite, ou o saldo já estiver zerado, a execução é pausada antes de chamar o modelo. Não há cobrança automática nem tentativa de ampliar a franquia.
4. Ao terminar, o adaptador fornece contagem real. A reserva é liberada e o consumo real é debitado, inclusive em falha quando houver uso reportado. Se o uso real superar a estimativa, registrar o estouro e pausar ao atingir/superar o limite.
5. Persistência concorrente deve executar reserva/finalização em transação serializável ou UPDATE condicional atômico por usuário/projeto/período. A função pura deste pacote não substitui esse lock/controle no banco.

reservarFranquia e concluirReserva implementam a política de domínio. criarRegistroUso normaliza o registro mínimo e rejeita contadores inválidos, referência fora do formato opaco (`referenciaOpaca`: só letras, dígitos e `._:/+-`, até 128 caracteres — espaço interno, e-mail, documento com dígito verificador válido em qualquer grafia com os separadores permitidos ou embutido com prefixo/sufixo, URL com ou sem esquema, controle, bidi e invisível nunca entram no registro), campo extra como prompt/resposta/chave (recusado, não ignorado em silêncio, inclusive herdado não enumerável ou símbolo, e também no uso de tokens e no estado da franquia; getter que lança é recusado sem ecoar a causa) e `registrado_em` fora de timestamp ISO 8601 em UTC com data existente no ano literal; cache omitido (`undefined`) por chamador JavaScript normaliza para zero em vez de persistir `undefined`, e `null` é recusado como defeito. Cada campo é lido uma única vez, para getter que muda entre validação e montagem não gerar registro inconsistente com o total validado. A contagem deve vir do campo de usage do adaptador real; não estimar tokens a partir de caracteres como se fossem medição.

## 3. BYOK (somente Premium)

- A permissão Premium deve ser verificada no servidor, por entitlement autenticado; o helper rejeita plano free, mas não é uma fonte de autorização.
- cifrarChaveByok usa AES-256-GCM, IV aleatório de 96 bits e autenticação; o AAD vincula usuário, projeto e provedor para impedir troca de envelope entre contextos.
- BYOK_MASTER_KEY é uma chave mestra de 32 bytes em base64, injetada pelo gerenciador de segredos do ambiente servidor. Não versionar, não expor em variáveis NEXT_PUBLIC_*, não colocar em logs e não retornar o plaintext à UI.
- decifrarChaveByok deve ser chamada somente no runtime Node do servidor, imediatamente antes de construir o cliente do provedor. Limpar referências temporárias quando possível; strings JavaScript não permitem garantia de zeroização.
- O envelope contém apenas algoritmo, versão, IV, tag e ciphertext. Rotação de chave mestra exige versionamento explícito e recriptografia controlada.
- A leitura do envelope é fail-closed: IV de 12 bytes, tag de 16 bytes e ciphertext não vazio, todos em base64 canônica (com ou sem o padding final; padding excessivo ou deslocado é recusado, com teto de comprimento conferido antes de decodificar), são exigidos antes de decifrar (`Buffer.from` sozinho ignoraria caracteres inválidos). Campo extra no envelope — por exemplo, a chave em claro ao lado do ciphertext — é recusado, não ignorado, sem ecoar nome nem valor. Adulteração e contexto divergente geram erro genérico, sem ecoar envelope, contexto ou causa interna; a chave decifrada passa pela mesma validação da cifra, então envelope forjado não devolve chave vazia ou defeituosa.
- O contexto do AAD aceita só `usuarioRef`, `projetoRef` e `provedor` como referências opacas no mesmo formato do registro, aparadas nas pontas (campo extra, inclusive herdado não enumerável ou símbolo, é recusado sem ecoar o nome; getter que lança não ecoa a causa). Como a referência opaca exclui NUL e demais controles, a junção do AAD é inequívoca entre contextos distintos — antes, referências com NUL podiam fazer contextos diferentes gerarem o mesmo AAD — e envelopes já cifrados com referências válidas seguem decifrando. Chave do provedor com espaço ou quebra de linha nas pontas é recusada na cifra, em vez de cifrada como veio ou aparada sem aviso; controle interno (NUL, ESC, DEL, C1), invisível/bidi, espaço unicode, caractere de substituição e surrogate solto também são recusados, com quebra de linha interna aceita para chave multilinha.
- Não há KMS, vault, rotação, provedor ou armazenamento real conectado neste incremento. Não cadastrar chaves reais durante testes.

## 4. Exemplo de domínio

```ts
const reserva = reservarFranquia(estado, estimativaMaxima);
if (reserva.status === "pausada") return { status: "FRANQUIA_ESGOTADA" };

try {
  const resposta = await chamarModelo();
  const uso = criarRegistroUso({
    execucaoId, usuarioRef, projetoRef, modeloRef,
    tokensEntrada: resposta.usage.inputTokens,
    tokensSaida: resposta.usage.outputTokens,
    tokensEntradaCache: resposta.usage.cachedInputTokens ?? 0,
    registradoEm: new Date().toISOString(),
  });
  // Persistir uso + concluir reserva na mesma transação do repositório.
} finally {
  // Em falha sem usage, liberar a reserva sem debitar tokens não observados.
}
```

O exemplo ilustra o contrato, não uma integração executada. O adaptador deve mapear nomes de usage por provedor sem persistir payloads.

## 5. Testes e limites

Vitest cobre soma e validação dos contadores, registro sem prompt/resposta (referência opaca sem e-mail/documento/controle, campo extra recusado, leitura única contra getter, timestamp UTC existente no ano literal e cache omitido), reserva dentro/fora da franquia, finalização/pausa, acesso Premium, cifra/decifra, adulteração e vínculo de contexto (contexto aparado, NUL sem ambiguidade de AAD, campo extra recusado sem ecoar o nome, envelope só com os cinco campos do contrato, base64 canônica sem padding excessivo, chave com espaços nas pontas ou controle interno recusada e envelope malformado recusado antes de decifrar). Esses testes exercitam funções puras e criptografia local com chave efêmera; não comprovam persistência concorrente, RLS, entitlement real, integração com provedor, contagem de usage em produção, gestão/rotação da chave mestra ou cobrança.

## 6. Checklist

- [x] Modelo mínimo de uso por usuário/projeto, sem prompt/resposta.
- [x] Reserva de franquia antes da chamada e pausa sem cobrança automática.
- [x] BYOK restrito a Premium no contrato e cifrado com AES-256-GCM.
- [x] Testes de domínio e criptografia local.
- [x] Envelope BYOK validado fail-closed na leitura e registro mínimo sem texto livre.
- [ ] Adaptador real de usage, persistência transacional/RLS e entitlement Premium do produto.
- [ ] Gestão operacional da chave mestra, vault/KMS e rotação.

## 7. Referências

- Node.js Crypto: https://nodejs.org/api/crypto.html
- Supabase Row Level Security: https://supabase.com/docs/guides/database/postgres/row-level-security
- AI SDK — Usage: https://ai-sdk.dev/docs/ai-sdk-core/generating-text

Sem chave real, provedor, conta, cobrança, serviço pago ou dado de cliente. A2-2026-002 cobre somente a base técnica F13; qualquer integração externa, segredo operacional, envio de dados ou custo exige decisão própria.
