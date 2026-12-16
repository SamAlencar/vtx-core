# PRD: plataforma-projetos (nome provisório)

> VTX-050 · Fase F8 (piloto) · Definição, triagem do tipo e PRD.
> Estado: **proposta aguardando aprovação de escopo e corte do MVP pelo
> Samuel** — portão da etapa 1 do fluxo
> [sistema-web-saas](../../../../knowledge/processos/fluxos/sistema-web-saas.md)
> (VTX-067). Nada aqui autoriza custo, publicação, dado pessoal real ou a
> execução do piloto (VTX-051, que segue `aguardando`).

## 1. Definição do projeto

Plataforma de projetos de engenharia/arquitetura: ambiente BIM/IFC flexível
onde projetistas projetam com as ferramentas de IA da Tekto, colaboram e
versionam o modelo — um "GitHub de projetos" (briefing de 31/10/2026;
entrevista do cliente VTX-084 na mesma data; decisão de construir em
paralelo ao med-hub em 20/10/2026). É o projeto piloto que valida a VTX
construindo um produto SaaS de ponta a ponta; as capacidades que faltavam
viraram a fase F13 (VTX-143..165, ver
[lacunas-vtx.md](../lacunas-vtx.md)).

Divisão acordada com a Tekto: Tekto = conhecimento de engenharia (funções,
cálculo, normas); VTX = plataforma. A plataforma **consome** os repositórios
tek por interface, não copia código; licenças tek ainda não informadas no
insumo de 31/10/2026, portanto nenhum embutimento ou cópia antes de
confirmar licença (inventário VTX-164:
[tekto-ferramentas.md](../../conhecimento/tekto-ferramentas.md)).

## 2. Triagem do tipo (guia VTX-066)

Ficha completa em [`../../ficha.yaml`](../../ficha.yaml). As 6 perguntas de
decisão do guia, na ordem:

| # | Pergunta | Resposta | Por quê |
|---|---|---|---|
| 1 | Já existe sistema em produção a alterar? | Não | Projeto novo; o repositório `SamAlencar/plataforma-projetos` guarda ideação/contexto, não um sistema em produção a manter. |
| 2 | Objetivo é validar ideia antes de investir (prazo fixo, escopo variável)? | Não como fluxo principal | É piloto da VTX, mas sem prazo fixo nem verba de teste declarados; a decisão de 11/12/2026 foi "começar o piloto agora", levantando o adiamento. O corte enxuto entra como MVP dentro do fluxo SaaS, não como PoC descartável. |
| 3 | Entrega principal é app instalado no celular? | Não | Ambiente de trabalho BIM no navegador. |
| 4 | Sem interface própria (só troca de dados)? | Não | Há interface própria de projeto/colaboração. |
| 5 | Majoritariamente conteúdo e divulgação? | Não | Regra de negócio central: modelo, versões, colaboração, IA. |
| 6 | Entrega principal é agente de IA / IA embutida? | Não como principal | A IA é capacidade embutida (ferramentas Tekto, modelagem assistida), não o produto inteiro; entra como módulo obrigatório. |

**Classificação: fluxo principal `sistema-web-saas` (VTX-067) + módulo
obrigatório `agente-ia` (VTX-198)** — módulo de IA não conta no limite de 2
módulos híbridos do guia. Sinais que confirmam SaaS: login, vários usuários
e clientes (tenants), assinatura/planos e créditos (VTX-149, VTX-155),
operação contínua.

Incerteza: requisitos **média** (briefing e entrevista existem; corte do MVP
ainda não aprovado), tecnologia **alta** (IFC no navegador VTX-144 parcial,
diff/merge de IFC VTX-151/152, desempenho 3D). As duas não são altas ao
mesmo tempo, então o guia não impõe começar como MVP/PoC; o risco
tecnológico é tratado com as PoCs nomeadas da F13 antes de prometer o
incremento correspondente.

