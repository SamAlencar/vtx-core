# Cofre de segredos para agentes

> VTX-289 · F3 — Segurança e operação · Decisão registrada: A2-2026-12-12-segredos.

## Objetivo e decisão vigente

Permitir que um processo autorizado use uma credencial sem colocar seu valor no contexto, na memória, na saída ou nos artefatos acessíveis ao agente. A credencial pertence a um projeto e ambiente; o acesso é concedido a uma identidade técnica dedicada e limitado à finalidade necessária.

A decisão já aprovada permanece inalterada:

| Cenário | Local de armazenamento/entrega | Regra |
|---|---|---|
| Desenvolvimento local | `.env` local, fora do Git | Arquivo apenas na máquina autorizada; não anexar, indexar, sincronizar ou incluir em contexto do agente. |
| CI e deploy | GitHub Actions Secrets, preferencialmente vinculados a GitHub Environments | Injetar apenas no job/step que precisa; ambiente de produção protegido por aprovação e regras próprias. |
| Cofre humano/administrativo | Bitwarden | Cofre para guardar e administrar credenciais; acesso humano controlado. O agente não recebe exportação, senha mestra nem conteúdo bruto do cofre. |
| Alternativa paga | 1Password | Descartado por custo; não reabrir a escolha sem A2 específica. |

Não se introduz fornecedor, conta, plano, integração, dependência ou custo novo neste procedimento.

## Modelo de segurança

### Papéis e fronteiras

- **Samuel / responsável pelo projeto:** aprova a criação, escopo, finalidade, ambiente e concessão de acesso quando a decisão for A2.
- **Responsável técnico pelo cofre:** administra o item no Bitwarden e sua associação ao projeto; não compartilha a senha mestra.
- **Agente produtor:** solicita o identificador lógico da credencial e a operação necessária. Não recebe o valor, não abre o cofre e não solicita que o valor seja colado no chat.
- **Executor confiável:** processo ou step explicitamente autorizado que recebe a variável em memória e executa a operação. Sua saída deve ser sanitizada e limitada ao resultado necessário.
- **Revisor:** confere escopo, permissões, diff e evidência sem acessar o valor secreto.

O agente e o executor não devem compartilhar uma fronteira de segurança que permita ao agente ler o ambiente, inspecionar memória, listar processos, depurar o executor ou alterar o comando para imprimir a credencial. Se o runtime não consegue impor essa separação, não alegar que o agente usa o segredo sem vê-lo: interromper o fluxo e registrar a limitação.

### Menor privilégio

Para cada credencial, registrar apenas metadados não secretos:

1. projeto/repositório e ambiente (`dev`, `staging` ou `prod`);
2. sistema de destino e finalidade específica;
3. identidade técnica proprietária/consumidora;
4. escopo mínimo (recurso, ações e, quando suportado, restrição de origem);
5. responsável pela aprovação e referência não secreta do item no Bitwarden ou nome do Secret/Environment;
6. validade/expiração e responsável pela revisão.

Preferir credencial exclusiva por projeto e ambiente. Não reutilizar chave de produção em desenvolvimento, chave pessoal em automação ou credencial entre clientes. Preferir somente-leitura quando a tarefa não exige escrita. Não conceder administração, criação de usuários ou acesso amplo por conveniência. Conta de serviço e offboarding seguem [contas de serviço](../operacao/contas-de-servico.md); o inventário de metadados fica em [contas e acessos](../operacao/contas-e-acessos.md).

## Procedimentos

### Desenvolvimento local

1. Confirmar projeto, ambiente e finalidade autorizados antes de solicitar a credencial.
2. O responsável obtém a credencial no Bitwarden e a disponibiliza somente ao processo local confiável, fora do chat e do contexto do agente.
3. Armazenar no `.env` local, com permissões de arquivo restritas ao usuário do sistema. Não colocar em pasta sincronizada, compartilhada ou dentro de diretório de fixtures.
4. Confirmar que `.env` e `.env.*` são ignorados pelo Git e pelo contexto do Cursor; manter a exceção apenas para `.env.example`, contendo nomes de variáveis e valores fictícios/ausentes.
5. O agente chama uma operação allowlisted do executor. O executor lê a variável e retorna somente código de saída, identificador de operação não sensível e mensagem sanitizada. Nunca retornar ambiente, stdout/stderr bruto ou resposta que possa conter a credencial.
6. Ao terminar, encerrar o processo que recebeu o segredo e remover cópias temporárias. A remoção de arquivo local não substitui revogação na origem.

