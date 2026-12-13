# Auditoria de maturidade, consistência e aderência do VTX-core

- **Data:** 2026-12-13
- **Escopo:** auditoria documental e estrutural direcionada
- **Repositório:** `SamAlencar/vtx-core`
- **Branch de trabalho:** `backlog/vtx-294-297-lacunas-operacionais`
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

## 4. Achados confirmados

### A-01 — Handoff não é ainda um contrato interoperável

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/handoff.md`, `roteador-de-papel.md`, `onboarding-agente.md`.
- **Evidência:** o handoff lista tarefa/objetivo, feito, falta, riscos, decisões A1/A2 e caminhos. Não define esquema validável, identificadores de execução, estados, transições, destinatário, confirmação de recebimento, rejeição, retry, cancelamento ou retomada.
- **Impacto:** agentes e runtimes podem interpretar de forma diferente a mesma passagem; retomadas e falhas ficam difíceis de automatizar.
- **Melhoria:** formalizar contrato independente de editor/runtime, com payload mínimo, estados, transições válidas, idempotência e exemplos válidos/inválidos. Não criar segundo formato de eventos: alinhar com VTX-087 e VTX-296.
- **Cobertura no backlog:** VTX-294 e VTX-296.

### A-02 — Roteamento e onboarding descrevem o caminho feliz, não a decisão operacional completa

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/roteador-de-papel.md`, `onboarding-agente.md`, `AGENTS.md`.
- **Evidência:** o roteador associa intenções a papéis e prompts, mas trata pedidos sem encaixe apenas com “o orquestrador distribui”. O onboarding tem cinco passos, sem exercício de validação, casos ambíguos, composição de papéis ou critério mensurável para concluir o onboarding.
- **Impacto:** classificação inconsistente, sobreposição entre QA/revisor e tarefas multidisciplinares sem dono explícito.
- **Melhoria:** adicionar árvore de decisão, regra de papel primário/secundário, desempate, escalação e testes com solicitações representativas. O onboarding deve terminar com uma tarefa prática e resultado verificável.
- **Cobertura no backlog:** VTX-278 e VTX-283 já tratam roteamento e onboarding; VTX-294 trata o contrato entre papéis. Não abrir tarefa duplicada.

### A-03 — Evals e métricas não possuem definição operacional suficiente e há sobreposição no backlog

- **Severidade:** alta.
- **Arquivos:** `knowledge/processos/evals-agentes.md`, `metricas-software-house.md`.
- **Evidência:** os documentos citam retrabalho, CI vermelho evitável, handoff incompleto, tarefa reaberta, tempo de ciclo e custo, mas não definem fórmula, evento de origem, unidade, janela, denominador, tratamento de dados ausentes, baseline, responsável ou limiar.
- **Inconsistência:** VTX-254 e VTX-288 apontam para `knowledge/processos/evals-agentes.md` e têm escopos parcialmente coincidentes. Um descreve evals da operação e o outro métricas da software house.
- **Impacto:** contagem manual ou divergente, indicadores não comparáveis e duplicidade de implementação.
- **Melhoria:** separar claramente (a) instrumentação e método de avaliação dos agentes; (b) catálogo de métricas operacionais da empresa; definir fórmulas, fontes, janelas e decisões associadas.
- **Cobertura no backlog:** VTX-254 e VTX-288; VTX-302 formaliza a resolução da sobreposição.

### A-04 — Auditoria periódica não tem procedimento nem evidência padronizados

- **Severidade:** média-alta.
- **Arquivo:** `knowledge/processos/auditoria-periodica.md`.
- **Evidência:** lista links quebrados, documentos órfãos, tarefas paradas, catálogo vencido, templates defasados, segredos no diff e CI instável; determina que achados virem tarefas, mas não define periodicidade, escopo mínimo, comandos, amostragem, severidade, registro, responsável ou fechamento.
- **Impacto:** auditorias dependem de quem as executa e não permitem comparar evolução entre ciclos.
- **Melhoria:** checklist versionado, periodicidade, evidências, classificação, regra de não autocertificação e vínculo de cada achado a tarefa/PR.

### A-05 — Runbooks de backup e incidentes não definem objetivos de recuperação