Riscos de escalonamento (SOP): LGPD (contas/dados de usuários), pagamento
(assinaturas), custo recorrente (hospedagem/armazenamento) — todos com
portão do Samuel no fluxo VTX-067 (§3) e fora do escopo desta tarefa.

## 3. Problema e usuário

Projetistas trocam arquivos IFC por canais sem histórico confiável: não há
versão canônica do modelo, diff semântico entre revisões, comentários
ancorados em objetos nem registro auditável de mudanças propostas por IA.
Ferramentas de cálculo/conhecimento (Tekto) existem isoladas, sem um
ambiente que as conecte ao modelo versionado.

Usuário principal: projetista de engenharia/arquitetura que produz e revisa
modelos IFC em equipe. Usuários secundários: revisor/coordenador BIM
(comenta, aprova), administrador do tenant (membros, papéis, plano).

## 4. Objetivos e métricas (propostas, sem meta inventada)

1. Um modelo IFC tem histórico de versões com autoria, diff semântico e
   comentários ancorados (BCF) — verificável por teste sobre arquivos
   sintéticos, sem dado real.
2. Mudanças propostas pela IA só entram no modelo após aprovação humana
   registrada (cartão de proposta auditado, desenho herdado do tek-studio).
3. Cálculo Tekto é consumido por interface (MCP) com unidades validadas na
   borda e registro de pedido/resposta/versão do modelo.
4. Isolamento entre tenants é provado por teste (nenhuma consulta cruza
   `tenant_id`), antes de qualquer usuário real.

Metas numéricas de adoção/receita **não** são definidas aqui: dependem do
programa alpha (VTX-161, aguardando) e de decisão comercial do Samuel.

## 5. Escopo do MVP proposto (aguarda aprovação do Samuel)

Dentro (fatias verticais, na ordem das dependências F13):

- Conta, tenant, papéis e convites (VTX-156) com isolamento testado.
- Upload de IFC preservando o original, com identificação de
  esquema/formato/unidades e validações separadas (sintática, IDS,
  geométrica) conforme [bim-ifc.md](../../conhecimento/bim-ifc.md) §7.
- Visualização do modelo no navegador (VTX-144) — só após a execução real
  no navegador fechar a parcial nomeada dessa tarefa.
- Versionamento: versões, diff semântico por GlobalId e comentários BCF
  (VTX-151, VTX-157); merge assistido só com a PoC VTX-152 evidenciada.
- IA embutida: funções de domínio (VTX-146) sobre o harness (VTX-148),
  proposta de mudança com aprovação humana, créditos/BYOK (VTX-149) e
  privacidade em IA (VTX-150). Provedor real de LLM é decisão A2.
- Quantitativos e memoriais a partir de propriedades verificadas
  (VTX-159), sem inferir dimensão ausente.
- Planos/créditos em modo de teste (VTX-155); gateway, conta e modo live
  são do Samuel.

Fora do MVP: app mobile, portfólio público/SEO (VTX-158), termos/LGPD
publicados (VTX-160, exige Samuel), alpha com projetistas reais (VTX-161),
fine-tuning (VTX-162), preços/4D, edição paramétrica completa no navegador,
importação DWG/DXF além do que a VTX-153 evidenciar.

## 6. Histórias de usuário (MoSCoW)

Must:

- Como projetista, envio um IFC e vejo esquema, unidades e resultado das
  validações, com o arquivo original preservado.
- Como projetista, vejo o histórico de versões do modelo e o diff semântico
  entre duas versões (objetos por GlobalId, casos de GUID perdido explícitos).
- Como revisor, comento ancorado num objeto (BCF) e o autor é notificado;
  posso reabrir um tópico resolvido.
- Como projetista, peço uma alteração à IA e ela vira cartão de proposta;
  nada muda no modelo sem minha aprovação registrada.
- Como administrador, convido membros com papéis e nenhum dado do meu
  tenant aparece para outro tenant.

Should:

- Como projetista, chamo um cálculo tek-calc a partir do modelo e recebo o
  resultado com unidades, registrado junto à versão do modelo.
