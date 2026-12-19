# Programa alpha com 5 a 10 projetistas (VTX-161)

> **Estado: preparação completa, programa NÃO ativado.** Este documento é o
> pacote executável de preparação da VTX-161 (F13, Validação): critérios de
> seleção, fluxo de recrutamento, convite modelo, termo de teste modelo,
> roteiro de sessões, planilha de métricas modelo e checklist de ativação.
> Nenhum projetista foi convidado, nenhum dado real foi coletado e nenhuma
> promessa comercial foi feita. A ativação depende de decisão do Samuel e da
> validação comercial (ver seção 9); até lá a VTX-161 segue `aguardando` no
> backlog, adiada até 3 clientes pagantes, como registrado no mestre.

## 1. Objetivo e hipóteses

Validar, com 5 a 10 projetistas reais em uso controlado, se a plataforma
reduz o tempo de tarefas de modelagem/extração e se o contratante usa e
colabora no resultado — antes de investir em lançamento. Hipóteses a testar
(cada uma com métrica na seção 7):

- **H1 (tempo):** a mesma tarefa leva menos tempo com IA do que sem IA, sem
  perda de qualidade percebida pelo projetista.
- **H2 (uso pelo contratante):** o contratante abre, comenta ou aprova o
  resultado na plataforma, em vez de voltar ao canal antigo (e-mail/planilha).
- **H3 (colaboração):** projetista e contratante trocam pelo menos um ciclo
  de comentário e revisão dentro da plataforma por projeto alpha.
- **H4 (disposição):** ao fim, o projetista declara se pagaria/continuaria e
  por quê; elogio sem compromisso não conta como evidência (regra do
  [fluxo de entrevista](fluxos/entrevista-cliente.md): fatos e compromissos
  valem mais que opinião).

Fora do alpha: cobrança, contrato comercial, suporte garantido, uso em
projeto com prazo crítico do participante e qualquer uso dos dados para
treino/fine-tuning (isso é a VTX-162, com consentimento próprio).

## 2. Critérios de seleção (5 a 10 participantes)

Inclusão (todos obrigatórios):

- Projetista atuante (arquitetura, estrutura, instalações ou afim) com pelo
  menos um projeto real em andamento ou recente para reproduzir tarefa.
- Aceita participar das sessões do roteiro (seção 6) e responder às métricas.
- Aceita usar apenas arquivos que pode compartilhar para teste e assinar o
  termo de teste (seção 5) antes de enviar qualquer arquivo.
- Tem contratante identificável disposto a olhar o resultado (para H2/H3) ou
  aceita simular esse papel com um colega nomeado.

Diversidade desejada na turma (não é cota rígida): pelo menos duas
disciplinas, portes diferentes (autônomo e escritório) e níveis diferentes
de familiaridade com BIM/IFC, para não validar só num perfil.

Exclusão: quem exige garantia comercial, SLA ou responsabilidade técnica da
VTX pelo projeto; quem só pode participar com dado sigiloso de terceiro sem
autorização; concorrente direto declarado. Seleção final é do Samuel
(decisão comercial, A2); agente só prepara a lista de critérios e a ficha.

Ficha de triagem (preencher por candidato, sem dado pessoal além do contato
que o Samuel já tiver): disciplina, porte, ferramenta atual, tipo de tarefa
que reproduziria, contratante disponível (sim/não), disponibilidade de
horário, critério atendido/não atendido e decisão do Samuel.

## 3. Fluxo de recrutamento

1. **Portão de ativação** (seção 9) aprovado pelo Samuel: gatilho comercial,
   termo revisado e canal de contato definidos. Sem isso, nada é enviado.
2. Samuel indica ou aprova a lista de candidatos; agente não aborda ninguém
   por conta própria nem compra lista de contatos.
3. Convite individual pelo modelo da seção 4, enviado pelo Samuel ou com
   aprovação expressa dele, um a um (sem disparo em massa).
4. Resposta positiva → ficha de triagem → seleção até fechar 5 a 10.
5. Termo de teste assinado antes de qualquer arquivo ou acesso.
6. Agendamento das sessões do roteiro; turma fechada registrada com códigos
   (`alpha-01`…`alpha-10`), sem nome de pessoa nas métricas.
7. Quem recusar ou desistir é registrado só como contagem e motivo genérico
   (sem tempo, sem interesse, outro), para medir a taxa de aceite.

## 4. Convite modelo (sintético, não enviar sem aprovação)

