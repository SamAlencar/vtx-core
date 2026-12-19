# Formato do Backlog

Dois tipos de arquivo:

## 1. Backlog mestre — `backlog/projeto.yaml` (plano completo)

```yaml
projeto: "Nome do projeto"
fases:
  - {id: F1, nome: "Processo e operação de agentes"}
tarefas:
  - id: VTX-010            # único, estável, nunca reutilizado
    titulo: "Texto curto"  # PÚBLICO
    fase: F1               # PÚBLICO
    area: "Base de Conhecimento"  # PÚBLICO
    prioridade: 10         # PÚBLICO — menor = antes (ordem de execução)
    status: "a fazer"      # PÚBLICO — valor base: a fazer | em andamento | concluído | aguardando | cancelado
    entregavel: "knowledge/..."   # PRIVADO
```

## 2. Diário — `backlog/AAAA-MM-DD.yaml` (o que foi feito no dia)

```yaml
data: "2026-10-10"
tarefas:
  - id: VTX-010
    titulo: "Texto curto"   # PÚBLICO
    area: "Base de Conhecimento"  # PÚBLICO
    status: "concluído"     # PÚBLICO: "a fazer" | "em andamento" | "concluído" | "aguardando" | "cancelado"
    responsavel: "agente-x" # PRIVADO
    notas: "detalhes"       # PRIVADO
```

## Regras
## Fluxo planejado e kanban (requisito de Samuel, 2026-12-19)

A plataforma de acompanhamento mostra detalhe por projeto além de números:
painel estilo kanban/canvas com backlog, etapas e tarefas em cada etapa,
clique na tarefa abre os detalhes, e gráfico visual do fluxo planejado com
as etapas a seguir. Para desenhar sem inventar dado, o mestre declara o
fluxo e cada tarefa declara sua etapa:

```yaml
fluxo:
  etapas:
    - {id: concepcao, nome: "Concepção", ordem: 1}
    - {id: implementacao, nome: "Implementação", ordem: 2, depende_de: [concepcao]}
    - {id: revisao, nome: "Revisão", ordem: 3, depende_de: [implementacao]}
tarefas:
  - id: VTX-010
    etapa: implementacao   # coluna do kanban; diário mais recente que citar etapa prevalece
```

- Colunas do kanban = `fluxo.etapas` na `ordem`; arestas do gráfico =
  `depende_de` (sem ciclo, validado). Detalhe do clique = campos da tarefa
  (título, área, fase, prioridade, status efetivo, tamanho, depende_de,
  notas/aceite, entregável, evidência e decisões citadas).
- `fase` continua sendo agrupamento temático; `etapa` é onde a tarefa está
  no fluxo. Sem `fluxo` (legado), a plataforma usa `fase` como coluna e não
  inventa gráfico. Mover de etapa é evento JSON com campo `etapa`, aplicado
  pelo orquestrador; etapa inexistente é recusada.


