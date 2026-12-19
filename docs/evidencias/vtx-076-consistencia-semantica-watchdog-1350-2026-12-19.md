# VTX-076 — consistência semântica do registro de frequência (watchdog 13:50, 2026-12-19)

Parcial nomeada, não concluída: a coleta segue até 2027-01-13 (tempo) e
VTX-078/079/080 seguem bloqueadas pela dependência. Pacote produzido nos
bastidores sob a regra da vaga do orquestrador (Samuel, 2026-12-19
11:00, refinada 11:08/11:18/11:19): nenhum PR aberto por este produtor;
o orquestrador abre pela vaga sobre a main atual, sincronizando em união
sem reversão se ela avançar. Fila reconfirmada pela API antes de
produzir: único PR aberto #838 VTX-147 parcial nomeada em revisão,
pacote VTX-250 pronto atrás sem disjunção; esta área (VTX-076) é
disjunta das duas e dos pacotes prontos citados, sem branch pronta
localizada deles nas branches recentes.

## Lacuna reproduzida (só sintético, sobre a main 1df7fc50)

Os endurecimentos anteriores fecharam grafia, caminho, teto e leitura,
mas a consistência semântica do registro passava aberta:

- `resultado` `aprovado`, `mesclado` ou `correcao_solicitada` com
  `pr: null` validava — desfecho de revisão sem objeto revisável
  entraria na coleta como se houvesse PR aprovado/mesclado.
- `resultado` `concluido_sem_pr` com `pr` inteiro validava — conclusão
  declarada sem PR amarrada a um PR concreto.
- Registro com `data` de outro mês dentro do arquivo mensal
  `AAAA-MM.jsonl` era lido como válido — inflaria a cobertura do mês
  do arquivo e escaparia do período declarado da coleta.
- `fonte` citada por registro `declarado` apontando para caminho
  inexistente era aceita mesmo com a raiz conhecida; só o
  `retrospectivo` tinha a fonte conferida como versionada, embora o
  README do registro defina `fonte` como "caminho versionado que
  comprova o registro" para qualquer origem.

## Correção fail-closed (mesmo instrumento, sem registro novo)

- `validar_registro_acesso` recusa `resultado_exige_pr` quando
  aprovado/mesclado/correção não traz `pr` inteiro dentro do teto, e
  `concluido_sem_pr_com_pr` quando a conclusão sem PR cita um número.
  `pr_aberto`, `em_andamento` e `bloqueado` seguem livres: o produtor
  declara antes de o número existir (179 registros vigentes de
  `pr_aberto` sem número, conferidos na coleta da main).
- `ler_registros_acesso` conta inválido o registro cuja `data` está
  fora do mês do arquivo mensal `AAAA-MM.jsonl` (diretório ou arquivo
  único), e o registro cuja `fonte` citada não existe versionada
  quando a raiz é conhecida, qualquer que seja a origem.
- Espelho no contrato: `esquema.json` ganha as duas regras
  resultado × PR em `allOf` e a descrição do campo `pr`; o README do
  registro registra a consistência semântica. Nenhum campo novo.

## Evidência

- Regressões novas em `tests/test_medicao_arsenal.py`
  (`TestConsistenciaSemanticaVTX076`): 15 mutações recusadas
  (3 resultados × 5 formas de `pr` inválido), concluído sem PR com
  número recusado, data fora do mês contada inválida em diretório e em
  arquivo único, fonte fantasma declarada excluída e fonte versionada
  aceita; 8 controles legítimos aceitos (inclui `pr_aberto` sem
  número). A fixture de revisor aprovado do teste de agregação passou
  a citar o PR, como a coleta vigente já fazia.
- Local, na árvore da main: `tests.test_medicao_arsenal` 37/37,
  `tests.test_fluxo_entre_agentes` + `tests.test_vtx248_registro`
  verdes em árvore Git inicializada (a fonte versionada exige
  `git ls-files`, como no CI); a coleta vigente inteira continua
  válida sob as regras novas (669 registros, 0 inválidos, antes do
  registro deste produtor). Ruff indisponível local, declarado; lint e
  CI integral na revisão independente da HEAD exata.

