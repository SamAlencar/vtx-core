# Dado pessoal e LGPD por projeto

> VTX-291 · F3 — Segurança. Guia operacional para planejar, registrar e entregar o tratamento de dados pessoais em cada projeto de cliente. Complementa, sem substituir, [LGPD e compliance técnico](lgpd-compliance.md), [isolamento entre clientes](isolamento-clientes.md), [cofre de segredos](cofre-de-segredos.md) e [governança e aprovações](../processos/governanca-e-aprovacoes.md).

> **Limite jurídico e de autorização:** este documento não escolhe base legal, define papel jurídico, aprova finalidade, fixa prazo de retenção nem autoriza coleta, importação, acesso ou compartilhamento de dados reais. Essas decisões dependem do controlador do projeto e, quando necessário, de assessoria jurídica. Na VTX, decisões e ações envolvendo dados pessoais são A2 de Samuel. Sem decisão documentada e registro mínimo completo, não iniciar o tratamento. Silêncio, CI verde, contrato-modelo ou aprovação deste PR não substituem A2.

## 1. Objetivo e regra de entrada

Cada projeto de cliente deve ter um registro próprio, versionado no repositório daquele cliente, que permita responder:

- por que cada categoria de dado é necessária;
- qual hipótese legal sustenta cada finalidade;
- quem determina o tratamento e quem executa instruções;
- quais sistemas, regiões e fornecedores recebem ou armazenam os dados;
- quais pessoas e funções podem acessá-los, para qual atividade;
- por quanto tempo cada categoria será mantida e o que acontece no fim;
- como atender direitos do titular, incidentes e solicitações de exclusão.

**Regra de bloqueio:** dado pessoal não pode ser coletado, importado, copiado para desenvolvimento, enviado a fornecedor ou disponibilizado a agente enquanto finalidade, base legal, controlador, acesso e retenção não estiverem registrados e aprovados no escopo aplicável. Se um campo não se aplica, registrar a justificativa; não deixar lacuna ambígua.

O registro é específico por projeto e ambiente. Não reutilizar automaticamente a base legal, os prazos, os fornecedores ou os perfis de acesso de outro cliente, mesmo que a aplicação use o mesmo template.

## 2. Conceitos e classificação

Nos termos da Lei 13.709/2018 (LGPD):

- **Dado pessoal:** informação relacionada a pessoa natural identificada ou identificável. Identificadores indiretos, logs, IP associado a conta e IDs pseudonimizados também podem ser dados pessoais.
- **Dado pessoal sensível:** inclui origem racial ou étnica, convicção religiosa, opinião política, filiação sindical, saúde, vida sexual, dado genético ou biométrico. Exige hipótese do art. 11 e controles proporcionais.
- **Titular:** pessoa natural a quem os dados se referem.
- **Controlador:** quem toma as decisões referentes ao tratamento (art. 5º, VI).
- **Operador:** quem trata dados em nome do controlador e segundo suas instruções (arts. 5º, VII, e 39).
- **Encarregado:** canal de comunicação entre controlador, titulares e ANPD, quando aplicável (art. 5º, VIII e art. 41).
- **Pseudonimização não é anonimização:** hash, UUID ou substituição do nome por código não retira automaticamente a informação do alcance da LGPD.

Classifique cada categoria como comum, sensível, dado de criança/adolescente, dado sujeito a sigilo profissional/legal ou dado de autenticação/financeiro. Uma categoria pode pertencer a mais de uma classe. Se a classificação for incerta, tratar provisoriamente como a classe de maior proteção e bloquear uso não essencial até a confirmação.

## 3. Registro obrigatório por projeto

Manter o registro no PRD, plano de tratamento ou documento equivalente do repositório do cliente. Uma linha por categoria de dado e finalidade; separar finalidades diferentes mesmo quando usam o mesmo campo.

