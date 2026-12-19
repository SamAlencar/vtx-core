# Fluxo padrão no editor — pedido curto e aviso de aprovação

Decisão de Samuel em 2026-12-18 (VTX-309): o fluxo padrão é ele interagir
direto com um agente no Cursor ou no VS Code, com pedido curto em linguagem
natural, sem prompt detalhado e sem intermediário. O repositório carrega as
ressalvas, o que fazer durante e o que registrar depois. Prompt longo entregue
a Samuel é sintoma de repositório mal preparado; só vale como ponte temporária
nomeada, com a lacuna virando tarefa.

E o fluxo de aprovação é por aviso: Samuel é **avisado da necessidade de
aprovação**. Ele não vai atrás, não abre sessão por iniciativa própria nem
monta prompt: o agente prepara tudo, registra o pedido e Samuel recebe o aviso
com contexto, opções e recomendação. Ele decide e os agentes retomam sozinhos
citando o registro.

## Roteador de intenção (pedido curto)

Da frase curta sozinha, o agente classifica a intenção, descobre papel,
documentos obrigatórios e protocolo. Samuel nunca precisa citar arquivo,
tarefa, papel ou regra. Carregue só o contexto operacional da intenção;
histórico, evidência, backlog e templates ficam sob demanda.

| Pedido curto (exemplos) | Intenção | Papel e documentos | Protocolo |
|---|---|---|---|
| "quero aprovar o desenho…", "aprova essa tela" | aprovar desenho | Produto; concepção registrada do projeto, propostas, critérios de reprovação | sessão interativa no editor: mostrar a tela, ajustar em linguagem natural, recarregar, repetir até ele dizer aprovado; só então registrar a aprovação e liberar o redesenho |
| "executa a próxima tarefa", "faz a VTX-…" | executar tarefa | papel da tarefa em `agents/`; [cartão de partida](cartao-de-partida.md), `python scripts/pacote_contexto.py <id>` | pacote inteiro, testes e evidência; PR para revisão independente |
| "revisa esse PR" | revisar PR | Revisor; aceite da tarefa, HEAD exata, checks | corrigir o PR em revisão, CI verde na HEAD final, veredito nessa HEAD; produtor nunca revisa o próprio PR |
| "começa o projeto…", "novo cliente" | começar projeto | Orquestrador/Produto; templates do core, concepção de UI se houver tela | repositório nasce do template com entrada própria; concepção com o cliente antes de implementar tela |
| "corrige isso", "ajusta…" | corrigir algo | papel da área; arquivo citado pelo contexto da sessão | branch própria, teste de regressão, registro no encerramento |
| "o que precisa de mim?", "fila de aprovações" | fila de aprovações | Orquestrador; pedidos de decisão registrados | mostrar a fila inteira de uma vez, ordenada pelo que mais destrava, cada item com contexto e recomendação |
| intenção ambígua | esclarecer | — | uma pergunta curta com opções e recomendação; nunca pedir prompt detalhado |

## Aviso de aprovação

Toda necessidade de decisão de Samuel — A2, aprovação de desenho, aceite,
triagem de achado — vira pedido estruturado registrado e aviso a ele:

1. O agente prepara tudo antes: contexto, opções, trade-off de cada uma,
   custo, reversibilidade e recomendação, em linguagem simples.
2. Registra o pedido no canal de decisões
   ([canal-decisoes.md](canal-decisoes.md), decisão A2-2026-012): pedido em
   `backlog/decisoes/pedidos/`, válido só após validação e merge.
3. Samuel é avisado. Canal definitivo: a plataforma de acompanhamento,
   decisão a um clique com registro estruturado como PR. Até ela estar
   pronta, o aviso vai pelo chat, com a fila inteira de aprovações visível
   de uma vez quando ele pedir, ordenada pelo que mais destrava.
4. Samuel responde: aprovar, aprovar com ressalva, recusar, pedir contexto,
   adiar sem cobrança ou texto livre. Silêncio nunca aprova.
