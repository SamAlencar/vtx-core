# Auditoria de maturidade, consistência e aderência do VTX-core

- **Data:** 2026-12-13
- **Escopo:** auditoria documental e estrutural direcionada
- **Repositório:** `SamAlencar/vtx-core`
- **Rastreamento:** [Pull Request #154](https://github.com/SamAlencar/vtx-core/pull/154)
- **Natureza:** diagnóstico e plano de correção; não representa certificação integral do código ou da operação.

## 1. Objetivo

Avaliar se os arquivos do núcleo organizacional e técnico da VTX permitem que agentes e supervisores humanos trabalhem de forma previsível, segura, reproduzível e verificável. O foco não é aumentar o volume de documentação: é transformar diretrizes em contratos, procedimentos, evidências e verificações, mantendo uma fonte de verdade por assunto.

## 2. Método e limites

A inspeção foi feita por leitura de arquivos centrais, comparação de referências e metadados de diretórios do GitHub. Foram examinados diretamente:

- governança e entrada dos agentes: `AGENTS.md`, `knowledge/INDEX.md`, `knowledge/processos/handoff.md`, `roteador-de-papel.md`, `onboarding-agente.md`, `evals-agentes.md`, `metricas-software-house.md` e `auditoria-periodica.md`;
- segurança e operação: `backup-e-restauracao.md`, `incidentes.md`, `cofre-de-segredos.md`, `rotacao-de-segredos.md` e `lgpd-por-projeto.md`;
- superfícies de agentes e templates: `agents/`, `.github/agents/` e `templates/projeto/docs/`;
- automação: `scripts/doctor.py`, `partida.py`, `verificar_links.py` e `gerar_roadmap.py`;
- backlog e seu schema: `backlog/projeto.yaml` e `backlog/SCHEMA.md`.

A auditoria não percorreu linha a linha todos os arquivos do repositório, não executou a suíte completa, não inspecionou todos os workflows nem testou integrações externas. Por isso, achados sobre áreas não lidas integralmente estão classificados como hipótese ou validação pendente, e não como defeito confirmado.

## 3. Critérios de classificação

- **Crítico:** pode permitir execução insegura, decisão sem autoridade clara ou perda de controle operacional.
- **Alto:** impede execução reproduzível ou deixa processo essencial dependente de interpretação.
- **Médio:** reduz descoberta, consistência, manutenção ou qualidade, sem bloquear necessariamente a operação.
- **Validar:** indício observado que exige teste mais amplo antes de concluir.

Um documento curto não é automaticamente fraco. É insuficiente quando a responsabilidade que assume exige entradas, saídas, condições, passos, exceções e evidências que não estão definidos.

## 4. Achados documentais confirmados e lacunas a validar

### A-01 — Handoff não é ainda um contrato interoperável

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/handoff.md`, `roteador-de-papel.md`, `onboarding-agente.md`.
- **Evidência:** o handoff lista tarefa/objetivo, feito, falta, riscos, decisões A1/A2 e caminhos. Não define esquema validável, identificadores de execução, estados, transições, destinatário, confirmação de recebimento, rejeição, retry, cancelamento ou retomada.
- **Impacto:** agentes e runtimes podem interpretar de forma diferente a mesma passagem; retomadas e falhas ficam difíceis de automatizar.
- **Melhoria:** não duplicar os entregáveis existentes: concluir o schema pela VTX-253, especificar estados/transições/cancelamento/retomada/idempotência pela VTX-294 e estender a correlação da VTX-179 até handoff e PR pela VTX-296. O harness da VTX-177 continua sendo a referência para retry/timeout.
- **Cobertura no backlog:** VTX-253, VTX-177 e VTX-179 (existentes); VTX-294 e VTX-296 (escopos complementares).

### A-02 — Roteamento e onboarding descrevem o caminho feliz, não a decisão operacional completa

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/roteador-de-papel.md`, `onboarding-agente.md`, `AGENTS.md`.
- **Evidência:** o roteador associa intenções a papéis e prompts, mas trata pedidos sem encaixe apenas com “o orquestrador distribui”. O onboarding tem cinco passos, sem exercício de validação, casos ambíguos, composição de papéis ou critério mensurável para concluir o onboarding.
- **Impacto:** classificação inconsistente, sobreposição entre QA/revisor e tarefas multidisciplinares sem dono explícito.
- **Melhoria:** adicionar árvore de decisão, regra de papel primário/secundário, desempate, escalação e testes com solicitações representativas. O onboarding deve terminar com uma tarefa prática e resultado verificável.
- **Cobertura no backlog:** VTX-278 e VTX-283 já tratam roteamento e onboarding; VTX-294 trata estados do ciclo de vida, sem redefinir o roteador ou o schema de handoff. Não abrir tarefa duplicada.

### A-03 — Evals e métricas não possuem definição operacional suficiente e há sobreposição no backlog

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/evals-agentes.md`, `metricas-software-house.md`.
- **Evidência:** os documentos citam retrabalho, CI vermelho evitável, handoff incompleto, tarefa reaberta, tempo de ciclo e custo, mas não definem fórmula, evento de origem, unidade, janela, denominador, tratamento de dados ausentes, baseline, responsável ou limiar.
- **Inconsistência:** VTX-254 e VTX-288 apontavam para `knowledge/processos/evals-agentes.md`, o mesmo entregável. O PR corrige a divisão: VTX-254 fica com o método de evals dos agentes; VTX-288 passa a entregar `knowledge/processos/metricas-software-house.md`.
- **Impacto:** contagem manual ou divergente, indicadores não comparáveis e duplicidade de implementação.
- **Melhoria:** separar claramente (a) instrumentação e método de avaliação dos agentes; (b) catálogo de métricas operacionais da empresa; definir fórmulas, fontes, janelas e decisões associadas.
- **Cobertura no backlog:** VTX-254 e VTX-288, com entregáveis e critérios separados diretamente neste PR; não é necessária uma tarefa intermediária.

### A-04 — Auditoria periódica não tem procedimento nem evidência padronizados

- **Severidade:** média-alta.
- **Arquivo:** `knowledge/processos/auditoria-periodica.md`.
- **Evidência:** lista links quebrados, documentos órfãos, tarefas paradas, catálogo vencido, templates defasados, segredos no diff e CI instável; determina que achados virem tarefas, mas não define periodicidade, escopo mínimo, comandos, amostragem, severidade, registro, responsável ou fechamento.
- **Impacto:** auditorias dependem de quem as executa e não permitem comparar evolução entre ciclos.
- **Melhoria:** checklist versionado, periodicidade, evidências, classificação, regra de não autocertificação e vínculo de cada achado a tarefa/PR.
- **Cobertura no backlog:** VTX-260 já trata a auditoria periódica; este achado deve refinar seu aceite, não criar uma tarefa paralela.

### A-05 — Runbooks de backup e incidentes não definem objetivos de recuperação

- **Severidade:** alta.
- **Arquivos:** `knowledge/operacao/backup-e-restauracao.md`, `incidentes.md`.
- **Evidência:** o backup exige espelhamento e ensaio de restauração, mas não define escopo, frequência, retenção, RPO/RTO, integridade, critérios de sucesso ou responsáveis. O runbook de incidentes traz três casos conhecidos, mas não define severidade, triagem, contenção, comunicação, recuperação e encerramento de forma geral.
- **Impacto:** a organização pode ter cópia sem saber quanto dado ou tempo aceita perder; incidentes não cobertos dependem de improviso.
- **Melhoria:** estabelecer objetivos proporcionais ao tipo de ativo/projeto, procedimentos de execução e restauração, matriz de severidade, árvore de decisão e modelo de registro. Não presumir valores de RPO/RTO: devem ser definidos por classe de ativo e aprovados quando houver custo/impacto A2.
- **Cobertura no backlog:** VTX-251 (backup/restauração) e VTX-258 (incidentes), ampliadas neste PR. Não criar uma terceira tarefa para os mesmos arquivos.

### A-06 — Políticas de segurança já possuem tarefas próprias, mas ainda não demonstram ciclo operacional completo

- **Severidade:** alta.
- **Arquivos:** `cofre-de-segredos.md`, `rotacao-de-segredos.md`, `lgpd-por-projeto.md`, além de `operacao/contas-de-servico.md` e `seguranca/auditoria-de-acessos.md`.
- **Evidência:** os arquivos estabelecem regras úteis (segregação por projeto/ambiente, não expor segredos, registrar finalidade/base legal/acesso/retenção), mas o recorte lido não demonstra inventário verificável, concessão temporária, expiração, revogação de acesso, prova de descarte nem teste de acesso negado.
- **Impacto:** a política pode ser compreendida sem que a execução e a evidência estejam garantidas.
- **Melhoria:** tratar os documentos como procedimentos testáveis, com responsável, pré-condições, comandos ou passos por provedor, resultado esperado e evidência sanitizada.
- **Cobertura no backlog:** VTX-289 a VTX-293 já cobrem cofre, rotação, LGPD, contas de serviço e auditoria de acesso. Refinar seus critérios; não criar tarefa paralela.

### A-07 — Paridade funcional entre runtimes ainda precisa ser validada

- **Classificação:** validar; diferença de tamanho não é evidência de defeito.
- **Arquivos:** `agents/*.md`, `.github/agents/*.agent.md`, regras Cursor e templates de projeto/VS Code.
- **Evidência:** os arquivos canônicos em `agents/` têm aproximadamente 1,7–3,3 KB; os adaptadores `.github/agents/` listados têm aproximadamente 0,77–0,88 KB. A diferença de tamanho não prova divergência, mas exige comprovar que os adaptadores preservam limites, responsabilidades, referências e critérios essenciais.
- **Impacto:** um papel pode se comportar de forma diferente conforme editor/runtime ou projeto derivado.
- **Melhoria:** definir fonte canônica, declarar explicitamente o que é específico de cada runtime e testar equivalência sem exigir igualdade textual. Validar bootstrap e sincronização nos projetos derivados.
- **Cobertura no backlog:** VTX-243 e `tests/test_vscode_*.py` já cobrem paridade de customizações; VTX-299 fica restrita à paridade funcional por papel. A diferença de tamanho dos arquivos, isoladamente, não comprova divergência.

### A-08 — Contratos condicionais dos templates precisam ser validados por perfil

- **Classificação:** validar; o tamanho dos arquivos não demonstra, por si só, insuficiência.
- **Arquivos:** `templates/projeto/docs/arquitetura.md`, `runbook.md`, `suporte.md`, `plano.md` e `instrucoes-de-uso.md`.
- **Evidência:** os arquivos são esqueletos de partida. A inspeção direcionada sugere que os campos obrigatórios e condicionais podem não estar definidos uniformemente; isso precisa ser confirmado por testes com perfis de projeto, não inferido pelo tamanho dos arquivos.
- **Impacto:** projetos podem avançar com documentos vazios ou agentes podem preencher seções sem pertinência.
- **Melhoria:** definir campos obrigatórios por tipo/risco/etapa, critérios de “não aplicável”, dono, evidência e validação no bootstrap/CI. Preservar templates leves quando o projeto não exigir o artefato.
- **Cobertura no backlog:** VTX-301. VTX-287 cobre especificamente instruções próprias do cliente; não substitui os contratos dos demais documentos.

### A-09 — O índice usa um único status “v1” para documentos de maturidades diferentes

- **Severidade:** média.
- **Arquivo:** `knowledge/INDEX.md`.
- **Evidência:** o índice declara formato padrão “Conceitos → Metodologia → Exemplos → Checklist → Fontes” e apresenta os documentos recentes como “v1”, inclusive documentos que são diretrizes curtas e outros que são procedimentos mais completos. O status não informa se o conteúdo foi testado, aprovado, tem proprietário ou precisa de revisão.
- **Impacto:** agentes não conseguem distinguir orientação inicial de procedimento validado.
- **Melhoria:** classificar tipo documental e maturidade (por exemplo: rascunho, experimental, validado, obsoleto), com proprietário e data de revisão. Automatizar índice se a fonte estruturada se mostrar sustentável.
- **Cobertura no backlog:** VTX-300 para metadados e integridade do catálogo; VTX-260 para a rotina de auditoria periódica.

### A-10 — Abrangência do health check precisa ser validada

- **Classificação:** validar; a existência de verificações estruturais não prova, isoladamente, que o diagnóstico seja insuficiente.
- **Arquivos:** `scripts/doctor.py`, `scripts/partida.py`.
- **Evidência:** `doctor.py` e `partida.py` devem ser avaliados pelos checks que realmente executam e pelos estados que reportam. O tamanho dos scripts não é usado como evidência de falha.
- **Impacto:** uma checagem verde pode transmitir confiança excessiva se ferramentas, schemas, permissões e comandos não forem exercitados.
- **Melhoria:** manter estados explícitos OK/AVISO/ERRO/NÃO VERIFICADO e testar somente integrações que possam ser verificadas com segurança; nunca afirmar conectividade quando não houve teste.
- **Cobertura no backlog:** VTX-277 e VTX-284 já cobrem partida e health check. Não criar tarefa duplicada.

### A-11 — A automação documental existente deve ser ampliada, não duplicada

- **Severidade:** média.
- **Arquivos:** `scripts/verificar_links.py`, `scripts/validar_catalogo.py`, `scripts/validar_decisoes.py`, `knowledge/processos/auditoria-periodica.md`.
- **Atualização posterior (VTX-257):** a validação de decisões A2 foi consolidada em `scripts/validar_backlog.py`; o script `scripts/validar_decisoes.py` foi removido para evitar contratos duplicados. Esta auditoria preserva a fotografia do repositório no momento em que foi elaborada.
- **Evidência:** já existem verificadores especializados. A necessidade identificada não é criar outro verificador genérico de links, mas complementar o conjunto com integridade de metadados, maturidade, referências a tarefas/entregáveis e cobertura dos templates.
- **Impacto:** uma nova ferramenta sobreposta aumentaria manutenção sem melhorar a garantia.
- **Melhoria:** mapear as verificações existentes e adicionar apenas regras não cobertas, integrando-as ao CI.
- **Cobertura no backlog:** VTX-300 e VTX-301; reaproveitar scripts existentes.

## 5. Mapa de correção e prevenção de duplicidade

| Grupo | Arquivos principais | Ação | Backlog |
|---|---|---|---|
| Contratos e execução entre agentes | handoff, roteador, onboarding, topologia, telemetria | Completar schema, máquina de estados e correlação sem duplicar implementações | VTX-253, VTX-177, VTX-179; VTX-294, VTX-296; VTX-278 e VTX-283 |
| Métricas e evals | evals-agentes, metricas-software-house | Separar método de avaliação de catálogo de métricas | VTX-254 e VTX-288, com entregáveis distintos |
| Continuidade e incidentes | backup-e-restauracao, incidentes | Ampliar os runbooks e ensaios existentes | VTX-251 e VTX-258 |
| Segurança e acessos | cofre, rotação, LGPD, contas, auditoria | Completar procedimentos e testes de ciclo de vida | VTX-289 a VTX-293 existentes |
| Paridade entre runtimes | agents, .github/agents, Cursor, templates VS Code | Reaproveitar paridade de customizações e testar paridade funcional por papel | VTX-243 e testes existentes; VTX-299 |
| Auditoria e maturidade documental | INDEX e auditoria-periodica | Classificação, proprietário, revisão e evidências de auditoria | VTX-300 |
| Contratos dos templates | templates/projeto/docs | Campos condicionais, gates e validação | VTX-287 existente; VTX-301 |
| Health check e automação | doctor, partida, verificadores | Ampliar testes sem duplicar scripts existentes | VTX-277, VTX-284 existentes |

## 6. Questões que exigem validação técnica posterior

1. Executar a suíte completa e registrar testes que falham, ignorados ou não executados.
2. Inspecionar todos os workflows e regras de proteção/merge para comparar enforcement real com a governança escrita.
3. Testar bootstrap de projeto limpo em Cursor e VS Code, incluindo os arquivos efetivamente carregados.
4. Comparar cada adaptador de agente com o papel canônico correspondente.
5. Executar ensaio real de backup/restauração e medir tempos; não inferir RPO/RTO sem ensaio.
6. Verificar se as verificações documentais existentes cobrem todos os links, referências, templates e artefatos gerados.
7. Revisar documentos fora da amostra, incluindo ferramentas, engenharia, competências especializadas, projetos internos e planos históricos.

## 7. Ordem recomendada

1. Resolver contrato de execução e handoff (VTX-294), sem aguardar implementação de uma plataforma própria.
2. Ampliar os runbooks existentes de backup e incidentes (VTX-251 e VTX-258).
3. Separar e instrumentar evals/métricas nas tarefas VTX-254 e VTX-288.
4. Provar paridade funcional entre runtimes (VTX-299), reaproveitando VTX-243 e VTX-279.
5. Estabelecer maturidade documental e qualidade dos templates (VTX-300 e VTX-301).
6. Executar a validação técnica ampla descrita na seção 6 antes de classificar a auditoria como integral.

## 8. Referências e descoberta

Esta auditoria é o registro do ciclo associado ao [PR #154](https://github.com/SamAlencar/vtx-core/pull/154). O roteiro recorrente permanece em `knowledge/processos/auditoria-periodica.md`; o aceite da VTX-260 foi ampliado neste PR para exigir cadência explícita, checklist versionado, severidade, responsável, evidência e vínculo de fechamento. Este relatório é uma evidência histórica, não substitui o procedimento.

## 9. Critério de encerramento da auditoria

A auditoria só deve ser considerada encerrada quando:
- cada achado confirmado estiver ligado a tarefa existente ou nova, com responsável/ordem definidos no fluxo do repositório e critério de aceite verificável;
- duplicidades e sobreposições tiverem sido resolvidas explicitamente;
- a suíte e os testes operacionais definidos na seção 6 tiverem resultados registrados;
- as correções forem verificadas por agente diferente daquele que as implementou, conforme a governança;
- o índice e artefatos gerados estiverem sincronizados.

## 10. Evidência técnica parcial — 14/12/2026

A primeira verificação técnica da seção 6 foi confrontada com a execução completa do workflow de CI no PR #238, na HEAD `d57641d137edd5b8cb6ebbf001e53c87b49dd1df`. O run [49270387894](https://github.com/SamAlencar/vtx-core/actions/runs/49270387894) do workflow `testes` (run #1357, evento `pull_request`) terminou com sucesso: **12/12 jobs**, incluindo `ci-required`.

No job `unittest` (ID `151586846381`), o log registra **471 testes em 18,291 s**, resultado `OK (skipped=2)`. Os dois testes ignorados e motivos registrados foram:

- `test_lint_sai_zero`: `markdownlint-cli2` não instalado nesse job; a verificação correspondente foi executada separadamente no job `lint-markdown`, que concluiu com sucesso.
- `test_tipo_do_tek_model`: `tekto-model` não clonado (teste restrito ao ambiente local).

Os demais jobs — `web-gerado`, `qualidade`, `site-gerado`, `lint-python`, `ifc-web`, `web-next`, `api-gerado`, `site`, `lint-markdown`, `api` e `ci-required` — também concluíram com sucesso. Em `qualidade`, passaram validação do backlog/INDEX, sincronismo do ROADMAP, links relativos, Gitleaks no histórico completo e validação do hook pre-commit.

**Limite da evidência:** a execução foi na HEAD do PR, antes do merge `5a0b6d60c55bbd6c6ac270838c2baf4ed8f19f70`; não foi feita uma segunda execução identificada no commit de merge. Esta evidência cobre a suíte automatizada do CI nessa HEAD, mas não substitui os testes operacionais restantes da seção 6 (bootstrap real nos editores, paridade funcional, ensaio de restauração, inspeção integral de workflows/configurações e revisão fora da amostra). A auditoria permanece **parcial e em andamento**; não há certificação integral.


## 11. Evidência técnica parcial — CI na HEAD de merge 4249dad

Após o merge do PR #239, o workflow `testes` foi executado novamente por evento `push` na branch `main`, diretamente sobre a HEAD de merge `4249dadb7a254bb464e652377024c32fed4571e0`. O run [49271830057](https://github.com/SamAlencar/vtx-core/actions/runs/49271830057) (run #1361) terminou com conclusão `success`: **12/12 jobs concluídos com sucesso**, incluindo `ci-required`. Os jobs foram `site`, `unittest`, `lint-python`, `api-gerado`, `site-gerado`, `ifc-web`, `web-next`, `qualidade`, `lint-markdown`, `web-gerado`, `api` e `ci-required`.

**Limite da evidência:** esta execução confirma o CI automatizado na HEAD de merge indicada. Não demonstra os testes operacionais restantes da seção 6, não fecha os achados da auditoria e não altera o status da VTX-260. A auditoria e a VTX-260 permanecem **parciais e em andamento**.
