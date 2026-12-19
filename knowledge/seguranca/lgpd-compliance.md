# LGPD e compliance técnico

> VTX-031 · Fase F5 · Segurança · v1 de 2026-12-05. Guia **técnico e operacional** para os agentes construírem sistemas em conformidade com a LGPD. Complementa [desenvolvimento seguro](desenvolvimento-seguro.md), [isolamento por cliente](isolamento-clientes.md), [modelagem de dados](../tecnologia/modelagem-de-dados.md) e o [fluxo de agente de IA](../processos/fluxos/agente-ia.md).

> **Não é parecer jurídico.** Os artigos abaixo foram conferidos no texto oficial em 05/12/2026 e servem para o time técnico saber *o que construir*. Escolher base legal, papel (controlador ou operador), prazo de retenção, comunicar incidente e assinar DPA ou cláusulas são **decisões jurídicas do cliente**: na VTX são **A2 do Samuel** ([governança §3](../processos/governanca-e-aprovacoes.md), "dados pessoais"), com advogado do cliente quando houver. DPA e contrato com cliente pagante são dependência externa (agentes de vendas/jurídico), não tarefa deste repositório. Item não conferido fica `[A CONFIRMAR]`.

## 1. Conceitos

| Termo | O que é (Lei 13.709/2018) | Efeito no código |
|---|---|---|
| Dado pessoal | Informação de pessoa natural identificada ou identificável (art. 5º, I) | CPF, e-mail, telefone, IP com conta, ID de usuário: tudo conta |
| Dado pessoal sensível | Origem racial ou étnica, religião, opinião política, sindicato, **saúde**, vida sexual, genético ou biométrico (art. 5º, II) | Só com hipótese do art. 11; ASVS nível 2; RIPD |
| Anonimizado | Não identificável por meios técnicos razoáveis (art. 5º, III e XI); fora da LGPD se não reversível (art. 12) | Pseudônimo (hash de CPF, UUID) **não** é anonimização |
| Controlador | Quem decide sobre o tratamento (art. 5º, VI) | Normalmente o **cliente** dono do produto |
| Operador | Trata em nome do controlador e segue as instruções dele (art. 5º, VII; art. 39) | A **VTX** ao desenvolver e operar; Supabase, Vercel, provedor de IA, gateway, e-mail |
| Encarregado | Canal entre controlador, titulares e ANPD (art. 5º, VIII; art. 41) | Contato publicado no site do produto (art. 41, §1º) |
| ANPD | Agência Nacional de Proteção de Dados (nome atual do art. 55-A no texto compilado) | Recebe comunicação de incidente e pedidos dos titulares |

Responsabilidade: o operador responde **solidariamente** se descumprir a lei ou as instruções lícitas do controlador (art. 42, §1º, I). Por isso a VTX segue a instrução escrita do cliente e registra o que fez.

**Bases legais (art. 7º)** mais usadas em software: I consentimento; II obrigação legal ou regulatória; V execução de contrato a pedido do titular; VI exercício regular de direitos; IX legítimo interesse (exige só o estritamente necessário, transparência e pode exigir RIPD: art. 10, §§1º a 3º); X proteção do crédito. **Sensíveis (art. 11)**: consentimento específico e destacado (I) ou, sem consentimento, só quando indispensável (II: obrigação legal, exercício regular de direitos inclusive em contrato, tutela da saúde por profissional ou serviço de saúde, prevenção à fraude na autenticação, entre outras). Dado de saúde não pode ser compartilhado entre controladores para vantagem econômica (art. 11, §4º).

## 2. Metodologia