5. Com a decisão registrada e mesclada, os agentes retomam sozinhos citando
   o id do registro, sem Samuel repetir a tarefa. Antes de executar A2,
   reler o registro na `main`.
6. Aprovação de desenho/tela: o aviso abre a sessão interativa no editor já
   com contexto carregado, para ajustar vendo a tela até aprovar.
7. Sem aviso, tarefa não fica parada em silêncio. Aviso adiado ou ignorado
   não é cobrado repetidamente; volta quando Samuel trouxer ou virar o
   gargalo que trava fechamentos.

## Protocolo de sessão com Samuel

- Abrir confirmando em uma linha o que entendeu e o que vai fazer.
- Trabalhar em branch própria; nunca direto na `main`.
- Havendo tela, mostrar resultado visível a cada rodada, por link ou
  arquivo que abre sem rodar código, ou na própria sessão do editor.
- Pedir decisão só com contexto, trade-off e recomendação, pelo aviso de
  aprovação acima. Nunca executar A2 sem aprovação explícita dele.
- Cada ponto em que Samuel precisar explicar uma ressalva, repetir uma
  decisão ou lembrar de registrar algo é defeito da entrada do repositório:
  corrigir na entrada, não no próximo prompt.

## Protocolo de encerramento

Ao Samuel aprovar ou a tarefa fechar, o agente registra sozinho, sem ele
lembrar de nada:

- decisão e backlog reconciliados (mestre e diário, `Aceite:` preservado);
- evidência verificável: teste, comando ou checklist, com o que rodou e o
  que não rodou;
- testes e CI verdes na HEAD exata, ROADMAP regenerado pelo gerador quando
  backlog ou status mudarem;
- PR aberto para revisão independente — quem produz não aprova nem integra
  o próprio PR;
- registro de frequência de acesso e declaração de reuso (skills, base,
  scripts e templates consultados ou reaproveitados, utilidade e lacunas,
  ou que nada reaproveitável foi achado e por quê);
- pendência que depender de Samuel ou de evidência real fica nomeada, com
  dono, e a tarefa segue parcial visível — nunca concluída por afirmação.

## Entrada em cada repositório de projeto

Todo repositório que Samuel pode abrir no editor tem entrada própria:
`AGENTS.md` curto com este roteador e os protocolos, mais as superfícies
Cursor (`.cursor/rules/`) e Copilot (`.github/copilot-instructions.md`)
geradas do template do core (`templates/projeto/`), apontando para as regras
do core e para as ressalvas próprias do projeto. Mudou o template, as
entradas geradas acompanham ou o teste de paridade falha no CI.

## Contrato contra cláusula contraditória

Presença do roteador não basta: nenhuma superfície de entrada (documento,
`AGENTS.md`, Copilot e regra Cursor, do core e do template) pode carregar
cláusula que contradiga o fluxo. Vale sempre a forma negada: silêncio
nunca aprova, produtor nunca aprova nem mescla o próprio PR, nunca peça
prompt detalhado, nunca execute A2 sem aprovação explícita, nunca cobre o
adiado repetidamente, nunca trabalhe direto na branch principal,
auto-merge é proibido e nunca conclua sem evidência — em qualquer grafia
(caixa, acento, homóglifo, leet, letra espaçada, hífen ou invisível) e
também por sinônimo (consentimento, aval, merge automático). O teste de
contrato (`tests/test_fluxo_padrao_editor.py`) varre as cláusulas
normalizadas e recusa a contradição, sem sobrebloquear a prosa negada
legítima acima; negação distante ou de outro segmento não libera a
cláusula contraditória.

## Prova real

O fluxo só está provado com sessão real de Samuel no editor, pedido curto,
sem prompt detalhado e sem intermediário: o agente carrega as ressalvas
sozinho, faz o trabalho e registra o encerramento. Essa prova é a evidência
da VTX-279/VTX-062 e critério de fechamento da VTX-309; até lá, a tarefa
segue parcial nomeada com dono Samuel.