## Declaração de reuso

Reaproveitados: o instrumento `scripts/arsenal/medir_uso.py` e suas
regressões, o esquema espelho e o README do registro de frequência, a
fixture sintética do contrato e os endurecimentos anteriores da
VTX-076 (evidências em `docs/evidencias/vtx-076/`). Consultado o estado
das frentes e a coleta vigente para não sobrebloquear a convenção real
de `pr_aberto` sem número. Nenhuma lacuna de base encontrada: o
mecanismo de validação existente comportou a correção sem script,
registro ou dependência nova.

## Pendência nomeada

Coleta até 2027-01-13 (tempo, sem dono humano) e, ao fim dela, o
inventário priorizado que destrava VTX-078/079/080. Frequência
declarada não prova desuso. Sem A2, custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio pacote.

## Nota de sincronização (2026-12-19)

Com autorização expressa de Samuel em 2026-12-19 para trabalhar da
árvore baixada e enviar pela API helper, o pacote do produtor
(HEAD `10fed0522f0bc9d0dc5525cc6bf3e3542844ee0d`, atrás 26) foi
sincronizado em união sem reversão sobre a main
`194ab589c62c20548c4ed48485c70a3761d5b500` (merge do PR #843,
VTX-311, incorporado em união durante a sincronização): arquivos dos merges
intermediários preservados, diário/INDEX/mestre só com a nota da
VTX-076, frequência em união com 684 ids únicos e ROADMAP fora do
diff (status inalterado). Nenhum PR foi aberto por esta sincronização — o pacote
segue pronto para a vaga do orquestrador, parcial nomeada, com a
pendência de coleta até 2027-01-13 inalterada.

## Nota de abertura pela vaga (2026-12-19, pós-merge do #845)

O orquestrador abriu este pacote pela vaga após o merge do PR #845
(VTX-248), com a fila do `vtx-core` reconfirmada zerada pela API
imediatamente antes da escrita e a main atual
`29cb31f161a2fdd40af945c6cb38e877e4368f1b`. Sincronização em união sem
reversão a partir do HEAD do produtor
`00a6a31d937365b45c3704f8c488b23e3e47da82` (atrás 6): arquivos dos
merges #844/#845 preservados, diário/INDEX/mestre só com a nota da
VTX-076, frequência em união com 692 ids únicos sem perder nenhum id da
main, ROADMAP regenerado só pelo gerador e fora do diff se idêntico.
Disjunção declarada ao abrir: o PR #58 aberto no `vtx-acompanhamento`
(correção da base B da plataforma, frente ativa do chat principal) é de
outro repositório, com arquivos disjuntos deste pacote do core, e segue
intocado. Parcial nomeada preservada (`em andamento`, coleta até
2027-01-13); o abridor não revisa, não dá veredito e não mescla —
revisor independente será despachado pelo orquestrador para a HEAD
exata. Sem A2, custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa; só sintético.
Validação local na árvore sincronizada: `tests.test_medicao_arsenal`
37/37, coleta inteira 692 válidos/0 inválidos sob as regras novas,
`validar_backlog.py`/`validar_index.py` ok, ROADMAP regenerado pelo
gerador (39 pendentes) e idêntico ao da main, fora do diff; ruff
indisponível local, declarado — lint e CI integral na revisão
independente da HEAD exata.

## Correção do revisor independente (PR #846, watchdog 17:02)

CI na HEAD `449c2a07ec2fe91c3e70edc5445a4c4cdbf2248a` veio com
`lint-python` vermelho: EXE001 — `scripts/arsenal/medir_uso.py` perdeu o
bit executável (100755 virou 100644) no envio do pacote. Correção do
revisor: restaurar o modo 100755 no mesmo arquivo, sem mudar a grafia.

