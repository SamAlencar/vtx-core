# Auditoria de uso de acessos

> VTX-293 · Fase F3 · Segurança. Procedimento para registrar e revisar o uso de acessos técnicos, sem copiar credenciais nem dados pessoais para o vtx-core.

## 1. Objetivo e limites

A auditoria responde, para cada evento relevante: **qual papel/agente usou qual acesso, quando, em qual escopo, para qual tarefa e com qual resultado**. O registro demonstra o uso observado; não prova, por si só, que todas as permissões ativas foram inventariadas ou que um acesso não documentado inexiste.

Este procedimento complementa o [mapa de contas e acessos](../operacao/contas-e-acessos.md), a [política de contas de serviço](../operacao/contas-de-servico.md), a [observabilidade](../operacao/observabilidade.md) e a [política de isolamento por cliente](isolamento-clientes.md).

- O escopo de auditoria é um repositório/projeto por vez. Não combinar eventos de clientes diferentes.
- A consulta é somente leitura. Este documento não autoriza criar, ampliar, compartilhar, alterar ou revogar contas e permissões.
- Mudança de conta, credencial, permissão ou integração segue A2 individual, conforme [governança](../processos/governanca-e-aprovacoes.md).
- O vtx-core público recebe apenas procedimento e evidência sintética. Registros reais permanecem no sistema de auditoria privado e autorizado da plataforma de origem.

## 2. Eventos que devem ser registrados

Registrar eventos de uso e de decisão de acesso, inclusive quando negados ou malsucedidos:

| Evento | Quando registrar |
|---|---|
| Autenticação/uso | Início ou renovação de sessão e uso efetivo de uma integração, quando a origem disponibilizar o evento |
| Autorização | Decisão de permitir ou negar uma ação sobre um recurso |
| Ação privilegiada | Ação administrativa, exportação, alteração de configuração ou acesso a escopo elevado |
| Mudança de acesso | Concessão, alteração de escopo, suspensão ou revogação, somente quando autorizada e executada por responsável competente |
| Falha relevante | Tentativa negada repetida, credencial inválida ou comportamento incompatível com a tarefa |

Não inventar eventos que a plataforma não fornece. Se a origem não expõe determinado tipo de evento, registrar a lacuna como **não verificável** e indicar a fonte consultada.

## 3. Campos mínimos do registro

Cada evento deve conter, sempre que a origem fornecer a informação:

| Campo | Conteúdo permitido |
|---|---|
| **event_id** | Identificador opaco e único do evento |
| **timestamp_utc** | Data/hora em UTC, formato RFC 3339 |
| **actor_role** | Papel funcional do agente ou automação; sem nome, e-mail ou identificador pessoal |
| **actor_ref** | Identificador técnico opaco da identidade de serviço/agente, se disponível |
| **access_ref** | Apelido não secreto da conta/conector/família de acesso; nunca o valor da credencial |
| **resource_ref** | Identificador sanitizado do recurso e do escopo (por exemplo, repositório-alvo) |
| **action** | Ação categorizada: leitura, escrita, administração, exportação, autenticação ou revogação |
| **purpose** | Finalidade objetiva vinculada a uma tarefa ou operação |
| **task_ref** | ID da tarefa/PR, quando houver; não copiar conteúdo privado |
| **decision** | Permitido, negado ou não verificável |
| **result** | Sucesso, falha, cancelado ou não observado |
| **approval_ref** | ID da decisão A2 aplicável; vazio quando não houver A2 |
| **run_id / trace_id** | Correlação com a execução, quando disponível |

Campos ausentes na fonte ficam explicitamente como null ou “não fornecido”; não preencher por inferência. Registrar separadamente a fonte, o intervalo consultado e quem/papel realizou a revisão, sem inserir identidade pessoal no documento público.

### 3.1 Como responder à pergunta de auditoria

A unidade de registro é **um evento de uso por agente, acesso e ação**. Para responder sem ambiguidade a “qual agente usou qual acesso, quando e para quê”, correlacione:

- **Quem:** `actor_role` identifica o papel/agente; `actor_ref` é uma referência técnica opaca e estável, quando a origem a fornecer.
- **Qual acesso:** `access_ref` é o apelido não secreto do acesso já cadastrado (por exemplo, `github-readonly`); nunca usar nome de usuário, token, chave, cookie ou valor de configuração.
- **Quando:** `timestamp_utc` registra o instante do evento observado na origem, em UTC/RFC 3339. Não usar horário de coleta como se fosse horário de uso.
- **Para quê:** `purpose` descreve a finalidade objetiva; `task_ref` e `run_id`/ `trace_id` correlacionam a tarefa e a execução sem copiar seu conteúdo privado.

Se uma execução utilizar acessos diferentes, emitir um evento por combinação de acesso e ação relevante. Autenticação, autorização, ação privilegiada e falha devem ser eventos distintos quando a origem assim os expuser. Eventos negados ou malsucedidos também são registros; não registrar somente sucessos. Campos que a fonte não fornecer permanecem explicitamente nulos ou como `não fornecido`, e a cobertura deve declarar a lacuna. Nunca deduzir agente, acesso, instante ou finalidade a partir do nome de uma branch, commit, sessão ou arquivo.

O exemplo da seção 8 demonstra a correlação agente → acesso → instante → finalidade com identificadores fictícios. Ele é um fixture de contrato, não um evento observado. Um registro operacional só pode ser produzido após consulta autorizada, somente leitura, à fonte nativa e sanitização antes de qualquer exportação. O vtx-core não mantém logs brutos nem substitui o sistema de auditoria da plataforma de origem.

## 4. O que nunca registrar no vtx-core

Não copiar para o repositório, diário, PR, evidência ou chat:

- Senhas, tokens, chaves, cookies, códigos de recuperação, cabeçalhos de autorização ou conteúdo de .env.
- E-mail, telefone, CPF, endereço, nome civil, IP, identificador de sessão de pessoa ou qualquer outro dado pessoal.
- Corpo de requisição/resposta, conteúdo de arquivos, mensagens, prompts, dumps ou URLs privadas que possam carregar dados ou credenciais.
- Logs brutos de plataforma que identifiquem pessoas ou revelem detalhes internos não necessários à evidência.

Mesmo quando uma plataforma exige identidade humana em seu log nativo, não copiar essa identidade para o vtx-core. Consultar o registro original somente por pessoa/papel autorizado e publicar apenas uma conclusão sanitizada e agregada. Pseudonimização não transforma automaticamente dado pessoal em dado público.

## 5. Rotina de auditoria

1. **Definir escopo:** um projeto/repositório, período e pergunta de auditoria. Registrar a referência do escopo sem incluir URL privada ou dado de cliente.
2. **Consultar a fonte autorizada:** usar somente leitura e respeitar as permissões já concedidas. Não criar conta, token, integração ou permissão para completar a auditoria.
3. **Conferir cobertura:** identificar quais categorias de eventos a fonte fornece, período de retenção visível, filtros aplicados e lacunas. Distinguir zero eventos de ausência de acesso ao log.
4. **Reconciliar:** comparar eventos observados com o mapa de contas/acessos e com a finalidade/tarefa documentada. Verificar acessos sem uso, escopo maior que o necessário, identidade órfã, uso fora da finalidade e tentativas negadas relevantes.
5. **Registrar resultado:** documentar período, fonte, categorias cobertas, limitações, contagens agregadas e achados sanitizados. Não anexar exportação bruta.
6. **Encaminhar:** criar tarefa separada para cada achado que exija correção. Qualquer concessão, ampliação, compartilhamento ou revogação de acesso aguarda A2; não executar como consequência automática da auditoria.

**Cadência:** revisão mensal como controle interno, e revisão extraordinária após incidente, mudança relevante de papéis, encerramento de projeto ou alteração autorizada de acesso. A cadência é uma meta de processo, não uma afirmação de que existe monitoramento automático.

## 6. Critérios para avaliar achados

| Situação | Tratamento |
|---|---|
| Acesso documentado, finalidade compatível e escopo mínimo | Registrar como compatível no período observado |
| Acesso sem uso no período | Marcar para confirmação com o responsável; não revogar automaticamente |
| Acesso com escopo amplo ou finalidade divergente | Registrar risco e propor redução; aguardar A2 antes de alterar |
| Identidade/conta sem responsável ou projeto associado | Registrar como órfã/não esclarecida; não presumir que esteja inativa |
| Tentativa negada ou falha repetida | Correlacionar com tarefa/incidente e encaminhar para triagem |
| Fonte sem histórico suficiente | Declarar cobertura parcial/não verificável; não concluir ausência de uso |

