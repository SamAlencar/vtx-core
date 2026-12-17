# VTX-149 — endurecimento do AAD, do registro mínimo e do envelope (17/12/2026)

## Estado reverificado e aceite

A VTX-149 (medição de tokens, franquia com pausa e BYOK) já estava
`concluído` no mestre sobre a main
`d0974fd2ce90b7e40529fe7c817632f574c3d15d` (fechamento no PR #547,
merge em 2026-12-16), fora do ROADMAP por já estar concluída, com
entregável `knowledge/engenharia/ia/medicao-tokens-byok.md` e domínio em
`templates/web-next/src/agentes/harness/medicao.ts` e `chaves-byok.ts`.
Os limites nomeados no fechamento seguem fora do domínio e do produto
adotante: adaptador real de usage, persistência transacional/RLS,
entitlement Premium operacional e vault/KMS/rotação. Este pacote não
reabre a tarefa nem declara esses limites como entregues; corrige
defeitos fail-open reproduzidos no domínio já mesclado, mantendo o
status `concluído`.

## Defeitos reproduzidos (sondagem adversarial, só sintético)

- **AAD ambíguo por NUL:** a referência opaca só recusava espaço
  (`\s`), então NUL passava e contextos distintos geravam o mesmo AAD
  na junção com `\u0000` — envelope cifrado para um contexto decifrava
  em outro contexto, contra a regra de vínculo usuário/projeto/provedor.
- **Referência "opaca" sem formato:** e-mail, documento, controle
  (ESC), bidi, zero-width e texto sem teto de comprimento entravam no
  registro mínimo e no contexto, contra a regra de nunca guardar texto
  livre ou dado pessoal.
- **Getter gerando registro inconsistente:** `criarRegistroUso` lia
  `tokensEntrada`/`tokensSaida` na totalização e de novo na montagem;
  getter que muda entre as leituras persistia contador diferente do
  validado (inclusive negativo) com o total da primeira leitura.
- **Campo extra ignorado em silêncio:** prompt/chave em campo extra do
  registro e chave em claro ao lado do envelope eram ignorados; campo
  extra não enumerável do contexto também passava, e o erro de campo
  extra do contexto ecoava o nome do campo, que pode ser o próprio dado
  colado por engano.
- **Base64 "canônica" com padding excessivo:** IV, tag, ciphertext e
  chave mestra aceitavam padding além do canônico, e o ciphertext era
  decodificado antes de qualquer teto de comprimento.
- **Chave do provedor com controle interno:** ESC e demais controles
  (exceto NUL) eram cifrados como vieram; timestamp com ano anterior a
  0100 era recusado mesmo existindo (`Date.UTC` mapeia 0..99 para
  1900..1999); cache `null` virava zero como se fosse omissão; objeto
  nulo quebrava com erro cru; `-0` era persistido.

## Correção (mesmos módulos, sem ampliar escopo)

- `referenciaOpaca` exportada de `medicao.ts` e reutilizada pelo
  contexto BYOK: só letras, dígitos e `._:/+-`, até 128 caracteres,
  aparada; e-mail, documento com dígito verificador válido (CPF/CNPJ
  sintéticos nos testes), controle, bidi e invisível recusados. Sem
  NUL, a junção do AAD é inequívoca e idêntica à anterior para
  referências válidas — envelope cifrado pelo código antigo com
  referência válida decifra no novo (conferido localmente).
- `recusarCamposExtras` exportada e reutilizada em registro, contexto e
  envelope: campo fora do contrato, inclusive não enumerável ou
  símbolo, é recusado sem ecoar nome nem valor.
- Leitura única de cada campo em `criarRegistroUso` e
  `decifrarChaveByok`; objeto nulo/array vira erro nomeado; cache
  `undefined` normaliza para zero e `null` é recusado; `-0` normaliza
  para zero; timestamp conferido no ano literal com `setUTCFullYear`
  atômico; pausa de `concluirReserva` em forma algébrica exata perto do
  inteiro seguro.
- Base64 canônica com ou sem o padding final; padding excessivo ou
  deslocado recusado, com teto de comprimento antes de decodificar
  (ciphertext até 24576 bytes, o teto real da cifra de 8192 caracteres).
- Chave do provedor sem controle interno (NUL, ESC, DEL, C1), caractere
  de substituição ou surrogate solto; quebra de linha interna segue
  aceita para chave multilinha.
