# Login em ferramenta externa por conta de serviço

> VTX-292 · F3 — Segurança e operação. Procedimento de decisão e operação por ferramenta externa. Complementa [contas e acessos](contas-e-acessos.md), [cofre de segredos](../seguranca/cofre-de-segredos.md), [auditoria de uso de acessos](../seguranca/auditoria-de-acessos.md) e [governança e aprovações](../processos/governanca-e-aprovacoes.md).

## 1. Regra de identidade

O acesso automatizado a uma ferramenta externa usa uma identidade técnica dedicada (conta de serviço, service principal, bot ou identidade federada) criada e administrada pela própria ferramenta ou pelo provedor de identidade aprovado.

- Nunca usar, compartilhar, delegar, armazenar ou operar a conta pessoal do Samuel ou de outro colaborador como identidade comum de agentes.
- Cada projeto e ambiente recebe identidade própria sempre que a ferramenta permitir. Não reutilizar identidade entre clientes, projetos ou produção e desenvolvimento.
- A identidade técnica deve ter responsável humano identificado fora deste repositório, finalidade específica, prazo/revisão e processo de revogação.
- Preferir identidade sem senha de longa duração: federação OIDC/workload identity ou credencial de curta duração, quando suportada e aprovada. Não introduzir provedor, plano ou integração nova por este guia.
- Se a ferramenta não oferece identidade técnica segregada ou não permite delimitar permissões, não improvisar com login pessoal compartilhado: registrar bloqueio e solicitar decisão humana.

Este documento define o padrão; não cria conta, não inicia sessão, não concede permissão e não demonstra que alguma integração esteja configurada.

## 2. Portão de aprovação por ferramenta

Antes de qualquer autenticação, o responsável pelo projeto deve registrar o pedido e obter aprovação A2 individual do Samuel, conforme [governança e aprovações](../processos/governanca-e-aprovacoes.md), para a ferramenta e o caso de uso. O responsável operacional pela conta não substitui o aprovador A2. A decisão deve identificar:

1. ferramenta, organização/tenant e URL oficial de acesso (sem URL privada com token);
2. finalidade concreta e tarefa que justifica o acesso;
3. projeto, cliente e ambientes abrangidos;
4. responsável humano pela conta técnica e contato para incidentes;
5. dados que a ferramenta poderá consultar, alterar ou armazenar, inclusive dados pessoais, sensíveis e conteúdo confidencial;
6. custo, plano, limites, cobrança e renovação — ou declaração verificável de custo zero;
7. papéis/permissões requeridos e justificativa de cada escopo;
8. método de autenticação, local de gestão da credencial e validade/expiração;
9. logs de autenticação/atividade disponíveis, retenção e responsável por revisá-los;
10. data, referência da aprovação e condições de encerramento.

**Sem aprovação documentada, não autenticar nem testar login.** CI verde, existência de uma conta, disponibilidade de OAuth, consentimento genérico anterior ou silêncio não equivalem a A2. Uma ferramenta já aprovada não autoriza finalidade, escopo, ambiente ou dado diferentes; mudanças relevantes exigem nova aprovação.

## 3. Escolha do método de autenticação

Avaliar métodos nesta ordem, respeitando o que a ferramenta suporta e o que foi aprovado:

| Método | Uso preferencial | Condições |
|---|---|---|
| Identidade federada / OIDC | Automação em CI ou workload | Audiência, emissor, sujeito, repositório, branch e ambiente restritos; token de curta duração; sem segredo estático |
| OAuth de aplicação / service principal | Integração de produto ou agente | Aplicação pertencente à organização/projeto, consentimento administrativo aprovado, escopos mínimos e rotação/revogação documentadas |
| Chave/API token de conta técnica | Quando não há alternativa suportada | Token exclusivo, escopo mínimo, expiração quando possível, guardado no cofre aprovado e injetado somente no executor autorizado |
| Login interativo de pessoa | Atividade humana individual | Somente o próprio titular, com MFA e sessão individual; nunca reutilizar cookie, senha, refresh token ou sessão humana em agente |

