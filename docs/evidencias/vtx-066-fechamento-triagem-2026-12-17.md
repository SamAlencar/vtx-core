# VTX-066 — Guia de classificação e triagem: reconciliação e fechamento

Data: 2026-12-17. Produtor subagente, rodada watchdog das 19:50
(America/Sao_Paulo), área disjunta triagem. Base: `main`
`0c8f9e04f3e524b6a8efd638d96ca63be8157c85`, conferida pela API do
helper. Sem tocar PRs #709/#710/#711/#712, produtores VTX-061/088,
frentes do ChatGPT VTX-251/252/261/285/300/081/162/097 nem
`entrevista-cliente.md` (só leitura do contrato já mesclado).

## Reverificação (API, antes de escrever)

- Mestre (`backlog/projeto.yaml`): VTX-066 `a fazer`, entregável
  `knowledge/processos/fluxos/triagem.md`, depende de VTX-010.
- Diário `backlog/2026-10-11.yaml`: VTX-066 já consta `concluído`
  (6 tipos, perguntas de decisão, híbridos, ficha, checklist). Pelo
  status efetivo (diário mais recente que cita a tarefa), a tarefa já
  estava concluída e fora do `knowledge/ROADMAP.md` (37 pendentes,
  sem VTX-066). O mestre estava defasado.
- Diário de 2026-12-17: nenhuma entrada VTX-066 (só menções nas notas
  de outras tarefas). Decisões (`backlog/decisoes.yaml`): nenhuma
  decisão sobre triagem até A2-2026-012. A VTX-084 (entrevista)
  fechou no PR #708 e já define o contrato pelo lado da entrevista,
  apontando a defasagem do mestre da VTX-066 para a frente dona.

## Lacunas reais encontradas e corrigidas no entregável

O guia já cobria os 7 tipos, as 6 perguntas de decisão, híbridos
(um fluxo principal, máximo de 2 módulos, IA obrigatória fora do
limite), modelo de ficha, exemplos e checklist. Faltava, para o
aceite ser aplicável como contrato com a etapa seguinte:

1. **Contrato triagem → entrevista sem duplicar:** a ficha era
   "entrada do agente de Produto" sem nomear a entrevista (VTX-084).
   Agora a saída da triagem é a ficha completa que satisfaz o P0 da
   entrevista, que não refaz a classificação; dúvida volta ao
   Orquestrador e os portões P0–P3 não se duplicam. A ficha ganhou
   `estado`, `sinais_evidencia`, `perguntas_decisao`,
   `hipoteses_lacunas`, `reclassificacoes` e `registro_dados`.
2. **Reclassificação vaga:** era "abre nova ficha e troca o fluxo no
   próximo incremento". Agora é na mesma ficha, com evidência e
   histórico (data, de/para, quem decidiu), sem apagar a
   classificação anterior, reavaliando portões; depois da validação
   do cliente ou do P3, exige nova validação e novo P3 antes do PRD,
   conforme o contrato da entrevista.
3. **Portões sem promessa:** prazo e orçamento eram extraídos sem
   regra. Agora entram só como hipótese declarada pelo cliente,
   nunca proposta/estimativa/compromisso da VTX; a triagem nunca
   promete preço, prazo, escopo, tecnologia ou data, o Samuel recebe
   a ficha e decide se a descoberta segue (sobretudo com risco
   escalonado) e pedido de compromisso é registrado e escalado.
   Exemplo com valor/prazo concretos virou sintético sem números.
4. **Consentimento e minimização:** a ficha era salva sem regra de
   dado pessoal. Agora: finalidade e consentimento explícito para o
   registro, mínimo necessário, documento/contato/saúde/financeiro/
   terceiros nunca na ficha (risco só pela categoria), dado real só
   em repositório privado ou de acesso controlado, gravação/
   transcrição/ferramenta externa só com permissão específica e
   ferramenta aprovada, revogação com descarte e retenção pelo
   combinado.
5. **Critérios de conclusão da triagem** explícitos: ficha completa,
   sinais, riscos e lacunas nomeados, nenhum compromisso e entrega
   à entrevista — ou bloqueio nomeado com dono.

## Pacote

- `knowledge/processos/fluxos/triagem.md` — lacunas acima.
- `tests/test_vtx066_triagem.py` — contrato sintético: tipos/
  perguntas/híbridos e fluxos existentes, ficha parseável e contrato
  com a entrevista, reclassificação, portões sem promessa,
  consentimento/minimização (inclusive ausência de contato/documento
  no próprio guia), mestre/diário reconciliados com uma entrada,
  ROADMAP sem a tarefa e esta evidência.
- `backlog/projeto.yaml` — VTX-066 `concluído` com nota de
  reconciliação (só esta tarefa).
- `backlog/2026-12-17.yaml` — uma entrada VTX-066 `concluído`.
- `registro/frequencia-acesso/2026-12.jsonl` — frequência do produtor.
- `knowledge/ROADMAP.md` — só pelo gerador; sem diff esperado, pois
  o status efetivo já era concluído desde o diário de 2026-10-11
  (paridade conferida no gate qualidade).

## Verificação local

- Teste de contrato executado localmente sobre os arquivos do pacote
  (resultado no PR/CI da HEAD exata). Ruff indisponível local
  (declarado); suíte completa só no CI integral da HEAD exata,
  aguardado pelo revisor.
- Só conteúdo sintético/documental: sem A2 executada, custo,
  publicação, segredo, dado real ou pessoal ou mudança administrativa.

## Declaração de reuso

Reaproveitados sem duplicar: o entregável existente `triagem.md`
(tipos, perguntas, híbridos, ficha, exemplos, checklist e fontes), o
contrato triagem/entrevista/PRD e as regras de consentimento já
mesclados em `entrevista-cliente.md` (VTX-084, só leitura, sem
reescrever os portões P0–P3), o padrão de teste de contrato da
VTX-084 e os mecanismos existentes de status efetivo, gerador de
ROADMAP e frequência de acesso. Nenhum documento, script ou
validador novo além do teste de contrato desta tarefa.

Produtor não mescla nem revisa o próprio PR; branch congelada após
abrir. Revisor sincroniza em união sem reversão se algum dos PRs 709,
710, 711 ou 712 ou frentes mesclarem antes (mestre/diário/frequência),
regenera
o ROADMAP pelo gerador se necessário, aguarda CI integral verde na
HEAD final exata e dá veredito.