### 2.1 Inventário e base legal (no PRD)
1. Tabela "Dado | De quem | Para quê | Base legal | Compartilhado com | Retenção" no PRD do projeto. O [template de PRD](../../templates/projeto/docs/produto/PRD.md) ainda não tem essa seção: usar como modelo a seção 8 do PRD do med-hub (§3 abaixo). Uma linha por grupo de dado; sem base legal, não coleta.
2. Marcar sensível e criança/adolescente (art. 14). **Alto risco** é um critério geral (larga escala ou afetar significativamente direitos) somado a um específico, como tecnologia emergente (IA), decisão só automatizada ou dado sensível (Res. CD/ANPD nº 2/2022, art. 4º): prever RIPD (art. 38) e não contar com a dispensa de encarregado do agente de pequeno porte (art. 11 da mesma resolução, que não vale para alto risco: art. 3º, I).
3. Registro das operações (art. 37): a própria tabela do PRD versionada no repositório do cliente serve de registro técnico.

### 2.2 Direitos do titular (arts. 18 e 19)
- Construir, por padrão: **confirmação e acesso** (simplificado na hora; declaração completa em até 15 dias: art. 19, I e II), **correção**, **eliminação/anonimização/bloqueio** (art. 18, IV e VI), **portabilidade/cópia eletrônica** quando a base for consentimento ou contrato (art. 18, V; art. 19, §3º), lista de com quem compartilhou (art. 18, VII) e revogação do consentimento (art. 18, IX).
- Implementação: endpoint ou ação de admin "exportar meus dados" (JSON) e "excluir minha conta", com registro de auditoria; ao corrigir ou eliminar, propagar aos operadores (art. 18, §6º). Pedido chega pelo canal do encarregado; atendimento sem custo (art. 18, §5º).
- Decisão automatizada que afete o titular (inclusive por LLM) dá direito a revisão e a explicação dos critérios (art. 20 e §1º): guardar entrada, versão de modelo/prompt e saída.

### 2.3 Retenção e eliminação (arts. 15 e 16)
- Termina o tratamento quando a finalidade acaba, o prazo vence, o titular pede ou a ANPD determina (art. 15). Depois, **eliminar**, salvo obrigação legal, pesquisa, transferência regular ou uso exclusivo anonimizado (art. 16).
- No código: coluna `excluir_em` ou política por tabela, job agendado de expurgo (ex.: `pg_cron` ou o worker do template) e teste que prova a exclusão. Backups expiram no ciclo do provedor (anotar no PRD).
- Prazos conhecidos: **registros de acesso a aplicações: 6 meses** (Marco Civil, Lei 12.965/2014, art. 15), sob sigilo e em ambiente controlado; **registro de incidente: mínimo de cinco anos** (Res. CD/ANPD nº 15/2024, art. 10). Prazos fiscais, trabalhistas e de prontuário: `[A CONFIRMAR]` com o contador/advogado do cliente (A2), não inventar.

### 2.4 Segurança (arts. 46 a 49) e privacy by design
- Medidas técnicas e administrativas contra acesso não autorizado, perda, alteração ou vazamento (art. 46), **desde a concepção do produto** (art. 46, §2º): é o *privacy by design* exigido em lei. Sistemas estruturados para cumprir segurança e boas práticas (art. 49); dever de sigilo vale mesmo após o fim do tratamento (art. 47).
- Padrão técnico da VTX: [desenvolvimento seguro](desenvolvimento-seguro.md) (ASVS nível 2 com dado sensível, pagamento ou saúde), [Supabase §8](../ferramentas/backend/supabase.md) e o template web:
  - **RLS** ligada em toda tabela com dado de cliente; o template já faz isso nas migrações e testa (`templates/web-next/supabase/migrations/`, `templates/web-next/tests/unit/migracao-*-rls.test.ts`). Teste de isolamento com dois usuários no CI.
  - `service_role` só no servidor (`templates/web-next/lib/supabase-admin.ts`); nada em `NEXT_PUBLIC_*`; [gitleaks](../ferramentas/bibliotecas-e-recursos.md) no CI.
  - **Logs sem CPF**: o template loga JSON com `trace_id`, `codigo` e `mensagem` (`templates/web-next/src/agentes/rotas/agente.ts`, `templates/web-next/src/agentes/jobs/worker.ts`). Regra: nunca logar corpo de requisição, input de tool ou prompt; `mensagem` de erro de banco pode carregar valor da linha, então em projeto com dado pessoal passar por um redator (mascarar CPF `\d{3}\.?\d{3}\.?\d{3}-?\d{2}`, e-mail e telefone) antes do `console.error`/pino. Auditoria guarda o **ID** do titular, não o CPF.
  - Criptografia em trânsito (TLS do provedor) e em repouso (do provedor); campo muito sensível (documento, laudo) em Storage privado com URL assinada de curta duração.
  - Ambiente `dev` só com dados **sintéticos**; nunca copiar produção para dev, eval ou fixture versionada.