**Limite importante:** `.gitignore` e `.cursorignore` reduzem exposição acidental; não são controle de acesso ao sistema operacional. Se o agente tem shell irrestrito sob o mesmo usuário que lê o `.env`, ele pode ler o arquivo. Nesse caso, não executar o fluxo como se houvesse isolamento: usar executor separado com identidade/permissões distintas ou manter a tarefa bloqueada.

### GitHub Actions / CI / deploy

1. Criar/selecionar um GitHub Environment por ambiente quando o recurso for necessário; associar Secrets ao repositório ou, preferencialmente, ao Environment de destino.
2. Restringir quem pode alterar workflows, Secrets e regras do Environment. Usar proteção/aprovação para produção conforme política vigente; não criar ou alterar essas regras neste procedimento.
3. Definir permissões mínimas no workflow (`permissions: contents: read` como padrão; elevar somente a permissão indispensável ao job).
4. Mapear o Secret apenas no step consumidor via `env:`; não passá-lo como argumento de linha de comando, URL, artefato, cache, output, matriz, nome de job ou parâmetro de ação de terceiros.
5. Não executar código de contribuição não confiável em job que tenha acesso a Secrets. Separar validação de PR/fork do deploy privilegiado; não expor Secrets em eventos `pull_request_target` sem desenho de segurança específico.
6. Não usar `set -x`, `env`, `printenv`, dumps de configuração, logs HTTP brutos ou comandos de diagnóstico que revelem valores. Não habilitar debug de runner com Secrets presentes.
7. Restringir o Secret ao job/step e à identidade técnica necessária; mascaramento automático do GitHub é defesa adicional, não autorização para imprimir ou transformar o segredo.
8. Verificar apenas o resultado funcional e os logs sanitizados. Nunca registrar valor, prefixo/sufixo, hash reversível ou trecho do segredo.

Exemplo de padrão seguro (nomes ilustrativos, sem valor real):

```yaml
permissions:
  contents: read

jobs:
  operacao-limitada:
    runs-on: ubuntu-latest
    environment: desenvolvimento
    steps:
      - name: Executar operação autorizada
        env:
          API_TOKEN: ${{ secrets.API_TOKEN }}
        run: python scripts/executor_seguro.py executar-operacao-allowlisted
```

O exemplo não cria Secret, Environment nem conta. O executor de referência é `scripts/executor_seguro.py`, com registro em `scripts/executor_seguro_registro.json`: ele valida a operação allowlisted, não permite shell arbitrário, nunca imprime o ambiente e a CLI não aceita registro arbitrário (`--registro`): a allowlist é a versionada e revisada, para a prova HMAC não virar oráculo sobre variável fora dela. Não adicionar Secrets a jobs de teste/lint que não precisem deles.

### Executor de referência (`scripts/executor_seguro.py`)

- O agente pede apenas o nome lógico da operação e parâmetros não secretos validados; o valor existe somente no ambiente do executor, injetado pelo GitHub Secrets/Environments no step de CI ou pelo `.env` local fora do Git.
- O registro versionado contém só metadados: operação, nome da variável, conta de serviço (`svc-<projeto>-<ambiente>-<finalidade>`), projeto, ambiente, finalidade, escopo exato de menor privilégio, data de revisão e origem. Campo de valor, comando, escopo amplo/`admin:*`, conta pessoal ou de outro projeto/ambiente, revisão vencida ou ambiente `prod` sem aprovação registrada fazem o registro falhar fechado.
- Operações embutidas: `verificar-presenca` (escopo `presenca:verificar`) e `assinar-desafio` (escopo `desafio:assinar`, prova HMAC-SHA256 de desafio validado, verificável pelo serviço sem revelar o valor). Nova operação exige código revisado neste módulo; o registro não inventa operação nem comando.
- A saída é JSON sanitizado com metadados, resultado, identificador da operação e instante UTC — nunca valor, trecho ou hash da credencial. Operação fora da allowlist, ambiente divergente, credencial ausente e parâmetro não permitido são negados sem emitir valor.
- O registro de referência usa a variável `VTX_EXECUTOR_SMOKE_TOKEN` e a conta lógica `svc-vtx-core-dev-executor` apenas como modelo: nenhuma conta, credencial ou Secret real foi criado ou associado. Para uso real, registrar a operação do projeto com aprovação aplicável e injetar o valor somente no executor.
- O executor não cria isolamento de sistema operacional: deve rodar onde o agente não tem shell nem leitura do ambiente (step de CI sem o agente, ou processo local sob identidade técnica distinta). Com shell irrestrito compartilhado, o limite da seção de desenvolvimento local continua valendo.

