# Fluxo de trabalho entre agentes (SOP)

> VTX-010 · Fase F1 · Base de Conhecimento. Procedimento operacional padrão de como o trabalho passa de um agente para outro em qualquer projeto da VTX. Os fluxos específicos por tipo de projeto (VTX-066 a 072) partem deste documento.

## 1. Princípios
1. **Passagem por artefato, não por conversa.** Cada etapa termina com um documento ou código salvo no repositório. O próximo agente lê o artefato, não o histórico (modelo de SOP do MetaGPT).
2. **Uma responsabilidade por etapa.** Cada etapa tem um dono (papel) e critérios de saída claros.
3. **Separação de autor e revisor.** Quem produz não aprova o próprio trabalho. A aprovação é o veredito de sessão diferente da produtora, registrado na HEAD exata; comentário escrito pelo autor, mesmo mencionando um revisor, não comprova revisão independente. Identidade GitHub diferente para o revisor é meta futura (VTX-227), não portão da fase atual.
4. **Lotes pequenos.** Tarefas e PRs pequenos reduzem retrabalho e risco (DORA).
5. **Humano no controle.** Samuel aprova escopo, publicação em produção, gastos e qualquer comunicação externa.
6. **Contexto mínimo.** Cada agente carrega só a definição do seu papel, o artefato de entrada e os documentos da base que a tarefa pede.
7. **Contrato entre fatias tem dono.** Antes de despachar frentes paralelas que vão se costurar, o Orquestrador nomeia o dono do contrato entre fatias e registra o contrato como artefato (lição da retrospectiva do piloto VTX-051, VTX-052).
8. **Acesso a arquivo é registrado.** Cada execução declara os arquivos consultados/reaproveitados e as lacunas encontradas (VTX-076, decisão de Samuel em 2026-12-16); frequência sem registro não é inferida.
9. **Produção paralela, integração sequencial (decisão do Samuel em 2026-12-19).** Produção paralela, integração sequencial: frentes produzem pacotes inteiros em áreas disjuntas nos bastidores, sem abrir PR; só **1 PR aberto por vez** neste repositório, nascido sobre a branch principal atual, com revisão independente e CI verde na HEAD exata; mesclou, o próximo pacote pronto abre em seguida. Exceção só com decisão do Samuel. Métrica: tarefas concluídas com evidência por hora, não merges por hora. O orquestrador controla a vaga do PR (decisão do Samuel em 2026-12-19 às 11:08): produtor declara o pacote pronto sem abrir PR por conta própria, orquestrador escolhe o próximo e despacha o revisor, revisor mescla e avisa o orquestrador, que libera a vaga. PR automático do Dependabot fica fora da vaga de produção, mas dentro da integração sequencial do orquestrador: um por vez entre pacotes, segurança fura a fila, revisão independente e CI verde na HEAD exata (decisão do Samuel em 2026-12-19 às 11:18). O orquestrador pode abrir múltiplos PRs caso um não defase o outro: conjuntos de arquivos disjuntos, nenhum arquivo compartilhado e nenhuma dependência de conteúdo entre eles; na dúvida, 1 PR por vez, e o orquestrador declara a disjunção ao abrir (refinamento do Samuel em 2026-12-19 às 11:19). Detalhe na §4.1.
10. **Interface se concebe com o cliente, não se adivinha.** Produto com tela passa pela etapa de concepção de UI (1.5) com participação do cliente antes da implementação do front definitivo; aprovação de escopo no PRD não substitui aprovação do desenho (lição do front do piloto VTX-051, avaliado pelo Samuel como cliente em 2026-12-16).