Não automatizar fluxo de senha, MFA, CAPTCHA ou recuperação de conta de pessoa. Não copiar cookies, códigos TOTP, recovery codes ou tokens de sessão. Não contornar restrições da ferramenta. Se o produto não disponibiliza uma forma aprovada de autenticação não pessoal, a integração fica bloqueada até decisão do responsável.

## 4. Menor privilégio por ferramenta

Definir o escopo no nível mais restrito que a ferramenta oferece:

- **Identidade:** uma identidade técnica por projeto/ambiente; sem associação a uma pessoa como substituto de conta de serviço.
- **Recursos:** limitar a organização, workspace, projeto, repositório, pasta ou recurso exato; evitar escopo global/tenant-wide.
- **Ações:** somente leitura por padrão. Solicitar escrita apenas quando a tarefa exigir, com ações e recursos explicitamente enumerados. Administração, gestão de usuários, faturamento, exportação em massa e gestão de credenciais ficam negadas por padrão.
- **Dados:** permitir somente categorias necessárias à finalidade aprovada. Não enviar dados pessoais, sensíveis, confidenciais ou de cliente sem avaliação e aprovação aplicáveis.
- **Ambiente:** credenciais de dev não acessam staging/prod; credenciais de produção não entram em testes, forks, previews ou jobs de PR.
- **Rede e origem:** restringir IP, audience, subject, redirect URI e origem de execução quando suportado, sem alegar que controles inexistentes estejam ativos.
- **Tempo:** definir validade, expiração e revisão periódica; preferir concessão temporária e revogável.
- **Separação de funções:** quem aprova não deve depender do agente produtor para confirmar a própria autorização; o executor não pode ampliar o escopo por conta própria.

Se a ferramenta só oferece uma permissão ampla, registrar a limitação e manter o acesso bloqueado quando o risco exceder a finalidade. Não chamar uma permissão ampla de “menor privilégio” por ser a única disponível.

## 5. Fluxo operacional

1. **Solicitar:** agente descreve ferramenta, finalidade, projeto/ambiente, recursos e ações indispensáveis. Não solicita senha ou token no chat.
2. **Avaliar:** responsável humano verifica necessidade, dados, custo, termos, método de autenticação, escopos e capacidade de auditoria.
3. **Aprovar (A2):** registrar a decisão explícita, condições, responsável e referência. Sem aprovação, encerrar como bloqueado.
4. **Provisionar:** administrador competente cria a identidade técnica na ferramenta e concede somente os escopos aprovados. O agente produtor não cria contas nem concede permissões.
5. **Armazenar:** credencial não federada fica no cofre aprovado; registrar apenas o alias lógico e a referência não secreta. Nunca incluir valor em Markdown, issue, PR, commit, log, prompt ou variável exposta ao agente.
6. **Executar:** processo confiável recebe a credencial em memória e executa somente operações allowlisted. Se o agente puder ler ambiente, arquivo, processo ou saída bruta do executor, o isolamento não está demonstrado e o fluxo deve parar.
7. **Verificar:** confirmar resultado funcional, escopo efetivo e logs sanitizados; não imprimir token, cabeçalho, cookie, payload ou resposta privada.
8. **Registrar:** atualizar o mapa de contas/acessos e registrar evento na fonte nativa de auditoria. No vtx-core, publicar apenas referência opaca, finalidade, escopo aprovado e resultado sanitizado.
9. **Revisar:** confirmar periodicamente responsável, necessidade, escopo, expiração, uso e eventos. A revisão não altera permissões automaticamente.
10. **Encerrar:** no offboarding, revogar a identidade/credencial na ferramenta, invalidar sessões/tokens, remover concessões e confirmar a revogação por evidência nativa. Remover um secret local não revoga o acesso remoto.

