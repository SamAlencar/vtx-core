# Concepção de UI: descoberta no chat, HTML só para o visual

> **Refinamento de Samuel em 2026-12-19 (11:35):** formulário só de
> perguntas e respostas é conduzido pelo **próprio agente no chat**, em
> etapas, sem formulário externo. Formulário HTML só entra quando for
> **visual ou interativo** e ajudar uma concepção mais completa —
> escolher layout, fontes, tipo de menu, efeitos visuais, cores,
> organização visual ou outra escolha que precise ser vista e mexida,
> com prévia viva. O histórico abaixo (formulários dinâmicos de
> 2026-12-16/17) fica preservado; o que muda é o instrumento de cada
> parte: texto no chat, visual no HTML. Desenho aprovado pelo cliente
> continua portão da etapa 1.5.

> Etapa 1.5 do [SOP entre agentes](fluxo-entre-agentes.md) · decisão de
> Samuel em 2026-12-16 (22:50), depois de avaliar como cliente a primeira
> página do piloto VTX-051: a concepção da interface passa a usar
> **formulários dinâmicos, flexíveis por demanda**, com personalização
> visual (fonte, cor, seções, organização, exibição) e de ferramentas
> (menu, barra lateral, conteúdo por página), base teórica de UX ligada
> aos objetivos do projeto — nada simplista. Quem preenche é o **gestor
> humano a partir do cliente**; agente prepara a configuração e as
> propostas, nunca responde pelo cliente.

Ferramenta: [`scripts/formulario_concepcao_ui.py`](../../scripts/formulario_concepcao_ui.py)
(Python, só biblioteca padrão) gera um HTML interativo autônomo a partir
de uma configuração JSON declarativa. Exemplo genérico (sem piloto, sem
cliente): [configuração](concepcao-ui/exemplo-generico.json) e
[HTML gerado](concepcao-ui/exemplo-generico.html).

Quando houver escolha visual ou interativa, o formulário HTML é um
**assistente em etapas** (insight de Samuel em 2026-12-17): cada etapa
personaliza a seguinte, com prévia viva — ver seção 2.1. Sem escolha
visual/interativa a fazer, nenhum HTML é gerado: a descoberta textual
no chat, registrada, basta.

A descoberta textual é em **etapas no chat** (triagem, aprofundamento
e direcionamento, insight de Samuel em 2026-12-16 23:12, instrumento
refinado em 2026-12-19): o agente pergunta simples e objetivo
primeiro, aprofunda depois, e as respostas de uma etapa **direcionam**
a próxima e, se houver, a configuração do HTML visual. Exemplo
genérico completo: [descoberta em etapas](concepcao-ui/exemplo-descoberta-etapas.json)
[respostas sintéticas da triagem](concepcao-ui/exemplo-descoberta-respostas.json)
e [do aprofundamento](concepcao-ui/exemplo-descoberta-respostas-aprofundamento.json).

```bash
python scripts/formulario_concepcao_ui.py minha-config.json --validar
python scripts/formulario_concepcao_ui.py minha-config.json --saida formulario.html
# Descoberta em etapas:
python scripts/formulario_concepcao_ui.py descoberta.json --etapa triagem --saida etapa1.html
python scripts/formulario_concepcao_ui.py descoberta.json --respostas r1.json --etapa aprofundamento --saida etapa2.html
python scripts/formulario_concepcao_ui.py descoberta.json --respostas r1.json --respostas r2.json \
    --config-direcionada config-final.json --trilha trilha.md --saida final.html
# (r1 = artefato da triagem, r2 = artefato do aprofundamento; gerar uma
# etapa avalia só as regras que miram essa etapa)
```

Na descoberta textual, o agente conduz as perguntas no chat, uma
etapa por vez, e **registra as respostas** (gestor humano a partir do
cliente quando houver gestor; agente nunca responde pelo cliente) num
artefato versionado JSON + Markdown no repositório do projeto, com o
porquê de cada resposta relevante. Quando houver HTML visual, o
gestor abre no navegador (sem servidor, sem dependência externa ou
paga), preenche com o cliente comparando propostas A/B/C com prévia
viva e exporta em **JSON e Markdown** (download ou copiar), com a
exportação testada antes de enviar. Registro do chat e export do HTML,
quando houver, formam o **artefato de decisão** da etapa 1.5: alimenta
jornada/telas-chave e protótipo e é citado no despacho do front
definitivo. Sem artefato registrado, a concepção não está registrada —
conversa solta não conta (princípio 1 do SOP).

