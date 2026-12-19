# Evidência VTX-161 — endurecimento do portão de preparação (2026-12-18)

VTX-161 segue **aguardando (parcial nomeada)**, sem conclusão: o pacote
de preparação já estava entregue e o restante final continua sendo
gatilho comercial/decisão do Samuel, termo revisado por advogado,
produto testável e turma real de 5 a 10 projetistas. Base conferida
pela API: `main` em `0e0a38f66e6b024d8cf4600a8e94518f2ecd9a20`, fila
com 2 PRs abertos (#812 VTX-285 e #763 VTX-227, áreas disjuntas, não
tocadas), abaixo do teto WIP de 4 de Samuel (2026-12-18 14:49).
Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem decisão
ou evidência do Samuel, coleta, validação comercial ou concepção
aprovada; este é o passo executável sem A2 da VTX-161.

## Restante executável encontrado (sondagem só com sintético)

O contrato anterior conferia presença de seções e trechos. Acrescentar
ao documento, sem remover trecho exigido, texto sintético declarando
programa ativado e turma formada, convites enviados a projetistas
convidados, dados reais coletados com sessões realizadas e resultados
do alpha, termo vigente com termos assinados, recrutamento sem
aprovação do Samuel ou preço fechado com resultado garantido mantinha
o contrato verde — ativação por deriva de texto, exatamente o que o
estado `aguardando` deve impedir. Além disso, o checklist de ativação
dizia que a dependência VTX-084 seguia `a fazer` no mestre, estado
defasado: o mestre já marca a VTX-084 `concluído`.

## Correção fail-closed

- `tests/test_vtx161_programa_alpha.py`: varredura normalizada (sem
  acento, invisível ou largura cheia, só para detectar e sem ecoar
  valor) recusando ativação declarada, convite/contato/documento,
  dado real ou medição declarada, termo vigente, execução sem o
  Samuel e preço/promessa; regressões sintéticas por código de
  violação, grafia disfarçada (invisível, largura cheia, contato com
  `[at]`/`ponto`) e prosa legítima de preparação sem sobrebloqueio
  (`programa não ativado`, `nenhum projetista foi convidado`,
  `nenhum dado real foi coletado`, `termo não vigente`, convite
  modelo `não enviar sem aprovação`, `preço [A CONFIRMAR — Samuel]`,
  exemplo sintético que `não é medição real`).
- `knowledge/processos/programa-alpha.md`: item da dependência
  VTX-084 marcado como concluído com evidência no mestre, sem ativar
  o programa (demais portões abertos), e portão de preparação
  explícito na seção 9 — ativação legítima muda status, mestre,
  diário e contrato no mesmo pacote, com evidência da decisão do
  Samuel.
- Reconciliação: mestre só com a nota da VTX-161, diário 2026-12-18
  com uma entrada `aguardando`, registro de frequência do produtor
  em união de ids únicos; ROADMAP fora do diff (status, título e
  entregável inalterados), paridade pelo gerador no gate qualidade.

## Declaração de reuso

Reaproveitados, sem duplicar: o pacote e o contrato da VTX-161 já
mesclados; o padrão de normalização só para detectar e de códigos de
violação sem eco já usado no endurecimento do portão de preparação
da VTX-083 (`tests/test_vtx083_papeis_administrativos.py`), adaptado
às declarações próprias do programa alpha; fluxo de entrevista
(VTX-084), métricas da software house e governança citados no
documento; catálogo, roteamento e INDEX vigentes. Lacuna procurada e
não achada: validador genérico de portão de preparação reutilizável
entre tarefas — cada contrato cobre só as declarações da sua tarefa,
sem duplicar catálogo, links ou backlog, que seguem com os
validadores próprios. Nenhuma minuta da VTX-160, papel da VTX-083 ou
captura da VTX-162 foi tocada.

## Verificação do produtor

- Sondagem sintética equivalente aos padrões do contrato sobre o
  documento final: 0 violações; 6 variantes recusadas, uma por
  código; grafia disfarçada (invisível, largura cheia, `[at]`)
  recusada; prosa legítima de preparação sem sobrebloqueio.
- Ruff indisponível local nesta sessão (declarado); suíte do arquivo
  e CI integral na HEAD exata ficam para a revisão independente, que
  também sincroniza em união se a `main` avançar. Produtor não mescla
  nem revisa o próprio PR; branch congelada após abrir.

## Revisão corretora independente (PR #813)

Sondagem limitada de variantes do mesmo mecanismo, só com sintético
(41 declarações), reproduziu escapes da HEAD do produtor — só 2
recusadas — e fechou no mesmo contrato fail-closed, sem ampliar
escopo: `alpha ativado`, ativação do programa concluída, programa em
operação/funcionando, turma pronta com projetistas, projetistas
selecionados, convites despachados/disparados, projetistas foram
convidados, sessões realizadas com participantes no meio, dados dos
participantes coletados, resultados mostram, medições reais
concluídas, termo assinado no singular, assinaturas obtidas, sem o
Samuel, sem aprovação dele, não precisa de aprovação, preço de valor,
custa valor, garantimos/prometemos resultado, inglês equivalente,
homóglifo de outro alfabeto, ênfase Markdown e hífen entre as
palavras. Após a correção, 40 das 41 são recusadas; a restante
(`chamar no WhatsApp do participante`) não declara contato feito e
segue fora, com `wa.me`/`t.me` e contato sem ponto recusados.
Prosa legítima de preparação sem sobrebloqueio novo, incluindo
`sessões planejadas, ainda não realizadas`, `ativação não concluída`
e o portão `não enviar sem aprovação do Samuel` / `não recrutar sem
aprovação do Samuel`, que a HEAD do produtor bloqueava; a lista da
seção 9 foi reescrita em forma nominal sem mudar o sentido. Suíte do
arquivo 13/13 local em árvore simulada, `py_compile`/YAML/JSONL ok,
ruff indisponível local declarado, lint no CI. Reuso da revisão: o
mesmo contrato e a declaração acima, sem arquivo novo; lacuna
genérica de validador de portão segue como registrada. VTX-161 segue
aguardando, parcial nomeada, pendências abaixo inalteradas.

## Restante nomeado (não concluído)

1. **Gatilho comercial (Samuel):** decisão de ativar, adiada até 3
   clientes pagantes; antecipar é decisão dele, registrada.
2. **Termo de teste (Samuel com advogado):** revisão e aprovação,
   alinhadas à VTX-160 e ao encarregado da VTX-083.
3. **Produto testável e turma real (Samuel/comercial):** acesso
   controlado com exclusão de dados e 5 a 10 projetistas reais.

Sem A2 executada, custo, publicação, convite, contato, segredo ou
dado real/pessoal; só sintético. Produtor não mescla nem revisa o
próprio PR.
