# VTX-076 — segundo endurecimento fail-closed do instrumento (2026-12-17)

Parcial nomeada (não concluída). A coleta de frequência de acesso segue
de 2026-12-15 a 2027-01-13; este pacote não encerra a coleta, não
fabrica métrica e não libera VTX-078, VTX-079 nem VTX-080. Frequência
continua sendo declarada: arquivo sem registro é "sem acesso
registrado", nunca prova de desuso.

## Lacunas reproduzidas (sintético, sobre a main `2b328911`)

Sondagem adversarial do instrumento já endurecido uma vez
(`scripts/arsenal/medir_uso.py`) reproduziu, só com registros sintéticos:

- Tipo malformado derrubava o validador: `papel`/`origem`/`resultado`/
  `tipo`/`caminho`/`desfecho_tarefa`/`ci`/tipo de lacuna como lista ou
  dict levantavam `TypeError` (unhashable) em vez de contar linha
  inválida — uma linha corrompida derrubava o relatório inteiro,
  contra a promessa do README do registro.
- `data` no futuro (`2099-01-01`) era aceita: registro datado à frente
  entraria na janela da coleta antes de a execução acontecer.
- Sem tetos: `pr` e `retrabalho_revisao` de 10^18 e 5.000 arquivos num
  único registro inflavam a métrica sem recusa.
- Caminho com quebra de linha, `|`/crase (quebrando a tabela markdown),
  invisível, controle, surrogate (derrubando o encode do relatório),
  percent-encoding (`%2e%2e`) e grafia NFD eram aceitos; o mesmo arquivo
  em duas caixas no mesmo registro não disparava `arquivo_duplicado`.
- Diretório de acessos vazio ou só com `2026-12.JSONL` (maiúsculo)
  gerava cobertura zero em silêncio — a mesma ausência fabricada que o
  primeiro endurecimento fechou para `--acessos` inexistente.
- Agregador confiava em entrada direta não validada (KeyError ou
  inflação) e aceitava id duplicado; lacuna com/sem acento dividia a
  recorrência.
- Evento de invocação/tokens aceitava rotina com texto livre ecoado no
  relatório (inclusive com cara de segredo), campo extra não declarado,
  data futura e tokens de 10^18; arquivo de eventos ausente gerava zero
  invocações indistinguível de evidência de zero usos.
- Segredo em outra grafia na lacuna passava: `senha -> valor`,
  `credenciais=valor`, `codigo_secreto: valor`, `bearer=valor`,
  `api_key=valor`.

## Correção

- Enum validado só com `str` (`_enum`); caminho duplicado comparado por
  NFC+caixa e só para `str`. Tipo malformado conta inválido, sem exceção.
- `data` de registro/evento nunca no futuro, com margem de 1 dia de
  fuso (`data_futura`); o limite `--fim` do período segue podendo ser
  futuro. A fixture sintética, que trazia data futura de exemplo, passou
  a data passada sintética para continuar válida no contrato.
- Tetos generosos espelhados no esquema: `pr` até 1.000.000,
  retrabalho até 100, 500 arquivos e 100 lacunas por registro, tokens
  até 100.000.000 por comparação.
- `_texto_seguro` recusa controle, invisível/formato, surrogate e
  separador de linha/partição; caminho exige NFC, sem percent-encoding
  e sem segmento com espaço na borda ou ponto final. Markdown escapa
  `|` e crase em caminho e lacuna.
- Leitura de diretório descobre `.jsonl` em qualquer caixa e falha sem
  relatório quando não há nenhum.
- Agregador valida cada registro e recusa id duplicado e `invalidos`
  negativo; lacuna recorrente agrupa ignorando caixa, espaços e acento.
- Evento exige conjunto exato de campos, rotina slug canônica, data não
  futura e teto de tokens; relatório ganha `eventos_fonte_presente` e
  limite explícito quando a fonte está ausente.