- Dados ininteligíveis para terceiros reduzem a gravidade de um incidente (art. 48, §3º).

### 2.5 Incidente de segurança (art. 48; Resolução CD/ANPD nº 15/2024)
1. Detectou (alerta, Sentry, relato): conter e abrir postmortem no repositório do cliente ([suporte e SLA](../operacao/suporte-e-sla.md)). Avisar o Samuel **na hora** (A2/A3: vazamento de dado pessoal).
2. Avaliar risco: há risco ou dano relevante quando pode afetar significativamente direitos do titular **e** envolve ao menos um destes: dado sensível; criança, adolescente ou idoso; dado financeiro; dado de autenticação; dado sob sigilo legal ou profissional; larga escala (Res. 15/2024, art. 5º).
3. Se relevante, o **controlador** (cliente) comunica à ANPD e aos titulares em **três dias úteis** contados do conhecimento de que dados pessoais foram afetados (Res. 15/2024, arts. 6º e 9º; [canal da ANPD](https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis)); complemento em até 20 dias úteis (art. 6º, §3º). A VTX, como operador, entrega ao cliente os fatos técnicos: natureza e categoria dos dados, número de titulares, medidas antes e depois, causa, datas de ocorrência e de conhecimento (art. 6º, §2º).
4. Registrar **todo** incidente, comunicado ou não, por no mínimo cinco anos, com data, circunstâncias, dados, titulares, avaliação de risco, medidas e motivo de não comunicar (Res. 15/2024, art. 10).

### 2.6 Transferência internacional (art. 33; Resolução CD/ANPD nº 19/2024)
- Dado que sai do Brasil (Vercel/Supabase fora de `sa-east-1`, provedor de IA nos EUA, e-mail transacional) é transferência internacional. Precisa de **base legal** (art. 7º ou 11) **e** de um **mecanismo** (Res. 19/2024, Anexo I, art. 9º), limitado ao mínimo necessário.
- Mecanismos práticos: país ou organismo com adequação reconhecida pela ANPD (a União Europeia foi reconhecida pela Res. CD/ANPD nº 32/2026) ou **cláusulas-padrão contratuais** da ANPD, adotadas **integralmente e sem alteração** (Res. 19/2024, Anexo I, art. 16). Quem já usava cláusulas contratuais tinha 12 meses da publicação (23/08/2024) para incorporar as cláusulas-padrão (art. 2º, parágrafo único). Também valem, entre outras, as hipóteses do art. 33, IX (execução de contrato, obrigação legal, exercício de direitos).
- Técnico: preferir região São Paulo; listar no PRD cada fornecedor, país e mecanismo. Conferir se o DPA do fornecedor traz as cláusulas da ANPD é **A2** (dependência externa).

