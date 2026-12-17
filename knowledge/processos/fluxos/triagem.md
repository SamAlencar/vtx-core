# Guia de classificação e triagem de projetos

> VTX-066 · Fase F1 · Base de Conhecimento. Detalha a **etapa 0 (Triagem)** do [SOP entre agentes](../fluxo-entre-agentes.md): como o Orquestrador identifica o tipo de projeto, escolhe o fluxo e combina fluxos em projetos híbridos.

## 1. Conceitos
- **Tipo de projeto:** categoria que define o fluxo a seguir (etapas, papéis, portões). A VTX trabalha com 7 tipos, cada um com seu documento em `knowledge/processos/fluxos/`.
- **Ficha do projeto:** artefato de saída da triagem (modelo na seção 5). É a entrada da [entrevista de descoberta](entrevista-cliente.md) (VTX-084) e, por ela, do agente de Produto: a entrevista usa a ficha e **não refaz a classificação** (contrato na seção 8).
- **Classificação provisória:** o tipo e os módulos valem como hipótese de trabalho até a descoberta confirmar os sinais. Triagem não aprova escopo nem promete preço, prazo ou data (seção 8).
- **Fluxo principal e módulos:** projeto híbrido segue **um** fluxo principal e incorpora etapas de outros fluxos como módulos, nunca dois fluxos completos em paralelo.
- **Incerteza:** quanto menos claros forem o problema e a solução, mais curto deve ser o ciclo e mais cedo deve vir a validação (Cynefin; Stacey). Por isso a triagem também avalia incerteza, não só a tecnologia.
- **Adaptação (tailoring):** o PMBOK 7 recomenda escolher a abordagem de desenvolvimento pelo contexto do projeto. A triagem é esse momento.

## 2. Os 7 tipos

| Tipo | Sinais no pedido | Fluxo |
|---|---|---|
| Sistema web / SaaS | login, painel, cadastros, vários usuários ou clientes, assinatura | `sistema-web-saas.md` (VTX-067) |
| App mobile | "app", loja (Play/App Store), câmera, GPS, notificação push, uso offline | `app-mobile.md` (VTX-068) |
| API e integrações | "integrar com", ERP, gateway de pagamento, webhook, sem tela própria | `api-integracoes.md` (VTX-069) |
| Site / landing page | divulgação, SEO, formulário de contato, conteúdo mais que lógica | `site-landing-page.md` (VTX-070) |
| Manutenção e evolução | sistema já existe, bug, lentidão, "adicionar função", código de terceiros | `manutencao-evolucao.md` (VTX-071) |
| MVP / prova de conceito | "testar a ideia", prazo curto, verba limitada, "ver se dá certo" | `mvp-poc.md` (VTX-072) |
| Agente de IA ou IA embutida | assistente, "agente", tool-calling, RAG, o modelo executa uma tarefa no produto | `agente-ia.md` (VTX-198) |