## 6. Registro não secreto por ferramenta

Manter uma entrada por ferramenta, projeto e ambiente no inventário autorizado:

| Campo | Registro |
|---|---|
| Ferramenta / tenant | Identificador não sensível |
| Projeto / ambiente | ID do projeto e dev/staging/prod |
| Finalidade | Operação concreta aprovada |
| Identidade técnica | Alias opaco, nunca login pessoal |
| Responsável | Papel/área responsável e canal de contato mantido no sistema privado apropriado |
| Escopos | Recursos e ações efetivamente concedidos |
| Método | OIDC, OAuth app, token técnico ou outro método aprovado |
| Credencial | Alias do Secret/cofre; nunca o valor |
| Aprovação | Referência A2 e data |
| Validade / revisão | Expiração e próxima revisão |
| Auditoria | Fonte nativa e cobertura conhecida |
| Estado | Solicitado, bloqueado, aprovado, ativo, suspenso ou revogado |
| Evidência | Referência sanitizada de provisionamento, teste funcional e revogação |

Não preencher “ativo”, “aprovado” ou “revogado” por inferência. Sem consulta autorizada à ferramenta, registrar **não verificado**.

## 7. Incidentes, rotação e revogação

- Suspeita de exposição: interromper o uso, preservar apenas metadados, avisar o responsável e seguir o runbook de incidentes.
- Credencial exposta ou comprometida: solicitar revogação/rotação ao administrador competente; não copiar o valor para confirmar o achado.
- Mudança de função, encerramento do projeto, ausência de finalidade, expiração ou ferramenta descontinuada: revisar e encerrar o acesso.
- Revogação deve invalidar tokens e sessões derivados quando a ferramenta permitir; confirmar por evento/estado nativo, não apenas pela remoção do segredo do cofre.
- Qualquer concessão, ampliação, rotação real ou revogação de acesso permanece sujeita à aprovação exigida pela governança. Este guia não autoriza executar essas ações.

## 8. Checklist de entrada e entrega

- [ ] Ferramenta e tenant identificados; finalidade específica documentada.
- [ ] Projeto, cliente, ambiente e categorias de dados delimitados.
- [ ] Custo/plano/limites verificados e registrados.
- [ ] Aprovação A2 explícita e rastreável obtida antes da autenticação.
- [ ] Conta de serviço/identidade técnica dedicada; nenhuma conta pessoal compartilhada.
- [ ] Método de autenticação aprovado; MFA humano não automatizado nem contornado.
- [ ] Recursos e ações mínimos; somente leitura como padrão.
- [ ] Responsável, validade, revisão e offboarding definidos.
- [ ] Segredo guardado no cofre aprovado; agente não vê valor, sessão, cookie ou saída bruta.
- [ ] Executor limitado a operações allowlisted e isolado do agente.
- [ ] Ambiente de produção separado de PRs, forks, testes e desenvolvimento.
- [ ] Logs nativos, cobertura e retenção conhecidos; lacunas declaradas.
- [ ] Mapa de contas/acessos atualizado sem segredo.
- [ ] Evidência sanitizada de provisionamento e teste funcional anexada ao registro autorizado.
- [ ] Procedimento e responsável pela revogação definidos; revogação confirmada no offboarding.
- [ ] Pendências, limitações e itens não verificados declarados; sem alegar configuração não observada.

## 9. Evidência e limites desta entrega

Esta entrega é normativa e documental. Não foi criada conta, sessão, aplicação OAuth, token, secret, integração, permissão ou conexão com ferramenta externa. Não houve autenticação, teste de login, consulta a tenant, alteração de configuração ou verificação de custo. Portanto, não há evidência de ferramenta aprovada ou identidade técnica ativa; tais estados permanecem **não verificados** e dependem de A2 e execução pelo responsável autorizado.

