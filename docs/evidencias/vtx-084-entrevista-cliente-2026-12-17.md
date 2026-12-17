# VTX-084 — Fluxo de entrevista com o cliente (descoberta): reconciliação e fechamento

Data: 2026-12-17. Produtor subagente, rodada watchdog das 18:50
(America/Sao_Paulo). Base: `main`
`f690712d7e591c5b9b6ada1cfef0cf20877ed2da`, conferida pela API do
helper. Sem tocar PRs #705/#706 nem as frentes do ChatGPT
VTX-066/067/069/071/130/072/038/099.

## Reverificação (API, antes de escrever)

- Mestre (`backlog/projeto.yaml`): VTX-084 `a fazer`, entregável
  `knowledge/processos/fluxos/entrevista-cliente.md`, depende de
  VTX-066. VTX-066 também `a fazer` no mestre.
- Diários: VTX-066 consta `concluído` em `backlog/2026-10-11.yaml` e
  VTX-084 consta `concluído` em `backlog/2026-10-16.yaml`. Pelo status
  efetivo (diário mais recente que cita a tarefa,
  `scripts/backlog_lib.py`), as duas já estavam concluídas e fora do
  `knowledge/ROADMAP.md` (37 pendentes, sem VTX-084/VTX-066; paridade
  do gerador conferida localmente antes da mudança). O mestre estava
  defasado; a dependência VTX-066 não bloqueia o fechamento.
- Diário de 2026-12-17: nenhuma entrada VTX-084 (só menção nas notas
  da VTX-161). Decisões (`backlog/decisoes.yaml`): nenhuma decisão nova
  sobre entrevista/descoberta. Catálogo/INDEX já registram o documento
  (curadoria completa no lote 61 da VTX-300, maturidade experimental).
- A defasagem do mestre da VTX-066 é da frente dona dela (ChatGPT nesta
  rodada); este pacote não toca `triagem.md` nem o status da VTX-066.

## Lacunas reais encontradas e corrigidas no entregável

O documento já cobria etapas teoria × prática, papéis, roteiro em 10
blocos, modo assíncrono, exemplo do piloto, checklist e fontes.
Faltava, para o aceite ser aplicável fora do piloto:

1. **Contrato triagem → entrevista → PRD:** entrada é a ficha da
   triagem (VTX-066), sem refazer classificação; reclassificação com
   evidência quando as respostas mudam o tipo; saída é briefing
   validado/aprovado (P3), backlog inicial e lacunas com dono; PRD e
   concepção de interface são etapas próprias, sem duplicar.
2. **Roteiro preso ao piloto:** os blocos estavam escritos para
   `plataforma-projetos` sem regra de adaptação. Agora a ordem e a
   intenção de cada bloco se mantêm e os substantivos vêm da ficha,
   com exemplo sintético de outro tipo e corte de bloco já respondido.
3. **Portões do Samuel incompletos:** além do P3, a entrevista nunca
   promete preço, prazo, escopo, tecnologia ou data; proposta
   comercial, custo novo e compromisso com o cliente são decisão do
   Samuel, com escalonamento sem responder em nome da VTX.
4. **Registro sem consentimento/dados pessoais:** gravar/transcrever
   só com permissão explícita registrada; mínimo necessário no
   registro; nenhum dado real de cliente em repositório público ou
   exemplo; retenção pelo combinado e pela política aplicável.
5. **Critérios de conclusão e riscos típicos** explícitos (descoberta
   aberta bloqueia PRD sobre premissa não nomeada; tabela de riscos
   com sinal e resposta), e checklist com ficha atualizada e ausência
   de compromisso indevido.

## Pacote

- `knowledge/processos/fluxos/entrevista-cliente.md` — lacunas acima.
- `tests/test_vtx084_entrevista_cliente.py` — contrato sintético:
  roteiro/adaptação, contrato triagem/PRD e links existentes, portões
  P0–P3 e não-compromisso, consentimento/dados pessoais (inclusive
  ausência de contato/documento no próprio fluxo), riscos/checklist,
  mestre/diário reconciliados com uma entrada e esta evidência.
- `backlog/projeto.yaml` — VTX-084 `concluído` com nota de
  reconciliação (só esta tarefa; VTX-066 intocada).
- `backlog/2026-12-17.yaml` — uma entrada VTX-084 `concluído`.
- `registro/frequencia-acesso/2026-12.jsonl` — frequência do produtor.
- `knowledge/ROADMAP.md` — só pelo gerador; paridade conferida (status
  efetivo não muda, pois já era concluído no diário de 2026-10-16).

## Verificação local

- Gerador do ROADMAP executado localmente sobre mestre + diários:
  paridade antes da mudança e conferida de novo após o pacote.
- Teste de contrato executado localmente (ver PR/CI para o resultado
  na HEAD exata). Ruff indisponível local (declarado); suíte completa
  só no CI integral da HEAD exata, aguardado pelo revisor.
- Só conteúdo sintético/documental: sem A2 executada, custo,
  publicação, segredo, dado real ou pessoal ou mudança administrativa.

## Declaração de reuso

Reaproveitados sem duplicar: o entregável existente
`entrevista-cliente.md` (etapas, roteiro, modo assíncrono, checklist e
fontes), a ficha e as regras de reclassificação de `triagem.md`
(VTX-066, só leitura), a etapa de pesquisa de domínio da VTX-130 já
citada no fluxo, o registro no catálogo/INDEX (lote 61 da VTX-300) e
os mecanismos existentes de status efetivo, gerador de ROADMAP e
frequência de acesso. Nenhum documento, script ou validador novo além
do teste de contrato desta tarefa.

Produtor não mescla nem revisa o próprio PR; branch congelada após
abrir. Revisor sincroniza em união sem reversão se #705/#706 ou
frentes mesclarem antes (mestre/diário/frequência), regenera o ROADMAP
pelo gerador se necessário, aguarda CI integral verde na HEAD final
exata e dá veredito.

## Revisão independente (2026-12-17, rodada watchdog das 19:20)

Revisor subagente sobre a HEAD `f83a0626a1367e8e0ba5ec393a2e3de381691c43`
(CI 22/22 verde, 0 comentários/reviews — nenhum achado da revisão
somente leitura do ChatGPT presente antes do veredito). Correções do
revisor no mesmo escopo, só com sintético: consentimento valia só no
modo assíncrono e agora cobre também a sessão síncrona (finalidade,
gravação/transcrição/ferramenta externa de IA só com permissão
específica e ferramenta já aprovada, revogação, terceiros presentes);
registro consolidado só em repositório privado ou de acesso
controlado (público: no máximo síntese anonimizada); reclassificação
após validação/P3 exige nova validação do cliente e novo P3;
validação só fecha portão com interlocutor com autoridade pelo
cliente, com a exceção do piloto (Samuel cliente e aprovador)
nomeada como não precedente; faixas de orçamento/prazo são hipótese
do cliente, nunca proposta da VTX, e o prazo combinado é o
operacional da síntese, não o de entrega; contrato reforçado,
inclusive contato/documento em grafia disfarçada ou sem formatação
ausentes do próprio fluxo. Sincronização em união sem reversão sobre
a main do merge do PR #706 (mestre/diário/frequência preservando
VTX-083 e VTX-076, frequência do revisor registrada), ROADMAP sem
diff/paridade pelo gerador no gate qualidade. Sem A2 executada,
custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa.