### Bitwarden

- Manter o Bitwarden como cofre administrativo decidido; não armazenar credenciais em Markdown, issues, PRs, planilhas, arquivos de configuração versionados ou memória do agente.
- Nomear itens com identificador não sensível que permita associar projeto, ambiente e finalidade; não incluir o próprio valor no nome/notas.
- Conceder acesso humano apenas a quem administra a credencial. Não compartilhar senha mestra, recovery code ou exportação do cofre.
- Quando um processo automatizado precisar do valor, exigir desenho de integração e isolamento aprovado, com identidade técnica própria e escopo mínimo. Não presumir que instalar CLI, exportar item ou entregar sessão desbloqueada ao agente satisfaça o requisito “sem ver o valor”.
- Bitwarden é o cofre definido, mas este documento não afirma que exista integração automatizada, conta de serviço, coleção compartilhada ou permissão configurada.

## Proibições e resposta a exposição

Nunca:
- colar credenciais no prompt, chat, issue, PR, commit, comentário, arquivo de evidência ou documentação;
- ler ou imprimir `.env`, variáveis de ambiente, Secrets, tokens, cookies, chaves privadas ou senha mestra;
- colocar segredo em `NEXT_PUBLIC_*`, bundle cliente, frontend, URL, argumento de processo, artefato, cache ou log;
- copiar credenciais entre projetos/ambientes ou usar conta pessoal compartilhada;
- tratar mascaramento de log ou exclusão do arquivo depois como compensação para exposição.

Suspeita de exposição: parar o uso, avisar o responsável sem reproduzir o valor, identificar a origem e o escopo por metadados, e seguir [rotação e revogação](rotacao-de-segredos.md). Rotação/revogação de credencial real e alteração de acesso continuam sujeitas à aprovação exigida pela governança; este documento não as autoriza.

## Evidência e checklist de cada uso

Registrar evidência sanitizada contendo:

- projeto/repositório e ambiente;
- referência lógica não secreta do Secret/item;
- identidade técnica e finalidade;
- executor/step e versão do workflow ou commit;
- data/hora UTC e resultado (sucesso/falha/negado);
- escopo concedido e confirmação de que não houve saída de segredo;
- lacunas ou limitações observadas.

Checklist do produtor/revisor:

- [ ] A finalidade e o ambiente estão explícitos e autorizados.
- [ ] Identidade técnica dedicada; nenhum login pessoal compartilhado.
- [ ] Escopo mínimo e validade/revisão definidos.
- [ ] Agente não recebe valor, arquivo, saída bruta nem acesso ao cofre.
- [ ] Executor isolado; sem shell arbitrário, dump de ambiente ou logs brutos.
- [ ] `.env` permanece fora do Git e do contexto; CI usa Secret no menor escopo.
- [ ] Nenhuma credencial de produção chega a testes/PRs não confiáveis.
- [ ] Evidência contém metadados e resultado, nunca o segredo.

## Validação desta entrega e limites

Os testes em `tests/test_segredos.py` verificam que as decisões vigentes e os controles documentados continuam presentes, que `.gitignore`/ `.cursorignore` protegem os arquivos locais e que o documento não contém padrões de credencial real. Os testes em `tests/test_executor_seguro.py` demonstram com valor sintético, só no ambiente do executor, que o agente aciona a operação allowlisted e recebe apenas metadados e prova HMAC verificável pelo serviço, sem o valor aparecer na interface, na CLI ou nas recusas; registro inválido, escopo amplo, conta pessoal ou de outro projeto/ambiente, revisão vencida, `prod` sem aprovação, ambiente divergente e credencial ausente falham fechado. Evidência em `docs/evidencias/vtx-289-cofre-segredos-2026-12-15.md`.

**Limites nomeados, fora deste aceite:** integração real Bitwarden → executor e primeira credencial/conta de serviço real exigem autorização específica (A2 quando houver custo ou conta nova) e não foram executadas; existência/configuração de GitHub Environments/Secrets e permissões efetivas de contas técnicas não foram consultadas nem alteradas; isolamento de sistema operacional depende de onde o executor roda, conforme a fronteira acima. Nenhuma conta, chave, Secret, Environment ou permissão foi criada, consultada ou alterada, e nenhum valor real foi usado.

## Referências relacionadas

- [Rotação e revogação de segredos](rotacao-de-segredos.md).
- [Contas de serviço](../operacao/contas-de-servico.md).
- [Mapa de contas e acessos](../operacao/contas-e-acessos.md).
- [Desenvolvimento seguro](desenvolvimento-seguro.md).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
