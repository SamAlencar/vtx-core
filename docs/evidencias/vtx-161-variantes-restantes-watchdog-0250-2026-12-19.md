# Evidência VTX-161 — variantes restantes do portão de preparação (2026-12-19)

VTX-161 segue **aguardando (parcial nomeada)**, sem conclusão: o pacote
de preparação já estava entregue e o restante final continua sendo
gatilho comercial/decisão do Samuel (adiada até 3 clientes pagantes),
termo revisado por advogado e aprovado, produto testável por
terceiros e turma real de 5 a 10 projetistas. Base conferida pela API
antes de produzir: `main` em
`d955f70a5046f5a1b7473a4860a824981cc9ba37` (merge do PR #820),
fila com 3 PRs abertos (#821 VTX-292, #819 VTX-160 e #818 VTX-083,
áreas disjuntas, não tocadas, todos com revisores) e 0 nos demais
repositórios da operação, abaixo do teto WIP de 4 de Samuel
(2026-12-18 14:49). Nenhuma das 38 pendentes do ROADMAP fecha
integral agora sem decisão/evidência do Samuel, coleta VTX-076,
validação comercial ou concepção aprovada; este é o passo nomeado
executável sem A2 da VTX-161.

## Lacuna reproduzida (sondagem só com sintético)

Sondagem com 30 frases sintéticas do mesmo mecanismo — a mesma
declaração contraditória em sinônimo restante — passou verde no
contrato mesclado (30/30 sem violação): abertura do programa
(inscrições/vagas abertas, alpha aberto, começamos/iniciamos, alpha
em andamento, programa rodando, primeira turma começou), contato já
feito (contatamos/abordamos/ligamos, mensagens disparadas, contato
feito), recolhimento já feito (feedback/respostas coletados,
métricas reais apuradas, tempos medidos, participantes usaram),
adesão/consentimento já obtidos e termo em uso, dispensa do Samuel
(sem anuência, sem o aval dele, dispensamos o Samuel, independente
do Samuel) e valor/promessa (investimento de valor, valor/mês,
economia/retorno garantidos).

## Correção fail-closed

- `tests/test_vtx161_programa_alpha.py`: os mesmos seis códigos de
  violação passam a recusar também esses sinônimos, na mesma
  normalização só para detectar e sem ecoar valor; regressão nova
  `test_produtor_watchdog_0250_variantes_restantes` com as 30
  mutações sintéticas e 10 controles legítimos de preparação
  (inscrições futuras após o gatilho, alpha ainda não aberto,
  contato só após aprovação, exemplo sintético, consentimento modelo
  ainda não obtido, nada/não recrutar sem anuência do Samuel, valor
  `[A CONFIRMAR — Samuel]`, economia não garantida), sem
  sobrebloquear a prosa do documento.
- `knowledge/processos/programa-alpha.md`: seção 9 espelha a regra
  (sinônimos de abertura, contato, recolhimento, adesão,
  dispensa de aprovação e valor/promessa também recusam).
- Reconciliação: mestre só com a nota da VTX-161, diário 2026-12-19
  com uma entrada `aguardando`, INDEX (data do documento 123 e linha
  desta evidência), registro de frequência do produtor em união de
  ids únicos; ROADMAP fora do diff (status inalterado), paridade
  pelo gerador no gate qualidade.

Verificação local em árvore simulada com os arquivos da main:
suíte do arquivo 15/15, `py_compile`/YAML/JSONL ok, ruff
indisponível local (declarado; lint no CI). CI integral na HEAD
exata fica com a revisão independente. Produtor não mescla nem
revisa o próprio PR; branch congelada após abrir.

## Declaração de reuso

Reaproveitados, sem duplicar: o pacote e o contrato da VTX-161 já
mesclados (normalização só para detectar, códigos de violação sem
eco, controles de prosa legítima), o documento
`knowledge/processos/programa-alpha.md` com suas fontes (fluxo de
entrevista VTX-084, métricas da software house, governança), o
catálogo/roteamento/INDEX vigentes e o padrão de pacote
(evidência, mestre só na nota, diário uma entrada, frequência em
união) das entregas anteriores. Skills/base/scripts/templates
consultados: skill `github_official_change`, conector
`custom.github-vtx`, ROADMAP e mestre do backlog. Lacuna procurada
e não achada: validador genérico de portão de preparação
reutilizável entre tarefas — cada contrato segue local ao seu
documento; registrado como lacuna, sem criar abstração nova nesta
entrega.

Sem A2 executada, custo, publicação, contato com projetista,
coleta de dado real ou pessoal, segredo ou mudança administrativa;
só sintético. Pendência nomeada inalterada, dono Samuel: gatilho
comercial (3 clientes pagantes ou antecipação decidida por ele),
termo revisado por advogado e aprovado, produto testável e turma
real de 5 a 10 projetistas.