- Como projetista, gero quantitativos/memorial só de propriedades
  verificadas, com a origem de cada número rastreável.

Could:

- Como projetista, consulto norma/modelo do tek-docs com citação da fonte,
  sem reprodução de texto de norma (depende do pipeline de indexação).

Won't (nesta versão): os itens "fora do MVP" da seção 5.

## 7. Requisitos não funcionais

- **Isolamento multi-tenant:** `tenant_id` em toda tabela e consulta;
  teste negativo de cruzamento obrigatório (fluxo VTX-067 §4).
- **Integridade do modelo:** original imutável; entidades/propriedades
  desconhecidas nunca descartadas em importação/exportação; GlobalId como
  correspondência, com reconciliação explícita quando instável.
- **Segurança:** OWASP ASVS nível 1–2 nas jornadas críticas antes de
  lançamento (etapa 6 do fluxo); segredos só nos cofres decididos
  (`.env` local fora do Git, GitHub Secrets, Bitwarden).
- **Privacidade/LGPD:** minimização, base legal e retenção definidos com
  Segurança e aprovados pelo Samuel antes de dado pessoal real (VTX-160);
  em IA, política fail-closed da VTX-150 (sem treino, ZDR quando aplicável).
- **Desempenho:** orçamento de carga/visualização definido pela PoC
  VTX-152 com modelo sintético nomeado — sem número prometido antes da
  medição.
- **Acessibilidade:** WCAG 2.2 AA nas jornadas principais (etapa 2).
- **Custo:** só ferramentas grátis/open-source com licença e pin; qualquer
  custo recorrente é portão do Samuel.

## 8. Dependências e estado (conferido em 2026-12-16)

Dependências da VTX-050 (VTX-066..072, fluxos de triagem) concluídas —
registro no diário de 2026-12-11 e em
[decisões de 11/12](../../../../docs/decisoes/2026-12-11-decisoes-samuel.md).
Capacidades F13 que o MVP consome têm estados próprios no backlog (ex.:
VTX-144 e VTX-154 parciais nomeadas; VTX-152 aguardando VTX-144; VTX-158,
160, 161, 162 aguardando liberação) — este PRD não promove nenhuma delas.
A execução do piloto (VTX-051) e a validação (VTX-052) seguem `aguardando`:
dependem deste PRD aprovado e das capacidades centrais.

## 9. Riscos e dúvidas em aberto

- Diff/merge de IFC pode não fechar com desempenho aceitável → PoC VTX-152
  decide o corte antes da promessa; alternativa é versionamento sem merge
  assistido no MVP.
- Licenças tek não informadas → consumo por interface apenas; cópia ou
  embutimento bloqueados até confirmar.
- Nome definitivo do projeto ainda provisório → decisão do Samuel, sem
  bloquear o PRD.
- Provedor de LLM, hospedagem e gateway: escolhas com custo/A2, fora daqui.

## 10. Decisão pendente do Samuel (portão da etapa 1)

O que é: aprovar (ou ajustar) o escopo e o corte do MVP das seções 5–6 e
confirmar a classificação SaaS + módulo de IA da seção 2. Por que agora: sem
isso a classificação não fica firme (guia VTX-066) e a VTX-051 não pode ser
despachada. Opções:

- **A) Aprovar como proposto** — VTX-050 fecha; VTX-051 continua aguardando
  as capacidades F13 centrais, sem custo nem publicação automáticos.
- **B) Aprovar com corte menor** (ex.: sem IA embutida no MVP) — o PRD é
  ajustado e a VTX-050 fecha com o corte registrado.
- **C) Não aprovar agora** — VTX-050 volta a `aguardando` com o motivo;
  nada é executado.

Recomendação do produtor: **A**, porque o corte já exclui tudo que exige
custo, dado real ou liberação pendente, e cada fatia depende de capacidade
F13 com evidência própria. Custo de aprovar: nenhum imediato; reversível
antes da VTX-051.
