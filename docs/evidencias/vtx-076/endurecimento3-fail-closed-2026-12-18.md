# VTX-076 — terceiro endurecimento fail-closed do instrumento

Parcial nomeada (não concluída), produtor Devi na rodada watchdog
das 21:05 de 2026-12-18, sobre a main
`1ff6ab596c12c48aadb32d88b79e348b8d9fc59a`, fila com 2 PRs abertos
(#809 VTX-252, #763 VTX-227); a main avançou durante a
preparação com o merge do PR #804 e o pacote foi
ressincronizado em união sem reversão antes da escrita, abaixo do teto WIP de 4
de Samuel (14:49), despacho normal e área disjunta dessas frentes.
Nenhuma das 37 pendentes do ROADMAP fecha integral agora sem
decisão ou evidência de Samuel, coleta da VTX-076, validação
comercial ou concepção aprovada; a VTX-076 tem passo executável sem
A2: fechar variantes restantes do mesmo mecanismo fail-closed do
instrumento de frequência, só com sintético.

## Sondagem e correção

Sondagem limitada com registros sintéticos sobre a main reproduziu
escapes aceitos pelo validador:

- Caminho com homóglifo de outro alfabeto (cirílico/grego no lugar
  de letra latina) era aceito: mesmo nome visual em outra chave,
  dividindo a frequência e fabricando ausência no universo.
- Caminho com curinga, expansão ou separador de comando
  (`knowledge/*.md`, `{INDEX,ROADMAP}.md`, `$HOME/...`, `;`, `&`)
  era aceito sem identificar um arquivo só.
- Nome reservado de sistema (`CON.md`, `aux.txt`) era aceito como
  caminho canônico multiplataforma.
- Texto de lacuna com atribuição em outra grafia passava:
  separador com espaços (`senha - valor`), cópula com valor
  (`senha é valor-sintetico`, `password is valor-sintetico`),
  esquema sem dois-pontos (`Authorization Basic valor`), rótulo
  `auth:` e contato/URL disfarçados (`[arroba]`/`ponto`, espaço
  após o arroba, `www.`, `hxxps://`, `https : //`), além de
  documento pessoal com separador variante e telefone formatado.

Correção no mesmo instrumento (`scripts/arsenal/medir_uso.py`),
sem validador novo: caminho recusa letra não latina, curinga e
nome reservado; o padrão proibido cobre as grafias acima. A coleta
vigente serviu de controle contra sobrebloqueio e apertou o
desenho: hífen só conta como separador com espaços (slug como
`rotacao-token-canal-decisoes.md` continua válido) e a cópula só
com valor com dígito, hífen ou sublinhado (prosa como "credencial
e envio de dados" continua válida). Acento latino (`café.md`),
rota dinâmica com colchetes (`[id]`) e caminho com parênteses
continuam aceitos; o esquema espelho
(`registro/frequencia-acesso/esquema.json`) ganhou a mesma recusa
de curinga no padrão de caminho.

## Evidência

- Regressão nova `TestEndurecimento3FailClosedVTX076` (2 testes,
  8 caminhos recusados, 4 legítimos, 14 textos recusados e 5 de
  prosa legítima) em `tests/test_medicao_arsenal.py`.
- Suíte do arquivo local em árvore simulada: 30/30 testes.
- Coleta vigente intacta: os 531 registros de
  `registro/frequencia-acesso/2026-12.jsonl` na main continuam
  válidos no validador endurecido (531 válidos, 0 inválidos, ids
  únicos), antes do registro deste produtor.
- `py_compile` ok e JSON do esquema válido. Ruff indisponível no
  ambiente local do produtor e suíte completa não rodada
  localmente; declarado aqui e no PR. O CI integral roda na HEAD
  do PR e o veredito é do revisor independente nessa HEAD.

## Declaração de reuso

Reaproveitados sem duplicar: o instrumento `medir_uso.py` e seu
teste (PRs #335/#605 e os dois endurecimentos de 2026-12-17), o
esquema, o README e a fixture do registro, o inventário do arsenal
(entregável da VTX-076) e as evidências anteriores de
endurecimento. Nenhum agregador, validador ou registro novo foi
criado; a tela da plataforma de acompanhamento (F11) consome o
mesmo contrato, agora também sem homóglifo nem curinga dividindo
a frequência.

## Pendências nomeadas

- Coleta até 2027-01-13 (tempo): relatório final só ao fechar o
  período, decidindo com evidência o que sai, o que muda de prompt
  e o que vira tarefa; sem amostra suficiente, a VTX-076 segue
  parcial nomeada. Dono: tempo de coleta, com registro obrigatório
  por execução/PR de cada agente.
- VTX-078 (`revisao.py`), VTX-079 (`seguranca.py`) e VTX-080
  (`prontidao_deploy.py`) seguem bloqueadas pela dependência da
  VTX-076; nenhum foi implementado neste pacote.
- Economia de tokens segue não mensurável sem pares comparáveis
  antes/depois versionados; ausência não é economia zero.

Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa. Só sintético. Produtor não
revisa nem mescla o próprio PR.