- Atribuição proibida cobre sinônimos e separadores novos
  (`credenciais`, `autenticação`, `codigo_secreto`, `api_key`,
  `access_token`, `private_key`, `chave_privada/secreta`, `bearer`,
  `basic`; separadores `:`, `=`, `->`, `=>`), sem sobrebloquear prosa
  como "token de leitura para alertas".

## Evidência

- `tests/test_medicao_arsenal.py`: 27 testes, incluindo 8 novos do
  segundo endurecimento (tipo malformado, futuro/tetos, caminho
  controle/percent/NFD/caixa, segredo em outra grafia sem sobrebloquear
  prosa, diretório vazio/`.JSONL`, agregador não validado/duplicado,
  lacuna com acento e markdown escapado, evento/fonte ausente).
  Executados localmente: 27/27.
- Coleta atual intacta: os 199 registros de
  `registro/frequencia-acesso/2026-12.jsonl` na main `2b328911`
  continuam válidos no validador endurecido (199 válidos, 0 inválidos,
  ids únicos), antes do registro deste produtor.
- Ruff indisponível no ambiente local do produtor e suíte completa
  não rodada localmente; declarado aqui e no PR. O CI integral roda
  na HEAD do PR e o veredito é do revisor independente nessa HEAD.

## Declaração de reuso

Reaproveitados sem duplicar: o instrumento `medir_uso.py` e seu teste
(PRs #335/#605 e primeiro endurecimento), o esquema, o README e a
fixture do registro, o inventário do arsenal (entregável da VTX-076) e
a primeira evidência de endurecimento. Nenhum agregador, validador ou
registro novo foi criado; a tela da plataforma de acompanhamento (F11)
consome o mesmo contrato, agora também sem tipo malformado derrubando a
leitura e sem data futura na coleta.

## Pendências nomeadas

- Coleta até 2027-01-13 (tempo): relatório final só ao fechar o
  período, decidindo com evidência o que sai, o que muda de prompt e
  o que vira tarefa; sem amostra suficiente, a VTX-076 segue parcial
  nomeada. Dono: tempo de coleta, com registro obrigatório por
  execução/PR de cada agente.
- VTX-078 (`revisao.py`), VTX-079 (`seguranca.py`) e VTX-080
  (`prontidao_deploy.py`) seguem bloqueadas pela dependência da
  VTX-076; nenhum foi implementado neste pacote.
- Economia de tokens segue não mensurável sem pares comparáveis
  antes/depois versionados; ausência não é economia zero.

## Revisão independente (2026-12-17)

Sondagem do revisor, só com sintético, reproduziu variantes restantes do
mesmo mecanismo e fechou no mesmo instrumento: `tipo` de evento como
lista derrubava a leitura com `TypeError` e rotina sem teto; lacuna
repetida no mesmo registro (caixa/acento) inflava a recorrência;
segredo/contato em grafia disfarçada passava (chave entre aspas,
`api key`/`secret key`/`chave de acesso`/`token de acesso`,
`Authorization` em outro esquema, contato `[at]`/`[dot]` ou sem TLD,
fullwidth e acento trocado); caminho fullwidth ou com seletor de
variação dividia a frequência; `id`/`tarefa`/`projeto` sem teto; chave
extra não textual derrubava a ordenação do erro; `.jsonl` vazio gerava
cobertura zero silenciosa, `.jsonl` aninhado era ignorado em silêncio e
link simbólico lia fora do registro; universo duplicado por caixa
inflava o sem-acesso e tipo malformado no universo derrubava o
agregador. Correção com detecção sobre cópia normalizada (NFKD sem
acento, sem alterar o valor), regressão sintética nova e coleta vigente
revalidada sem sobrebloquear prosa legítima. Sincronização em união sem
reversão sobre a main do merge do PR #696 (VTX-187), preservando
mestre/diário/frequência das duas tarefas.

Sem A2 executada, custo, publicação, segredo ou dado real. Produtor
não revisa nem mescla o próprio PR.