### 2.7 Uso de LLMs (liga com a VTX-150)
- Provedor de modelo é **operador** (e, em geral, transferência internacional). Mínimo no prompt: sem CPF, RG, dado de saúde ou de terceiros quando não for indispensável; trocar por ID ou placeholder antes de enviar e reidentificar só no servidor.
- Exigir do provedor, por contrato: não treinar com os dados, retenção curta ou zero, região e cláusulas (A2). BYOK: vale o contrato da conta de quem paga.
- Logs, traces e evals: sem dado pessoal real; evals só com sintético. Tool que grava dado pessoal passa pela confirmação humana do harness do template.
- Saída do modelo que decide algo sobre a pessoa: guardar insumo e versão para revisão (art. 20).
- O checklist por provedor, a regra de minimização e a retenção zero ficam na **VTX-150** (`knowledge/conformidade/ia-privacidade.md`, a criar), que depende desta VTX-031 e da VTX-148.

## 3. Exemplo: checklist aplicado ao PRD do med-hub

Fonte: PRD do med-hub, seção 8 (`docs/produto/PRD.md` no repositório privado `SamAlencar/4medco-med-hub`) (`docs/produto/PRD.md` no repositório privado `SamAlencar/4medco-med-hub`). Papéis propostos: 4med.co controladora; VTX operadora (desenvolve e opera); Supabase, Vercel, gateway, e-mail e provedor de IA operadores. Parceiros contábil e jurídico têm deveres profissionais próprios e **podem ser controladores**, não operadores como o PRD supõe: decisão jurídica `[A CONFIRMAR]` (A2). O piloto roda só com dados sintéticos (plano (`docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub`)).

| Dado (PRD §8) | Base legal (PRD) | Conferido | Retenção / eliminação | Lacuna técnica ou decisão |
|---|---|---|---|---|
| Nome, CPF, e-mail, telefone, endereço | Execução de contrato (art. 7º, V) | ok, art. 7º, V | Enquanto a assinatura durar; depois, eliminar salvo obrigação legal (art. 16, I) `[A CONFIRMAR prazo]` | CPF fora de log e de prompt; mascarar na UI de parceiro |
| CRM/UF, especialidade, diploma | Contrato (art. 7º, V) e obrigação legal (art. 7º, II) | ok; a obrigação legal citada precisa da norma `[A CONFIRMAR]` | Idem | Diploma em Storage privado, URL assinada |
| RG, comprovante de endereço | Contrato (art. 7º, V) | ok | Eliminar após abrir a PJ, se o contador não precisar guardar `[A CONFIRMAR]` | Job de expurgo com teste |
| Faturamento, plantões, notas, guias, pró-labore | Contrato (art. 7º, V) e obrigação legal (art. 7º, II) | ok | Prazo fiscal do contador `[A CONFIRMAR]` | Dado financeiro: incidente tende a ser relevante (Res. 15/2024, art. 5º, III) |
| Contratos e pedidos jurídicos | Contrato (art. 7º, V) | ok | `[A CONFIRMAR]` com o advogado | Sigilo profissional (Res. 15/2024, art. 5º, V); RLS: só o parceiro jurídico do cliente |
| Conversas do chat | Contrato (art. 7º, V); legítimo interesse (art. 7º, IX) para melhoria | ok; legítimo interesse exige mínimo necessário, transparência e teste de balanceamento registrado (art. 10; art. 37) | **Falta prazo no PRD**: propor expurgo (ex.: 12 meses) como A2 | Provedor de IA: VTX-150; não treinar; minimização; transferência internacional |
| Dados de pagamento | Contrato (art. 7º, V) | ok | Gateway guarda; plataforma não guarda cartão | Webhook sem PII em log |
| Log de acesso | Obrigação legal (Marco Civil, art. 15: 6 meses) | ok, art. 15 conferido | Mínimo de 6 meses, sob sigilo | Log de acesso separado do de aplicação; sem CPF |
| Dados de saúde de pacientes | Não é finalidade; se vierem por engano, art. 11, II, "d" e "f" `[A CONFIRMAR]` | alíneas existem; a "f" exige procedimento por profissional ou serviço de saúde, aplicabilidade é jurídica | Eliminar ao detectar, salvo se o pedido jurídico exigir | Assistente pede para não enviar; não mandar anexos ao LLM sem filtro; é o único dado sensível previsto |

