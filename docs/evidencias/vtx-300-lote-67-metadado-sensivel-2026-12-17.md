# VTX-300 — lote 67: metadado sensível, campo extra e YAML duplicado (2026-12-17)

Base: `be5eecb5b3ee40f027f39fbd0aeaf9595b7d7543` (main após o merge do
PR #690; PRs abertos ao produzir: #689 VTX-117 e #691 VTX-149, áreas
disjuntas não tocadas; nenhum PR aberto no vtx-acompanhamento).
A main avançou durante a produção (merge do #689, main
`238f6970`): mestre, diário e frequência sincronizados em união
sem reversão sobre ela antes do push.
Produtor não mescla nem revisa o próprio PR.

## Reverificação dos bloqueados (contagem na main atual)

Sem mudança desde o lote 66: **144 registros, 134 completos,
10 pendentes, 0 sem registro**. Os 10 bloqueados seguem intactos:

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

Promover qualquer um dos 10 sem isso inventaria metadado ou
executaria decisão que não é do produtor. O restante executável
real estava no instrumento do aceite.

## Lacunas reproduzidas (só sintético)

Sondagem adversarial sobre `scripts/validar_catalogo.py` da base,
com raiz e registros sintéticos e `hoje=2026-12-17`. Passavam sem
achado, contra o aceite de descoberta/metadados verificáveis:

1. Chave YAML duplicada na raiz, num registro ou num recurso: o
   `safe_load` mantinha a última em silêncio — um segundo
   `documentos:` escondia o catálogo inteiro e um segundo
   `maturidade:` trocava a classificação declarada.
2. Campo extra em registro, em `uso` ou na raiz do catálogo era
   ignorado, inclusive campo de credencial.
3. Segredo, e-mail ou controle em metadado livre (`evidencia`,
   `proprietario`, `criterio` de uso, `caminho`, `referencia`)
   passava; e valor inválido de enum (`tipo`, `maturidade`,
   `curadoria`, `uso.classe`/`carga`) era ecoado sem sanitização
   no achado, com quebra de linha e o próprio segredo.
4. Referência ao próprio `knowledge/catalogo.yaml` ou a arquivo de
   segredo (`.env`) contava como evidência verificável.
5. Recurso `Adotado` (caixa divergente) ou `adotado com restrições`
   sem licença declarada escapava da regra de licença; registro de
   recurso não-objeto ou `id` não textual derrubava o validador com
   exceção em vez de achado nomeado; `link` não-https passava.

## Correção (fail-closed, mesmo validador)

- `carregar_yaml_estrito`: carregador seguro que recusa chave
  duplicada ou não escalar citando só a linha, sem ecoar chave ou
  valor; usado na CLI para catálogo e recursos.
- Allowlist de campos do registro, de `uso` e da raiz; campo não
  reconhecido vira achado nomeado.
- Padrões de segredo/dado pessoal/controle recusados em metadado
  livre e em `caminho`/`referencia`, sem ecoar o valor; achado de
  enum inválido não ecoa mais o valor e rótulo de caminho sensível
  é genérico.
- Referência ao próprio catálogo ou a nome de arquivo de segredo
  (`.env*`, `*secret*`, `*credential*`, `id_rsa*`, `*.pem`/`*.key`/
  `*.p12`/`*.pfx`) não é evidência verificável. Referências
  vigentes a `INDEX.md`/`ROADMAP.md` seguem válidas.
- Recurso: registro deve ser objeto, `id` textual não sensível,
  campos obrigatórios textuais (`revisado_em` também aceita data
  YAML), `link` só https, `status` no enum exato e licença
  declarada exigida também para `adotado com restrições`.
- Nenhum registro do catálogo foi alterado: o validador endurecido
  aprova o catálogo vigente (144/134/10/0) e os 75 recursos.

## Evidência e testes

- `tests/test_vtx300_lote67.py` (7 testes): registro válido,
  campo extra e segredo em metadado recusados sem eco, enum
  inválido sem eco, referência ao catálogo/`.env` recusada, chave
  YAML duplicada recusada, recurso adotado exigindo licença e
  status exato, catálogo vigente e bloqueados intactos.
