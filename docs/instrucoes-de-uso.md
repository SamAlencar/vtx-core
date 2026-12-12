# Instruções de uso do vtx-core

Para o humano que dirige e para o agente que executa. Este é o mapa de entrada; o detalhe vive nos documentos apontados.

## Para o humano (Samuel)

### O que é isto

O `vtx-core` é o núcleo da VTX, software house operada por agentes de IA sob sua supervisão. Aqui vivem o time, as regras, a base de conhecimento, o backlog e os templates que geram repositórios de cliente com o mesmo time.

### Abrir e trabalhar

1. Abra a pasta no Cursor ou no VS Code. As regras e customizações carregam sozinhas.
2. Peça a tarefa em linguagem natural, ou aponte um ID do backlog.
3. Aprove só o que é A2: escopo, custo, produção, comunicação externa, dado pessoal, credencial e irreversível.
4. Merge só acontece com CI verde e veredito do revisor na HEAD exata.

### Onde olhar

- Andamento: painel-central e `knowledge/ROADMAP.md`.
- Fila: `backlog/projeto.yaml` e diário do dia.
- Decisões suas: `backlog/decisoes.yaml`.
- Conhecimento: `knowledge/INDEX.md`, pelo roteiro por intenção.

### Novo cliente

Use o bootstrap de projeto para gerar o repositório do cliente já com time, regras e governança nas duas superfícies. Cliente defasado é avisado na ressincronização, nunca atualizado em silêncio.

## Para o agente

### Comece aqui

1. Leia `AGENTS.md` e o cartão de partida em `knowledge/processos/cartao-de-partida.md`.
2. Assuma o papel da tarefa em `agents/<papel>.md`; sem papel definido, o orquestrador distribui.
3. Monte o contexto com `python scripts/pacote_contexto.py <id>` e leia só o que ele listar.
4. Classifique a ação em A0 a A3. A2 para e pede ao Samuel. A3 nunca faz.
5. Biblioteca ou repositório externo: protocolo search-first, catálogo coringa, licença e pin antes de instalar.

### Entregue assim

Plano curto, branch, implementação mínima com teste, diário do dia, PR pequeno. Quem produz não aprova o próprio trabalho. Evidência antes da afirmação: teste, comando ou checklist.

### Se travar

Contexto estourou, capacidade insuficiente ou decisão faltando: registre o ponto exato, escale conforme a matriz de capacidade e entregue handoff curto com feito, falta e próximo passo.
