# VTX-076 — endurecimento fail-closed do instrumento (2026-12-17)

Parcial nomeada (não concluída). A coleta de frequência de acesso segue
de 2026-12-15 a 2027-01-13; este pacote não encerra a coleta, não
fabrica métrica e não libera VTX-078, VTX-079 nem VTX-080. Frequência
continua sendo declarada: arquivo sem registro é "sem acesso
registrado", nunca prova de desuso.

## Lacunas reproduzidas (sintético, sobre a main `a845300e`)

Auditoria adversarial do validador/agregador já mesclados
(`scripts/arsenal/medir_uso.py`, PRs #335 e #605) reproduziu, só com
registros sintéticos:

- Caminho não canônico aceito: `./knowledge/INDEX.md`,
  `knowledge//INDEX.md`, `knowledge/./INDEX.md`, caminho com espaços
  nas bordas, `knowledge/INDEX.md#L1`, `#`, `.` e `knowledge/`. Com só
  a grafia `./knowledge/INDEX.md` registrada, o agregador marcava
  `knowledge/INDEX.md` como sem acesso registrado — ausência
  fabricada — e o mesmo arquivo em duas grafias dividia a frequência
  sem disparar `arquivo_duplicado`.
- `data` de semana ISO (`2026-W51-4`) aceita, fora da comparação de
  texto do filtro de período.
- Período `--inicio lixo` ou invertido filtrava tudo em silêncio:
  cobertura zero indistinguível de ausência de coleta. Caminho de
  `--acessos` inexistente idem: zero válidos e zero inválidos.
- Linha com UTF-8 quebrado derrubava a leitura com
  `UnicodeDecodeError`; chave JSON duplicada na mesma linha era aceita
  com o último valor vencendo em silêncio.
- Universo com caminho duplicado inflava `universo_total` e caminho
  absoluto entrava na lista de sem acesso registrado; falha do
  `git ls-files` virava universo vazio (`0 de 0`).

## Correção

- `_caminho_relativo` exige grafia canônica única (sem `./`, `//`,
  segmento `.` ou `..`, espaços nas bordas; fragmento `#L<n>` com
  `n >= 1` só em `fonte`, nunca em `arquivos[].caminho`), espelhado
  nos `pattern` de `registro/frequencia-acesso/esquema.json` e no
  README do registro.
- `_data_valida` aceita só `AAAA-MM-DD` de calendário, no registro, no
  evento e nos limites `--inicio`/`--fim`; período inválido ou
  invertido levanta erro e a CLI sai sem relatório.
- `ler_registros_acesso` falha com `FileNotFoundError` para caminho
  inexistente; entrada `*.jsonl` que não é arquivo conta inválida.
- Leitura JSONL compartilhada (`_linhas_jsonl`): UTF-8 quebrado, JSON
  inválido, chave duplicada, constante `NaN`/`Infinity` e
  aninhamento excessivo contam como linha inválida, sem exceção;
  erro de leitura do arquivo propaga.
- Universo deduplicado e validado como caminho canônico; falha do
  `git ls-files` propaga como em `contar_historico_git`.
- Lacuna recorrente agrupa ignorando caixa e espaços repetidos em
  `procurado`.

## Evidência

- `tests/test_medicao_arsenal.py`: 19 testes, incluindo 9 novos de
  endurecimento (caminho não canônico, fragmento de fonte, data de
  semana, período, acessos inexistente, linha corrompida, universo,
  lacuna e coleta versionada válida). Executados localmente: 19/19.
- Coleta atual intacta: os 112 registros de
  `registro/frequencia-acesso/2026-12.jsonl` na main `a845300e`
  continuam válidos no validador endurecido (112 válidos, 0
  inválidos) e no esquema atualizado; a fixture sintética também.
  No período oficial 2026-12-15 a 2027-01-13 são 111 registros
  (o retrospectivo de 2026-12-14 fica fora da janela) — contagem de
  cobertura da declaração, não conclusão da coleta.
- Ruff indisponível no ambiente local do produtor e suíte completa
  não rodada localmente; declarado aqui e no PR. O CI integral roda
  na HEAD do PR e o veredito é do revisor independente nessa HEAD.

## Declaração de reuso

Reaproveitados sem duplicar: o instrumento `medir_uso.py` e seu teste
(PRs #335/#605), o esquema e o README do registro, o inventário do
arsenal (entregável da VTX-076), o primeiro relatório de frequência e
a fixture sintética. Nenhum agregador, validador ou registro novo foi
criado; a tela da plataforma de acompanhamento (F11) consome o mesmo
contrato, agora com grafia canônica garantida na fonte.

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

Sem A2 executada, custo, publicação, segredo ou dado real. Produtor
não revisa nem mescla o próprio PR.
