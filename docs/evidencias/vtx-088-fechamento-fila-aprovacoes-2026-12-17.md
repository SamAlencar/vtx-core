# Evidência — VTX-088: fechamento do formato da fila de aprovações

Data: 2026-12-17. Produtor: subagente de Devi, rodada watchdog das
19:50 (America/Sao_Paulo), área disjunta dos PRs #709/#710/#711/#712,
dos produtores VTX-061/066 e das frentes ChatGPT
VTX-251/252/261/285/300/081/162/097. Somente dado sintético; sem A2
executada, custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa. Produtor não revisa nem mescla o próprio PR.

## Reverificação

Main do despacho `0c8f9e04f3e524b6a8efd638d96ca63be8157c85` (merge
do PR #707), conferida pela API do helper; durante a produção a main
avançou para `68540ef11bba0571ec4c37c7ec139c7d468820e9` (merge do
PR #709/VTX-014) e o pacote foi sincronizado em união sobre ela, sem
reversão de mestre, diário ou frequência. Mestre
(`backlog/projeto.yaml`): VTX-088, "Formato da fila de aprovações do
Samuel", `a fazer`, entregável `registro/aprovacoes.yaml +
backlog/SCHEMA.md`, dependência VTX-087. Diário de 2026-12-14 já
registrava `concluído`: PR #304 integrado no merge `c485650d`, HEAD
revisada `de151447`, CI 18/18, veredito independente aprovado;
contrato v1 com fila inicial vazia, validador offline
`scripts/validar_aprovacoes.py` e testes negativos. ROADMAP gerado
(37 pendentes) sem a tarefa: status efetivo concluído, mestre
defasado. Nenhuma decisão em `backlog/decisoes.yaml` sobre a tarefa
além da A2-2026-001, que só liberou a fase F11.

## Lacunas reais sondadas e fechadas

Sondagem somente com valores sintéticos contra o validador vigente
reproduziu, antes da correção:

- texto livre (`pedido`, `motivo`, `impacto_risco`, `opcoes`,
  `motivo_encerramento`) aceitava padrão de e-mail (inclusive grafia
  `[at]`/`[dot]`), token, documento formatado, telefone, credencial
  embutida em link e atribuição de senha, embora o SCHEMA exija
  resumo sanitizado e publicável — a fila mora no repositório;
- `categoria` ou `status` como lista derrubava a validação com
  `TypeError` em vez de erro de contrato;
- `versao: true` e `versao: 1.0` passavam como versão 1;
- `pedido_em`, `respondido_em` e `encerrada_em` futuros, retirada
  encerrada antes do pedido, `prazo_decisao` sem teto e ano do `id`
  divergente do ano de `pedido_em` eram aceitos;
- opções repetidas (inclusive só mudando caixa/espaço), resumo sem
  teto de tamanho e caractere invisível ou de controle passavam;
- resposta podia apontar decisão central de outra tarefa ou com
  `respondido_em` divergente do registro central, e a ausência de
  `backlog/decisoes.yaml` era silenciosa.

Correção no mesmo validador, sem mudar o formato v1 nem a fila vazia:
recusa de padrão sensível com os mesmos padrões do registro central
(VTX-257) e da evidência A2 (VTX-174), detecção sobre cópia
normalizada (NFKD, sem acento/invisível/largura-cheia) e erro sem
ecoar o valor; atribuição de credencial exige valor com dígito para
não bloquear prosa legítima sobre rotação de token ou senha (caso
positivo coberto em teste). Tipo malformado vira erro de validação,
`versao` é o inteiro 1, datas de fato não são futuras, retirada e
resposta não antecedem o pedido, prazo até 366 dias, ano do `id`
igual ao de `pedido_em`, opções distintas de até 300 caracteres,
resumos de até 1000 caracteres sem controle/invisível, resposta
coerente com o registro central (mesma tarefa quando declarada e
mesmo `respondido_em`) e falha fechada sem mestre ou registro
central legíveis. `backlog/SCHEMA.md` §4 alinhado ao contrato.

## Evidência executada

- `python3 -m unittest discover -s tests -p 'test_aprovacoes.py'`:
  18/18 locais (11 pré-existentes preservados, 7 novos de
  endurecimento), incluindo CLI sobre o YAML real do repositório.
- Sondagem sintética anterior à correção reproduziu cada lacuna
  acima; depois da correção, os mesmos casos são recusados e a
  prosa legítima sobre segurança continua aceita.
- Ruff indisponível neste ambiente e suíte completa não rodada
  localmente (declarado); o CI integral na HEAD exata é o gate.
- ROADMAP: sem diff esperado, porque o status efetivo, o título e o
  entregável não mudam; paridade do gerador conferida no gate
  qualidade do CI. Gerador não executado localmente sem checkout
  completo (declarado).
- Mestre reconciliado para `concluído` somente na VTX-088, diário de
  2026-12-17 com uma entrada `concluído` e frequência do produtor
  registrada.

## Declaração de reuso

Reaproveita os padrões de dado sensível já vigentes no registro
central de decisões (VTX-257) e na evidência A2 (VTX-174), o
contrato e os testes existentes da própria VTX-088 e o formato de
reconciliação mestre/diário/frequência das entregas anteriores.
Nenhuma dependência nova e nenhum código copiado de fora do
repositório.

## Limites nomeados

- A fila continua índice operacional vazio: não é canal de resposta
  nem autorização, e silêncio nunca aprova. Pedidos reais e a
  interface da fila são a VTX-092/VTX-096, atrás do Access, com
  dono próprio; nada foi publicado aqui.
- A varredura recusa padrões conhecidos; ela não prova ausência de
  todo dado sensível em texto livre — a revisão independente e o
  resumo sanitizado continuam obrigatórios.
- Rótulo `aprovacao-samuel` da VTX-064 é mecanismo do GitHub, fora
  deste formato local; nenhuma alteração administrativa foi feita.
