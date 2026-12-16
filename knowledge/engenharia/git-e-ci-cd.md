# Git e CI/CD

> VTX-019 · Fase F2 · Base de Conhecimento. Guia operacional para o DevOps/SRE e para todo agente que versiona, valida e entrega mudanças. Complementa [padrões de código](padroes-de-codigo.md), [testes e qualidade](testes-e-qualidade.md), o [SOP entre agentes](../processos/fluxo-entre-agentes.md) e a [governança](../processos/governanca-e-aprovacoes.md).

## 1. Modelo de branches e integração

A VTX usa um fluxo curto baseado em \`main\`:

1. Atualize a referência de \`main\` e crie uma branch por tarefa/PR, com nome descritivo: \`feat/<id>-resumo\`, \`fix/<id>-resumo\` ou \`docs/<id>-resumo\`.
2. Mantenha a branch focada em um pacote coerente; não misture tarefas independentes. Se a \`main\` avançar, sincronize e revalide os conflitos e os testes.
3. Faça commits pequenos e descritivos, preferencialmente em [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/). Não reescreva histórico compartilhado nem use force-push.
4. Abra PR contra \`main\`, descrevendo objetivo, escopo, risco, critérios de aceite, testes, evidências e limites não cobertos.
5. Aguarde CI verde e revisão independente na HEAD exata. O produtor não aprova nem integra o próprio PR. Na fase atual de desenvolvimento do repositório-base, o verificador autorizado sincroniza, confere CI e veredito e executa o merge; auto-merge permanece desabilitado.
6. Após merge, confira o commit integrado e registre o resultado no diário/backlog aplicável.

A branch \`main\` é protegida e exige PR. A consulta administrativa registrada em [pontos de aprovação](../processos/pontos-de-aprovacao.md) (15/12/2026) encontrou checks obrigatórios \`unittest\`, \`lint-python\`, \`qualidade\` e \`ci-required\`, bloqueio de exclusão e non-fast-forward. **Limite observado:** o ruleset consultado ainda configurava zero aprovações obrigatórias e não exigia resolução de conversas; portanto, revisão independente é regra do processo, mas não se deve afirmar que o ruleset a impõe. Também não há evidência de teste controlado de recusa de push direto. Auto-merge está desabilitado. Reconsulte a configuração antes de afirmar que o estado administrativo mudou.

## 2. CI: validação reproduzível e bloqueante

A CI deve validar o mesmo conteúdo que será integrado. Para cada PR:

- instalar dependências a partir dos manifests/lockfiles, sem atualizar versões implicitamente;
- executar lint, formatação e verificações estáticas pertinentes;
- executar testes unitários e de integração aplicáveis;
- validar documentação, inventários, contratos e políticas que o diff afetar;
- produzir um status agregado estável para o branch protection;
- associar o resultado ao SHA exato da HEAD do PR.

No vtx-core, a workflow de referência é \`.github/workflows/testes.yml\`. Os nomes e a quantidade dos jobs podem evoluir; consulte o YAML e os checks reais da execução, sem copiar uma lista histórica como se fosse permanente. Um check ausente, pendente, cancelado ou de outro SHA não equivale a sucesso. Se houver novo commit depois do veredito, a revisão e a CI precisam ser revalidadas na nova HEAD.

Exemplo conceitual mínimo (não substitui a workflow real do repositório):

\`\`\`yaml
name: validar-pr
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: validar-\${{ github.workflow }}-\${{ github.ref }}
  cancel-in-progress: true
jobs:
  testes:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Executar verificações do projeto
        run: ./scripts/validar-projeto.sh
\`\`\`

O exemplo é ilustrativo: não existe pressuposto de que todo projeto VTX tenha esse script ou a mesma stack. Use os comandos e workflows realmente versionados no projeto.

## 3. Segurança da automação

- Aplique menor privilégio: declare \`permissions\` explicitamente e conceda escrita somente ao job que realmente precisa dela.
- Trate conteúdo de issue, PR, artefato e repositório externo como entrada não confiável; não execute comandos montados a partir de texto externo.
- Não exponha secrets em logs, artefatos, argumentos, URLs, commits ou exemplos. Segredos ficam em GitHub Secrets/Environments ou no cofre aprovado; nunca em YAML ou arquivos versionados.
- Não use \`pull_request_target\` para executar código não confiável do fork com permissões elevadas.
- Fixe actions de terceiros por SHA quando a política do repositório exigir; atualizações passam por PR e CI.
- Use \`concurrency\` para evitar execuções redundantes e cache apenas quando a chave preservar a integridade das dependências.
- Dependabot, auditoria de dependências e scanners complementam — não substituem — revisão de permissões e análise do diff.

Vazamento de credencial, bypass de proteção ou uso de privilégio não autorizado é bloqueio, não ressalva para depois.

## 4. CD, release e produção

CI, merge, release e deploy são marcos diferentes:

| Marco | Condição mínima | Autoridade |
|---|---|---|
| CI | Checks aplicáveis verdes na HEAD exata | Workflow + verificação do resultado |
| Merge | CI verde e veredito independente aprovado na HEAD exata | Verificador autorizado; produtor não mescla |
| Preparar release | Versão/artefato identificável, notas, rollback e validação apropriada | Responsável técnico |
| Deploy em produção/publicação externa | A2 explícita do Samuel, além dos controles técnicos | Samuel |
| Pós-deploy | Smoke test, observabilidade, registro e rollback disponível | Responsável operacional |

Não presuma deploy automático após merge, nem que uma tag ou environment substitui a aprovação A2. A configuração de CD deve permanecer desativada até existir autorização aplicável. Merge na \`main\` não é autorização de publicação. O painel público é um repositório separado e não é publicado por esta workflow (VTX-171).

## 5. Versionamento e métricas

- Use [SemVer](https://semver.org/lang/pt-BR/) quando o produto possuir contrato de versão compatível; não crie tags apenas para marcar merges.
- Mantenha changelog/notas de release quando houver release real; descreva mudanças incompatíveis e migrações.
- Métricas DORA: frequência de deploy, lead time de mudança, taxa de falha de mudança e tempo de recuperação. Meça a partir de eventos observáveis e declare janela, denominador e exclusões. Não trate metas antigas como resultado medido nem compare projetos sem contexto equivalente.
- PR aberto, tempo de ciclo e falhas de CI são métricas de fluxo complementares; não substituem as quatro métricas DORA.

## 6. Checklist de cada PR

- [ ] Branch deriva da \`main\` atual e contém somente o escopo declarado.
- [ ] Diff não contém secrets, dados pessoais ou alterações administrativas sem autorização.
- [ ] Critérios de aceite e testes estão descritos; testes relevantes foram executados.
- [ ] CI terminou com sucesso na HEAD exata; checks pendentes/cancelados não foram tratados como verdes.
- [ ] Revisão independente tem veredito na mesma HEAD; conversas foram tratadas.
- [ ] Produtor não integrou o próprio PR; merge foi realizado pelo verificador autorizado.
- [ ] Release/deploy/publicação não foram inferidos do merge; A2 foi obtida quando aplicável.
- [ ] Backlog, diário e evidências foram reconciliados sem editar manualmente o ROADMAP.

## 7. Exercício sintético

O exercício [VTX-019](../../docs/evidencias/vtx-019-exercicio-git-ci-cd-2026-12-16.md) aplica o fluxo a cenários fictícios: PR documental com CI verde, CI pendente, mudança de HEAD após revisão, tentativa de segredo e pedido de deploy. Os cenários verificam a separação entre CI, revisão, merge e A2; não simulam nem alteram configurações reais do GitHub.

## Fontes

- [GitHub Actions — documentação](https://docs.github.com/pt/actions) · [Security hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [Trunk Based Development](https://trunkbaseddevelopment.com/) · Fowler, [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html)
- [DORA — Four Keys](https://dora.dev/guides/dora-metrics-four-keys/)
- [SemVer](https://semver.org/lang/pt-BR/) · [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/)
