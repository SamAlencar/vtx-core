# VTX-157 — Comentários no modelo 3D (BCF) e notificações: evidência

Data: 2026-12-16. Aceite do mestre: comentário ancorado em
elemento/vista, compatível com BCF; notificações por e-mail e na
plataforma com opção de sair; padrão e exemplo.

## O que foi entregue

- `knowledge/engenharia/bim/comentarios-notificacoes.md` — padrão
  completo: anatomia do tópico (GUID, projeto, versão do modelo,
  título sem dado pessoal, autor/atribuído opacos, prioridade, âncora
  em GlobalId, vista em perspectiva, rótulos, comentários), mapeamento
  para BCF-XML `markup.bcf`, máquina de estados
  (aberto/em_andamento/resolvido/fechado com reabertura), regras de
  notificação (eventos, canais plataforma/e-mail, opt-out
  total/do tópico/do e-mail, autor não notificado, idempotência por
  `(evento_id, usuario_id, canal)`, conteúdo mínimo no e-mail, digest
  opcional), exemplo sintético completo, checklist de adoção e limites.
- `core/comentarios_bcf.py` — política executável pura e fail-closed,
  só biblioteca padrão: `criar_topico` (GlobalId de 22 caracteres,
  vista com câmera finita/direção não nula e não paralela ao vetor
  cima/campo de visão 0–180°), `transicionar`, `comentar` (fechado
  exige reabertura; GUID repetido recusado), `decidir_notificacoes`
  (opt-out, autor, idempotência) e `serializar_markup_bcf`
  (subconjunto BCF-XML com escape de texto).
- `tests/test_comentarios_bcf.py` — 19 testes sintéticos: exemplo do
  documento, âncoras/vistas inválidas recusadas, deduplicação, caminho
  de estados e reabertura, transição inválida, comentário em fechado,
  comentário repetido, exemplo de notificação, autor/opt-out,
  idempotência com entregas existentes e destinatário repetido,
  evento/canal inválidos, parse do `markup.bcf` serializado com escape,
  cobertura do documento e INDEX/roteamento apontando para ele; correções do revisor independente: `descricao` não-texto, estado inventado ao comentar/serializar, autor vazio e `entregas_existentes` inválidas recusados (fail-closed) e GUID próprio determinístico do `ViewPoint`, distinto do GUID do tópico.
- INDEX item 114 e roteamento (documento + intenção) no mesmo pacote;
  registro no `catalogo.yaml` fica na fila de curadoria da VTX-300
  (`sem registro: 12` nomeado em `tests/test_catalogo_coringa.py`, junto
  dos documentos da VTX-063, da VTX-156 e da VTX-062).

## Verificação

- Testes do pacote executados pelo produtor sobre os arquivos
  preparados (política pura, sem executar clone local): resultado no
  corpo do PR; suíte completa e ruff pelo CI na HEAD exata.
- ROADMAP regenerado somente pelo gerador oficial
  `scripts/gerar_roadmap.py` no mesmo diff ou, se a paridade falhar na
  sincronização, pelo revisor com o mesmo gerador — nunca edição manual.

## Limites nomeados (fora do aceite)

- Nenhum e-mail é enviado por este pacote; transporte, provedor e
  conta são do projeto adotante. Nenhum custo, segredo ou dado pessoal.
- Visualizador real, seleção integrada e snapshot dependem da VTX-144
  (renderização no navegador ainda parcial) e da VTX-152.
- Arquivo `.bcfzip` aberto em ferramenta de cliente real não foi
  exercitado; o subconjunto serializado e conferido por parse é o
  `markup.bcf`. BCF-API, snapshot e planos de corte são extensões do
  adotante.
- Persistência, papéis e RLS são do projeto (padrão multi-inquilino
  próprio); aqui só a política de decisão.
- Dependência VTX-144: skill IFC web já na main com pins/testes;
  o fechamento formal dela segue tarefa própria e não é presumido aqui.
  A2-2026-002 já registrada libera a base técnica F13; sem A2 novo.