## 1. Base teórica: o que cada conceito manda fazer

- **Design centrado no usuário (ISO 9241-210):** entender contexto de
  uso, especificar requisitos a partir dele, produzir soluções e avaliar
  com o usuário, em ciclo. O formulário é a primeira volta do ciclo:
  ele não pergunta "que cor você gosta?" solto, pergunta dentro do
  contexto (quem usa, em que situação, com que frequência) e cada
  resposta vira requisito avaliável no protótipo.
- **Jobs-to-be-done:** o cliente "contrata" o produto para um trabalho
  (situação → motivação → resultado). A tela inicial, a jornada e a
  hierarquia nascem do job principal; preferência visual sem job vira
  decoração que o primeiro uso real desmonta.
- **Heurísticas de Nielsen:** visibilidade do estado do sistema,
  correspondência com o mundo real, controle e liberdade, consistência
  e padrões, prevenção de erros, reconhecimento em vez de lembrança,
  flexibilidade e eficiência, estética minimalista, recuperação de
  erros e ajuda. No formulário, cada pergunta declara qual heurística
  ela protege (`conceito_ux`), para a revisão do desenho cobrar o
  conceito certo, não gosto pessoal.
- **Carga cognitiva (Sweller; leis de Hick e Miller):** memória de
  trabalho é curta; opção demais paralisa, bloco demais sobrecarrega.
  Por isso propostas comparáveis vêm em 2–8 opções com prós/riscos
  escritos (o gestor não precisa segurar o trade-off na cabeça), seção
  tem no máximo 12 perguntas e o formulário inteiro no máximo 80 — o
  validador recusa acima disso. Complexidade inevitável fica no sistema
  (Tesler), não na tela nem no formulário.
- **Hierarquia visual:** tamanho, peso, cor e posição dizem o que ler
  primeiro. A pergunta não é "bonito ou feio", é "o que a pessoa precisa
  ver primeiro para cumprir o job" — daí propostas de organização
  (coluna única, grade, lista+detalhe) comparáveis, com o risco de cada
  uma nomeado.
- **Consistência (e lei de Jakob):** o usuário vive em WhatsApp, Google
  e no banco dele; padrão familiar vence menu exótico. Menu, barra
  lateral e ação principal no mesmo lugar em toda página é decisão de
  formulário, registrada uma vez e cobrada em toda tela — ver
  [princípios de UX](../design/principios-de-ux.md).
- **WCAG 2.2 AA:** contraste 4,5:1, tudo pelo teclado com foco visível,
  alvo mínimo, 320 px sem cortar, erro ao lado do campo. Acessibilidade
  entra na concepção (cor e fonte já nascem conferidas), não como
  remendo no front — detalhe em
  [UX/UI e acessibilidade](../tecnologia/ux-ui-acessibilidade.md). O
  próprio formulário gerado segue a regra: `label`/`fieldset`/`legend`,
  foco visível, responsivo, `prefers-reduced-motion`, sem depender só
  de cor para comunicar.

## 2. Descoberta em etapas: do simples ao direcionado

Um formulário único e profundo de uma vez cobra do cliente o que ele
ainda não sabe responder e pergunta o que talvez nem se aplique. A
descoberta em etapas resolve com dois conceitos:

- **Funil de perguntas:** começa fechado e objetivo (sim/não, escolha
  única curta, escala), avança para o aberto e profundo (objetivos,
  jornada, dores, referências) e fecha no direcionamento
  (expectativas, limites, aceite). Pergunta profunda sem triagem vira
  interrogatório; triagem sem aprofundamento vira chute.
- **Divulgação progressiva:** complexidade só aparece quando a resposta
  anterior mostra que ela é necessária. Se o cliente já tem marca, o
  aprofundamento de identidade não aparece; se o uso é no celular, a
  pergunta de densidade de grade sai do formulário final. Menos carga
  cognitiva, formulário final direcionado às reais necessidades.

| Etapa | Perguntas | Objetivo | Critério de saída |
|---|---|---|---|
| 1. Triagem (chat) | Simples/objetivas: sim/não, escolha única curta, escala; todas obrigatórias, no máximo 12 | Mapear o terreno: o que existe, o que não se aplica, quem usa e como | Todas respondidas com o cliente e registradas no artefato |
| 2. Aprofundamento (chat) | Objetivos, jornada, dores, referências — só nas dimensões que a triagem abriu | Embasar a concepção e, se houver escolha visual, a configuração do HTML | Job, jornada, dores e expectativas registrados |
| 3. Direcionamento (chat) | Expectativas, limites, critério de aceite e aprovador | Fechar o que entra, o que fica fora e como julgar | Direcionamento registrado com trilha auditável; HTML visual só se restar escolha visual/interativa |