| Campo | O que registrar | Critério de completude |
|---|---|---|
| Projeto e ambiente | Identificador do projeto, cliente e ambientes abrangidos | Delimita dev, homologação e produção; não inserir dado pessoal no título |
| Categoria e titulares | Tipos de dados, classificação e grupos de titulares | Inclui dados indiretos, sensíveis e dados recebidos incidentalmente |
| Finalidade | Resultado específico pretendido e operação realizada | Clara, legítima, explícita e limitada; evitar descrições genéricas como “melhorar o serviço” |
| Necessidade e minimização | Por que cada campo é necessário e alternativa menos invasiva avaliada | Campo sem necessidade demonstrada é removido ou fica bloqueado |
| Base legal | Hipótese aplicável e artigo da LGPD para aquela finalidade/categoria | Decisão do controlador; consentimento, quando usado, deve ser demonstrável e revogável |
| Papéis | Controlador, operadores, suboperadores, encarregado/canal e responsáveis | Relação e instruções documentadas; papel não é presumido apenas pelo nome do fornecedor |
| Fluxo e localização | Origem, destino, sistemas, região/país, cópias, integrações e transferências | Inclui backup, logs, analytics, suporte, IA e fornecedores indiretos conhecidos |
| Acesso | Papéis/funções, operações permitidas, justificativa e responsável | Menor privilégio, necessidade de conhecimento e segregação por cliente |
| Retenção | Prazo ou evento de término, fundamento e exceções | Prazo por categoria e finalidade, aprovado pelo controlador; sem “indefinido” sem justificativa |
| Eliminação | Método, responsável, propagação e ciclo de backup | Explica exclusão em produção, réplicas, fornecedores e backups, ou a limitação técnica |
| Direitos e incidentes | Canal, responsável, fluxo e prazos legais/contratuais aplicáveis | Processo conhecido antes da entrada em produção |
| Evidência e revisão | Aprovação, versão, data, responsável e gatilhos de reavaliação | Evidência verificável, sem reproduzir dados pessoais ou conteúdo privado |

### 3.1 Modelo preenchível

Copiar e preencher no repositório do cliente. Usar identificadores de categoria e sistemas; não inserir exemplos com dados reais.

| Categoria | Titulares / classe | Finalidade | Necessidade | Base legal + artigo | Controlador | Operadores/suboperadores | Sistemas / país | Acesso por função | Retenção / evento | Eliminação / backup | Aprovação / evidência |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `DADO-01` | `[classe]` | `[finalidade]` | `[justificativa]` | `[decisão do controlador]` | `[papel/entidade]` | `[lista]` | `[sistema/região]` | `[funções]` | `[prazo/evento]` | `[método/ciclo]` | `[referência]` |

Para cada finalidade, registrar também a origem do dado, operações realizadas (coleta, consulta, armazenamento, uso, compartilhamento, eliminação), destinatários e se há decisão automatizada. Se não houver tratamento em uma categoria, registrar “não tratado” e a fronteira que impede sua entrada.

### 3.2 Registro verificável por máquina

A tabela acima tem uma forma estruturada equivalente em YAML, validada de forma fail-closed por `scripts/validar_registro_lgpd.py` (uso: `python scripts/validar_registro_lgpd.py <registro.yaml>`). O validador reprova, entre outros: placeholder não preenchido, finalidade genérica, base legal com artigo incompatível com a classe do dado (comum no art. 7º, sensível no art. 11, criança/adolescente no art. 14), legítimo interesse sem balanceamento, consentimento sem forma de revogação, retenção “indefinida” ou sem prazo/evento de término, acesso por função genérica (inclusive em texto livre, como “todos os operadores”), qualquer operação em produção por desenvolvimento, QA ou agente de IA — também quando a função vem escrita em texto livre, como “agente de IA” ou “desenvolvedor”, e não só consulta/exportação — sem exceção com justificativa, escopo, janela, responsável, trilha de auditoria e aprovação, sistema fora do Brasil sem mecanismo de transferência, checklist de entrega com item pendente ou ausente e dado pessoal real (padrão de CPF ou e-mail) dentro do próprio registro.

O exemplo completo e sintético — projeto, cliente, controlador, operador e decisões fictícios, só categorias, nenhum dado pessoal real — está em `docs/evidencias/vtx-291-registro-sintetico.yaml` e é exercitado por `tests/test_registro_lgpd.py`, inclusive nos controles negativos. O validador confere completude e coerência interna do registro; ele não escolhe base legal, não certifica conformidade e não substitui a decisão do controlador nem a aprovação A2 de Samuel. Registro de projeto real nasce no repositório daquele cliente, preenchido a partir deste modelo.

## 4. Base legal, papéis e decisões

### 4.1 Base legal por finalidade