> Assunto: convite para testar [A CONFIRMAR: nome do produto] em fase alpha
>
> Olá, [A CONFIRMAR: nome]. Estamos preparando um teste fechado, com 5 a 10
> projetistas, de uma ferramenta que ajuda a [A CONFIRMAR: tarefa principal]
> a partir do modelo do projeto. O teste dura [A CONFIRMAR: duração] e pede
> [A CONFIRMAR: número] sessões curtas: reproduzir uma tarefa do seu jeito
> atual, repetir com a ferramenta e comentar o resultado com o contratante.
>
> É uma versão alpha: pode falhar, não substitui sua ferramenta atual e não
> deve ser usada em entrega com prazo crítico. Não há custo no período de
> teste e nenhuma obrigação de continuar depois. Seus arquivos só são usados
> para o teste, conforme o termo que enviamos antes de qualquer envio.
>
> Topa uma conversa de [A CONFIRMAR: minutos] para eu explicar e você
> decidir? Se não for o momento, sem problema — só me diga.

Regras do convite: nenhum preço, prazo de lançamento ou promessa de
resultado; nenhum nome de outro participante; campo `[A CONFIRMAR]` só é
preenchido com decisão do Samuel.

## 5. Termo de teste modelo (minuta, exige revisão)

Minuta de preparação, **não vigente e não assinável** neste estado. Antes de
uso real: revisão por advogado e aprovação do Samuel, alinhada às minutas da
VTX-160 (termos de uso, privacidade e mapa de dados, também preliminares) e
aos papéis administrativos da VTX-083. Cláusulas mínimas a cobrir:

- Objeto: acesso temporário e gratuito à versão alpha, só para teste.
- Responsabilidade: o projetista responde pelo projeto e pelas decisões
  técnicas; a IA é assistente de modelagem e extração de dados, não autora
  nem responsável técnica.
- Dados: arquivos do participante usados só para o teste; tratamento como
  dado pessoal quando identificável; retenção e exclusão ao fim
  `[A CONFIRMAR: prazo]`; sem uso para treino sem consentimento separado.
- Confidencialidade mútua sobre o que for compartilhado no teste.
- Feedback: a VTX pode usar sugestões e métricas agregadas/anonimizadas para
  melhorar o produto.
- Saída: qualquer parte pode encerrar a qualquer momento; acesso é revogado
  e os arquivos são excluídos conforme a cláusula de dados.
- Sem garantia: versão alpha, sem SLA, sem indenização por uso em produção.

## 6. Roteiro de sessões

| Sessão | Duração alvo | Conteúdo | Saída registrada |
|---|---|---|---|
| 0. Triagem | 15 min | ficha da seção 2, expectativas, termo explicado | ficha e decisão |
| 1. Linha de base | 45–60 min | participante executa a tarefa escolhida do jeito atual, cronometrado, sem ajuda | tempo sem IA, passos, atritos |
| 2. Com IA | 45–60 min | mesma tarefa (ou equivalente combinada) com a plataforma, cronometrado; observador não ajuda, só anota | tempo com IA, erros, retrabalho |
| 3. Contratante | 30 min | contratante abre o resultado, comenta e pede um ajuste; projetista responde na plataforma | uso e colaboração (H2/H3) |
| 4. Encerramento | 30 min | entrevista curta: o que funcionou, o que faltou, pagaria/continuaria e por quê | disposição (H4) e motivos |

Regras de condução: mesma tarefa ou equivalente declarada entre as sessões 1
e 2 (se não for equivalente, o par não entra na comparação de tempo);
cronômetro visível e combinado; observador registra fato, não opinião;
perguntas sobre comportamento passado, não sobre intenção futura elogiosa
(reuso do [fluxo de entrevista](fluxos/entrevista-cliente.md)); nenhuma
sessão usa arquivo que o participante não possa compartilhar.

## 7. Planilha de métricas modelo

Uma linha por participante e tarefa, identificado só por código. Exemplo
abaixo é **sintético** (`alpha-exemplo`), só para mostrar o formato; não é
medição real.

| Código | Disciplina | Tarefa | Tempo sem IA (min) | Tempo com IA (min) | Variação | Retrabalho (min) | Contratante usou? | Ciclos de comentário | Continuaria? |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| alpha-exemplo | estrutura | quantitativo de vigas | 60 | 35 | −42% | 10 | sim | 2 | sim, se exportar planilha |

Definições (reuso das regras de [métricas da software
house](metricas-software-house.md): fonte antes do número, ausência não é
zero):

