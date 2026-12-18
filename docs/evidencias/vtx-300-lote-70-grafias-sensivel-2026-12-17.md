# VTX-300 — lote 70: grafias que escondiam dado sensível (2026-12-17)

Base: `be3ee7c0f6dd96b9154eb67ec475c1f2c78d05af` (main reverificada
pela API ao despachar; PRs abertos #728 VTX-081 e #731 VTX-251, áreas
disjuntas não tocadas). A main avançou durante a produção (merge
do PR #728/VTX-081, main `c9b149b1`): mestre, diário e frequência
ressincronizados em união sem reversão sobre ela antes do push
(frequência em união, ids únicos). Produtor não revisa nem
mescla o próprio PR.

## Reverificação dos bloqueados (contagem na main atual)

Sem mudança desde o lote 69: **144 registros, 134 completos,
10 pendentes, 0 sem registro** e 75 recursos. Os 10 bloqueados
seguem intactos:

- Seis exclusões de escopo da matriz do lote 36, mantidas fora pela
  decisão A2-2026-003: `versionamento-ifc.md` (VTX-151),
  `funcoes-de-dominio.md` (VTX-146), `graphify.md`,
  `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md`. Dono do desbloqueio: Samuel
  (revogar a exclusão).
- Registros de tarefas não concluídas: backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço
  (VTX-292) e golden paths (VTX-285), todas `em andamento` no
  mestre. Dono do desbloqueio: cada tarefa fechar com evidência
  verificável.

Nenhuma promoção, atribuição de maturidade, proprietário ou revisão
foi inferida; A2-2026-003 não foi executada. O restante executável
real estava no instrumento do aceite de metadados/descoberta.

## Lacunas reproduzidas (só sintético)

Sondagem adversarial sobre `scripts/validar_catalogo.py` da base,
só com valores sintéticos montados em tempo de execução. Variantes
dos mecanismos dos lotes 67 (metadado sensível) e 69 (identificador
como número) ainda escapavam só pela grafia:

1. Identificador válido agrupado com separador não canônico — só
   pontos, só hífens, barras, underscore, espaços ou misto no CPF;
   espaços ou só pontos no CNPJ — passava, embora a forma canônica
   e a sem formatação fossem recusadas.
2. Identificador válido com **três** zeros à esquerda gravado sem
   aspas vira inteiro de 8 dígitos (CPF) ou 11 dígitos (CNPJ) e
   escapava; o lote 69 e a correção do revisor cobriam até dois.
3. Campo de credencial **aninhado** em campo opcional de recurso
   aninhado passava: só o nome no topo era recusado e o valor
   opaco não casa padrão algum. O mesmo valia para grafias do nome
   no topo (com hífen, espaço ou plural).
4. Atribuição com chave entre aspas ou seta, `Authorization:` com
   valor opaco sem bearer/basic/token, webhook com segredo no
   caminho e URL com senha embutida passavam.
5. Marca combinante ou separador de linha partindo a
   palavra-chave/token, acento no domínio do e-mail e e-mail
   ofuscado (`[dot]`, ponto espaçado, percent-encoding do `@`/ponto)
   passavam.

## Correção (fail-closed, mesmo validador)

- `_contem_documento`: agrupamento 3-3-3-2 (CPF) e 2-3-3-4-2
  (CNPJ) com qualquer separador de ponto/hífen/barra/underscore/
  espaço, misto inclusive; o dígito verificador segue sendo o
  portão.
- `_numero_contem_documento`: até três zeros à esquerda perdidos
  (8–10 dígitos completam o CPF, 11–13 completam o CNPJ); abaixo
  de 8 dígitos o número comum não é completado.
- `_campo_credencial`: nome normalizado sem acento, caixa ou
  separador, conferido no topo e em qualquer mapa aninhado da
  varredura recursiva; `token_count` e `autenticacao` passam.
- Padrões ampliados: atribuição com aspas/seta, `Authorization`
  opaco, webhook Slack/Discord e URL com senha embutida.
- Detecção sobre a forma decomposta sem marcas combinantes (Mn/Me),
  invisíveis (Cf) e separadores de linha/parágrafo (Zl/Zp), com
  `%40`/`%2e` decodificados só para detectar; e-mail com `[dot]`,
  ponto espaçado e domínio acentuado é recusado.
- Sem sobrebloqueio: versão, data, agrupado sem dígito
  verificador, prosa sobre token/senha no cofre, `token_count`,
  número comum de 8 dígitos e URL com `%40` no caminho passam.
  Nenhum registro do catálogo ou dos recursos foi alterado: o
  validador endurecido aprova o vigente (144/134/10/0, 75 recursos,
  zero achados na varredura de todos os valores vigentes).

## Evidência e testes

- Regressão sintética em `tests/test_catalogo_coringa.py`
  (`test_grafias_que_escondiam_dado_sensivel_recusadas`),
  identificador e segredos montados em tempo de execução, achado
  sem ecoar valor.
- Local: 3/3 testes do recorte coringa (lotes 68, 69 e 70) e 8/9
  de `tests/test_vtx300_lote67.py` (o nono exige a árvore completa
  do repositório e roda no CI); varredura do catálogo/recursos
  vigentes sem achado novo. Ruff indisponível local (declarado);
  suíte completa e ruff no CI desta HEAD.
- Contagens antes e depois idênticas: 144 registros, 134
  completos, 10 pendentes, 0 sem registro.

## Declaração de reuso

Reaproveitados sem duplicar: o validador
`scripts/validar_catalogo.py`, sua conferência de dígito verificador
e padrões sensíveis (lote 67), a varredura iterativa por identidade
(lote 68) e a conferência de número aninhado (lote 69);
`tests/test_catalogo_coringa.py` como suíte coringa existente; a
evidência do lote 69 como fonte da lista de bloqueados;
`knowledge/INDEX.md` e o registro de frequência da VTX-076. Nenhum
validador paralelo, documento, script ou template novo além deste
arquivo de evidência.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 10 bloqueados
  acima, até as exclusões serem revogadas por Samuel ou as tarefas
  donas (VTX-251, VTX-147, VTX-292, VTX-285) fecharem com
  evidência.
- O endurecimento não promove registro, não infere metadado e não
  declara maturidade de documento algum.
- Sem A2 executada, custo, publicação, segredo, dado real/pessoal
  ou mudança administrativa. ROADMAP somente pelo gerador oficial
  `scripts/gerar_roadmap.py`; neste lote status, título e
  entregável da VTX-300 não mudam, sem diff esperado e com paridade
  a conferir no gate de qualidade.

## Correção do revisor independente (PR #737)

Sondagem do revisor, só com sintético montado em tempo de execução,
reproduziu variantes do mesmo mecanismo ainda fora da HEAD do
produtor, fechadas no mesmo validador sem sobrebloquear contagem
(`token_count`), tokenização, versão, data nem prosa sobre
token/senha no cofre:

- identificador válido agrupado com dois-pontos, vírgula, ponto e
  vírgula, barra vertical, sinal de mais, ponto médio, travessão ou
  espaço repetido/ao redor do separador;
- campo de credencial aninhado com nome composto, plural ou
  sinônimo (`api-token`, `session_token`, `meu_token`,
  `token_value`, `senha_usuario`, `cookie`, `segredo`,
  `chave-secreta`, `tokens`), inclusive chave em bytes/tupla;
- atribuição com prefixo/sufixo no nome, chave em crase e
  separador seta/barra, percent-encoding (inclusive duplo) e
  entidade HTML do separador, homóglifo cirílico/grego na
  palavra-chave e `Bearer:` com dois-pontos;
- e-mail com espaço ao redor do `@` ou depois do ponto, com
  entidade HTML ou percent-encoding duplo, webhook do Telegram e
  cabeçalho de chave privada PGP com `BLOCK`.

Regressões no mesmo teste coringa; sincronização em união sem
reversão sobre a main `938151d7` (merges do #734/VTX-172 e do #738/VTX-147),
preservando mestre, diário e frequência das duas frentes
(257 registros, ids únicos). Ruff indisponível local declarado;
suíte completa e ruff no CI da HEAD final exata, com veredito do
revisor nessa HEAD. Pendência nomeada inalterada: os 10 bloqueados
acima, donos Samuel e as tarefas VTX-251/VTX-147/VTX-292/VTX-285.