- **Status efetivo** de uma tarefa = o do diário mais recente que cita o id; se nenhum cita, vale o do mestre. Valores: `a fazer`, `em andamento`, `concluído`, `aguardando`, `cancelado`. Qualquer outro valor vira `a fazer`.
- **Dia ativo (VTX-248):** na janela de 28 dias, conta como ativo o diário com ao menos uma tarefa em `em andamento` ou `concluído`. Diário vazio ou com entradas apenas em `a fazer`, `aguardando` ou `cancelado` não conta como atividade. Dia ativo sem nova conclusão entra na série de throughput com zero; cada ID concluído só conta uma vez, na primeira data em que aparece como `concluído`.
- **aguardando:** a tarefa existe, mas espera aprovação, dependência externa ou decisão do Samuel. Não entra na fila do `proxima_tarefa.py` e continua no denominador do progresso. **Motivo obrigatório** no campo `notas` (ex.: «adiado até 3 clientes pagantes»).
- **cancelado:** a tarefa saiu de escopo (ex.: VTX-142). Não entra na fila, não conta como concluída e é excluída do total do progresso e do roadmap. **Motivo obrigatório** no campo `notas` (ex.: referência à auditoria ou à tarefa em que foi fundida).
- **F14 (Primeiros clientes):** fase da frente, só com trabalho técnico neste repositório. Marketing, contabilidade/NFS-e, vendas, ofertas/preços, contrato, funil comercial e métricas de negócio são dependências externas — trabalho dos agentes de marketing, contabilidade e vendas, não do vtx-core. Quando o trilho de receita e o piloto interno med-hub competirem pelas 5 h/semana do Samuel, o trilho de receita vem primeiro.
- Tarefas novas entram primeiro no mestre (com id, fase e prioridade); depois são citadas nos diários.
- Campos opcionais PRIVADOS no mestre: `depende_de` (lista de ids), `notas` e `tamanho` (`P` = 1 sessão, `M` = 2, `G` = grande demais, volta ao refinamento; método em [estimativas](../knowledge/gestao/estimativas.md)). Toda tarefa aberta tem `tamanho`; ele pesa a previsão por fase que `scripts/gerar_roadmap.py` escreve no `knowledge/ROADMAP.md` (VTX-248).
- **aprovacao (VTX-174, PRIVADO, mestre ou diário):** marca a tarefa como A2 ([governança](../knowledge/processos/governanca-e-aprovacoes.md) §3) e guarda a evidência:

  ```yaml
  aprovacao:
    pedido_em: "2026-12-01"      # obrigatório: data do pedido (formato §4 da governança)
    respondido_em: "2026-12-02"  # data da resposta do Samuel ou do veredito delegado
    evidencia: "https://github.com/SamAlencar/vtx-core/pull/60#issuecomment-..."  # link http(s), PR (#n, n ≥ 1) ou caminho que exista no repositório
  ```

  O bloco é mesclado campo a campo na ordem mestre → diários (o mais recente prevalece), como o status. O `validar_backlog.py` recusa `concluído` sem `respondido_em` e `evidencia`, chave desconhecida, data fora de AAAA-MM-DD, resposta antes do pedido e evidência que não seja link http(s), PR (`#n` com n ≥ 1) ou caminho existente no repositório (recusa texto tipo `sim/ok`, `#0`, diretório e caminho inexistente). Limites da checagem offline: `#n` só é conferido no formato (o validador não consulta o GitHub) e caminho com âncora (`arquivo.md#secao`) é recusado; para apontar uma seção, use o link http(s). Sem dado pessoal: a evidência aponta o registro, não copia o texto; o validador também recusa evidência com padrão de dado sensível (token, e-mail, CPF/CNPJ, chave privada — os mesmos padrões do registro central da VTX-257) ou credencial embutida em link (`https://usuario:senha@host`), sem ecoar o valor recusado na mensagem de erro. **Limite:** tarefa A2 sem o bloco não é detectada pelo validador; a revisão quinzenal da governança (§6) cobre esse caso.