**Regras de direcionamento** são declarativas na configuração da
descoberta: `quando` (pergunta + operador `igual`/`diferente`/`contem`/
`maior_igual`/`menor_igual` + valor) dispara `incluir_secao`,
`excluir_secao`, `incluir_pergunta` ou `excluir_pergunta` numa etapa
posterior ou na configuração final, sempre com `motivo`. Tudo começa
incluído; a regra só olha para pergunta da própria etapa ou anterior e
só mira etapa posterior ou o final. O gerador produz a **trilha
auditável** (Markdown): cada regra avaliada, disparada ou não, a
resposta que a decidiu e o motivo de cada bloco removido — exclusão
nomeada, nunca silenciosa. Como tudo começa incluído, `incluir_*`
reinclui o que regra anterior excluiu — para bloco que só entra quando a
resposta pede, pareie `incluir_*` com o `excluir_*` complementar (como no
exemplo, identidade e personalização). Regra inválida (pergunta ou alvo
desconhecido, valor fora das opções, triagem com pergunta profunda),
resposta ausente, fora do domínio da pergunta ou de pergunta
desconhecida são **fail-closed**: direcionamento não adivinha pelo
cliente. O domínio inclui os limites que o HTML impõe — seleção
múltipla fora do mínimo/máximo ou com opção repetida e ordenação que
não seja a permutação completa das opções são recusadas, mesmo em
artefato editado à mão. A leitura de configuração e respostas é JSON
estrito: chave duplicada (o último valor não vence em silêncio),
`NaN`/`Infinity` e aninhamento excessivo são erro nomeado, sem gerar
formulário nem direcionar. Gerar a etapa seguinte exige o artefato das etapas anteriores e
avalia só as regras que miram essa etapa — regra de etapa futura não
bloqueia a próxima, e etapa sem direcionamento não é gerada em silêncio. Artefato de cada etapa (JSON + Markdown exportados) é
versionável no projeto, como o artefato final.

### 2.1 O HTML final também é assistente em etapas

Todo HTML gerado pelo script é um assistente em etapas (wizard), não
uma página longa única: uma etapa por vez, navegação voltar/avançar,
lista de etapas com a atual marcada, progresso (etapa x de y e
perguntas obrigatórias respondidas) e **validação por etapa** —
avançar exige as obrigatórias da etapa atual respondidas, com erro
nomeado; voltar é livre e não apaga respostas. A exportação
(JSON + Markdown) fica na última etapa e carrega a **trilha do
assistente**: início, avanços com etapa validada, voltas, regras
disparadas e exportações, com horário — trilha auditável de como a
personalização aconteceu, junto das respostas.

A exportação é robusta em qualquer contexto de abertura (navegador,
webview ou iframe): além de baixar JSON/Markdown, há **copiar JSON** e
**copiar Markdown** com retorno visual, e todo clique de exportar
**exibe o conteúdo na própria página** numa área selecionável — se o
download for bloqueado em silêncio pelo aparelho, nada se perde e o
gestor copia manualmente. A tela nunca afirma sucesso de download que
não pode confirmar.

Cada etapa personaliza a seguinte de três jeitos:

- **Prévia viva:** cor, fonte, menu, organização, exibição e densidade
  escolhidos aparecem numa prévia (topo, menu e conteúdo de exemplo)
  que acompanha todas as etapas seguintes; o cliente julga a próxima
  escolha já vendo o efeito das anteriores, não no escuro.