A stack típica de cada tipo está na [matriz ferramenta × fluxo](../../ferramentas/README.md#matriz).

## 3. Metodologia (passo a passo)
1. **Ler o pedido e extrair só o necessário para classificar:** objetivo de negócio, usuário principal, plataformas, integrações e se existe código prévio. Prazo e orçamento citados pelo cliente entram na ficha como **hipótese declarada pelo cliente**, nunca como proposta, estimativa ou compromisso da VTX. Não coletar nem registrar dado pessoal além do mínimo da seção 9.
2. **Responder às 6 perguntas de decisão, nesta ordem** (a primeira resposta "sim" define o fluxo principal):
   1. Já existe um sistema em produção que será alterado? → **Manutenção e evolução**
   2. O objetivo é validar uma ideia antes de investir (prazo fixo, escopo variável)? → **MVP / PoC**
   3. A entrega principal é um app instalado no celular? → **App mobile**
   4. A entrega não tem interface própria (só troca de dados entre sistemas)? → **API e integrações**
   5. É majoritariamente conteúdo e divulgação, com pouca regra de negócio? → **Site / landing page**
   6. A entrega principal é um agente de IA ou uma IA embutida (assistente, tool-calling, RAG)? → **Agente de IA ou IA embutida**
   - Nenhuma das anteriores → **Sistema web / SaaS**
3. **Listar módulos híbridos:** para cada parte que não pertence ao fluxo principal, anexar as etapas do fluxo correspondente (seção 4).
4. **Classificar incerteza** (baixa / média / alta) em requisitos e em tecnologia. Se as duas forem altas, propor começar como MVP/PoC.
5. **Avaliar riscos de escalonamento** do SOP: dado pessoal (LGPD), pagamento, serviço pago novo, prazo crítico.
6. **Preencher a ficha** (seção 5) com os sinais que sustentam a classificação, as respostas às 6 perguntas, incerteza, riscos e dúvidas com dono. Enviar ao Samuel e entregar à entrevista de descoberta: ficha completa é o que satisfaz o portão de entrada (P0) da entrevista, sem duplicar os portões dela.
7. **Reclassificar quando os sinais mudarem** (ex.: MVP aprovado vira produto, ou a entrevista revela sistema existente): seguir a regra da seção 8, com evidência registrada na própria ficha, sem apagar o histórico.

## 4. Projetos híbridos
Regras:
- **Um fluxo principal** dita etapas, ritmo e portões de aprovação; módulos acrescentam etapas, artefatos e papéis.
- **Contrato primeiro:** quando houver app + backend ou sistema + integração, o contrato da API (ex.: OpenAPI) é o primeiro artefato da arquitetura, para os times trabalharem em paralelo.
- **Portões somam:** vale o portão mais rigoroso entre os fluxos envolvidos (ex.: publicação em loja de apps exige aprovação do Samuel mesmo que o principal seja SaaS).
- **Máximo de 2 módulos.** Acima disso, dividir em subprojetos com fichas próprias.
- **IA é módulo obrigatório:** sempre que a entrega usar um modelo de IA (assistente, agente, RAG, classificação, extração ou geração), o fluxo [agente-ia.md](agente-ia.md) entra como módulo, qualquer que seja o fluxo principal (manutenção, API, MVP, site ou SaaS). Se o principal já for agente de IA, as quatro peças entram pelo próprio fluxo, não como módulo extra. Esse módulo é requisito técnico e **não conta** no limite de 2 módulos acima.

| Combinação comum | Principal | Módulos |
|---|---|---|
| SaaS com app para clientes | Sistema web / SaaS | App mobile |
| App que consome sistema existente | App mobile | Manutenção (backend atual) + API |
| Site institucional com área do cliente | Sistema web / SaaS | Site / landing page |
| Teste de app antes do produto | MVP / PoC | App mobile |
| Nova integração em sistema antigo | Manutenção e evolução | API e integrações |
| Sistema web com assistente ou agente embutido | Sistema web / SaaS | Agente de IA |

## 5. Modelo da ficha do projeto
```yaml
projeto: "nome-curto"
estado: "provisoria"                 # provisoria | confirmada_na_descoberta | reclassificada
pedido: "resumo em 1–2 frases, sem dado pessoal desnecessário"
objetivo_negocio: ""
usuario_principal: ""
tipo_principal: "sistema-web-saas"   # um dos 7 tipos
modulos: []                          # ex.: ["app-mobile"]; módulo de IA obrigatório não conta no limite
sinais_evidencia: []                 # sinais observados que sustentam tipo e módulos
perguntas_decisao: []                # respostas às 6 perguntas, na ordem
incerteza: {requisitos: "media", tecnologia: "baixa"}
restricoes: {prazo_hipotese_cliente: "", orcamento_hipotese_cliente: "", stack_obrigatoria: ""}
integracoes: []
codigo_existente: false
riscos_escalonar: []                 # só a categoria, ex.: ["LGPD", "pagamento"], sem o dado em si
hipoteses_lacunas: []                # cada uma com dono e forma de validação na descoberta
duvidas_para_samuel: []
reclassificacoes: []                 # histórico: data, de/para, evidência e quem decidiu
registro_dados: {consentimento: "", minimizacao: "só o necessário para classificar"}
```

## 6. Exemplos
- **"Quero um sistema de agendamento para minha clínica, com app para os pacientes."** Não há sistema existente; não é teste de ideia; a entrega central é o sistema de gestão. Principal: **Sistema web / SaaS**; módulo: **App mobile**; risco: dados de saúde (LGPD), escalar ao Samuel.
- **"Nosso ERP precisa enviar pedidos para o Mercado Livre."** Sem tela própria, ERP de terceiro. Principal: **API e integrações**.
- **"Tenho uma verba limitada e poucas semanas para ver se um app de caronas funciona."** (exemplo sintético; valores e prazos citados seriam hipótese do cliente, não promessa da VTX). Prazo fixo e validação. Principal: **MVP / PoC**; módulo: **App mobile**.
- **"O site da loja ficou lento e queremos um blog."** Já está em produção. Principal: **Manutenção e evolução**; módulo: **Site / landing page**.
- **"Quero um assistente que preencha o rascunho do laudo para o profissional revisar."** A entrega principal é o agente, não o cadastro. Principal: **Agente de IA ou IA embutida**; risco: dado de saúde (LGPD), escalar ao Samuel.

## 7. Checklist da triagem
- [ ] Objetivo de negócio e usuário principal identificados
- [ ] As 6 perguntas respondidas na ordem; fluxo principal definido e sinais registrados na ficha
- [ ] No máximo 2 módulos híbridos (o módulo de IA, quando obrigatório, não conta nesse limite); se mais, projeto dividido
- [ ] Incerteza classificada; MVP considerado se ambas forem altas
- [ ] Riscos de escalonamento (LGPD, pagamento, custo, prazo) listados só pela categoria
- [ ] Prazo/orçamento registrados só como hipótese do cliente; nenhum compromisso assumido
- [ ] Consentimento e minimização da seção 9 respeitados no registro
- [ ] Ficha salva em `projects/<projeto>/ficha.yaml`, enviada ao Samuel e entregue à entrevista
- [ ] Dúvidas e lacunas registradas com dono, nada adivinhado

## 8. Contrato com a entrevista, portões e reclassificação
- **Saída da triagem (entrada da entrevista):** a ficha completa da seção 5, com tipo principal, módulos, sinais, incerteza, restrições conhecidas, riscos e lacunas. A entrevista (VTX-084) usa a ficha para cortar blocos já respondidos e adaptar o roteiro; dúvida de classificação volta ao Orquestrador, não vira pergunta solta ao cliente nem reclassificação informal na sessão.
- **Portão da triagem:** o Orquestrador classifica e registra; o Samuel recebe a ficha e decide se a descoberta segue, sobretudo com risco escalonado (LGPD, pagamento, custo novo, prazo crítico). Com risco escalonado, a descoberta só segue após a ciência do Samuel; sem essa ciência, não há compromisso com o cliente nem avanço sobre o risco. Os portões seguintes (P0–P3) são da entrevista e não se duplicam aqui: a triagem só entrega o que o P0 exige.
- **O que a triagem nunca promete:** preço, prazo, escopo fechado, tecnologia ou data de entrega. Estimativa informal, faixa de preço ou prazo provável passados ao cliente também são promessa para este portão. Classificar não é propor: proposta comercial, custo novo e qualquer compromisso são decisão do Samuel, fora da triagem. Se o cliente pedir compromisso já no pedido, registrar o pedido na ficha e escalar, sem responder em nome da VTX.
- **Reclassificação:** quando evidência nova mudar os sinais (na entrevista ou durante o projeto), o Produto registra a evidência e o Orquestrador decide a reclassificação **na mesma ficha**, acrescentando uma entrada em `reclassificacoes` (data, de/para, evidência, quem decidiu) e atualizando tipo, módulos, incerteza e riscos — nunca apagando a classificação anterior nem abrindo ficha paralela. Portões dos fluxos envolvidos são reavaliados e vale o mais rigoroso. Reclassificação antes do PRD segue o fluxo novo; se vier depois da validação do cliente ou do P3 da entrevista, briefing e ficha passam por nova validação do cliente e novo P3 antes do PRD, conforme o contrato da entrevista. Samuel e cliente são informados quando a mudança afetar hipóteses já apresentadas, sem que isso vire promessa nova. Reclassificação que cria risco escalonado novo (LGPD, pagamento, custo novo, prazo crítico) volta ao portão da triagem: ciência do Samuel antes de a descoberta seguir sobre esse risco.
- **Critérios de conclusão da triagem:** ficha completa e salva, classificação provisória com sinais, riscos e lacunas nomeados, nenhum compromisso assumido e entrega à entrevista feita — ou bloqueio nomeado com dono (ex.: risco aguardando decisão do Samuel). Faltando qualquer item, a entrevista não começa sobre premissa não nomeada.

## 9. Consentimento e minimização no registro
- **Finalidade e mínimo:** a triagem registra só o necessário para classificar e preparar a descoberta. Antes de guardar notas do pedido, dizer ao cliente a finalidade (classificação e briefing da descoberta), o que será guardado, quem acessa e por quanto tempo, e obter **consentimento explícito** para esse registro. Silêncio, ausência de resposta ou consentimento presumido não são consentimento, e o consentimento vale só para esta finalidade e este projeto: não se reaproveita de outra finalidade, projeto ou contexto, nem autoriza registrar o que nunca entra na ficha ou dado de terceiros. Quem consente é o titular ou interlocutor com autoridade pelo cliente; relato de terceiro não prova consentimento. Sem consentimento, só notas mínimas internas sem dado pessoal, e a classificação segue provisória com a lacuna nomeada.
- **O que nunca entra na ficha:** documento, contato pessoal, dado de saúde, dado financeiro ou dado de terceiros. Risco de LGPD se registra só pela categoria (ex.: "dados de saúde"), nunca com o dado em si. Nenhum dado real de cliente em repositório público ou em exemplo deste guia; ficha com dado real só em repositório privado ou de acesso controlado (público: no máximo síntese anonimizada e não reidentificável).
- **Gravação e ferramenta externa:** triagem não grava nem transcreve por padrão. Se houver conversa gravada, transcrita ou enviada a ferramenta externa de transcrição/IA, vale a regra da entrevista: só com permissão específica e ferramenta já aprovada, nunca por padrão. Se houver terceiros na conversa, a permissão cobre todos os presentes ou não se grava nem se registra dado deles.
- **Revogação, retenção e descarte:** o consentimento pode ser revogado a qualquer momento: para o registro futuro e o material já guardado é descartado conforme o combinado e a política de privacidade aplicável. Retenção segue o combinado com o cliente, nunca o padrão silencioso de guardar tudo para sempre.

## Recursos por papel
Este fluxo ainda não escolhe stack. Depois do tipo definido, consultar o [registro](../../ferramentas/recursos.yaml) e as seções “Recursos por papel” em [Orquestrador](../../../agents/orquestrador.md). Não adotar ferramenta na entrevista ou na triagem.

## Fontes
- Snowden, D. & Boone, M., *A Leader's Framework for Decision Making*, Harvard Business Review (2007): https://hbr.org/2007/11/a-leaders-framework-for-decision-making
- Stacey, R., *Strategic Management and Organisational Dynamics* (matriz de concordância × certeza).
- PMI, *PMBOK Guide*, 7ª ed. (2021), domínio "Abordagem de desenvolvimento e ciclo de vida" e adaptação: https://www.pmi.org/standards/pmbok
- ISO/IEC/IEEE 12207:2017, processos do ciclo de vida de software: https://www.iso.org/standard/63712.html
- Ries, E., *The Lean Startup* — MVP e ciclo construir-medir-aprender: https://theleanstartup.com/principles
- Singer, R., *Shape Up* (Basecamp) — prazo fixo, escopo variável: https://basecamp.com/shapeup