Outras lacunas do med-hub (para o PRD, não bloqueiam o piloto sintético):
- **Retenção por dado** não consta no PRD: acrescentar a coluna (decisão A2).
- **Encarregado**: o PRD prevê nomear antes do lançamento; manter, porque IA pode tornar o tratamento de alto risco e afastar a dispensa do pequeno porte (Res. 2/2022, arts. 3º, I, 4º e 11).
- **Direitos do titular**: o PRD fixa 15 dias; a lei pede formato simplificado imediato e declaração completa em até 15 dias (art. 19). Prever "exportar" e "excluir conta" no backlog do produto.
- **Região e transferência**: Supabase `sa-east-1` `[A CONFIRMAR]`; provedor de IA e e-mail com cláusulas-padrão da ANPD (Res. 19/2024) é A2.
- **Incidente**: plano de três dias úteis e registro de cinco anos no runbook do repositório do produto.

## 4. Checklist por projeto

Copiar para o plano do projeto (repositório do cliente). Itens com dado pessoal novo, fornecedor novo, prazo de retenção ou comunicação de incidente são **A2**.

- [ ] Tabela de dados no PRD: dado, titular, finalidade, base legal (art. 7º ou 11), compartilhamento, retenção
- [ ] Dado sensível, de criança/adolescente ou IA marcado; RIPD previsto se alto risco
- [ ] Papéis definidos por escrito: controlador, operadores, encarregado e canal publicado
- [ ] RLS em toda tabela com dado de cliente e teste de isolamento com dois usuários no CI
- [ ] `service_role` só no servidor; gitleaks no CI; dev só com dados sintéticos
- [ ] Logs, traces, prompts e evals sem CPF nem dado pessoal (redator no logger); auditoria por ID
- [ ] "Exportar meus dados" e "excluir conta" implementados e testados; propagação aos operadores
- [ ] Expurgo agendado por prazo de retenção, com teste; log de acesso guardado 6 meses
- [ ] Fornecedores listados com país e mecanismo de transferência (adequação ou cláusulas-padrão)
- [ ] LLM: minimização, sem treino, retenção do provedor conhecida (checklist da VTX-150)
- [ ] Plano de incidente no runbook: avaliar risco, aviso ao controlador, três dias úteis, registro de cinco anos
- [ ] Decisões jurídicas pedidas ao Samuel (A2) com evidência da resposta

## 5. Fontes

Conferidas em 05/12/2026.

- Brasil. Lei 13.709/2018 (LGPD), texto compilado: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm (arts. 5º, 7º, 10, 11, 12, 14 a 20, 33, 37 a 39, 41, 42, 46 a 49, 52 e 55-A)
- Brasil. Lei 12.965/2014 (Marco Civil da Internet), art. 15: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm
- ANPD, regulamentações vigentes (lista das Res. 2/2022, 15/2024, 18/2024, 19/2024 e 32/2026): https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd
- ANPD, Res. CD/ANPD nº 15/2024 (comunicação de incidente): orientações e canal: https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis (a lista de regulamentações acima aponta para o texto no DOU em in.gov.br, que não respondeu à conferência automática em 05/12/2026: [A CONFIRMAR] o texto integral antes de citar artigo)
- ANPD, Res. CD/ANPD nº 19/2024 (transferência internacional e cláusulas-padrão): https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-19-de-23-de-agosto-de-2024 · visão geral: https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados
- ANPD, Res. CD/ANPD nº 2/2022 (agentes de pequeno porte, alto risco, encarregado): https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-2-de-27-de-janeiro-de-2022
- Não conferidos artigo a artigo (citar só depois de ler): Res. CD/ANPD nº 18/2024 (encarregado) e nº 4/2023 (dosimetria de sanções).