- **Regras declarativas** em `assistente.regras` da configuração:
  `quando` (pergunta + operador + valor) dispara `mostrar_pergunta`,
  `ocultar_pergunta`, `mostrar_secao`, `ocultar_secao` ou
  `destacar_proposta` (`pergunta:opcao`, com selo "recomendada a
  partir da etapa anterior" e o motivo) numa etapa posterior. Tudo
  começa visível; `mostrar_*` reinclui o que regra anterior ocultou,
  na ordem declarada. Pergunta direcionada para fora sai da validação
  e entra na exportação marcada `direcionada_fora`, nunca some em
  silêncio.
- **Agrupamento de etapas** em `assistente.etapas`: o gestor agrupa
  seções em etapas nomeadas conforme a demanda (ex.: contexto →
  visual → ferramentas → conteúdo → fechamento). Sem o bloco
  `assistente`, cada seção é uma etapa — o HTML nasce em etapas de
  qualquer jeito, inclusive o de cada etapa da descoberta (triagem,
  aprofundamento, direcionamento) e o final direcionado.

Quando o direcionamento da descoberta exclui seção ou pergunta citada
no assistente da configuração final, o gerador **poda** etapas e regras
afetadas e nomeia cada poda nos removidos do direcionamento — o HTML
final direcionado nasce em etapas em vez de falhar; se restar menos de
duas etapas, vale o padrão de uma seção por etapa.

Validação **fail-closed** do assistente: etapa sem título/descrição,
seção fora de qualquer etapa (inalcançável) ou em duas etapas, regra
com ação/alvo/valor desconhecido e regra que mira a mesma etapa ou
etapa anterior à pergunta que decide são rejeitados com erro nomeado
e nenhum HTML é gerado. Sem JavaScript, todas as etapas ficam
visíveis e a exportação continua acessível; na impressão, todas as
etapas aparecem.

## 3. Blocos do formulário: conceito × objetivo do projeto

A configuração é declarativa e flexível por demanda: seções e perguntas
são escolhidas pelo tipo de projeto (SaaS denso pede ferramentas por
página e densidade; site institucional pede identidade, conteúdo e
referências). Cada seção e cada pergunta carregam `objetivo` (o que
aquilo decide para o projeto) e `conceito_ux` (a base teórica) —
pergunta sem os dois é rejeitada pelo validador. Bloco da concepção
completa que ficar fora é **nomeado** na geração
(`blocos_ausentes`), nunca omitido em silêncio.

| Bloco | Pergunta que responde | Conceito | Objetivo no projeto |
|---|---|---|---|
| `objetivos-publico` | Para quem e para qual trabalho? | jobs-to-be-done, design centrado no usuário | Amarrar desenho a resultado; decidir para quem otimizar em conflito |
| `jornada-telas-chave` | Qual caminho e quais telas? | visibilidade, hierarquia visual | Protótipo cobre a jornada; tela sem história vira lacuna |
| `identidade-visual` | Fonte e cor com amostra comparável | WCAG, estética minimalista | Identidade legível e com contraste antes do front |
| `layout-organizacao` | Como a página se organiza e com que densidade? | hierarquia visual, carga cognitiva, Miller | Busca visual mínima na tarefa diária |
| `formas-exibicao` | Tabela, cartão, gráfico, linha do tempo? | reconhecimento, flexibilidade | Cada dado na forma que a decisão pede, com alternativa acessível |
| `navegacao` | Menu, barra lateral, ferramentas globais? | Jakob, consistência, Hick | Localização constante; padrão único do produto |
| `ferramentas-por-pagina` | O que cada página permite fazer? | controle e liberdade, flexibilidade | Ferramenta perto do dado; personalização decidida, não improvisada |
| `conteudo` | Linguagem, estados vazio/erro/sucesso? | mundo real, recuperação de erros, pico-fim | Voz do produto e estados definidos antes do código |
| `referencias` | O que o cliente aprova — e o que não repetir? | Jakob, design centrado no usuário | Referência registrada com o aspecto aprovado |
| `expectativas` | O que entra, o que fica fora, confiança? | carga cognitiva, pico-fim | Expectativa alinhada antes do código; hipótese marcada para testar |
| `aceite-visual` | Como o desenho será julgado e por quem? | visibilidade, WCAG | Portão de saída da etapa 1.5 com critério verificável e aprovador nomeado |

Tipos de pergunta: `sim_nao` (triagem), `escolha_unica` e `escolha_multipla` (propostas
comparáveis com título, descrição, prós e riscos; múltipla com mínimo/
máximo de seleções), `texto_livre`, `escala` (com rótulos nas pontas),
`cor` (amostra + ajuste livre), `fonte` (amostra tipográfica) e
`ordenacao` (priorização com botões subir/descer, operável só com
teclado). Toda pergunta aceita comentário "por quê / ajuste" — a
nuance do cliente não cabe só no clique, e é ela que evita retrabalho.

## 4. Papel do gestor humano

1. **Preparar:** a partir do PRD, montar o roteiro da descoberta
   textual em etapas no chat e, só se houver escolha visual/interativa,
   a configuração do HTML (copiar os exemplos genéricos e adaptar
   etapas, regras, blocos e perguntas à demanda). Proposta comparável exige descrição, prós e riscos honestos
   — opção de palha para empurrar a preferida do agente é manipulação,
   não concepção.
2. **Conduzir com o cliente, etapa a etapa:** perguntas e respostas
   textuais no chat, conduzidas pelo agente — triagem simples primeiro,
   aprofundamento só no que a triagem abriu, direcionamento fechando
   expectativas — na linguagem dele, registrando respostas e o porquê
   no artefato antes da próxima etapa. HTML só para a parte visual ou
   interativa, com prévia viva. Em piloto interno o cliente é
   o Samuel; em projeto de cliente, o cliente ou usuário designado —
   nunca um agente respondendo no lugar dele (etapa 1.5).
3. **Registrar e versionar:** salvar o registro do chat e, quando
   houver, o export JSON + Markdown do HTML no repositório do projeto
   como artefato de decisão e citar no registro de feedback da rodada.
   Mudança de desenho em rodada nova gera artefato novo; o antigo não é
   editado em silêncio.
4. **Fechar o portão:** só com artefato registrado, jornada/telas-chave,
   protótipo navegável, feedback registrado e desenho aprovado pelo
   cliente o front definitivo é despachado.

## 5. Segurança e limites da ferramenta

- Validação **fail-closed**: chave desconhecida, tipo desconhecido,
  conceito fora da lista, id duplicado, cor fora de `#RRGGBB`, família
  de fonte com sintaxe de CSS e excesso de perguntas/opções são
  rejeitados com erro nomeado; nenhum HTML é gerado de config inválida.
- Texto da configuração/descoberta tem teto de 2.000 caracteres e a
  resposta livre, de 10.000 (multilinha); controle, bidi, invisível,
  não atribuído e uso privado são recusados fail-closed, e erro de
  validação não ecoa o valor recebido (só rótulo seguro ou omitido).
- Todo texto da configuração é escapado; o JavaScript lê só o DOM e
  cria nós com `textContent` (sem `innerHTML` com dado da config).
- Sem servidor, conta, custo ou envio de dado: as respostas ficam no
  navegador até o gestor exportar. Dado pessoal do cliente não entra na
  configuração versionada — o artefato registra decisões, não dados.
- Limites nomeados: o formulário registra decisão, não substitui
  protótipo navegável nem teste com usuário; amostra de fonte usa a
  fonte instalada no aparelho (sem download); contraste da cor livre
  escolhida no ajuste manual precisa ser conferido pelo gestor contra
  WCAG AA antes de virar token.

## Checklist

- [ ] Descoberta textual em etapas conduzida no chat pelo agente
      (triagem simples, aprofundamento, direcionamento), sem formulário
      externo para pergunta e resposta, com critério de saída de cada
      etapa cumprido e respostas registradas no artefato
- [ ] Trilha de direcionamento versionada: por que cada bloco entrou ou
      saiu da concepção e, se houver, do HTML visual
- [ ] HTML só se houve escolha visual/interativa (layout, fontes, menu,
      efeitos, cores, organização visual): assistente em etapas
      conduzido etapa a etapa (voltar/avançar, validação por etapa,
      prévia viva conferida com o cliente), exportação testada e
      trilha do assistente no artefato exportado
- [ ] Configuração adaptada à demanda, com `objetivo` e `conceito_ux`
      em cada seção/pergunta e blocos ausentes nomeados
- [ ] Propostas comparáveis com descrição, prós e riscos honestos
- [ ] Respostas vieram do cliente, registradas pelo agente/gestor (não agente respondendo no lugar dele)
- [ ] Artefato registrado (JSON + Markdown do chat e, se houver, do HTML) versionado no projeto
- [ ] Jornada, telas-chave e protótipo citam o artefato de decisão
- [ ] Critérios de aceite visual e aprovador nomeados antes do front

## Fontes

- Nielsen Norman Group, *10 Usability Heuristics*: https://www.nngroup.com/articles/ten-usability-heuristics/
- ISO 9241-210, design centrado no humano; W3C, *WCAG 2.2*: https://www.w3.org/TR/WCAG22/
- Christensen et al., jobs-to-be-done (*Competing Against Luck*, 2016)
- Sweller, teoria da carga cognitiva; leis de Hick, Miller, Jakob,
  Tesler e pico-fim em [princípios de UX](../design/principios-de-ux.md)