- **Severidade:** alta.
- **Arquivos:** `knowledge/operacao/backup-e-restauracao.md`, `incidentes.md`.
- **Evidência:** o backup exige espelhamento e ensaio de restauração, mas não define escopo, frequência, retenção, RPO/RTO, integridade, critérios de sucesso ou responsáveis. O runbook de incidentes traz três casos conhecidos, mas não define severidade, triagem, contenção, comunicação, recuperação e encerramento de forma geral.
- **Impacto:** a organização pode ter cópia sem saber quanto dado ou tempo aceita perder; incidentes não cobertos dependem de improviso.
- **Melhoria:** estabelecer objetivos proporcionais ao tipo de ativo/projeto, procedimentos de execução e restauração, matriz de severidade, árvore de decisão e modelo de registro. Não presumir valores de RPO/RTO: devem ser definidos por classe de ativo e aprovados quando houver custo/impacto A2.
- **Cobertura no backlog:** VTX-298.

### A-06 — Políticas de segurança já possuem tarefas próprias, mas ainda não demonstram ciclo operacional completo

- **Severidade:** alta.
- **Arquivos:** `cofre-de-segredos.md`, `rotacao-de-segredos.md`, `lgpd-por-projeto.md`, além de `operacao/contas-de-servico.md` e `seguranca/auditoria-de-acessos.md`.
- **Evidência:** os arquivos estabelecem regras úteis (segregação por projeto/ambiente, não expor segredos, registrar finalidade/base legal/acesso/retenção), mas o recorte lido não demonstra inventário verificável, concessão temporária, expiração, revogação de acesso, prova de descarte nem teste de acesso negado.
- **Impacto:** a política pode ser compreendida sem que a execução e a evidência estejam garantidas.
- **Melhoria:** tratar os documentos como procedimentos testáveis, com responsável, pré-condições, comandos ou passos por provedor, resultado esperado e evidência sanitizada.
- **Cobertura no backlog:** VTX-289 a VTX-293 já cobrem cofre, rotação, LGPD, contas de serviço e auditoria de acesso. Refinar seus critérios; não criar tarefa paralela.

### A-07 — Instruções de agentes em diferentes runtimes têm tamanhos e superfícies distintos

- **Severidade:** alta; equivalência funcional ainda precisa ser testada.
- **Arquivos:** `agents/*.md`, `.github/agents/*.agent.md`, regras Cursor e templates de projeto/VS Code.
- **Evidência:** os arquivos canônicos em `agents/` têm aproximadamente 1,7–3,3 KB; os adaptadores `.github/agents/` listados têm aproximadamente 0,77–0,88 KB. A diferença de tamanho não prova divergência, mas exige comprovar que os adaptadores preservam limites, responsabilidades, referências e critérios essenciais.
- **Impacto:** um papel pode se comportar de forma diferente conforme editor/runtime ou projeto derivado.
- **Melhoria:** definir fonte canônica, declarar explicitamente o que é específico de cada runtime e testar equivalência sem exigir igualdade textual. Validar bootstrap e sincronização nos projetos derivados.
- **Cobertura no backlog:** VTX-061 e VTX-279 tratam sincronização e piloto; VTX-299 trata a verificação de paridade funcional.

### A-08 — Templates de projeto são esqueletos, mas não distinguem campo opcional de gate obrigatório

- **Severidade:** média-alta.
- **Arquivos:** `templates/projeto/docs/arquitetura.md`, `runbook.md`, `suporte.md`, `plano.md` e `instrucoes-de-uso.md`.
- **Evidência:** os arquivos têm aproximadamente 336–573 bytes (exceto arquitetura, 358 bytes) e funcionam como pontos de partida. Não indicam, de modo uniforme, quando cada documento é obrigatório, quais campos são condicionais, quem aprova ou qual gate impede avanço.
- **Impacto:** projetos podem avançar com documentos vazios ou agentes podem preencher seções sem pertinência.
- **Melhoria:** definir campos obrigatórios por tipo/risco/etapa, critérios de “não aplicável”, dono, evidência e validação no bootstrap/CI. Preservar templates leves quando o projeto não exigir o artefato.
- **Cobertura no backlog:** VTX-301. VTX-287 cobre especificamente instruções próprias do cliente; não substitui os contratos dos demais documentos.

### A-09 — O índice usa um único status “v1” para documentos de maturidades diferentes

