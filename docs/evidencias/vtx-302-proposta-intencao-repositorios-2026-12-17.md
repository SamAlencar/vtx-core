# VTX-302 — proposta de decisão sobre repositórios sem referência e cobertura restante (2026-12-17)

## Natureza e limites

Este documento é **proposta para decisão de Samuel**, não uma decisão A2 nem uma autorização de mudança. Foi preparado a partir do inventário somente-leitura registrado em [inventário completo do owner](vtx-302-inventario-owner-2026-12-16.md) e da [revalidação do primeiro run](vtx-302-primeiro-run-cobertura-2026-12-17.md). Não houve acesso ao conteúdo dos quatro repositórios listados abaixo, nem alteração de visibilidade, permissão, branch protection, workflow, segredo, publicação ou artefato.

A classificação “intenção não registrada” significa somente que o vtx-core não documenta a finalidade; **não permite inferir** que o repositório deva ser privado, público, arquivado ou eliminado.

## 1. Quatro repositórios sem referência documental

| Repositório | Evidência disponível | Estado da intenção | Pergunta proposta a Samuel |
|---|---|---|---|
| `SamAlencar/acestep-runpod` | Metadados públicos no inventário do owner | Não documentada no vtx-core | Confirmar finalidade, responsável e se a visibilidade pública é intencional. |
| `SamAlencar/percept-drive` | Metadados públicos no inventário do owner | Não documentada no vtx-core | Confirmar finalidade, responsável e se a visibilidade pública é intencional. |
| `SamAlencar/pub-policy` | Metadados públicos; Pages habilitado conforme revalidação | Não documentada no vtx-core | Confirmar finalidade, responsável e se a publicação Pages é intencional, além da visibilidade do repositório. |
| `SamAlencar/tek-token` | Metadados públicos no inventário do owner | Não documentada no vtx-core | Confirmar finalidade, responsável e se a visibilidade pública é intencional. |

**Proposta de resposta por repositório (sem pré-seleção):** Samuel registra uma das opções — manter público por intenção explícita; restringir visibilidade; arquivar; ou declarar que a finalidade ainda será definida. Qualquer mudança de visibilidade, arquivamento, permissão ou publicação exige decisão A2 individual e tarefa/execução autorizada separada. Até lá, manter o estado atual e classificar metadados/histórico como públicos.

## 2. Proteção de branches padrão — B-09

A revalidação de 17/12 identificou oito branches padrão sem proteção; a única protegida é `SamAlencar/vtx-core:main`.

| Repositório | Branch padrão | Estado observado |
|---|---|---|
| `SamAlencar/painel-central` | `main` | Sem proteção |
| `SamAlencar/vtx-acompanhamento` | `main` | Sem proteção |
| `SamAlencar/plataforma-projetos` | `master` | Sem proteção |
| `SamAlencar/4medco-med-hub` | `main` | Sem proteção |
| `SamAlencar/acestep-runpod` | `main` | Sem proteção |
| `SamAlencar/percept-drive` | `main` | Sem proteção |
| `SamAlencar/pub-policy` | `main` | Sem proteção |
| `SamAlencar/tek-token` | `main` | Sem proteção |

**Proposta para A2:** avaliar, repositório a repositório, ruleset equivalente ao baseline de PR + checks + bloqueio de exclusão/non-fast-forward do núcleo, adaptado ao fluxo real de cada projeto. A tabela não ativa nem recomenda aplicação automática: branch protection/rulesets são configuração administrativa e permanecem inalterados até autorização explícita de Samuel.

## 3. Cobertura contínua somente-leitura e limite de alertas

O workflow diário `.github/workflows/vtx-302-auditar-superficies.yml` e o script `scripts/auditar_superficies_publicas.py` já cobrem os nove repositórios do inventário. O primeiro run `49964271472` terminou com sucesso, sem achados confirmados na amostra e sem imprimir valores sensíveis. Isso comprova a execução do mecanismo, **não** ausência absoluta de segredos, PII ou conteúdo interno.

O token padrão do job recebeu HTTP 403 nos endpoints de alertas dos nove repositórios; portanto, `abertos: null` significa **não consultável**, não zero alertas. A cobertura de alertas segue bloqueada até Samuel decidir se autoriza credencial de leitura apropriada e sua gestão como segredo do workflow. Nenhum token foi criado, solicitado, copiado ou configurado nesta entrega. Sem essa autorização, manter a cobertura atual e reportar a lacuna de modo explícito.

## 4. Decisões e donos

| Item | Dono | Estado | Próximo passo |
|---|---|---|---|
| Intenção dos quatro repositórios não referenciados | Samuel | A2 pendente | Responder por repositório à proposta §1. |
| B-09 — oito branches sem proteção | Samuel | A2 pendente | Decidir individualmente se aplica ruleset; execução administrativa em tarefa separada. |
| Alertas no workflow contínuo | Samuel | A2 pendente | Decidir se autoriza credencial de leitura; não criar segredo nesta tarefa. |
| Inventário, metadados, amostras e execução diária | Agente produtor VTX | Executável entregue | Reutilizar script/workflow existentes; manter somente leitura. |

## Checklist de escopo

- [x] Reutilizados inventário do owner, evidência do primeiro run, script e workflow existentes.
- [x] Registrada proposta neutra de intenção para os quatro repositórios sem referência, sem inferir finalidade.
- [x] Nomeados os oito alvos de B-09, com branch padrão e estado observado.
- [x] Registrado o HTTP 403 como lacuna de observabilidade, sem confundir com zero alertas.
- [x] Preservados os donos e os bloqueios A2 de Samuel.
- [x] Nenhuma visibilidade, proteção, permissão, segredo, dado pessoal, publicação, custo ou configuração administrativa alterada.
- [x] Nenhuma leitura de conteúdo de repositório externo executada.
- [x] Produtor não mescla nem revisa o próprio PR.

## Validação

Teste contratual: `tests/test_vtx302_intencao_repositorios.py` verifica os quatro nomes, os oito alvos de B-09, o caráter de proposta e a preservação dos bloqueios A2. A execução integral e o CI devem ser avaliados na HEAD exata do PR; não se declara teste aprovado antes do resultado do CI.

Correção do revisor independente: removida linha em branco dupla (MD012) em `docs/auditorias/exposicao-publica-classificacao.md`, única falha do `lint-markdown` na HEAD despachada; nenhum conteúdo, escopo ou bloqueio alterado.