- A ordem de execução é a `prioridade`, não o id (ex.: F9 vem antes de F8). A ordem das fases no painel segue a lista `fases`.
- Após editar o mestre, rodar `python scripts/gerar_roadmap.py` para atualizar `knowledge/ROADMAP.md`.
- `titulo`, `area` e `fase` aparecem no [painel público](https://samalencar.github.io/painel-central/): **nunca** colocar dados sensíveis neles.
- O painel público (`SamAlencar/painel-central`) lê o backlog pela API e se atualiza no próprio repositório. `scripts/exportar_painel.py` é um exportador local de campos sanitizados (projeto: id, titulo, fase, area, prioridade, status; diários: data, id, titulo, area, status); não publica o site.

## Rotina diária
1. `python scripts/proxima_tarefa.py` → mostra a tarefa em andamento ou a próxima "a fazer" de menor prioridade.
2. Executar a tarefa (um documento por sessão) e atualizar `knowledge/INDEX.md`.
3. Criar/atualizar `backlog/AAAA-MM-DD.yaml` citando o id com o novo status e fazer push. O [painel público](https://samalencar.github.io/painel-central/) reflete a mudança na próxima atualização dele (cerca de 30 min), não por um workflow deste repositório.

Cada id aparece no máximo uma vez por diário: mudança de status no mesmo dia atualiza a entrada existente (status e notas), sem acrescentar outra. O `scripts/validar_backlog.py` recusa id repetido no mesmo diário a partir do diário de 2026-12-12 (antes disso a mudança de status entrava como entrada nova; esses diários ficam como estão). O mesmo validador recusa id repetido no mestre. Até este ajuste, o padrão de nome dos diários no validador estava errado e nenhum diário era conferido; agora todos são.

## 3. Registro central de decisões A2 — `backlog/decisoes.yaml` (VTX-257)

A partir da data fixa `2026-12-14` em `vigente_desde` (o validador recusa alteração dessa data), toda decisão A2 respondida deve ter um registro central com ID estável `A2-AAAA-NNN`, data do pedido, resumo sanitizado do pedido, data da resposta, resumo sanitizado da resposta, resultado (`aprovada` ou `reprovada`), evidência verificável (link, PR ou caminho existente) e, quando ligada a uma tarefa, `tarefa_id`. O registro não substitui o bloco `aprovacao` de VTX-174: ele consolida a decisão; o bloco continua sendo a evidência da aprovação na tarefa.

Cada entrada de diário que registra ou atualiza uma tarefa com decisão A2 respondida deve incluir `decisoes_a2: [A2-AAAA-NNN]`. O validador verifica completude, formato e unicidade dos IDs, datas coerentes, resultado, evidência, tarefa existente, referência válida no diário e presença da citação no diário da resposta ou posterior. A regra é prospectiva; diários anteriores à data de vigência não são reescritos. Entradas legadas anteriores a 14/12/2026 permanecem no arquivo com o formato histórico e não recebem campos ou evidências retroativas inventadas; o validador as preserva, mas só aplica o contrato novo às decisões registradas a partir da vigência.

Somente o ID legado `A2-2026-12-12-segredos` é preservado no formato anterior; o validador não aceita novas entradas retrodatadas para usar o formato legado.

Como o repositório está público temporariamente, `pedido`, `resposta` e `evidencia` devem conter apenas resumos e links publicáveis. Não inserir credenciais, dados pessoais, detalhes sigilosos nem o conteúdo integral da conversa; use evidência apontando para o registro apropriado.

Exemplo:

```yaml
vigente_desde: "2026-12-14"
decisoes:
  - id: A2-2026-001
    data_pedido: "2026-12-14"
    pedido: "Resumo público do pedido de aprovação."
    respondido_em: "2026-12-14"
    resposta: "Resumo público da resposta."
    resultado: aprovada
    evidencia: "https://github.com/owner/repo/pull/123"
    tarefa_id: VTX-250
```

## 4. Fila local de aprovações — `registro/aprovacoes.yaml` (VTX-088)

A fila é um índice operacional de pedidos A2 e **não** é canal de resposta, mecanismo de autorização ou fonte de verdade da decisão. O Samuel responde no fluxo GitHub aplicável. A decisão respondida continua tendo como fonte canônica `backlog/decisoes.yaml` (VTX-257); a fila guarda apenas o ID da decisão, sem copiar a resposta ou a evidência.

Contrato v1:

```yaml
versao: 1
aprovacoes:
  - id: APR-2026-001
    tarefa_id: VTX-999
    categoria: escopo_prazo
    pedido: "Resumo curto e publicável do que precisa ser decidido."
    motivo: "Por que a tarefa está bloqueada."
    opcoes:
      - "A) opção recomendada"
      - "B) alternativa"
    impacto_risco: "Impactos, custos, dados e reversibilidade."
    pedido_em: "2026-12-14"
    prazo_decisao: "2026-12-20"
    status: aguardando
```

O exemplo é ilustrativo; a fila inicial permanece vazia e nenhum pedido ou aprovação é criado por esta entrega.

- `id`: identificador estável `APR-AAAA-NNN`; não reutilizar.
- `tarefa_id`: tarefa existente no backlog, formato `VTX-NNN`.
- `categoria`: `escopo_prazo`, `dinheiro`, `producao_publicacao`, `comunicacao_externa`, `dados_lgpd`, `seguranca_acessos`, `irreversivel` ou `juridico_estrategico`.
- `pedido`, `motivo` e `impacto_risco`: resumos sanitizados e publicáveis de até 1000 caracteres; nunca incluir dados pessoais, credenciais ou conteúdo privado. O validador recusa padrão de dado sensível ou credencial no texto livre (mesmos padrões do registro central VTX-257 e da evidência A2 VTX-174, detecção sobre cópia normalizada sem ecoar o valor), caractere de controle ou invisível e resumo acima do teto.
- `opcoes`: duas ou três opções textuais distintas de até 300 caracteres, incluindo não fazer quando aplicável; silêncio nunca é aprovação.
- `pedido_em` e `prazo_decisao`: datas ISO `AAAA-MM-DD`; `pedido_em` não pode ser futura, o prazo não pode anteceder o pedido nem exceder 366 dias dele, e o ano do `id` é o ano de `pedido_em`.
- `status`: `aguardando`, `respondida` ou `retirada`. Pedido aguardando não pode conter campos de resposta.
- Ao responder: adicionar `decisao_a2_id` (`A2-AAAA-NNN`) e `respondido_em` (não futura nem anterior ao pedido). O ID deve existir em `backlog/decisoes.yaml`, pertencer à mesma tarefa quando o registro central declara `tarefa_id` e ter o mesmo `respondido_em` do registro central; resultado e evidência permanecem exclusivamente no registro central. Não transformar comentário, CI ou merge em aprovação do Samuel.
- Ao retirar: adicionar `encerrada_em` (não futura nem anterior ao pedido) e `motivo_encerramento` sanitizado; retirada não equivale a aprovação.
- Campos desconhecidos são recusados, `versao` é o inteiro `1` e tipo malformado em qualquer campo é erro de validação, nunca exceção. IDs de pedido e de decisão não podem se repetir na fila. Sem `backlog/projeto.yaml` ou `backlog/decisoes.yaml` legíveis, a validação falha fechada.

Validação local e no CI (via unittest):

```bash
python3 scripts/validar_aprovacoes.py
python3 -m unittest discover -s tests -p 'test_aprovacoes.py' -v
```

O validador verifica estrutura, campos, estados, datas, unicidade e vínculo de decisões respondidas com o registro central. A fila não altera os gates A2/A3, não executa ações e não substitui a revisão independente por pessoa distinta do autor (VTX-064).

## Gantt adaptado: previsto x executado (Samuel, 2026-12-19)

Kanban está decidido; ao lado dele, a plataforma exibe Gantt adaptado para
visualizar fluxos paralelos e prever alocação de recursos. Adaptação: nada de
data seca fingindo precisão.

- **Previsto** (dono: orquestrador, único escritor via evento JSON `plano`):
  em `fluxo.etapas[].plano` e/ou `tarefas[].plano` do mestre —
  `previsto: {inicio_min, inicio_max, fim_min, fim_max}` (faixa),
  `recurso` (slug da frente/recurso alocado; barras do mesmo recurso em
  janelas sobrepostas = conflito de alocação visível) e dependências
  (`depende_de` da etapa/tarefa, já validadas sem ciclo/inexistente).
- **Executado** é derivado, nunca digitado no plano: início = primeiro
  diário/evento `em andamento`, fim = diário/evento `concluído` com
  evidência, etapa atual = diário mais recente. Agentes emitem evento de
  início/conclusão; só o orquestrador emite `plano` (previsto/alocação).
- **Aguardando gatilho** não tem barra inventada: `plano: {gatilho: "..."}`
  sem `previsto`, marco aberto no gráfico. Validação fail-closed recusa
  janela incoerente, recurso fora de slug e previsto em tarefa aguardando.
- **Planejado passado opcional** (Samuel, 2026-12-19 11:56): interruptor
  mostrar/ocultar o previsto já passado no Gantt; o executado permanece
  sempre visível. A preferência é salva com as personalizações do usuário
  atrás do login. Sem redesenho sem aprovação do desenho.
