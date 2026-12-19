# Apanhado de repositórios parecidos com a plataforma de acompanhamento

Data: 2026-12-19. Análise somente-leitura de README, documentação e licenças públicas de Synth City, Armada, Overdeck, Preloop, AlianHub, Vikunja e TropaTT. Nenhum repositório foi clonado e nenhuma implementação foi copiada. Funcionalidades citadas são as declaradas pelos projetos; projetos jovens têm README promocional e recursos experimentais, tratados como tal.

## Veredito

Nenhum dos sete substitui a plataforma desenhada por Samuel. Eles se dividem em orquestradores de agentes (Synth City, Armada, Overdeck), governança de agentes (Preloop) e gestão clássica de projetos (AlianHub, Vikunja, TropaTT). A composição da VTX continua original: urgência decisão > CI vermelho > frente parada > bloqueio antigo, decisão a um clique registrada como PR, kanban, gráfico de fluxo, Gantt adaptado previsto/executado, bolinhas de automação, frequência de acesso, modo estreito e painel sem rolagem. O que se aproveita são peças: motivo de espera, cartão de decisão, honestidade de dado, execução de automação como entidade e visões derivadas.

## Por capacidade aproveitável

### Urgência e atenção
- Fila única de "precisa de você", contada uma vez e derivada da mesma fonte da lista (Overdeck, Armada, Preloop). Painel geral, bloco de decisões e modo estreito nunca divergem.
- Motivo de espera + próximo ator + próxima ação como dado estruturado de tarefa, PR e projeto (Synth City, Armada). É o que torna a urgência explicável, sem score opaco.
- Estacionar com motivo em vez de bloquear a rodada (Overdeck); adiamento por impressão digital do motivo: motivo novo reaparece sozinho (Preloop).
- Filtro salvo entre projetos como lugar navegável (Vikunja): decisões, CI vermelho e frentes paradas são lugares, não só contadores.

### Decisão a um clique registrada como PR
- Cartão de proposta com o quê, por quê e mudanças exatas antes do clique (AlianHub, Armada); aprovar, aprovar com ressalva/editar, recusar com motivo devolvido a quem propôs; recusa também registrada.
- Só pessoa decide: nenhuma ferramenta de agente aprova (AlianHub). Item tipado com prazo e o que bloqueia (Preloop).
- Estados honestos: pendente, desfazer disponível, enviando como PR, registrado, aplicado pelo orquestrador, falha visível. É o "respondido, não recolhido" do Preloop traduzido para PR.
- Desfazer antes de virar registro; depois do merge, só supersessão, nunca apagar histórico.

### Kanban
- Coluna derivada de filtro sobre o estado real do repositório/PR/CI, não edição local (Vikunja). Arrastar, se existir, gera registro; nunca diverge em silêncio. Kanban decorativo do Overdeck é contraexemplo.
- Limite de WIP, coluna padrão e "feito", contador, cartão denso com dono, espera, PR, próximo passo e uma ação.

### Gráfico de fluxo
- Relações tipadas entre tarefas/etapas: bloqueia, depende de decisão, depende de evidência, produz, resolve (Vikunja, Preloop). Aresta sem tipo é enfeite.
- Grafo que colapsa para principais e vizinhos, truncamento rotulado, nunca silencioso (Overdeck, Preloop).

### Gantt adaptado
- Nenhum entrega previsto × executado; continua desenho da VTX. Peças: barra-resumo de etapa com pontas em losango, ponta aberta em degradê para data desconhecida, marco em losango (Vikunja, AlianHub).
- Previsto, executado ativo e espera são três coisas separadas (Synth City); toda barra parada diz o motivo de espera em uma frase (Overdeck).

### Bolinhas diária/semanal de automação
- Heartbeat com promessa de próximo check e estado derivado pelo relógio, não autodeclaração (Synth City). Estados distintos: rodou e passou, rodou e falhou, não rodou/atrasada, esperando aprovação, pausada, sem dado.
- Execução de automação como entidade com passos inspecionáveis (TropaTT, AlianHub); agendamento tipado com fuso, próximo disparo e tick pulado registrado (Preloop).
- Automação nova nasce desligada e não reage a outra automação por padrão (AlianHub); interruptor global de pausa visível.

