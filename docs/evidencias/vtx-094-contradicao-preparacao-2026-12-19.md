# Evidência VTX-094 — portão contra cláusula contraditória (2026-12-19)

VTX-094 segue **em andamento (parcial nomeada)**, sem conclusão: a
preparação do relatório do MVP continua sendo só preparação. O
restante final segue com o Samuel: a semana de uso real com dado real
atrás do Access e registro diário, cuja exposição e execução
dependem dele, e a decisão continuar/pivotar/parar com destino do
código, também portão dele. A H4 segue não avaliada sem aprovação
específica de publicação, e a VTX-097 operacional segue bloqueada
até a decisão de continuar. Base conferida pela API: `main` em
`cbb0de08`; PRs abertos ao produzir: nº 823 VTX-172, nº 821 VTX-292
e nº 819 VTX-160, áreas disjuntas, não tocados, abaixo do teto de
trabalho em andamento de 4 do Samuel. Nenhuma das 38 pendentes do
ROADMAP fecha integral agora sem decisão ou evidência do Samuel,
coleta VTX-076, validação comercial ou concepção aprovada.

## Restante executável encontrado (sondagem só com sintético)

O contrato mesclado da VTX-094 só exigia presença de trechos
(hipóteses, limiares, reuso, limites) nas superfícies. Sondagem só
com sintético reproduziu o escape: cláusulas declarando a semana
dada como feita, a decisão dada como tomada pelo Samuel, a VTX-097
dada como liberada, o Supabase dado como contratado e a prévia
pública dada como no ar, acrescentadas à evidência de preparação,
passavam verdes na suíte do arquivo (6/6 antes), porque nenhum
trecho exigido some quando a contradição entra ao lado.

## Correção fail-closed

- `tests/test_vtx094_relatorio_mvp.py`: varredura por cláusula das
  cinco superfícies da preparação (evidência de 2026-12-17, esta
  evidência, nota do mestre, entrada do diário de 2026-12-17 e
  entrada do diário de 2026-12-19), normalizando caixa, acento,
  homóglifo cirílico/grego comum, marca invisível, leet colado em
  letra e letra espaçada, só para detectar e sem ecoar valor.
  Recusa declarar feito o que segue pendente do Samuel: semana ou
  uso real dado como iniciado ou encerrado, registro diário dado
  como preenchido, dado real dado como alimentado ou exposto,
  decisão dada como tomada ou aprovada, destino do código dado
  como definido, VTX-097 dada como liberada, hipóteses ou H4 dadas
  como aprovadas, prévia pública dada como no ar, Supabase ou auth
  dados como contratados, custo dado como aprovado, relatório dado
  como final e tarefa dada como encerrada, inclusive em inglês e
  sem o aval do Samuel, contra a vontade dele ou por silêncio.
- Sem sobrebloquear a preparação legítima: prosa negada, pendente,
  em branco, sugerida, do exemplo sintético, do modelo ou do
  roteiro, critério e matriz de decisão e a VTX-097 bloqueada
  seguem aceitos, como nos controles da regressão nova
  `test_produtor_watchdog_0420_clausulas_contraditorias` (21
  mutações sintéticas recusadas, 10 controles aceitos) e na
  varredura das superfícies reais sem achado.
- Ativação legítima continua mudando status, mestre, diário e
  contrato no mesmo pacote, com evidência da semana e da decisão
  do Samuel; esta correção não inicia uso, não decide, não
  contrata e não publica nada.
- Reconciliação: mestre só a nota da VTX-094, diário de 2026-12-19
  com uma entrada `em andamento`, INDEX com esta evidência e
  registro de frequência do produtor com id único; status, título
  e entregável inalterados e ROADMAP só pelo gerador, nunca edição
  manual.

## Correção do revisor independente (PR #824)

Revisão sobre a HEAD do produtor reproduziu, só com sintético,
escapes do mesmo mecanismo e o vermelho de lint do CI
(`lint-python`, variável de laço sobrescrita). Fechados no mesmo
contrato, sem ampliar escopo: sinônimos restantes de encerramento
da semana e do uso, contagem de dias em algarismo, diário da
semana, dado real já exposto, aprovação atribuída ao Samuel,
decisão de continuar dada como tomada, VTX-097 dada como
desbloqueada (a isenção por conter a palavra de bloqueio não vale
mais, fronteira de palavra), prévia dada como no ar sem o
qualificador, conta e auth dadas como ligadas, relatório dado
como pronto, inglês restante das hipóteses, da H4, do custo e do
relatório, dispensa do aval ou do consentimento do Samuel e
silêncio valendo como sim. Rótulo de modelo, roteiro ou exemplo
não isenta mais declaração de feito; isenção só por negação ou
pendência explícita na cláusula. Regressão nova
`test_revisao_824_variantes_restantes` (23 mutações recusadas, 5
controles aceitos); suíte do arquivo 9/9 local em árvore
simulada, `py_compile` ok, ruff indisponível local declarado
(lint no CI). Registro de frequência do revisor com id único em
união. Pendência nomeada inalterada, dono Samuel, como nos
limites abaixo.

Revisão independente redespachada do PR #824 (watchdog 05:05 de
2026-12-19, main pós-#823): sincronização em união sem reversão e
sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD anterior em sinônimos de
encerramento do período, uso em curso, escolha e aval do Samuel,
liberação operacional da tarefa seguinte, hipótese dada como
confirmada, prévia exposta, serviço dado como ativo, dado real
em ambiente produtivo, tarefa dada como encerrada, negação da
pendência isentando o feito e inglês restante. Fechados no mesmo
contrato fail-closed com regressão nova, sem sobrebloquear prosa
negada ou pendente. Parcial nomeada e etiqueta preservadas;
pendência do Samuel inalterada, como nos limites abaixo.

## Declaração de reuso

Reaproveitados, sem duplicar: a preparação e o contrato da VTX-094
já mesclados (hipóteses H1–H4, limiares, matriz de decisão e
limites nomeados), o avaliador fail-closed do acompanhamento citado
na evidência de preparação e o padrão de normalização só para
detectar dos endurecimentos recentes do repositório. Nenhum
validador genérico foi duplicado: catálogo, links e backlog seguem
com os validadores próprios. Lacuna procurada e não encontrada:
inventário versionado de grafias equivalentes fora deste contrato;
as equivalências ficaram locais ao teste, sem criar módulo novo.

## Limites nomeados (parcial; dono Samuel)

- Semana de uso real com dado real atrás do Access e registro
  diário: não iniciada, exposição e execução dependem do Samuel.
- Decisão continuar/pivotar/parar e destino do código: portão do
  Samuel, seção de decisão em branco; nenhum agente preenche por
  inferência.
- H4 e prévia pública: não avaliadas, publicação exige aprovação
  específica do Samuel, não dada.
- Supabase + auth: só com necessidade comprovada e justificativa
  escrita após a semana; nenhum custo novo autorizado aqui.

Sem A2 executada, custo, publicação, conta nova, segredo ou dado
real ou pessoal; só sintético. Produtor não revisa nem mescla o
próprio PR; branch congelada após abrir.
