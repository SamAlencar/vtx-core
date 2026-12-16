# Git e CI/CD

> VTX-019 · Fase F2 · Base de Conhecimento. Referência operacional para branches, commits, revisão, integração contínua e limites de entrega. Complementa [padrões de código](padroes-de-codigo.md), [testes e qualidade](testes-e-qualidade.md), [fluxo entre agentes](../processos/fluxo-entre-agentes.md) e [porta para produção](../processos/porta-para-producao.md).

## 1. Modelo de trabalho Git

A VTX adota integração frequente sobre uma linha principal protegida (trunk-based development), com branches curtas por tarefa. A branch de trabalho não é ambiente de aprovação nem substitui a CI.

1. Atualize a referência de main antes de abrir a branch; use uma branch por tarefa e um PR por pacote coerente.
2. Nomeie a branch com tipo e identificador, por exemplo feat/VTX-123-resumo, fix/VTX-123-validacao ou docs/VTX-123-procedimento. Não reutilize branch de outra tarefa.
3. Faça commits pequenos e descritivos, preferencialmente no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/): feat:, fix:, docs:, test:, build: ou chore:. O corpo explica contexto e impacto quando o título não basta.
4. Abra PR para main com objetivo, escopo, critérios de aceite, testes executados, evidências, riscos e limitações. Não misture refatoração sem relação com o objetivo.
5. Sincronize a branch com main quando necessário e revalide toda a CI e revisão na HEAD final. Conflitos não justificam descartar mudanças alheias nem sobrescrever branch compartilhada.
6. Não faça push direto em main, force-push em branch compartilhada, nem use --no-verify para contornar controles. Nunca versione .env, credenciais, tokens, dumps ou dados pessoais.

Branches curtas reduzem divergência e custo de integração; não há SLA universal de dois dias: tamanho e duração devem refletir o escopo real. Funcionalidade incompleta só entra na linha principal se estiver isolada e segura, por exemplo por feature flag com comportamento padrão desativado e teste correspondente.

## 2. Revisão, CI e integração na VTX

A regra vigente para este repositório-base é explícita: **quem produz não aprova nem integra o próprio PR**. O revisor é uma sessão/papel independente; o veredito deve identificar a HEAD exata. O veredito do autor não é revisão independente. A identidade GitHub distinta é uma meta da operação futura (VTX-227), não deve ser presumida como já implantada.

- O produtor abre e mantém o PR; não executa merge, não ativa auto-merge e não interpreta CI verde como aprovação.
- O verificador autorizado confere escopo, evidências, conversas e CI; só integra depois de veredito **Aprovado** na HEAD exata e todos os checks exigidos verdes.
- Após qualquer alteração solicitada, o veredito anterior deixa de validar a nova HEAD; revisão e CI devem ser reavaliadas.
- Auto-merge permanece proibido. A consulta administrativa de 15/12/2026 registrou repo.allow_auto_merge=false, main.protected=true e ruleset 29515867 ativo exigindo PR e checks. A mesma consulta registrou que o ruleset ainda não exige aprovação formal (0 aprovações) nem resolução de conversas. Portanto, a política operacional de revisão independente é mais rigorosa que esses dois campos administrativos; não declarar que a proteção já exige aprovação ou resolução de threads.

### Workflow real do núcleo

O arquivo [.github/workflows/testes.yml](../../.github/workflows/testes.yml) executa em pull_request e em push para main. No estado consultado para esta entrega, seus jobs incluem:

| Job | Responsabilidade |
|---|---|
| unittest | suíte Python e medição de cobertura por módulo |
| lint-python | Ruff e mypy |
| lint-markdown | markdownlint |
| npm-audit | auditoria dos lockfiles dos diretórios Node declarados na matriz |
| ifc-web, web-next, web-gerado | testes, tipos, avaliação/build dos pacotes web e do projeto gerado |
| site, site-gerado | lint, tipos, testes, build e Lighthouse do site gerado |
| api, api-gerado | lint, tipos, testes, contrato OpenAPI e build |
| qualidade | backlog, catálogo, conexões, INDEX, roteamento, memória, ROADMAP oficial, links relativos e Gitleaks no histórico |
| ci-required | agregado que falha se qualquer job listado como dependência não terminar em sucesso |

O job agregado é importante: um job ignorado, cancelado ou com falha não deve ser interpretado como CI integralmente verde. O conjunto de jobs e a matriz podem evoluir; confira sempre o workflow na branch/HEAD do PR, não copie esta tabela como configuração imutável.

### Controles do workflow