### Frequência de acesso a recursos
- Registrar quem acessou, não só quantas vezes, fragmentável por projeto/agente (AlianHub); recurso com versão/hash do que foi consultado (Armada).
- Frescor/decaimento e qualidade do recurso, lição moderada com proveniência (TropaTT). Frequência diz o que foi usado; fricção reportada pelo agente diz o que atrapalhou (Armada, papercuts).
- Declarado × observado, cobertura e "não medido" explícito, nunca zero inventado (Overdeck).

### Modo estreito e painel sem rolagem
- Três colunas viram abas com contagem; lista-ou-detalhe preservando busca, filtros e posição (Overdeck, Preloop). Ícone sempre com rótulo acessível, nenhum estado só por cor.
- Teto de linhas por bloco com contagem do resto e expansão interna (Overdeck, Preloop): mecânica concreta do sem rolagem.
- Idade do dado e frescor rotulado; falha de leitura nunca vira "ocioso" ou zero.

### Governança e evidência
- Findings de autovigilância com código, idade e recuperação: PR sem revisor, decisão sem PR, evento não aplicado, dado velho (Synth City).
- Falha com causa classificada, evidência limitada/redigida e recuperação recomendada (Armada, black box enxuto).
- Escopo declarado da tarefa para checar disjunção de arquivos e saída de escopo (Synth City); concorrência otimista com conflito devolvendo estado atual, idempotência e credencial por recurso (TropaTT).

## Modelo de dados que emerge
Visão salva completa e estado por visão; coluna por filtro com WIP; filtro salvo entre projetos; tarefa com início/fim/vencimento separados e relações tipadas; proposta de decisão com conteúdo exato e estados; linha de auditoria nomeando agente e pessoa; execução de automação com passos; episódio de experiência/lição com frescor e proveniência; delta de especificação; versão de linha e idempotência. Tudo como projeção de leitura reconstruível a partir de Git, PRs e eventos JSON, com o orquestrador único escritor.

## Código e licenças
- AlianHub, Vikunja e TropaTT: AGPL-3.0. Não reaproveitar código: copyleft de rede criaria dívida quando a plataforma virar produto. Ideia, padrão e modelo podem ser reimplementados de forma independente.
- Overdeck: MIT, exceto serviços hospedados sob FSL-1.1-MIT. Preloop: Apache 2.0 com NOTICE. Synth City e Armada: MIT no nível do repositório, com código de terceiros adaptado declarado no Synth City.
- Mesmo onde a licença permite, não recomendar código agora: implementação não foi lida, pilhas e modelos de estado divergem do desenho da VTX, projetos jovens mudam rápido. Reuso pontual futuro exige auditoria arquivo a arquivo, dependências e avisos.

## O que não aproveitar
Adotar plataforma ou motor de despacho/landing; auto-merge, auto-approve, bypass e timeout que decide sozinho; gateway interceptando toda chamada; segunda fonte da verdade fora de Git/PR/evento; kanban decorativo; score opaco; CRM, chat embutido, faturamento, apontamento de horas e captura de tela; sprints/burndown; multi-tenant e RBAC fino agora; campos personalizados livres; superfície MCP gigante; gerador automático de tarefas sem concepção; TUI/mobile próprios; vocabulário náutico/cidade; custo/token como métrica principal; memória de agente opaca; captura ampla de conteúdo por padrão.

## Prioridades sugeridas
P0: vocabulário fechado de motivo de espera + próximo ator; caixa de decisões com cartão exato e estados honestos; uma contagem, uma fonte; honestidade de dado desconhecido/velho; heartbeat das automações.
P1: findings de autovigilância; kanban derivado por filtro; relações tipadas; frequência com quem, versão, frescor e fricção; teto de linhas e modo estreito por abas.
P2: retrospectiva tempo ativo × espera; saúde de projeto por sinais nomeados; atalhos de teclado para decisão; forecast em ondas como leitura complementar.

Samuel autorizou em 2026-12-19 a entrada no backlog como VTX-311, aguardando o desenho aprovado; nada é executado ou redesenhado antes desse portão.
