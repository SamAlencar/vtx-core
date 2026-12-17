# Evidência — VTX-094: preparação do relatório do MVP (parcial nomeada)

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta (único
PR aberto no vtx-core ao despachar era o #628 da VTX-083, mesclado
durante a produção e preservado na sincronização; nenhum PR aberto
no vtx-acompanhamento; VTX-158/161/162 não duplicadas).
Somente dado sintético; sem A2 novo, custo, publicação, segredo ou
dado real. Produtor não mescla nem revisa o próprio PR.

## Aceite

Backlog mestre (`backlog/projeto.yaml`, main `a7564151`): VTX-094,
"Plataforma: uso real por uma semana e decisão continuar ou pivotar",
fase F11, status `a fazer`, entregável
`vtx-acompanhamento/docs/relatorio-mvp.md`, dependência VTX-093
(concluída com evidência sintética em 2026-12-17), notas "Etapas 5 a
6 do mvp-poc. Portão: Samuel decide. Avaliar se Supabase + auth se
justifica." Hipóteses H1–H4, limiares e apetite (cinco dias úteis de
uso, custo adicional R$ 0) aprovados por Samuel em 14/12/2026 no PRD
do acompanhamento (`docs/prd-mvp.md` §5–§6 e §10).

## Entrega (preparação completa; parcial nomeada do restante)

Implementação no `SamAlencar/vtx-acompanhamento` PR #16, HEAD do
produtor `5ea1d54ff5c824cf5faf19c726a31ebf9182556c` sobre a main
`1c0180d3` (CI conferido no corpo do PR de reconciliação):

- `docs/relatorio-mvp.md` (entregável da tarefa): relatório modelo e
  roteiro de avaliação das etapas 5–6 do mvp-poc — estado "uso real
  NÃO iniciado", pré-condições da semana, roteiro diário H1 com
  tabela dos cinco dias úteis consecutivos, conferências H2 (amostra
  mínima de 20 tarefas contra a fonte) e H3 (timestamp em todas as
  telas, atualização detectável, falha nunca como dado atual), H4
  fora da semana sem aprovação específica de publicação, custo
  observado contra o apetite de R$ 0, débitos técnicos, critério de
  Supabase + auth (necessidade comprovada de histórico consultável ou
  ações gravadas + arquivos no repositório insuficientes +
  justificativa escrita), matriz de recomendação
  continuar/pivotar/parar/incompleto com consequências (continuar
  libera a VTX-097 operacional; pivotar/parar não liberam), seção de
  resultado vazia e seção de decisão de Samuel em branco.
- `gerador/relatorio_mvp.py`: avaliador fail-closed do registro da
  semana (chaves exatas em todos os níveis, tipos estritos sem
  booleano como número, dias sequenciais, H4 avaliada sem aprovação
  de publicação recusada), aplicando os limiares do PRD sem alterá-los
  e sugerindo a recomendação; a saída declara a decisão pendente de
  Samuel e não autoriza conta/custo de Supabase mesmo quando
  justificado.
- `data/relatorio-mvp.synthetic.json`: exemplo sintético preenchido
  (dias de 4, 5, 3, 6 e 4 minutos → H1 aprovada 4/5; amostra 20/20
  concordante e com fonte → H2 aprovada; timestamp 6/6 → H3 aprovada;
  H4 não avaliada; custo R$ 0; Supabase não justificado),
  explicitamente não evidência de uso.
- `tests/test_relatorio_mvp.py` (13 testes) e evidência
  `docs/evidencias/vtx-094-relatorio-mvp-preparacao-2026-12-17.md`
  naquele repositório; README com link para o relatório.

Reconciliação neste repositório: mestre `a fazer` → `em andamento`
com nota da parcial nomeada, diário `backlog/2026-12-17.yaml` uma
entrada `em andamento`, esta evidência, teste de contrato
`tests/test_vtx094_relatorio_mvp.py`, registro de frequência do
produtor e ROADMAP somente pelo gerador oficial (paridade sem diff:
35 pendentes, a tarefa segue aberta).

## Evidência executada

- Acompanhamento: `python3 -m gerador.relatorio_mvp
  data/relatorio-mvp.synthetic.json` → H1/H2/H3 aprovadas no exemplo,
  H4 `nao_avaliada`, recomendação sugerida `continuar`, Supabase não
  justificado, decisão pendente de Samuel.
- Acompanhamento: testes novos 13/13; suíte Python completa 91/91
  localmente com `VTX_CORE_BACKLOG_LIB` como no CI (78 anteriores +
  13 novos); `py_compile` dos módulos novos OK.
- vtx-core: paridade byte a byte do ROADMAP conferida contra a main
  antes da mudança (35 pendentes) e regeneração só pelo gerador
  oficial após mestre/diário, sem diff (status `a fazer` →
  `em andamento` não muda pendentes); teste de contrato novo 4/4
  local.
- Ruff local: não instalado neste ambiente (declarado); o CI do
  vtx-core valida lint e testes na HEAD do PR. Suíte completa do
  vtx-core não executada localmente (sem checkout integral; leituras
  e escritas só pela API do helper).

## Declaração de reuso

Reaproveita os limiares e cartões de hipótese do PRD (VTX-086), as
etapas 5–6, o portão de decisão e o destino do código do fluxo
`knowledge/processos/fluxos/mvp-poc.md`, a regra "Supabase + auth só
se justificado" de
`knowledge/projetos-internos/plataforma-acompanhamento.md` e da visão
do acompanhamento, o padrão de fixture sintética, validação fail-closed
e teste de contrato das VTX-092/093/118 e a fronteira
somente-leitura da VTX-096. Nenhuma dependência nova, nenhum código
copiado de fora dos repositórios.

## Limites nomeados (parcial; donos)

- Semana de uso real (cinco dias úteis consecutivos com dado real
  atrás do Access) e registro diário: não iniciada; depende da
  VTX-096 (publicação protegida na Cloudflare e teste negativo sem
  login, dono Samuel) e da fonte com dado real atrás do Access.
  Dono do uso: Samuel.
- Decisão continuar/pivotar/parar e destino do código (evoluir ou
  descartar): portão de Samuel, seção 9 do relatório em branco;
  nenhum agente preenche por inferência.
- H4 (prévia pública sintética): não avaliada; publicação exige
  aprovação específica de Samuel, não dada.
- VTX-097 operacional segue bloqueada até a decisão de continuar;
  VTX-091 e VTX-118 seguem parciais nomeadas (fontes reais).