Achados de possível exposição, uso indevido ou comprometimento seguem o fluxo de [incidentes](../operacao/incidentes.md) e a política de [desenvolvimento seguro](desenvolvimento-seguro.md). A auditoria não faz teste de intrusão nem tenta contornar controles.

## 7. Contrato JSON do evento

O [JSON Schema Draft 2020-12](auditoria-de-acessos.schema.json) formaliza o contrato do evento sanitizado. As nove chaves centrais permanecem obrigatórias para tornar a lacuna visível, mas, quando a fonte não fornece o valor, cada uma aceita `null` ou a string literal `não fornecido`; isso não autoriza inferir nem fabricar dados. Quando presentes, os valores continuam sujeitos aos tipos, limites, enumerações e formato de timestamp RFC 3339 em UTC terminado em `Z`. Campos opcionais de correlação e aprovação podem ser omitidos ou receber `null`; propriedades desconhecidas são recusadas. O schema não identifica nem redige PII/segredos e não torna logs brutos seguros para publicação: a sanitização e a autorização da fonte continuam pré-condições obrigatórias.

Validação local do exemplo documental: `python -m unittest tests.test_auditoria_acessos -v`. Para conferir um arquivo JSONL **já sanitizado**, execute `python scripts/validar_eventos_auditoria.py caminho/local/eventos.jsonl`; o comando é somente leitura e não exibe valores rejeitados. Consulte também a [evidência do validador](../../docs/evidencias/vtx-293-validador-jsonl-2026-12-15.md) e a [evidência de UTF-8 inválido por registro](../../docs/evidencias/vtx-293-utf8-invalido-por-registro-2026-12-15.md). O CLI valida estrutura e formato, não sanitiza nem detecta todos os segredos ou dados pessoais. Também limita a entrada a 10 MiB por arquivo e 256 KiB por linha e lê o arquivo em modo binário, registro a registro, sem carregar o conteúdo integral em memória; linhas excessivas são descartadas até o próximo LF sem alocação proporcional ao tamanho da linha. Também rejeita chaves JSON duplicadas, constantes não padronizadas (`NaN`, `Infinity` e `-Infinity`), literais inteiros com mais de 128 dígitos antes da conversão e strings com surrogate Unicode isolado, raiz que não seja objeto e conteúdo que não seja UTF-8 válido. Um registro com UTF-8 inválido gera diagnóstico específico para sua linha e não impede a validação dos registros seguintes; falhas ao abrir/ler o arquivo ou carregar/validar o schema falham de forma fechada, com diagnóstico genérico que não expõe caminho nem conteúdo. Uma falha de leitura simulada após a entrega de um primeiro registro válido também descarta a contagem parcial e mantém o mesmo diagnóstico genérico na API e no CLI. A regressão também cobre o caso combinado de registro inválido terminado em CRLF seguido por registro válido no fim do arquivo sem LF final. Também cobre a ordem inversa: evento válido terminado em CRLF, linha em branco e registro UTF-8 inválido no EOF, preservando a contagem anterior e o número da linha. Esses controles não substituem a sanitização prévia. Para separar registros, considera LF e CRLF; os caracteres Unicode U+0085, U+2028 e U+2029 dentro de strings JSON são preservados e não tratados como delimitadores de linha. Para limitar consumo de memória e volume de saída em arquivos com muitas linhas inválidas, o CLI registra no máximo 100 diagnósticos detalhados e interrompe a leitura lógica após esse limite, emitindo uma mensagem única de truncamento.

### 7.1 Registrador de uso (append-only, com cadeia de hashes)

`scripts/registrar_uso_acesso.py` é o registrador de referência que produz o registro do aceite — qual agente usou qual acesso, quando e para quê, sem registrar segredo. Cada linha do arquivo de registro é um envelope JSON com o evento sanitizado deste contrato e uma cadeia de hashes SHA-256 (`hash_anterior` liga ao `hash` da linha anterior; a primeira usa o literal `GENESIS`), de modo que adulteração, remoção ou reordenação de linhas é detectável e registrar sobre cadeia quebrada é recusado.