1. O controlador descreve a finalidade e a necessidade de cada categoria.
2. O controlador, com assessoria jurídica quando necessário, seleciona e documenta a hipótese dos arts. 7º ou 11 da LGPD, conforme o tipo de dado. Não escolher legítimo interesse por conveniência: documentar necessidade, expectativas do titular, balanceamento e salvaguardas nos termos do art. 10.
3. Se houver dado sensível, criança/adolescente, dado de saúde, biometria, perfilamento ou decisão automatizada relevante, interromper a aprovação técnica até a avaliação específica e os controles adicionais.
4. A equipe técnica verifica que a implementação respeita a finalidade, minimização, transparência e limites aprovados. Não converte uma decisão técnica em parecer jurídico.
5. Mudança de finalidade, categoria, titular, base legal, compartilhamento ou tecnologia que altere o risco exige nova avaliação e aprovação antes da mudança.

Não existe base legal universal para um projeto inteiro: a análise é vinculada à finalidade e à categoria. Consentimento não é solução padrão para qualquer tratamento; quando for a hipótese escolhida, registrar como será obtido, comprovado, informado e revogado.

### 4.2 Papéis e instruções

- Identificar por escrito quem é controlador e quem atua como operador em cada operação. Um fornecedor pode ser controlador independente em atividade própria; não classificá-lo automaticamente como operador.
- Registrar instruções documentadas do controlador, limites de uso, confidencialidade, segurança, subcontratação, assistência a direitos, incidentes, auditoria e devolução/eliminação ao fim.
- Relacionar suboperadores e serviços que possam receber dados, inclusive hospedagem, banco, e-mail, monitoramento, suporte, analytics e modelos de IA.
- Confirmar encarregado/canal de contato e responsabilidades conforme a situação do controlador e a regulamentação aplicável.
- Contratos, DPA, cláusulas, papéis controversos e decisões jurídicas permanecem pendentes até validação competente. Não declarar conformidade contratual sem evidência.

## 5. Acesso por projeto e ambiente

O acesso deve ser concedido por pessoa/função, projeto e ambiente, nunca por conveniência ou por pertencer à equipe técnica.

| Perfil funcional | Acesso padrão | Condições |
|---|---|---|
| Desenvolvimento | Código, schema e dados sintéticos | Sem acesso rotineiro a produção ou dados reais |
| QA/testes | Dados sintéticos e fixtures anonimizadas de forma efetiva | Dados reais somente se indispensáveis, autorizados e isolados |
| Suporte/operação | Metadados mínimos para diagnosticar | Acesso a conteúdo pessoal excepcional, temporário, registrado e aprovado |
| Administrador do cliente | Operações administrativas previstas no produto | Separação entre administração técnica e visualização de conteúdo |
| Agente de IA | Apenas contexto mínimo necessário à tarefa | Não enviar dado pessoal a modelo/tool sem finalidade, base, fornecedor e instrução aprovados |
| Terceiro/fornecedor | Somente escopo contratado e necessário | Suboperador documentado, acesso limitado e revogável |

Regras obrigatórias:

- Isolar dados entre clientes em todas as camadas; aplicar autorização no servidor e RLS quando suportada pelo banco. Testar acesso cruzado negativo com pelo menos dois tenants/usuários sintéticos.
- Separar ambientes e credenciais. Desenvolvimento, CI, demonstrações e evals usam dados sintéticos; nunca copiar produção para esses ambientes por padrão.
- Conceder acesso nominal, mínimo, com MFA quando disponível, prazo/revisão e responsável. Contas compartilhadas não substituem identidade individual.
- Registrar concessão, uso administrativo relevante, alteração e revogação por identificador opaco, finalidade, responsável e instante. Logs de auditoria não devem replicar o conteúdo do dado.
- Não registrar CPF, documento, token, corpo de requisição, prompt, anexo ou resposta bruta em logs, traces, métricas, comentários, tickets ou artefatos. Mascaramento não deve ser a única barreira.
- Acesso excepcional a produção exige justificativa, escopo, janela, responsável, trilha de auditoria e aprovação aplicável. Encerrada a necessidade, revogar e verificar.
- Revisar acessos em mudança de função, saída de pessoa, fim de contrato, incidente e periodicidade definida pelo controlador.

## 6. Retenção, bloqueio e eliminação

A retenção é definida por categoria e finalidade pelo controlador, com validação jurídica quando houver obrigação legal, regulatória, fiscal, trabalhista, profissional ou exercício regular de direitos. A equipe técnica não inventa prazo padrão e não presume que “guardar para eventual necessidade” seja justificativa suficiente.

Para cada linha do inventário, registrar:

