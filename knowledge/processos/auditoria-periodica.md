# Auditoria periódica do repositório

## Objetivo e limites

Executar uma inspeção reproduzível do núcleo VTX para identificar riscos, inconsistências e lacunas que mereçam correção. A auditoria é diagnóstico, não certificação de segurança, conformidade ou prontidão para produção.

A auditoria é **somente leitura**. O agente não altera arquivos, não abre PR, não muda configurações, não instala dependências, não acessa credenciais, não executa deploy e não envia comunicação externa. Achados são registrados em relatório e encaminhados ao fluxo normal de backlog; qualquer escrita posterior ocorre em tarefa/PR separado.

A execução pelo prompt `.github/prompts/auditar-repositorio.prompt.md` é a porta de entrada operacional. Este procedimento é a fonte normativa para método, amostragem, severidade, registro e relatório; o prompt deve segui-lo integralmente.

## Cadência e custo

- **Cadência inicial:** mensal, no primeiro dia útil de cada mês.
- **Execução extraordinária:** após incidente, mudança estrutural de governança/segurança, alteração relevante de CI ou antes de iniciar operações com clientes.
- **Custo:** execução manual, usando ferramentas e franquias já disponíveis. Não criar workflow agendado, serviço externo, assinatura ou armazenamento pago para esta rotina.
- **Data-base:** cada relatório registra data, commit/branch examinados e relatório anterior usado como comparação.

A cadência pode ser revista depois de três ciclos, com evidência de duração, volume de achados e retrabalho. A revisão da cadência não autoriza gasto.

## Escopo mínimo

1. **Objetivo e arquitetura:** README, AGENTS.md, INDEX, mapa de codebase, fontes únicas, documentos órfãos/duplicados e referências entre módulos.
2. **Processos e governança:** SOP, handoff, A0–A3, decisões A2, aprovações, papéis, prompts, skills e regras dos editores.
3. **Backlog:** IDs duplicados, dependências, tarefas paradas, critérios vagos, entregáveis inexistentes, status sem evidência e sobreposição de escopo.
4. **Código e qualidade:** testes, lint, tipos, scripts, comandos de bootstrap, verificadores e falhas reproduzíveis.
5. **Segurança e operação:** permissões mínimas, segredos, dependências, workflows, backup/restauração, incidentes, acessos e dados pessoais.
6. **Templates e projetos gerados:** arquivos geridos, documentação de cliente, exemplos, configuração de CI e divergências entre fonte e template.
7. **Integrações externas:** existência e estado observável das integrações; nunca presumir funcionamento com base apenas na configuração.
8. **Auditoria de catálogo/INDEX:** `knowledge/INDEX.md`, catálogo e metadados de revisão; identificar documentos vencidos ou sem revisão registrada e encaminhar divergências à VTX-300, sem duplicar seu validador.
9. **Duração/instabilidade do CI:** duração por workflow/job, tendência de lentidão, falhas intermitentes, cancelamentos e instabilidade. Distinguir regressão medida de percepção; registrar janela, runs comparados e limites da evidência.

## Método e amostragem

1. Defina repositório, commit-base, escopo, data e relatório anterior.
2. Leia instruções do repositório e o INDEX antes de explorar arquivos.
3. Inspecione **100% dos arquivos alterados desde a auditoria anterior** e **100% das configurações de segurança, permissões, CI e governança** dentro do escopo.
4. Para documentos e templates não alterados, selecione ao menos um representante por área e siga referências de entrada/saída até verificar os pontos de integração. Registre explicitamente o que ficou fora da amostra.
5. Verifique evidências diretamente no arquivo, teste, workflow, histórico ou execução. Diferencie defeito confirmado, hipótese e item não testado.
6. Não execute código de terceiros, migração, escrita externa ou ação destrutiva como parte da auditoria.
7. Compare os achados com tarefas e PRs existentes antes de propor item novo, para evitar duplicidade.

## Comandos de referência

Execute no ambiente já preparado. Se uma ferramenta não estiver instalada, registre como não executada; não baixe binários nem instale serviços durante a auditoria.

```bash
git status --short
git diff --check
python scripts/validar_backlog.py
python scripts/verificar_links.py
python -m unittest discover -s tests -v
ruff check core scripts tests
```

Quando o pacote local de Markdown estiver instalado:

```bash
scripts/markdownlint/node_modules/.bin/markdownlint-cli2
```

Quando Gitleaks estiver disponível no ambiente, faça a varredura do histórico conforme o procedimento de segurança vigente e registre versão, escopo e resultado sanitizado. Não copie valores detectados para o relatório. Se a ferramenta não estiver disponível, marque a verificação como pendente, sem instalar ou baixar nada.

Comandos que falham devem ter saída relevante resumida, comando exato, ambiente/versão e commit examinado. Não declarar CI verde com base apenas em execução local.

## Severidade

| Nível | Critério | Tratamento |
|---|---|---|
| Crítico (P0) | Exposição de segredo/dado, execução não autorizada, perda de controle de produção ou risco imediato de integridade | Escalar imediatamente; interromper a atividade afetada; não tentar rotacionar credencial sem decisão A2 |
| Alto (P1) | Falha em processo essencial, controle de segurança ausente ou risco material de perda/corrupção | Prioridade alta, responsável e plano de contenção |
| Médio (P2) | Inconsistência que reduz confiabilidade, rastreabilidade, manutenção ou qualidade | Criar/atualizar tarefa com aceite verificável |
| Baixo (P3) | Melhoria localizada, impacto limitado e sem bloqueio | Agrupar quando fizer sentido, sem criar ruído |
| Validar | Evidência insuficiente para confirmar defeito ou impacto | Definir experimento somente-leitura e prazo para validar |

