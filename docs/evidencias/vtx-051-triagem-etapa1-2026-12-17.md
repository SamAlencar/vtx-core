# VTX-051 — triagem de concepção de UI, etapa 1 (2026-12-17)

## Entrega

Aplicação da descoberta em etapas ao piloto `plataforma-projetos`, sem preencher respostas em nome de Samuel:

- `docs/concepcao-ui/plataforma-projetos/descoberta-etapas.json`: configuração específica do piloto; seis perguntas curtas de triagem e estrutura das etapas posteriores mantida como scaffold não aprovado.
- `docs/concepcao-ui/plataforma-projetos/README.md`: objetivo, conceito UX, critério de saída e instruções para abrir o formulário, preencher e exportar JSON/Markdown.
- `docs/concepcao-ui/plataforma-projetos/exemplo-sintetico-etapa1.md`: exemplo fictício separado e explicitamente rotulado.
- `tests/test_vtx051_triagem_etapa1.py`: contrato da configuração e execução de CLI do gerador oficial em diretório temporário.

## Reuso declarado

- `knowledge/processos/concepcao-ui-formularios.md`: consultado; regras de descoberta progressiva, objetivos/conceitos UX e exportação.
- `scripts/formulario_concepcao_ui.py`: reaproveitado; CLI oficial, validação fail-closed e geração do HTML.
- `knowledge/processos/concepcao-ui/exemplo-descoberta-etapas.json`: reaproveitado como estrutura/esquema para as três etapas e regras de direcionamento; conteúdo de triagem adaptado ao PRD do piloto.
- `tests/test_formulario_concepcao_ui.py`: consultado para padrões de contrato e geração.
- `projects/plataforma-projetos/docs/produto/PRD.md`: consultado para público, contexto e capacidades do MVP aprovadas.
- `docs/evidencias/vtx-051-concepcao-ui-2026-12-16.md`: consultado para evitar duplicar a correção de processo já mesclada no PR #610.
- `backlog/projeto.yaml`, `backlog/2026-12-17.yaml`, `backlog/SCHEMA.md`, `registro/frequencia-acesso/README.md` e `registro/frequencia-acesso/esquema.json`: consultados/reaproveitados para reconciliação e registro desta execução.

A ferramenta e o processo não foram copiados. O HTML é um artefato derivado: o README contém o comando oficial para gerá-lo no ambiente de Samuel; o teste executa a mesma CLI e verifica o HTML produzido em diretório temporário. O HTML gerado não é versionado nesta rodada.

## Critério e parcial nomeada

A etapa 1 só sai quando Samuel responder às seis perguntas, exportar JSON e Markdown e revisar as respostas com o gestor. Etapas 2 e 3 permanecem não geradas até esse retorno real; o exemplo sintético não é resposta e não pode alimentar o direcionamento.

O status da VTX-051 permanece `em andamento`; não se altera o conjunto de dependências já registrado. O ROADMAP não requer diff porque o status efetivo não mudou; nenhuma edição manual foi feita. A paridade do arquivo gerado é conferida pela suíte/CI usando somente `scripts/gerar_roadmap.py`.

## Limites de execução

Sem nova A2, custo, publicação, contato com projetistas, segredo ou dado real. Produtor não mescla nem revisa o próprio PR. Revisão independente deve emitir veredito na HEAD exata após CI.

Não duplica VTX-158, VTX-162, VTX-203, VTX-252 ou VTX-094.

## Correção do revisor independente (CI vermelho na HEAD do produtor)

A HEAD do produtor reprovou em `unittest` (3 falhas): o pacote estava em
`projects/plataforma-projetos/docs/concepcao-ui/`, área legada onde só
documentação `.md` e diagrama são permitidos
(`test_isolamento_clientes`) e todo arquivo precisa constar do manifesto
de migração da VTX-187 (`test_vtx187_migracao`); além disso, a asserção do
teste do exemplo sintético colidia com a frase "arquivo de respostas
reais" do próprio exemplo. O revisor relocou o pacote, sem mudar conteúdo
nem escopo, para `docs/concepcao-ui/plataforma-projetos/` (fora do legado
`projects/`), ajustou a frase do exemplo para "arquivo de respostas do
cliente" e reforçou a asserção, e sincronizou com a `main` após o merge
do PR #631 (VTX-252) por união de diário, mestre e frequência, sem
reversão. Nenhuma resposta foi preenchida em nome de Samuel; a parcial
nomeada permanece: etapas 2 e 3 só depois das respostas reais dele.