- Use permissões mínimas por workflow/job (padrão observado: contents: read); amplie somente com justificativa e escopo restrito.
- Fixe actions de terceiros por SHA completo e mantenha o comentário de versão legível. Atualizações passam por revisão de dependências.
- Use lockfiles e instalação reproduzível (uv sync --locked, npm ci); não execute scripts de instalação sem necessidade.
- Agrupe execuções obsoletas por PR/referência com concurrency; não cancele trabalhos de outra PR.
- Gitleaks examina o histórico completo no job qualidade; um segredo detectado deve ser revogado/rotacionado pelo responsável e removido conforme procedimento, não apenas mascarado no diff.
- Não coloque segredo em YAML, log, artefato ou comentário. Use secrets/variables do ambiente somente quando o fluxo autorizado realmente precisar deles.
- Não adicione runner, serviço pago ou nova integração sem decisão de custo e aprovação aplicável.

## 3. CI não é CD: limites de publicação

CI valida o artefato proposto; não publica nem autoriza publicação. A árvore de workflows consultada contém testes.yml, supply-chain.yml e vtx-249-verificar-painel.yml; não foi identificado workflow de deploy automático deste núcleo. Não documente homologação ou produção como automáticas sem workflow, ambiente e evidência correspondentes.

Qualquer publicação em produção, comunicação externa, gasto ou uso de dados pessoais segue a [governança e aprovações](../processos/governanca-e-aprovacoes.md). A aprovação de um PR não equivale a A2 para publicar. Planeje rollback e observabilidade antes de uma implantação autorizada; registre o resultado no runbook/retrospectiva pertinente.

## 4. Versionamento e entrega

- Use [SemVer](https://semver.org/lang/pt-BR/) para versões de produto/biblioteca quando houver contrato de compatibilidade; não crie tag para cada merge.
- Mantenha notas de mudança adequadas ao consumidor. CHANGELOG automático só é útil se o repositório tiver convenção e processo real que o mantenham.
- Tags/releases são artefatos de distribuição, não gatilho implícito de deploy. Proteja a criação de release conforme risco e governança.
- Meça as quatro métricas DORA — frequência de deploy, lead time de mudança, taxa de falha de mudança e tempo de recuperação — somente quando houver dados operacionais. Não invente metas ou métricas sem baseline; use-as para orientar melhoria, não para ranquear pessoas.

## 5. Exemplo sintético de ponta a ponta

Uma tarefa documental VTX-XYZ altera um guia e acrescenta teste de contrato. O exercício registrado desta tarefa está em [docs/evidencias/vtx-019-exercicio-git-ci-cd-2026-12-16.md](../../docs/evidencias/vtx-019-exercicio-git-ci-cd-2026-12-16.md):

1. O produtor consulta main, cria docs/VTX-XYZ-guia e implementa apenas os arquivos do escopo.
2. Executa os testes locais disponíveis e abre PR com aceite, comandos e evidências.
3. O evento pull_request dispara os jobs de testes.yml; ci-required agrega os resultados.
4. Se um job falha, o produtor corrige na mesma branch e a nova HEAD dispara nova validação.
5. Com CI verde, o revisor independente inspeciona diff, teste, evidência e conversas e registra o veredito na HEAD exata.
6. O verificador autorizado integra o PR. O produtor não faz merge e não há auto-merge.
7. Se a tarefa implicar publicação, esta permanece separada e aguarda a aprovação exigida; merge não é autorização de produção.

Este é um exercício de processo, não afirma que uma publicação, deploy ou medição DORA ocorreu.

## 6. Checklist de PR

- [ ] Branch criada a partir da main atual e dedicada a uma tarefa.
- [ ] Escopo, critérios de aceite, testes e evidências estão descritos no PR.
- [ ] Sem segredos, dados pessoais ou dependências/custos não autorizados.
- [ ] CI integral verde na HEAD atual, incluindo ci-required.
- [ ] Conversas de revisão resolvidas e veredito independente na HEAD exata.
- [ ] Integração feita somente pelo verificador autorizado; sem auto-merge.
- [ ] Publicação/deploy tratado separadamente, com A2 quando aplicável.

## 7. Fontes

- [Trunk Based Development](https://trunkbaseddevelopment.com/) · Fowler, [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html)
- GitHub, [Actions documentation](https://docs.github.com/pt/actions) · [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/) · [Semantic Versioning](https://semver.org/lang/pt-BR/)
- DORA, [Four Keys](https://dora.dev/guides/dora-metrics-four-keys/)