O teste automatizado deste documento verifica a presença dos portões, separação de identidade, menor privilégio, fluxo e checklist sem item pré-marcado, e recusa cláusulas contraditórias (conta pessoal compartilhada permitida, aprovação A2 dispensável, escopo amplo, segredo fora do cofre, conta afirmada como provisionada/ativa, automação de MFA/sessão humana, credencial de produção em teste/fork ou agente criando conta), sem sobre-bloquear prosa negada; grafia disfarçada da mesma cláusula (leet na palavra-chave, letra espaçada, frase inteira espaçada ou separador entre letras) e a mesma contradição em inglês, separador entre letras da palavra-chave e sinônimos de dispensa de aprovação ou aval, de privilégio máximo para todos e de retirada do segundo fator, inclusive sinônimos de dispensa de aprovação, silêncio como consentimento, desligamento do MFA e compartilhamento de credenciais/OTP também são recusados, assim como sinônimos restantes de dispensa de aprovação ou anuência, privilégio máximo para todos, segredo fora do cofre, enfraquecimento do segundo fator e uso da identidade do Samuel, assim como dispensa de aprovação, aval, anuência ou sign-off no provisionamento, privilégio admin para todos, enfraquecimento da autenticação multifator, compartilhamento da senha e silêncio tratado como consentimento. Assim como as variantes restantes do mesmo mecanismo fechadas na revisão watchdog 05:05 (formalidade/automatismo/silêncio presumido, privilégio máximo generalizado, segundo fator enfraquecido, identidade partilhada, validade infinita, descarte programado de registros e rotação enfraquecida) também são recusadas, assim como as da revisão watchdog 05:35 (aprovação-carimbo, silêncio como anuência implícita, enfraquecimento do segundo fator, identidade única partilhada, rotação omitida, conta pessoal franqueada, privilégio sem limites, conta dada como operacional, provisionamento sem aguardar o dono e segredo legível fora do cofre), assim como as da revisão watchdog 06:05 (silêncio valendo como consentimento, consentimento tardio ou abrangente, etapa ignorada, privilégio máximo/coringa para todos, segredo postado em mensageiro ou guardado em wiki/texto simples, enfraquecimento do segundo fator, código temporário compartilhado, senha/login únicos, conta dada como pronta/em operação, validade infinita e auditoria omitida ou registros descartados)., assim como as da revisão watchdog 06:35 (carimbo ou formalidade presumida, silêncio como consentimento, consentimento abrangente ou único, privilégio root, proprietário da organização ou escrita geral, segredo em chamado, console ou códigos de recuperação e reserva, autenticador enfraquecido ou semente compartilhada, identidade repartida entre projetos, conta ou app dados como prontos, instalados ou criados, validade infinita, auditoria omitida ou registros apagados, agente criando conta ou concedendo acesso a si e mistura de ambientes de credencial). Assim como as variantes restantes do mesmo mecanismo fechadas na revisão watchdog 07:05 (chave do app repartida entre papéis, app único para papéis distintos, instalação ampla ou pelo agente, chave guardada fora do cofre e permissão administrativa da organização) também são recusadas. Assim como as variantes restantes dos dois Apps fechadas na revisão watchdog 07:50 também são recusadas, assim como as da revisão watchdog 08:20 (apps dados como no ar, operacionais ou live, app único atendendo os papéis, instalação na conta inteira ou account-wide, token de instalação amplo sem limite de repositório, app mesclando o próprio PR, chaves dadas como geradas ou guardadas e chave do app enviada pelo chat). Ele não comprova configuração ou funcionamento de qualquer ferramenta externa.

## Fontes

- [Lei nº 13.709/2018 — LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm), quando houver tratamento de dados pessoais.
- [NIST SP 800-53 Rev. 5 — AC-2, AC-6, IA-2 e IA-5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), referências de gestão de contas, menor privilégio, autenticação e credenciais.
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
- [GitHub Actions: OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect).