A stack de cada tipo de projeto está na [matriz ferramenta × fluxo](../ferramentas/README.md#matriz).

## 2. Etapas padrão

| # | Etapa | Dono | Entrada | Saída (artefato) | Portão de saída |
|---|---|---|---|---|---|
| 0 | Triagem | Orquestrador | Pedido do Samuel | Ficha do projeto (tipo, objetivo, restrições) | Tipo e fluxo escolhidos (VTX-066) |
| 0.5 | Pesquisa de domínio (VTX-130) | Produto + Arquiteto | Ficha + entrevista | Base `projects/<p>/conhecimento/` ([pesquisa-de-dominio.md](pesquisa-de-dominio.md)) | Checklist da pesquisa completo |
| 1 | Requisitos | Produto | Ficha + base de domínio | PRD + histórias com critérios de aceite | **Aprovação do Samuel (escopo)** |
| 1.5 | Concepção de UI (se houver interface) | Produto + UX/UI, com o cliente | PRD + referências do cliente | Jornada, telas-chave, protótipo/wireframe navegável, registro de feedback e expectativas alinhadas | **Aprovação do desenho pelo cliente** |
| 2 | Arquitetura | Arquiteto | PRD | Documento de arquitetura + ADRs | Revisão do Orquestrador; Segurança se houver dado sensível |
| 3 | Planejamento | Orquestrador | PRD + arquitetura | Issues pequenas, priorizadas, com dependências | Cada issue cabe em 1 PR |
| 4 | Implementação | Dev Backend / Frontend-Mobile | Issue | PR com código, testes e descrição | CI verde |
| 5 | Testes de produto | QA | PR + critérios de aceite | Relatório de testes funcionais e não funcionais | Critérios de aceite verificados; defeitos voltam ao Dev |
| 5.5 | Revisão independente do PR | Revisor independente | PR, diff, CI, aceite e evidências | Veredito na HEAD exata, com achados e bloqueios | CI verde, conversas resolvidas, critérios verificados e veredito aprovado de sessão diferente da produtora |
| 6 | Publicação | DevOps/SRE | PR aprovado | Release em homologação/produção, notas de versão | **Aprovação do Samuel (produção)** |
| 7 | Operação e aprendizado | DevOps/SRE + Orquestrador | Release ou entrega aceita | Monitoramento, incidentes, [retrospectiva](../templates/retrospectiva.md) | Retrospectiva com no máximo 3 ajustes, cada um tarefa VTX ou PR |

### Etapa 1.5 — Concepção de UI com o cliente (obrigatória se houver interface)

Nenhum front definitivo é despachado sem esta etapa. Ela existe
porque aprovar escopo e MVP no PRD não diz como a tela deve ser:
no piloto VTX-051 o front foi codado direto a partir do PRD e do
contrato de dados, sem descoberta com o cliente, e a primeira
página foi avaliada por Samuel — cliente do piloto — como bem
ruim em 2026-12-16. O retrabalho de desenho depois do código é o
custo que esta etapa evita.

1. **Descoberta com o cliente:** quem usa, em que contexto, dores,
   necessidades e expectativas — inclusive o que ele espera ver
   primeiro e o que considera fora. Em piloto interno, o cliente
   é o Samuel; em projeto de cliente, é o cliente ou usuário
   designado por ele, nunca um agente no lugar dele.
   Pergunta e resposta textual é conduzida pelo **próprio agente no
   chat, em etapas** (refinamento de Samuel em 2026-12-19), sem
   formulário externo: triagem simples e objetiva (sim/não, escolha
   curta), aprofundamento (objetivos, jornada, dores, referências) e
   direcionamento (expectativas, limites, aceite), com as respostas de
   uma etapa direcionando a próxima — divulgação progressiva e funil
   de perguntas, nunca interrogatório isolado e profundo de uma vez.
   O agente/gestor registra as respostas e o porquê num artefato
   versionado; nunca responde pelo cliente. Formulário **HTML só
   quando for visual ou interativo** e ajudar a concepção mais
   completa — escolher layout, fontes, tipo de menu, efeitos visuais,
   cores, organização visual ou outra escolha que precise ser vista e
   mexida — usando o **formulário dinâmico de concepção**
   ([guia](concepcao-ui-formularios.md),
   `scripts/formulario_concepcao_ui.py`) como assistente em etapas com
   prévia viva, propostas comparáveis com prós/riscos, base teórica de
   UX ligada ao objetivo do projeto e exportação testada. Sem escolha
   visual/interativa, nenhum HTML é gerado. Registro do chat e export
   do HTML, quando houver, são o **artefato de decisão exportado** da
   etapa, versionado no projeto.
2. **Referências:** produtos, telas e padrões que o cliente traz ou
   aprova como referência de desenho e de experiência, registrados
   como artefato; referência não registrada não orienta o front.
3. **Jornada e telas-chave:** fluxo principal do usuário e as
   telas que o sustentam, ligadas às histórias do PRD; tela sem
   história e história sem tela são lacunas nomeadas, não
   preenchidas por invenção do produtor.
4. **Protótipo/wireframe navegável:** desenho clicável das
   telas-chave com dado sintético, descartável por natureza;
   protótipo exploratório nunca é promovido a front definitivo
   sem passar pelo feedback e pela aprovação desta etapa.
5. **Rodada de feedback:** o cliente navega, opina e pede ajustes;
   cada rodada vira registro versionado (o que foi mostrado, o que
   o cliente disse, o que muda e o que não muda, com o porquê).
   Feedback só em conversa, sem artefato, não conta.
6. **Alinhamento de expectativas e necessidades:** o que entra no
   desenho aprovado, o que fica fora e para quando, limites
   conhecidos (dado sintético, sem backend, sem visualizador) e
   critério do que é "bom" para o cliente nesta entrega.
7. **Aprovação do desenho pelo cliente:** portão de saída da
   etapa. Só depois dela o Orquestrador despacha a implementação
   do front definitivo, citando o artefato aprovado no despacho;
   mudança de desenho durante a implementação volta a esta etapa
   em rodada nova, não é decidida pela fatia produtora.

Checklist de saída da concepção de UI:

- [ ] Cliente identificado e participou da descoberta (não foi
      representado por agente)
- [ ] Descoberta em etapas conduzida pelo gestor humano com o cliente
      (triagem simples, aprofundamento, direcionamento), artefato de
      cada etapa exportado e trilha de direcionamento versionada
- [ ] Formulário dinâmico de concepção direcionado, conduzido como
      assistente em etapas pelo gestor humano com o cliente, e
      artefato de decisão exportado (JSON + Markdown, com a trilha
      das etapas) versionado no projeto
- [ ] Expectativas, necessidades e referências registradas como
      artefato
- [ ] Jornada e telas-chave ligadas às histórias do PRD
- [ ] Protótipo/wireframe navegável apresentado ao cliente
- [ ] Feedback registrado por rodada, com o que muda e o que não
      muda
- [ ] Expectativas alinhadas: entra, fica fora, limites e critério
      de "bom" escritos
- [ ] Desenho aprovado pelo cliente antes de codar o front
      definitivo

As etapas 4, 5 e 5.5 se repetem por issue até o backlog do incremento acabar (ciclo curto, no estilo Scrum/Kanban). O QA verifica o comportamento e os critérios de aceite; o Revisor faz a avaliação independente do PR. São responsabilidades distintas, mesmo quando usam evidências em comum. O autor não aprova o próprio PR. **Fase atual — desenvolvimento excepcional do repositório-base (decisão do Samuel em 13/12/2026):** o produtor não integra o próprio PR; o verificador autorizado sincroniza a branch, valida CI verde e revisão aprovada na HEAD exata e realiza o merge. **Fase futura — operação com clientes:** integração automática após review autenticado por identidade diferente (VTX-227) e portões verdes. A consulta administrativa de 15/12/2026 encontrou `repo.allow_auto_merge=false`, `main.protected=true` e ruleset `29515867` (`Proteção da main`) ativo para `refs/heads/main`. O ruleset exige PR e os checks `unittest`, `lint-python`, `qualidade` e `ci-required`, além de bloquear exclusão e non-fast-forward; porém configura `required_approving_review_count=0` e `required_review_thread_resolution=false`. O endpoint de detalhes de proteção não está acessível à integração e a recusa de push direto não foi ensaiada. Portanto a VTX-250 está parcialmente aplicada, não concluída; esta entrega não altera configuração administrativa.

## 3. Regras de passagem (handoff)
- **Formato:** toda passagem cita o artefato (caminho no repositório ou link da issue/PR), o que foi feito, o que falta e as dúvidas em aberto.
- **Definition of Ready (para começar):** entrada completa, critérios de aceite claros, dependências resolvidas.
- **Definition of Done (para entregar):** artefato salvo, critérios atendidos, testes passando, documentação mínima atualizada.
- **Devolução:** se a entrada estiver incompleta, o agente devolve à etapa anterior com a pergunta específica, sem adivinhar requisito.
- **Limite de tentativas:** após 2 ciclos de retrabalho na mesma issue, o Orquestrador escala ao Samuel ou ao Arquiteto.

## 3.1 Contrato entre fatias (antes do despacho paralelo)

Quando duas ou mais frentes produzem fatias que serão integradas, o
despacho só acontece depois de registrado, num artefato único com dono
nomeado (Orquestrador ou Arquiteto), o contrato entre fatias:

- **Representação única de entidade compartilhada:** uma só forma
  canônica para cada entidade que cruza fatias (campos, tipos,
  serialização), reutilizada por todas; conversão entre representações
  é código de costura nomeado, nunca convenção inventada na integração.
- **Identidade e isolamento transversais:** toda fatia recebe e impõe
  o escopo (tenant/ator) na própria API; autor nunca é texto livre.
  Isolamento é requisito transversal testado em cada fatia com
  tentativa cruzada que falha fechada, não propriedade só da costura
  nem de uma fatia só.
- **Unidades, relógio, ids e erros comuns:** unidade conferida e
  convertida entre entrada, modelo e saída; um só formato de instante
  (com fuso); esquema de ids sem colisão entre escopos; hierarquia de
  erros nomeados com base comum e código estável.
- **Transação e idempotência entre elos:** sequência de escritas que
  precisa valer junta é desenhada como transação ou compensação
  nomeada; repetir uma operação não debita nem sobrescreve decisão já
  tomada em silêncio.
- **Política de produto decidida antes:** matriz de papéis, segregação
  (quem gera não aprova) e aprovação humana são decisão registrada no
  contrato, não escolha da fatia de integração.
- **Forma dos valores que cruzam fatias:** o contrato único fixa, antes
  do despacho, a forma de antes/depois (valor cru ou envelope
  `{presente, valor}` — uma só forma, a que o backend emite, sem
  inferência na costura), a forma de `diff.problemas` (campos e
  tipos), o upload por versão (o que cada versão carrega e
  referencia) e o mapa autor id→nome (onde vive e quem resolve).
  Lacuna dessas formas é nomeada no contrato; forma que depende de
  decisão de produto não é inventada pela fatia — fica registrada
  como pendência para quem decide (lacunas do front do piloto
  VTX-051).

Sem esse contrato, áreas disjuntas evitam conflito de arquivos, mas o
atrito migra para a costura, como mostrou o piloto VTX-051.

## 3.2 Checklist de revisão (itens do piloto VTX-051)

Além do aceite e do CI, o revisor independente confere, quando
aplicável ao diff:

- [ ] Números inválidos rejeitados na fronteira: NaN e infinito não
      entram em cálculo, diff, quantitativo nem persistência
- [ ] Aprovação humana não forjável: status/decisão não podem ser
      alterados pelo chamador; a API devolve cópias, nunca referência
      viva de objeto com estado de aprovação
- [ ] Regeneração e repetição idempotentes: gerar de novo não debita
      de novo nem sobrescreve proposta/registro já decidido
- [ ] Isolamento testado na fatia: tentativa cruzada entre escopos
      falha fechada, inclusive conhecendo os ids do outro escopo
- [ ] Entidade compartilhada na representação única do contrato, sem
      conversão improvisada nem campo recuperado por convenção
- [ ] Front definitivo cita o desenho aprovado pelo cliente na
      etapa 1.5 (concepção de UI); sem essa aprovação, o PR de
      front não fecha
- [ ] Registro de frequência de acesso da execução presente e válido
      (`registro/frequencia-acesso/AAAA-MM.jsonl`), com lacunas declaradas

## 3.3 Reuso da base: consultar antes e declarar no PR

Antes do despacho, produtor e revisor consultam o que a base já tem
para o tipo de trabalho — skills, docs de `knowledge/`, scripts e
templates pertinentes — e **declaram no PR** o que consultaram e
reaproveitaram, com o caminho de cada item; se nada reaproveitável
foi encontrado, declaram isso e o porquê. A declaração é o registro
que permite controlar a frequência de acesso aos arquivos da base e
enxergar lacunas, arquivos desnecessários e oportunidades de reuso.
Lacuna real que motivou a regra: no front do piloto VTX-051, os
produtores não consultaram `knowledge/tecnologia/frontend-web.md`,
`knowledge/processos/fluxos/sistema-web-saas.md`, as instruções
`frontend-seguranca` nem a skill `ifc-web`, que já existiam na base.

## 3.4 Registro de frequência de acesso (VTX-076)

Complemento estruturado da declaração de reuso da §3.3: além de declarar
no PR, o agente registra em formato agregável. Ao fim de cada
execução/PR, o agente acrescenta uma linha em
`registro/frequencia-acesso/AAAA-MM.jsonl` (no mesmo PR da entrega),
seguindo `registro/frequencia-acesso/esquema.json` e o
[README do registro](../../registro/frequencia-acesso/README.md): tarefa,
projeto, papel, arquivos consultados com tipo (skill, knowledge, script,
template, prompt, código, backlog, outro), uso (reaproveitado ou só
consultado) e utilidade (útil, neutro ou não útil), lacunas encontradas
(procurou e não achou, achou desatualizado, incompleto ou conflitante),
resultado e sucesso do fluxo (desfecho da tarefa, CI e retrabalho de
revisão). Sem dado pessoal nem segredo. O mesmo contrato alimenta a
plataforma de acompanhamento (F11), fragmentável por projeto e papel.

- **Despacho:** quem despacha inclui a obrigação no pacote da tarefa; o
  pacote de contexto de cada papel é ajustado pelo que aquele papel de
  fato reaproveita nos registros.
- **Revisão:** o revisor confere a linha do produtor como confere o diário
  e registra a própria execução de revisão; sem registro, a entrega está
  incompleta.
- **Leitura da métrica:** frequência é declarada, com viés conhecido.
  Lacuna recorrente vira tarefa de base ou correção do documento; arquivo
  muito consultado e pouco reaproveitado pede revisão de prompt/índice;
  arquivo sem acesso registrado em janela longa é candidato a revisão de
  necessidade com decisão registrada, nunca exclusão automática. Acesso
  passado só entra como retrospectivo com fonte versionada citada; nunca
  reconstruir acesso por memória.
- **Relatório:** `python scripts/arsenal/medir_uso.py --formato markdown`
  agrega por arquivo/tipo/papel, reaproveitamento por tarefa, lacunas
  recorrentes e universo sem acesso registrado, sempre com cobertura e
  limites. Coleta da VTX-076 até 2027-01-13.

## 4. Coordenação
- **Quadro único:** issues no GitHub com rótulos de etapa (`requisitos`, `arquitetura`, `dev`, `qa`, `deploy`) e de papel. O backlog diário alimenta o painel.
- **Limite de trabalho em andamento (WIP):** no máximo 1 tarefa ativa por agente; o Orquestrador só puxa nova tarefa quando a anterior sai da etapa.
- **Integração:** 1 PR aberto por vez por repositório (§4.1); produção em paralelo não abre PR em paralelo.
- **Ritmo:** planejamento no início do incremento, status diário no backlog, retrospectiva no fim (Scrum Guide 2020).
- **Retrospectiva por entrega (VTX-205):** toda entrega encerrada (incremento do piloto ou entrega técnica ao cliente) gera uma retrospectiva no [modelo](../templates/retrospectiva.md), em até 2 dias úteis, com no máximo 3 ajustes na base; cada ajuste vira tarefa no backlog ou PR no mesmo dia. Conferir com `python scripts/verificar_retrospectiva.py`.

### 4.1 Método de integração: 1 PR por vez, produção em paralelo

Decisão do Samuel em 2026-12-19, válida para o núcleo e para todo projeto
da VTX (os templates de projeto herdam esta regra na entrada do
repositório). Motivo: com vários PRs abertos, cada merge defasa os
demais — sincronizar, regenerar artefatos compartilhados, rodar CI e
pedir veredito de novo é retrabalho; a produção não é o gargalo, a
compatibilização é.

1. **Produção em paralelo, nos bastidores.** Frentes e agentes trabalham
   ao mesmo tempo em áreas disjuntas, uma tarefa inteira por conversa,
   e preparam o pacote completo (implementação, testes, evidência,
   reconciliação de backlog/plano, registro de frequência e declaração
   de reuso) **sem abrir PR**. Pacote inteiro pronto, o produtor
   declara **pronto para a vaga**, com a evidência, e não abre PR por
   conta própria.
2. **Só 1 PR de produção aberto por vez por repositório, por padrão.**
   Havendo PR de produção aberto, nenhum pacote novo vira PR, salvo a
   exceção de disjunção do item 8. PR automático do Dependabot não
   ocupa essa vaga (item 7). O PR único nasce sobre a branch
   principal atual, recebe revisão independente (quem produz não
   aprova), correções do revisor inclusive de CI vermelho, CI verde na
   HEAD exata e veredito nessa HEAD; então mescla, com confirmação.
3. **O próximo abre em seguida.** Mesclado o PR único, o orquestrador
   libera a vaga e o próximo pacote pronto abre PR imediatamente, já
   sobre a branch principal nova. Se nenhum pacote estiver pronto, a
   produção continua e o primeiro que ficar pronto ocupa a vaga; a
   vaga vazia não autoriza PR parcial apressado.
4. **PR travado não fura a fila.** Se o PR único travar em CI ou
   revisão, revisores corretores atacam ele e as produtoras seguem
   preparando pacotes; abrir um segundo PR para contornar só cabe na
   exceção de disjunção do item 8. Qualquer outra exceção ao método só
   com decisão do Samuel registrada.
5. **Transição.** PRs já abertos quando o método entra drenam um a um,
   sem PR novo enquanto houver qualquer um aberto, até restar um.
6. **Métrica.** O método se julga por tarefas concluídas com evidência
   por hora, não por merges por hora; parcial nomeada continua parcial,
   com bloqueio e dono.
7. **Dependabot fora da vaga, integração sequencial (decisão do Samuel
   em 2026-12-19 às 11:18).** PR automático do Dependabot fica fora da
   vaga de produção — pode abrir sem ocupá-la, porque só mexe em
   dependências/lockfile e não nos arquivos compartilhados que defasam
   os pacotes. Mas ele entra na integração sequencial do orquestrador:
   só um PR automático é revisado e mesclado por vez, entre um pacote
   de produção e outro, nunca em paralelo com outro merge; atualização
   de segurança fura a fila de integração (passa na frente dos demais
   PRs automáticos e do próximo pacote ainda não aberto, sem
   interromper o PR de produção já aberto). Revisão independente e CI
   verde na HEAD exata valem igual; PR automático não se mescla sozinho
   nem por auto-merge.
8. **Múltiplos PRs só se um não defasar o outro (refinamento do Samuel
   em 2026-12-19 às 11:19).** O orquestrador pode abrir múltiplos PRs
   caso um não defase o outro, pelo critério objetivo: conjuntos de
   arquivos disjuntos, nenhum arquivo compartilhado entre eles
   (backlog, diário, ROADMAP, índice, catálogo, registro de frequência
   e lockfile são compartilhados por natureza e, se qualquer PR os
   toca, não há disjunção) e nenhuma dependência de conteúdo entre os
   PRs (um não pressupõe texto, código ou decisão do outro). Na
   dúvida, 1 PR por vez. O orquestrador declara a disjunção ao abrir,
   nomeando os conjuntos de arquivos e a ausência de compartilhado e
   de dependência; merge continua um por vez, com revisão independente
   e CI verde na HEAD exata de cada um, e se um merge defasar outro PR
   aberto apesar da declaração, o orquestrador volta a 1 PR por vez e
   registra o erro de critério.

**Quem controla a vaga do PR (decisão do Samuel em 2026-12-19 às
11:08).** A vaga única é recurso global do repositório e fica com o
**orquestrador** — um papel, não um agente controlador separado:

- **Produtor** entrega o pacote inteiro e declara pronto para a vaga,
  com evidência; não abre PR por conta própria nem controla as tarefas
  paralelas dos outros.
- **Orquestrador** detém a vaga única, escolhe o próximo pacote (o que
  está pronto, não defasado e mais destrava), manda abrir o PR sobre a
  branch principal atual e despacha o revisor.
- **Revisor** corrige o PR em revisão, inclusive CI vermelho, dá
  veredito na HEAD exata, mescla com confirmação e avisa o
  orquestrador, que libera a vaga para o próximo pacote.

Projeto com agente único: a mesma sessão acumula os papéis em
sequência, registrando a troca de papel; a revisão independente se
mantém (quem produz não aprova o próprio trabalho).

**Atualização de registro por evento JSON (decisão do Samuel em
2026-12-19 às 11:25).** Atualização recorrente de arquivo
compartilhado (backlog, diário, decisões/aprovações, frequência,
ROADMAP) não é edição direta do produtor: o produtor entrega um
**evento JSON** pequeno por atualização, no schema versionado
`registro/eventos/esquema.json` (tarefa, status, evidência, decisão,
frequência/reuso, chave de idempotência, autor/papel e data), e o
**orquestrador, único escritor** dos arquivos compartilhados, aplica
com `scripts/aplicar_evento_registro.py`, que valida fail-closed
(conclusão sem evidência, tarefa inexistente e schema inválido são
recusados sem escrever), aplica de forma atômica e idempotente
(evento repetido é no-op; chave reutilizada com conteúdo diferente é
recusada), regenera o ROADMAP pelo gerador existente e valida o
backlog, com rollback em falha e `--dry-run` para conferir o plano.

## 5. Quando escalar ao Samuel
Mudança de escopo ou prazo · publicação em produção · custo ou serviço pago novo · dado pessoal ou sensível (LGPD) · conflito entre agentes sem consenso · bloqueio por mais de 1 dia.

## 6. Exemplo curto
Pedido: "sistema de agendamento para clínica". Triagem → tipo *sistema web*. Produto escreve o PRD com 12 histórias; Samuel aprova. Arquiteto registra ADR-001 (stack) e ADR-002 (autenticação). Orquestrador cria 15 issues. Dev Backend abre PR da API de horários; QA reprova por falta de teste de conflito de horário; Dev corrige; QA aprova. DevOps publica em homologação; Samuel aprova produção.

## 7. Checklist do Orquestrador
- [ ] Tipo de projeto e fluxo definidos
- [ ] PRD aprovado pelo Samuel
- [ ] Se houver interface: concepção de UI (etapa 1.5) feita com o cliente — descoberta, referências, jornada e telas-chave, protótipo navegável, feedback registrado, expectativas alinhadas e desenho aprovado antes de codar o front definitivo
- [ ] Arquitetura e ADRs revisados
- [ ] Issues pequenas, com critérios de aceite e dono
- [ ] Contrato entre fatias registrado com dono nomeado antes do despacho paralelo (representação única, isolamento transversal, unidades/relógio/ids/erros, transação/idempotência, forma de antes/depois, `diff.problemas`, upload por versão e mapa autor id→nome)
- [ ] Produtor e revisor consultaram skills/docs/scripts/templates da base e declararam no PR o reuso com caminho, ou que nada reaproveitável foi encontrado e por quê
- [ ] QA verificou os critérios de aceite e registrou evidências
- [ ] Revisão independente aprovou a HEAD exata; comentário do autor não conta como aprovação; identidade diferente é meta futura (VTX-227)
- [ ] Integração pelo método da §4.1: pacotes produzidos em paralelo sem abrir PR, só 1 PR aberto por vez no repositório, próximo pacote pronto abrindo após o merge; exceção só com decisão do Samuel
- [ ] Vaga do PR sob controle do orquestrador: produtor declarou pacote pronto sem abrir PR por conta própria, orquestrador escolheu o próximo, mandou abrir sobre a branch principal atual e despachou o revisor; revisor mesclou e avisou o orquestrador, que liberou a vaga
- [ ] Dependabot fora da vaga de produção e dentro da integração sequencial do orquestrador: um PR automático revisado e mesclado por vez entre pacotes, segurança furando a fila de integração, revisão independente e CI verde na HEAD exata
- [ ] Múltiplos PRs só com disjunção declarada pelo orquestrador ao abrir: conjuntos de arquivos disjuntos, nenhum arquivo compartilhado (backlog, diário, ROADMAP, índice, catálogo, registro de frequência, lockfile) e nenhuma dependência de conteúdo entre eles; na dúvida, 1 PR por vez
- [ ] Atualizações de registro aplicadas pelo orquestrador via evento JSON validado, sem produtor editar arquivo compartilhado direto
- [ ] Gantt adaptado sob o orquestrador: previsto em faixa e alocação de recurso só por evento `plano` do orquestrador; executado derivado de diários/eventos; aguardando gatilho sem barra inventada; planejado passado opcional por interruptor, executado sempre visível, preferência nas personalizações atrás do login (kanban decidido, Samuel 2026-12-19)
- [ ] CI e conversas obrigatórias resolvidos; na fase atual o verificador autorizado mescla, na fase futura a integração é automática
- [ ] Publicação em produção aprovada pelo Samuel
- [ ] Retrospectiva registrada (no máximo 3 ajustes, cada um tarefa VTX ou PR; `verificar_retrospectiva.py` ok)
- [ ] Despacho incluiu a obrigação do registro de frequência de acesso (VTX-076) e o relatório do período foi lido para ajustar prompt/coordenação

## 8. Fechamento da VTX-010 e limites do aceite

O aceite da VTX-010 é este SOP operável na fase atual: etapas com
dono, entrada, saída e portão (§2), passagem por artefato com
Definition of Ready e Definition of Done (§3), contrato entre
fatias e checklist de revisão (§3.1–3.2), reuso declarado e
registro de frequência de acesso (§3.3–3.4), coordenação com WIP
de 1 tarefa por agente (§4) e escalação ao Samuel (§5). O SOP foi
exercitado de ponta a ponta em exercício sintético e na operação
real das frentes; a evidência de fechamento está em
`docs/evidencias/vtx-010-fechamento-sop-2026-12-16.md`.

Fechar a VTX-010 não fecha os portões da fase futura, que seguem
em tarefas próprias, sem serem apagados nem presumidos:

- **VTX-227** — identidade GitHub distinta do revisor e integração
  automática na operação com clientes (meta futura; depende de
  conta/GitHub App do Samuel).
- **VTX-250** — completar os portões administrativos do ruleset
  (aprovação obrigatória, resolução de conversas e evidência de
  recusa de push direto; a recusa de push direto não foi ensaiada
  e não é alegada como evidência).

Na fase atual vale o que está escrito acima: produtor não integra
o próprio PR, verificador autorizado mescla após CI verde e
revisão independente aprovada na HEAD exata, e nenhuma
configuração administrativa é alterada por este documento.

## Fontes
- Hong et al., *MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework* (2023): https://arxiv.org/abs/2308.00352
- Qian et al., *ChatDev: Communicative Agents for Software Development* (2023): https://arxiv.org/abs/2307.07924
- Schwaber & Sutherland, *The Scrum Guide* (2020): https://scrumguides.org/scrum-guide.html
- Google, *Engineering Practices: Code Review*: https://google.github.io/eng-practices/review/
- DORA, *Working in small batches*: https://dora.dev/capabilities/working-in-small-batches/
- Anderson, D., *Kanban* (2010) — limites de WIP e fluxo puxado.