- Local: 7/7 do arquivo novo e CLI do validador aprovando o
  catálogo vigente em árvore simulada a partir da main; ruff
  indisponível local (declarado) e suíte completa só no CI.
- Contagens antes e depois idênticas: 144 registros, 134
  completos, 10 pendentes, 0 sem registro.

## Declaração de reuso

Reaproveitados sem duplicar: o validador
`scripts/validar_catalogo.py` e seu contrato de achados, o padrão
de endurecimento fail-closed dos lotes 39–66 da VTX-300 e das
VTX-091/VTX-097/VTX-118 (padrões de segredo sem eco, JSON/YAML
estrito sem chave duplicada), a evidência do lote 66 como fonte da
lista de bloqueados e o registro de frequência da VTX-076. Nenhum
documento, script ou template novo além deste arquivo de evidência
e do teste dedicado.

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
  entregável da VTX-300 não mudam, sem diff esperado.

## Correção do revisor independente (HEAD despachada `73a8dfc6`)

Achado do revisor dedicado do ChatGPT numa HEAD anterior,
reverificado e reproduzido só com sintético na HEAD despachada:
em `validar()`, só `nome`/`responsavel` passavam pela verificação
de dados sensíveis — segredo/e-mail/controle em `link`, `licenca`,
`uso_agentes` e `riscos` passava sem achado, e o mesmo mecanismo
alcançava `revisado_em` textual, campo extra e valor aninhado de
campo opcional do recurso, sem regressões sintéticas. Correção
fail-closed no mesmo `scripts/validar_catalogo.py`, sem ampliar
escopo: todo campo do recurso (exceto `id`, já validado) passa por
verificação recursiva de chave/valor contra os mesmos padrões
sensíveis, com achado nomeando só o campo e nunca ecoando nome de
campo sensível nem valor. Regressão sintética nova em
`tests/test_vtx300_lote67.py` cobrindo os quatro campos nomeados e
as variantes do mesmo mecanismo, sem eco. Sem sobrebloqueio: os
75 recursos vigentes seguem aprovados sem alterar registro, e a
contagem do catálogo permanece 144/134/10/0 com os 10 bloqueados
intactos. Local: 7/7 testes do arquivo executáveis fora da árvore
completa (o teste do catálogo vigente roda no CI), ruff
indisponível local declarado; CI integral na HEAD final exata e
veredito do revisor antes do merge. VTX-300 segue parcial nomeada.

## Segunda correção do revisor independente (HEAD `29e9c563`)

Sondagem adversarial sintética do novo revisor sobre a HEAD final
do revisor anterior (CI 22/22 verde, sem veredito nem merge por
timeout) reproduziu variantes do mesmo mecanismo ainda abertas:
segredo partido por seletor de variação (U+FE0F) ou grapheme
joiner (U+034F) passava, atribuição em outra grafia
(`secretKey`/`accessToken`), `Authorization: Token`, chave
privada em minúsculas, CPF/CNPJ sem formatação ou agrupado com
espaços e e-mail `[at]`/`arroba` passavam, campo de credencial
com valor opaco em recurso era ignorado, licença `N/A`/`não
informada`/`desconhecido` em recurso adotado escapava, referência
com controle partindo o segredo era ecoada limpa — reconstruindo
o valor na saída — e YAML malformado ecoava o trecho da linha via
traceback do parser. Correção fail-closed no mesmo validador, sem
ampliar escopo: detecção sobre texto sem invisíveis (Cf, grapheme
joiner, seletores de variação), padrões ampliados espelhando os já
mesclados nas VTX-091/VTX-097, documento só com dígito
verificador válido, campo de credencial recusado pelo nome,
licença comparada sem acento, referência com controle só ecoada
se a forma limpa não for sensível e erro de YAML reduzido à linha,
sem eco. Sem sobrebloqueio: prosa `token dedicado`/`token_count`
e número de 11 dígitos sem dígito verificador passam, os 75
recursos e o catálogo vigentes seguem aprovados sem alterar
registro e a contagem permanece 144/134/10/0 com os 10 bloqueados
intactos. Regressão sintética nova em
`tests/test_vtx300_lote67.py`; ruff indisponível local declarado,
CI integral na HEAD final exata e veredito antes do merge.
VTX-300 segue parcial nomeada.