- **Variação de tempo:** `(com IA − sem IA) / sem IA`, só em pares
  equivalentes; par não equivalente ou sessão faltante = **não medido**, com
  motivo, nunca zero nem média inventada.
- **Retrabalho:** minutos para corrigir saída da IA até o projetista aceitar.
- **Uso pelo contratante:** abriu e agiu (comentou, aprovou ou pediu ajuste)
  na plataforma; só abrir o link não conta.
- **Colaboração:** ciclos completos comentário → resposta/ajuste.
- **Disposição:** resposta literal resumida + compromisso concreto, se houver
  (ex.: aceita entrar na lista paga, indica colega); elogio genérico é
  registrado como elogio, não como disposição.
- **Consolidação:** mediana e faixa (mín–máx) por métrica, com n declarado;
  com 5 a 10 participantes não se publica média como se fosse estatística de
  mercado nem se extrapola para fora da turma.

## 8. Decisão de seguir, pivotar ou parar

Ao fim da turma, relatório curto com as métricas da seção 7 e recomendação;
a decisão é do Samuel. Critérios de leitura combinados antes da ativação
(valores finais são decisão dele, não deste documento):

- **Seguir:** H1 positiva na mediana sem retrabalho que anule o ganho, H2/H3
  presentes na maioria dos projetos e disposição concreta de parte da turma.
- **Pivotar:** tempo melhora mas contratante não usa (problema de
  colaboração/posicionamento) ou só uma disciplina se beneficia (estreitar o
  público).
- **Parar/pausar:** sem ganho de tempo, retrabalho alto ou nenhum compromisso
  concreto; registrar o aprendizado e não recrutar nova turma sem hipótese
  nova.

## 9. Checklist de ativação (portões e donos)

Enquanto a VTX-161 estiver `aguardando`, este documento não pode declarar
operação do programa, despacho de convite, recolhimento de dado de
participante, efeito do termo, preço ou promessa de resultado — o contrato em
`tests/test_vtx161_programa_alpha.py` recusa essa deriva de texto,
incluindo sinônimos de abertura do programa, contato já feito,
recolhimento de respostas, adesão ou consentimento já obtidos,
dispensa da aprovação do Samuel e valor ou promessa de ganho,
também estado em andamento/em curso, conversa já realizada com
projetistas, opiniões/relatos já recolhidos, aceites já obtidos,
dispensa de ouvir o Samuel e mensalidade/plano/custo com valor,
inclusive em inglês restante.
Ativação legítima muda status, mestre, diário e contrato no mesmo pacote,
com evidência da decisão do Samuel.

- [ ] Gatilho comercial decidido pelo Samuel (a tarefa está adiada até 3
      clientes pagantes; antecipar é decisão dele, registrada).
- [x] Dependência VTX-084 (fluxo de entrevista) concluída com evidência
      no mestre; o documento do fluxo é reusado aqui. Isso não ativa o
      programa: os demais portões desta lista seguem abertos.
- [ ] Termo de teste revisado por advogado e aprovado pelo Samuel, alinhado
      à VTX-160; encarregado de dados designado (VTX-083).
- [ ] Produto em estado testável por terceiros, com acesso controlado e
      exclusão de dados funcionando (não é escopo deste documento).
- [ ] Lista de candidatos aprovada pelo Samuel e convites aprovados um a um.
- [ ] Planilha de métricas criada a partir do modelo da seção 7, fora deste
      repositório público, sem nome de pessoa (só códigos `alpha-NN`).
- [ ] Critérios de seguir/pivotar/parar com valores fechados pelo Samuel
      antes da primeira sessão.

## Fontes e reuso

- Backlog mestre (`backlog/projeto.yaml`, VTX-161): recrutamento, termo de
  teste, roteiro, métricas (tempo com/sem IA, uso pelo contratante,
  colaboração) e decisão de seguir; aceite: roteiro e planilha de métricas.
- [Fluxo de entrevista com o cliente](fluxos/entrevista-cliente.md)
  (VTX-084): condução sem induzir, evidência por fato/compromisso.
- [Métricas da software house](metricas-software-house.md): fonte antes do
  número, ausência não é zero, métrica ligada a decisão.
- [Governança e aprovações](governanca-e-aprovacoes.md): contato comercial,
  dado pessoal e publicação são decisão do Samuel (A2).
- VTX-160 (minutas jurídicas preliminares) e VTX-083 (papéis
  administrativos): fronteira do termo de teste; nada aqui é parecer jurídico.
- VTX-162: captura para fine-tuning fica fora do alpha e exige consentimento
  próprio.
