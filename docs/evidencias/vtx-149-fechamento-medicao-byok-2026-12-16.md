# VTX-149 — fechamento de medição de tokens, franquia e BYOK (16/12/2026)

## Aceite e estado anterior

A VTX-149 pede medição de tokens, franquia com pausa e chave própria
(BYOK). O domínio já estava na main desde 14/12/2026
(`templates/web-next/src/agentes/harness/medicao.ts`,
`chaves-byok.ts`, guia `knowledge/engenharia/ia/medicao-tokens-byok.md`,
testes Vitest e documental; evidência
`docs/evidencias/vtx-149-medicao-tokens-byok-2026-12-14.md`), mas a
tarefa seguia `em andamento` no mestre, sem fechamento formal, e a
revisão do código encontrou lacunas reais de validação.

## Lacunas fechadas neste pacote

- `decifrarChaveByok` não validava o envelope: `Buffer.from` ignora
  caracteres inválidos de base64, IV/tag de tamanho errado só falhavam
  dentro do decifrador, ciphertext vazio decifrava para chave vazia
  aceita e envelope nulo quebrava com erro cru. Agora IV de 12 bytes,
  tag de 16 bytes e ciphertext não vazio em base64 canônica são
  exigidos antes de decifrar; adulteração e contexto divergente geram
  erro genérico sem ecoar envelope, contexto ou causa interna; a chave
  decifrada passa pela mesma validação da cifra.
- `validarContexto` não aparava espaços (`" usr "` e `"usr"` geravam
  AADs diferentes), aceitava espaço interno em referência opaca e
  ignorava campo extra em silêncio, como se ele vinculasse o envelope.
  Agora só `usuarioRef`/`projetoRef`/`provedor` opacos e aparados
  entram no AAD, e campo extra é recusado.
- `cifrarChaveByok` cifrava chave do provedor com espaço ou quebra de
  linha nas pontas exatamente como veio (colagem defeituosa que só
  quebra no provedor). Agora recusa, sem aparar em silêncio.
- `criarRegistroUso` aceitava `registradoEm` qualquer texto, referência
  com espaços (texto livre/dado pessoal no registro mínimo) e
  persistia `tokensEntradaCache: undefined` quando chamador JavaScript
  omitia o cache. Agora exige timestamp ISO 8601 em UTC de data
  existente, referências opacas sem espaços e normaliza cache omitido
  para zero.

Testes Vitest sintéticos novos em
`templates/web-next/tests/unit/medicao-byok.test.ts` cobrem cada
lacuna (chave mestra efêmera gerada em tempo de execução, nenhum
segredo real); o guia foi reconciliado sem apagar os limites.

## Limites nomeados (fora do domínio, sem declarar como entregues)

- Adaptador real de usage por provedor, persistência transacional/RLS
  da franquia e entitlement Premium operacional são do produto que
  adotar o template; as funções puras não substituem transação atômica
  no banco.
- Gestão operacional da chave mestra, vault/KMS e rotação seguem
  decisão/infraestrutura do projeto concreto.
- Bump do template web-next para 1.6.0 (`VERSION`/`CHANGELOG`/
  `templates/INVENTARIO.json`) aplicado na revisão; o PR #517
  (VTX-148) também altera esses arquivos e quem mesclar depois
  ressincroniza o versionamento.

## Governança

Somente base técnica F13 já liberada pela A2-2026-002. Sem A2 novo,
custo, conta, credencial, provedor, chave real, dado pessoal,
cobrança, publicação ou deploy. ROADMAP regenerado somente pelo gerador
oficial `scripts/gerar_roadmap.py` no mesmo diff (66 → 65
pendentes na ressincronização da cadeia sequencial com a main 908f2c48). Produtor não mescla o próprio PR; fechamento
depende de CI verde e revisão independente na HEAD final exata.
