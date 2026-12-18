# VTX-302 — follow-up de variantes e bloqueios B-09 (2026-12-18)

## Estado e base

- Rodada do produtor: 2026-12-18 03:49 America/Sao_Paulo, sobre a
  `main` em `c73e69ee980ff939655751236f98eaf789fcec2f`. O clone falhou
  por DNS (`Could not resolve host: github.com`); o produtor registrou
  só o plano de sondagem, sem alteração de código nem teste executado.
- Revisão corretora independente (rodada watchdog das 04:05): pacote
  documental incompleto completado no mesmo PR, sincronizado em união
  sem reversão sobre a `main` em
  `134368aadbb5f48c788e1dca3baee7e7f85a1935` (mestre, diário,
  frequência e INDEX em união; ROADMAP fora do diff, paridade no gate
  `qualidade`). VTX-302 segue `em andamento`, parcial nomeada.
- Nenhuma regra de Gitleaks foi enfraquecida e nenhum ignore foi
  adicionado. Só valores sintéticos foram usados; nenhum valor aparece
  em relatório (o auditor só conta).

## Sondagem sintética executada — resultado

A bateria positivo/negativo planejada pelo produtor foi executada
contra o auditor da `main`. Positivos que escapavam e foram fechados
no mesmo auditor (`scripts/auditar_superficies_publicas.py`):

1. Separador seta/traço (`api_key → valor`, `api_key — valor`,
   `api_key - valor`), exigindo valor que parece credencial, como o
   separador só de espaço, para prosa não virar achado.
2. Chave com barra ou contrabarra (`api/key = valor`).
3. Esquema `Authorization: ApiKey valor` (Bearer/Basic/token já
   contavam; ApiKey passava).
4. Atribuição por ambiente/índice: `$env:API_KEY = valor`,
   `os.environ["API_KEY"] = valor` e padrão de
   `os.getenv("API_KEY", valor)`.
5. Concatenação de literais (`'syn' + 'thetic…'`) e valor em crase.
6. Senha curta forte (6–7 caracteres, quatro classes), sem baixar o
   piso geral de 8 para palavra comum.

Negativos que sobrebloqueavam e deixaram de contar:

1. Metadado sobre o segredo sem conter o valor: `token_expiry`,
   `password_changed_at`, `secret_version`, `token_rotation`,
   `token_issuer`, `password_algorithm`, `secret_scope` e afins
   (sufixo de metadado na chave).
2. Placeholder instrucional inteiro: `your-api-key-here`,
   `insert-token-here`, `sua-senha-aqui`, `[redacted]`, `(masked)`,
   `<insert api key>`, `{{secrets.API_KEY}}`, `undefined`, `not-set`.
   A mesma marca embutida num valor maior continua achado
   (`your-api-key-here-<valor>`, `[redacted]<valor>`), fail-closed.
3. Prosa documental (`o cabeçalho Authorization descreve o
   mecanismo`, `a senha é redefinida pelo usuário`,
   `senha - redefinida pelo usuario`) segue sem achado.

Regressão sintética nova em
`tests/test_vtx302_auditor_superficies.py`
(`test_variantes_atribuicao_e_prosa_followup_766`): 14 positivos e 18
negativos. Suíte do arquivo local em árvore simulada: 32/32 verde.
Ruff indisponível localmente (declarado); lint fica no CI integral da
HEAD final.

## Parcial nomeada — B-09 / dono: Samuel

Permanecem quatro decisões/limites sob responsabilidade de Samuel,
inalterados por este PR:

- **B-09:** decidir individualmente a proteção das oito branches
  padrão atualmente sem proteção.
- **Intenção dos repositórios:** confirmar individualmente
  `acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token`.
- **Credencial de leitura:** autorizar ou não credencial de leitura
  para consultar alertas de segurança do workflow; HTTP 403 continua
  sendo lacuna, nunca zero alertas.
- **Escopo de logs/artefatos:** decidir entre escopo minimizado de
  leitura ou ajuste formal do critério antes de qualquer inspeção
  integral. A amostra de um artefato e um log por repositório não
  prova ausência absoluta; conteúdo real/pessoal permanece fora.

Nenhuma decisão A2 foi tomada. Nenhuma credencial foi criada/usada,
permissão ou visibilidade alterada, publicação realizada, segredo
exibido, nem dado real/pessoal acessado.

## Reconciliação e reuso

- Mestre e diário de 2026-12-18 preservam VTX-302 como `em
  andamento`, uma entrada cada; ROADMAP não foi editado manualmente
  (status/título/entregável não mudaram).
- Declaração de reuso: reaproveitados e úteis
  `scripts/auditar_superficies_publicas.py` e
  `tests/test_vtx302_auditor_superficies.py` (mesmo auditor e mesmo
  arquivo de testes, sem script novo), evidência do produtor neste
  arquivo, mestre/diário, `knowledge/INDEX.md` e esquema da
  frequência; ROADMAP só consultado. Nenhuma skill ou template novo
  foi criado; lacuna procurada e não achada: nenhuma — as variantes
  couberam no mecanismo existente.
- Frequência de acesso registrada em
  `registro/frequencia-acesso/2026-12.jsonl` (produtor e revisor, em
  união com a `main`).

## Revisão corretora — rodada watchdog das 04:35

Sobre a HEAD `e9c802920c24bae16dca08f8cbd41404ceb42c52` (main
`0f72302e`, atrás 0, CI integral verde reconferido; único comentário
era o parecer técnico do revisor dedicado sobre a HEAD documental
antiga `9fc60217`, sem achado bloqueante e já superado pelas
correções de código). Varredura limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes e fechou no mesmo
auditor: separadores `:=`/`::=`/`<−`/setas `⟶`/`➜`/`↦`/`≔` e
bullets `•`/`·`/`▸` (fracos exigindo valor que parece credencial),
`Authorization: ApiKey: valor`, `environ.setdefault`/`setenv` com
padrão, concatenação de literais com `.`/`||`, valor em aspas
triplas e marca placeholder mascarando valor maior embutido
(`redacted-<valor>`, `example-<valor>`, `insert-<valor>-here`).
Sobrebloqueios corrigidos sem afrouxar: `your api key`,
`replace-me`/`change-me` e referência `process.env.API_KEY`;
`example-token-123` e `insert-your-api-key-here` seguem mascarados,
prosa com bullet/seta segue sem achado. Regressão nova
`test_variantes_separador_placeholder_revisor_766b` (20 positivos,
9 negativos); suíte do arquivo local em árvore simulada: 33/33
verde. Ruff indisponível localmente (declarado); lint no CI integral
da HEAD final. Variante fora da HEAD final vira follow-up nomeado
(ex.: chave `secret_file`/`api_key_file` com valor que não é caminho
segue tratada como metadado de arquivo). Parcial nomeada e os quatro
bloqueios do dono Samuel inalterados; nenhuma A2 executada.

Produtor não revisa nem mescla o próprio PR; o veredito é do revisor
corretor independente na HEAD final exata.