A severidade representa impacto e urgência, não tamanho de implementação.

## Registro de achados e decisão

Cada achado deve conter:

- ID estável (A-001, A-002...);
- severidade e estado (confirmado, hipótese ou validar);
- evidência reproduzível: caminho e linha, commit, execução ou referência;
- descrição objetiva, impacto e condição de reprodução;
- recomendação e critério de aceite;
- responsável/papel;
- tarefa VTX existente ou nova; se não virar tarefa, justificativa explícita de descarte;
- PR/commit de correção quando existir; enquanto aberto, registrar como pendente;
- verificação independente e referência de fechamento quando resolvido.

**Regra de disposição:** todo achado confirmado termina em (a) tarefa existente/novo item com ID e aceite, ou (b) descarte justificado e revisado. “Não fazer” sem motivo não é disposição válida. Não criar tarefas duplicadas: atualizar a tarefa existente quando o escopo coincidir. Proposta de tarefa nova só entra no backlog após decisão de Samuel; até lá, vincule o achado à tarefa existente mais próxima e registre a proposta no relatório.

O relatório é validável por máquina, fail-closed: `python scripts/validar_auditoria_periodica.py docs/auditorias/auditoria-<escopo>-AAAA-MM-DD.md` confere cabeçalho (data, commit-base, relatório anterior) e a tabela sob `## Achados` (colunas ID, Severidade, Estado, Evidência, Responsável, Critério de aceite, Disposição), com IDs únicos, vocabulário de severidade/estado e disposição em tarefa VTX existente no backlog ou `descarte: <justificativa>`. Relatório que reprova no validador não encerra o ciclo.

## Papéis e aprovações

- **Orquestrador/auditor:** coleta evidências, classifica e redige o relatório; não corrige o próprio achado durante a auditoria.
- **Revisor independente (Tzu ou outro agente):** verifica evidência, severidade, duplicidade e adequação da disposição.
- **Samuel:** decide A2 (custos, credenciais, produção, escrita externa, dados pessoais ou mudança administrativa) e resolve conflitos de prioridade.
- **Autor da correção:** não aprova a própria entrega. O fechamento exige CI e revisão independentes conforme o fluxo normal de PR.

## Checklist de execução

- [ ] Commit-base, data, escopo e relatório anterior registrados.
- [ ] Arquivos alterados e configurações críticas inspecionados integralmente.
- [ ] Amostra de documentos/templates e limites da amostra registrados.
- [ ] Comandos executados; falhas e itens não executados identificados.
- [ ] Achados com evidência, severidade, impacto e estado.
- [ ] Cada achado confirmado ligado a tarefa existente/nova ou descarte justificado.
- [ ] Responsável e critério de aceite registrados.
- [ ] Revisão independente concluída.
- [ ] PR/commit e referência de fechamento registrados para achados resolvidos.
- [ ] Relatório de auditoria redigido, aprovado em `scripts/validar_auditoria_periodica.py` e revisão independente registrada.
- [ ] Após a auditoria somente-leitura e a revisão independente, o orquestrador (em tarefa/PR separado) atualiza o diário e o backlog com resumo, resultado, IDs de achados e próximos passos. O auditor não edita esses arquivos nem abre PR.

## Modelo do relatório

Use `docs/auditorias/auditoria-<escopo>-AAAA-MM-DD.md` (mesmo padrão do primeiro ciclo). O relatório deve conter: objetivo, data/commit, escopo, método/amostra, comandos e resultados, limitações, resumo por severidade, tabela de achados, disposição de cada achado, revisão independente e próximos passos.

## Primeiro ciclo e evidência

O primeiro diagnóstico direcionado foi registrado em [Auditoria de maturidade, consistência e aderência do VTX-core — PR #154](../../docs/auditorias/auditoria-maturidade-vtx-core-2026-12-13.md). O relatório identifica escopo e limites, classifica A-01 a A-11, aponta evidências e vincula ações ao backlog. Foi uma auditoria documental/estrutural direcionada: não percorreu linha a linha todo o código, não executou a suíte completa nem testou todas as integrações. Portanto, serve como baseline e primeiro ciclo registrado, não como certificação integral.

O resultado e as limitações do primeiro ciclo devem permanecer no diário. Achados ainda abertos continuam pendentes até correção verificada e referência de fechamento; a existência do relatório não os encerra.

## Aceite desta rotina (VTX-260)

Procedimento somente leitura com cadência e custo zero definidos, escopo mínimo, amostragem, comandos, severidade, registro e disposição de achados, papéis sem autocertificação, prompt operacional vinculado e relatório validável por máquina; ciclos executados com achados vinculados a tarefas existentes ou descarte justificado. Pendências de outras tarefas (editor real, restauração, catálogo, ruleset) são observadas pela auditoria, mas não bloqueiam o procedimento.

O ciclo de 2026-12-15 está em [Auditoria periódica do vtx-core — ciclo de 2026-12-15](../../docs/auditorias/auditoria-vtx-core-2026-12-15.md), com achados A-013 a A-016 dispositionados e relatório aprovado pelo validador. A evidência de fechamento está em `docs/evidencias/vtx-260-auditoria-periodica-2026-12-15.md`.