- **Severidade:** média.
- **Arquivo:** `knowledge/INDEX.md`.
- **Evidência:** o índice declara formato padrão “Conceitos → Metodologia → Exemplos → Checklist → Fontes” e apresenta os documentos recentes como “v1”, inclusive documentos que são diretrizes curtas e outros que são procedimentos mais completos. O status não informa se o conteúdo foi testado, aprovado, tem proprietário ou precisa de revisão.
- **Impacto:** agentes não conseguem distinguir orientação inicial de procedimento validado.
- **Melhoria:** classificar tipo documental e maturidade (por exemplo: rascunho, experimental, validado, obsoleto), com proprietário e data de revisão. Automatizar índice se a fonte estruturada se mostrar sustentável.
- **Cobertura no backlog:** VTX-300.

### A-10 — Health check inicial é estrutural, não comprova prontidão operacional

- **Severidade:** média-alta.
- **Arquivos:** `scripts/doctor.py`, `scripts/partida.py`.
- **Evidência:** os arquivos têm menos de 1 KB cada; o diagnóstico deve ser confrontado com o critério mais amplo já previsto para hooks, regras, prompts, agentes e MCP. A existência de caminhos não deve ser confundida com integração funcional.
- **Impacto:** uma checagem verde pode transmitir confiança excessiva se ferramentas, schemas, permissões e comandos não forem exercitados.
- **Melhoria:** manter estados explícitos OK/AVISO/ERRO/NÃO VERIFICADO e testar somente integrações que possam ser verificadas com segurança; nunca afirmar conectividade quando não houve teste.
- **Cobertura no backlog:** VTX-277 e VTX-284 já cobrem partida e health check. Não criar tarefa duplicada.

### A-11 — A automação documental existente deve ser ampliada, não duplicada

- **Severidade:** média.
- **Arquivos:** `scripts/verificar_links.py`, `scripts/validar_catalogo.py`, `scripts/validar_decisoes.py`, `knowledge/processos/auditoria-periodica.md`.
- **Evidência:** já existem verificadores especializados. A necessidade identificada não é criar outro verificador genérico de links, mas complementar o conjunto com integridade de metadados, maturidade, referências a tarefas/entregáveis e cobertura dos templates.
- **Impacto:** uma nova ferramenta sobreposta aumentaria manutenção sem melhorar a garantia.
- **Melhoria:** mapear as verificações existentes e adicionar apenas regras não cobertas, integrando-as ao CI.
- **Cobertura no backlog:** VTX-300 e VTX-301; reaproveitar scripts existentes.

## 5. Mapa de correção e prevenção de duplicidade

| Grupo | Arquivos principais | Ação | Backlog |
|---|---|---|---|
| Contratos e execução entre agentes | handoff, roteador, onboarding, topologia | Formalizar contrato, estados e casos ambíguos | VTX-294, VTX-296; VTX-278 e VTX-283 existentes |
| Métricas e evals | evals-agentes, metricas-software-house | Separar método de avaliação de catálogo de métricas | VTX-254, VTX-288, VTX-302 |
| Continuidade e incidentes | backup-e-restauracao, incidentes | Criar runbooks com objetivos, passos e evidências | VTX-298 |
| Segurança e acessos | cofre, rotação, LGPD, contas, auditoria | Completar procedimentos e testes de ciclo de vida | VTX-289 a VTX-293 existentes |
| Paridade entre runtimes | agents, .github/agents, Cursor, templates VS Code | Validar equivalência funcional dos adaptadores | VTX-061, VTX-279 existentes; VTX-299 |
| Maturidade e descoberta documental | INDEX e documentos de knowledge | Classificação, proprietário, revisão e status de validação | VTX-300 |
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
2. Completar runbooks de continuidade e incidentes (VTX-298).
3. Separar e instrumentar evals/métricas (VTX-254, VTX-288, VTX-302).
4. Provar paridade funcional entre runtimes (VTX-299), reaproveitando VTX-061 e VTX-279.
5. Estabelecer maturidade documental e qualidade dos templates (VTX-300 e VTX-301).
6. Executar a validação técnica ampla descrita na seção 6 antes de classificar a auditoria como integral.

## 8. Critério de encerramento da auditoria

A auditoria só deve ser considerada encerrada quando:
- cada achado confirmado estiver ligado a tarefa existente ou nova, com responsável/ordem definidos no fluxo do repositório e critério de aceite verificável;
- duplicidades e sobreposições tiverem sido resolvidas explicitamente;
- a suíte e os testes operacionais definidos na seção 6 tiverem resultados registrados;
- as correções forem verificadas por agente diferente daquele que as implementou, conforme a governança;
- o índice e artefatos gerados estiverem sincronizados.