- Registrar: `python scripts/registrar_uso_acesso.py registrar --registro <arquivo> --actor-role <papel> --access-ref <apelido> --resource-ref <recurso> --action leitura --purpose "<finalidade>" --task-ref VTX-000 --decision permitido --result sucesso`. O `event_id` e o `timestamp_utc` (UTC, RFC 3339) são gerados no ato; eventos negados/falhos usam `--decision negado --result falha` e também são registrados.
- Verificar a cadeia: `python scripts/registrar_uso_acesso.py verificar --registro <arquivo>` devolve a contagem e o hash final.
- Consultar quem usou o quê: `python scripts/registrar_uso_acesso.py consultar --registro <arquivo> [--actor-role <papel>] [--access-ref <apelido>] [--task-ref <tarefa>]` lista os eventos sanitizados, que conformam o schema acima e podem ser conferidos com `scripts/validar_eventos_auditoria.py`.
- Escritores simultâneos não bifurcam a cadeia: leitura + acréscimo acontecem sob trava exclusiva do arquivo, `event_id` repetido ou fora do padrão `evt-...` é recusado e a permissão 0600 é garantida mesmo em arquivo preexistente.
- Fail-closed sem eco: referências fora do padrão slug opaco e qualquer valor com cara de credencial, e-mail, CPF, URL ou `senha:`/`token:` são recusados com código genérico, sem gravar nada e sem exibir o valor recusado.
- Limites honestos: o arquivo local é append-only por construção (`O_APPEND` + `fsync`, permissão 0600), não é WORM nem substitui o log nativo da plataforma de origem; quem tem escrita pode substituir o arquivo inteiro por uma cadeia nova, por isso a ancoragem externa do hash final e a conexão de cada fonte real (log nativo de cada plataforma) são passos seguintes, cada um com A2 própria. Registrar não concede acesso: decisão e resultado são declarados por quem chama e reconciliados na rotina mensal da seção 5.

Evidência da demonstração executada: [docs/evidencias/vtx-293-registro-uso-2026-12-15.md](../../docs/evidencias/vtx-293-registro-uso-2026-12-15.md); testes em `tests/test_registrar_uso_acesso.py`.

## 8. Exemplo sintético

O exemplo abaixo é fictício e não corresponde a conta, pessoa, projeto ou evento real:

~~~json
{
  "event_id": "evt-demo-0001",
  "timestamp_utc": "2026-12-15T12:00:00Z",
  "actor_role": "agente-qa",
  "actor_ref": "agent-demo-01",
  "access_ref": "github-readonly",
  "resource_ref": "repo-demo",
  "action": "leitura",
  "purpose": "validar-ci",
  "task_ref": "VTX-DEMO",
  "decision": "permitido",
  "result": "sucesso",
  "approval_ref": null,
  "run_id": "run-demo-01",
  "trace_id": "trace-demo-01"
}
~~~

O exemplo mostra a estrutura, não um formato obrigatório de API. A adaptação a uma plataforma deve preservar os limites de minimização e ser validada antes de uso.

## 9. Checklist de fechamento

- [ ] Escopo, período e fonte autorizada estão identificados.
- [ ] Eventos permitidos, negados, falhos e privilegiados foram considerados quando disponíveis.
- [ ] Cobertura, retenção e limitações da fonte foram declaradas.
- [ ] Uso observado foi reconciliado com finalidade, tarefa e escopo documentados.
- [ ] Acessos sem uso, excessivos, órfãos ou divergentes foram registrados sem alteração automática.
- [ ] Evidência contém somente referências opacas e resultados agregados; sem segredo ou dado pessoal.
- [ ] Ações corretivas estão em tarefas separadas e mudanças de acesso aguardam A2.

## Fontes e referências internas

- [NIST SP 800-53 Rev. 5 — AU (Audit and Accountability) e AC (Access Control)](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
- [Mapa de contas e acessos](../operacao/contas-e-acessos.md).
- [Observabilidade](../operacao/observabilidade.md).
- [Isolamento por cliente](isolamento-clientes.md).