- Guia reconciliado, template web-next 2.1.1 (`VERSION`, `CHANGELOG`,
  `templates/INVENTARIO.json`) e contrato documental estendido.

## Declaração de reuso

Reutilizados: o domínio e os testes Vitest da própria VTX-149 (PR #347
e fechamento PR #547), o guia e a evidência de fechamento de
2026-12-16, o precedente de campo extra recusado do contexto BYOK
(estendido a registro e envelope), o critério de documento só com
dígito verificador válido já usado nos módulos de atividade/catálogo do
acompanhamento e o validador de referência compartilhado entre medição
e BYOK em vez de duplicado. Nenhum módulo novo foi criado.

## Testes e evidência local

- Sondagem adversarial sintética em Node 24 contra o código mesclado
  reproduziu cada defeito acima; a mesma sondagem contra o código novo
  recusa todos, mantendo reserva zero com saldo e totalização como
  estavam (comportamento de contrato, sem mudança).
- Harness Node local com 34 asserções (casos antigos principais,
  regressões novas e compatibilidade de AAD antigo → novo) verde.
- Regressões permanentes em
  `templates/web-next/tests/unit/medicao-byok.test.ts` (bloco
  "endurecimento VTX-149 (2026-12-17)"), só com sintético e chave
  mestra efêmera gerada em tempo de execução.
- Ruff indisponível localmente e Vitest/typecheck/suíte completa não
  rodados localmente (sem dependências instaladas neste ambiente);
  declarado — CI integral na HEAD exata é a evidência completa.

## Correção do revisor independente (2026-12-17)

Sondagem adversarial sintética do revisor contra a HEAD do produtor
reproduziu variantes do mesmo mecanismo ainda abertas: documento com
dígito verificador válido em separadores `:`/`_`/`+` ou embutido com
prefixo/sufixo (`ref-<documento>`) e URL passavam como referência
opaca; campo extra era ignorado no uso de tokens e no estado da
franquia e, herdado enumerável, também em registro/contexto/envelope;
chave do provedor aceitava invisível/bidi/espaço unicode interno.
Correção nos mesmos módulos, sem ampliar escopo: documento conferido
por segmento de dígitos/separadores, `://` recusado, campo extra
recusado também em uso/estado e quando herdado, leitura única do
cache na totalização e chave do provedor sem invisível/bidi/espaço
unicode, com regressão Vitest sintética. Referência legítima de
configuração (`provedor/modelo.v2:2026-12-17`), reserva/conclusão
normais e chave multilinha seguem aceitos na sondagem do revisor.

## Correção complementar do revisor (rodada 2026-12-17 14:20)

Nova sondagem sintética contra a HEAD sincronizada reproduziu variantes
do mesmo mecanismo: campo extra herdado não enumerável ou símbolo
passava (só o herdado enumerável era recusado), getter/proxy que lança
ecoava a mensagem crua em registro/contexto/envelope, URL sem esquema
(`exemplo.com/caminho`, `www.`) passava como referência opaca e chave do
provedor aceitava invisíveis fora da lista anterior (seletor de variação
inclusive astral, grapheme joiner, mongolian vowel separator e marcas
interlineares/depreciadas). Correção nos mesmos módulos, sem ampliar
escopo: `recusarCamposExtras` percorre toda a cadeia de protótipos sem
ecoar causa, `lerCampo` lê cada campo uma única vez sem ecoar erro de
getter, URL sem esquema recusada e lista de invisíveis ampliada, com
regressão Vitest sintética e sem sobrebloqueio de referência de
configuração (`provedor/modelo.v2:2026-12-17`) nem de chave multilinha.

## Limites e governança

Limites inalterados, dono produto adotante/Samuel: adaptador real de
usage, persistência transacional/RLS, entitlement Premium operacional,
gestão da chave mestra, vault/KMS e rotação. Somente base técnica F13
já liberada pela A2-2026-002; sem A2 novo, custo, conta, credencial,
provedor, chave real, dado pessoal, cobrança, publicação ou deploy.
ROADMAP sem diff porque status, título e entregável não mudam (paridade
do gerador no gate de qualidade do CI; ROADMAP só pelo gerador
oficial). Produtor não revisa nem mescla o próprio PR; branch congelada
após abrir, aguardando revisão independente na HEAD exata.