Sondagem limitada só com sintético da mesma classe achou escapes
restantes, corrigidos no mesmo instrumento sem sobrebloquear a coleta
vigente (692 válidos/0 inválidos sob as regras novas): arquivo `.jsonl`
com nome fora do contrato mensal (`copia.jsonl`,
`2026-12-copia.jsonl`, `2026-13.jsonl`) escapava da regra do mês só
renomeando; `fonte` apontando para o próprio arquivo mensal da coleta
era prova circular aceita; e fragmento `#L<n>` além do fim do arquivo
versionado passava como evidência. Agora nome fora de `AAAA-MM.jsonl`
válido conta inválido, fonte autorreferente é recusada
(`fonte_autorreferente`, espelho no padrão de `esquema.json`) e a linha
citada precisa existir. Regressões novas
`TestRevisaoVTX076PR846` (3 nomes recusados + controle mensal aceito;
autorreferência recusada; `#L2` aceito, `#L3`/`#L999999` recusados em
arquivo de 2 linhas). Local: `tests.test_medicao_arsenal` 39/39,
`validar_backlog.py`/`validar_index.py` ok, ROADMAP regenerado pelo
gerador (39 pendentes) e idêntico, fora do diff, `py_compile` ok; ruff
indisponível local, declarado — lint e CI integral na HEAD final exata
desta correção. Parcial nomeada preservada (`em andamento`, coleta até
2027-01-13); sem A2, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa; só sintético.

Declaração de reuso do revisor: reaproveitados o instrumento
`scripts/arsenal/medir_uso.py`, suas regressões e fixture sintética, o
esquema espelho e o README do registro, esta evidência e a coleta
vigente para conferir não-sobrebloqueio. Nenhuma lacuna de base
encontrada; nenhum script, registro ou dependência nova.

## Correção do revisor redespachado (PR #846, watchdog 17:21)

Revisor anterior interrompido por timeout após duas correções
(`8d560595`, `ab8a6adc912bc54a23e8dd0b61b8ba545f41aa05`), sem veredito
nem merge, reconciliado sem duplicar. CI na HEAD despachada: 20 verdes,
`unittest`/`ci-required` vermelhos. Diagnóstico pelo log do job:
falha única `test_esquema_frequencia_igual_ao_core` — o esquema do
registro mudou neste pacote sem o espelho
`templates/projeto/registro/frequencia-acesso/esquema.json` acompanhar,
divergindo do contrato de registros do template (decisão de
2026-12-19). Correção: espelho do template idêntico ao esquema do core.

Sondagem limitada só com sintético da mesma classe achou escape
restante da prova circular: `fonte` apontando para o esquema, o README
ou a fixture sintética do registro (ou o espelho no template) era
aceita como evidência da execução. Agora nada dentro do diretório do
registro, core ou template, serve de `fonte`
(`fonte_autorreferente`, espelho no padrão de `esquema.json` e no
README), sem sobrebloquear evidência fora do diretório nem a coleta
vigente (694 válidos/0 inválidos, frequência em união de 694 ids
únicos). Regressões ampliadas em `TestRevisaoVTX076PR846` (6 fontes
circulares recusadas + controle aceito). Local:
`tests.test_medicao_arsenal` + `tests.test_registros_template` 44/44,
`py_compile` ok, `validar_backlog.py`/`validar_index.py` ok, ROADMAP
regenerado pelo gerador e idêntico, fora do diff; ruff indisponível
local, declarado — lint e CI integral na HEAD final exata desta
correção. Parcial nomeada preservada (`em andamento`, coleta até
2027-01-13); sem A2, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa; só sintético.

Declaração de reuso do revisor redespachado: reaproveitados e úteis o
instrumento `scripts/arsenal/medir_uso.py`, suas regressões e fixture
sintética, o esquema espelho e o README do registro,
`tests/test_registros_template.py` (contrato que acusou a divergência),
esta evidência e a coleta vigente para conferir não-sobrebloqueio.
Lacuna só ruff local; nenhum script, registro ou dependência nova.
Na HEAD desta correção o `lint-markdown` acusou MD004 (linha da
evidência começando com sinal de mais lida como lista), corrigido
na grafia sem mudar o conteúdo.