1. prazo ou evento que encerra a finalidade;
2. início da contagem e regra para dados derivados;
3. fundamento para retenção após o fim da finalidade, se houver;
4. ação no vencimento: eliminar, anonimizar de forma efetiva ou bloquear/acesso restrito;
5. responsável, mecanismo, frequência do expurgo e evidência;
6. prazo de expiração de backups, réplicas, snapshots, caches e cópias de fornecedores;
7. tratamento de retenções legais, litígios e pedidos de preservação, com escopo e revisão.

A eliminação deve alcançar, conforme arquitetura e contrato, banco primário, objetos/anexos, índices de busca, vetores, caches, filas, exportações, ambientes derivados e fornecedores. Se backup imutável não permitir exclusão individual, documentar o ciclo máximo, restringir restauração, reaplicar exclusões após restore e impedir retorno do dado ao uso normal. Não prometer eliminação imediata de cópias cuja janela técnica não foi verificada.

Prazos legais específicos devem ser identificados e conferidos na fonte aplicável; por exemplo, o Marco Civil da Internet prevê guarda de registros de acesso a aplicações por seis meses para o provedor sujeito ao art. 15. Esse prazo não é regra geral de retenção de todo dado pessoal. Registros de incidentes e obrigações setoriais também podem ter prazos próprios; confirmar a incidência antes de configurar retenção.

**Direito de eliminação não significa apagar indiscriminadamente:** pedidos devem ser avaliados pelo controlador quanto à hipótese legal, obrigações de conservação e exceções. Registrar decisão e execução, sem reter cópia desnecessária do conteúdo excluído.

## 7. Direitos do titular e incidentes

### 7.1 Direitos

Definir antes da produção um canal e um fluxo para receber, verificar e encaminhar solicitações ao controlador. O processo deve permitir, conforme aplicável, confirmação e acesso, correção, anonimização/bloqueio/eliminação, portabilidade, informação sobre compartilhamento e revogação de consentimento (art. 18). Observar o formato simplificado e o prazo legal da declaração completa do art. 19; não substituir prazos legais por SLA interno.

A VTX, quando operadora, presta assistência técnica ao controlador e não responde autonomamente ao titular sobre mérito jurídico. Registrar data de recebimento, responsável, categoria do pedido, encaminhamento, prazo e resultado sanitizado. Verificar identidade sem coletar documentos excessivos e não expor dados de outro titular.

### 7.2 Incidentes

Manter no runbook do projeto o canal de escalonamento e a obrigação de avisar imediatamente o controlador quando houver suspeita de incidente com dado pessoal. Preservar evidência na fonte autorizada, conter dentro das permissões aprovadas e não apagar rastros nem fazer comunicação externa por conta própria.

O controlador avalia risco/dano relevante e decide a comunicação à ANPD e aos titulares nos prazos da regulamentação aplicável; quando incidente sujeito à Resolução CD/ANPD nº 15/2024, observar a comunicação em até três dias úteis (art. 6º) e as hipóteses e regras de complementação previstas na norma. A equipe técnica fornece fatos verificáveis: sistemas afetados, categorias, janela conhecida, medidas de contenção e limitações. Registrar todo incidente, comunicado ou não, por no mínimo cinco anos, conforme a Resolução CD/ANPD nº 15/2024, art. 10; não incluir conteúdo pessoal no relatório público.

## 8. Fornecedores, compartilhamento e transferência internacional

Inventariar cada destinatário e suboperador com finalidade, categorias recebidas, país/região, retenção, controles, contrato/instruções e mecanismo de transferência internacional quando houver. Incluir suporte e telemetria, não apenas o banco principal.

Antes de habilitar integração ou enviar dado pessoal a fornecedor, confirmar:

- necessidade e escopo mínimo do compartilhamento;
- papel jurídico do fornecedor e instruções/contrato aplicáveis;
- país de armazenamento e acesso remoto;
- mecanismo válido de transferência internacional, quando aplicável (LGPD art. 33 e regulamentação da ANPD);
- retenção, uso secundário, treinamento de modelos, subprocessadores e exclusão;
- acesso, auditoria, notificação de incidente e encerramento.

Fornecedor novo, região nova, uso de IA com dado real, compartilhamento novo ou transferência internacional não documentada bloqueiam a integração até aprovação A2 e validação contratual. Não inferir país a partir da sede comercial: verificar regiões e subprocessadores efetivos.

## 9. Evidências e pacote de entrega ao cliente

A entrega documental de cada projeto deve incluir, no mínimo:

- inventário preenchido com finalidade, base legal, categoria, titular e necessidade;
- mapa de fluxo, sistemas, regiões, fornecedores e compartilhamentos;
- matriz de papéis (controlador, operadores, suboperadores e encarregado/canal);
- matriz de acesso por função, projeto e ambiente, com responsáveis e revisões;
- tabela de retenção por categoria, evento de término, exceções e plano de eliminação/backup;
- desenho de atendimento a direitos do titular e runbook de incidente;
- evidência técnica de isolamento entre clientes, controle de acesso, logs sanitizados e expurgo testado, ou lacuna nomeada com plano e responsável;
- decisões A2 e pendências jurídicas/contratuais claramente identificadas;
- data, versão, responsável pela preparação e aceite/validação do controlador.

A evidência deve ser sanitizada: usar referências opacas, IDs de tarefa, nomes de sistemas e resultados agregados. Não incluir dados de titulares, documentos, credenciais, conteúdo de tickets, prompts ou logs brutos no repositório VTX ou em material público.

## 10. Checklist de execução e entrega

O checklist de entrega também é item obrigatório do registro estruturado da seção 3.2: item `pendente` ou ausente reprova no validador e bloqueia a entrega; `nao_aplicavel` exige justificativa e `concluido` exige evidência. Itens centrais do aceite — inventário/finalidade/base legal, papéis, retenção/eliminação, matriz de acesso, direitos do titular, runbook de incidente e pendências/aceite do controlador — não podem ser marcados `nao_aplicavel`.

### Antes de desenvolver ou integrar

- [ ] Projeto, cliente, ambientes e responsável pelo tratamento identificados.
- [ ] Categorias de dados, titulares e classificação (incluindo sensíveis/crianças) inventariados.
- [ ] Finalidade específica e necessidade de cada categoria documentadas.
- [ ] Base legal por finalidade/categoria decidida pelo controlador e validada quando necessário.
- [ ] Papéis de controlador, operador, suboperadores e encarregado/canal documentados.
- [ ] Fornecedores, países/regiões, fluxos e transferências internacionais mapeados.
- [ ] Retenção por categoria e eventos de término aprovados; exceções justificadas.
- [ ] Matriz de acesso por função/ambiente e responsáveis definida.
- [ ] Aprovações A2 registradas antes de coleta, importação, compartilhamento ou acesso real.
- [ ] Lacunas bloqueadoras permanecem explícitas; sem dado real em desenvolvimento.

### Antes de liberar ou entregar

- [ ] Isolamento entre clientes validado com testes negativos.
- [ ] Acesso mínimo, MFA quando disponível, trilha de auditoria e revogação verificados.
- [ ] Logs, prompts, traces, métricas e artefatos sem dado pessoal desnecessário.
- [ ] Direitos do titular têm canal, responsável e fluxo testável.
- [ ] Retenção e expurgo implementados e testados para dados primários e derivados.
- [ ] Backups, restauração e fornecedores têm ciclo de retenção/exclusão documentado.
- [ ] Runbook de incidente identifica escalonamento imediato ao controlador.
- [ ] Contratos, instruções e mecanismos de transferência foram validados pelos responsáveis.
- [ ] Pacote documental e evidências sanitizadas entregues ao cliente.
- [ ] Pendências, limitações, responsáveis, prazos e aceite do controlador registrados.

### Gatilhos de reavaliação

Reabrir o inventário antes de alterar finalidade, categoria, base legal, público, acesso, fornecedor, região, modelo de IA, compartilhamento, prazo de retenção, mecanismo de exclusão ou arquitetura que afete isolamento. Reavaliar também após incidente, solicitação relevante de titular, mudança contratual ou revisão periódica definida pelo controlador.

## 11. Limites e fontes

Este guia traduz controles técnicos e operacionais; não certifica conformidade, não substitui DPA/contrato, RIPD, parecer jurídico ou decisão do controlador. Itens sem evidência devem permanecer como pendência, não como “conforme”.

Fontes primárias e referências:

- Brasil. Lei nº 13.709/2018 (LGPD), texto compilado, especialmente arts. 5º, 6º, 7º, 10, 11, 14 a 20, 33, 37 a 41, 42 e 46 a 49: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
- Brasil. Lei nº 12.965/2014 (Marco Civil da Internet), art. 15: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm
- ANPD. Regulamentações vigentes e atos normativos: https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd
- VTX. [LGPD e compliance técnico](lgpd-compliance.md), para controles de implementação, direitos, retenção, segurança e incidentes.
- VTX. [Governança e aprovações](../processos/governanca-e-aprovacoes.md), para os portões A2/A3.
