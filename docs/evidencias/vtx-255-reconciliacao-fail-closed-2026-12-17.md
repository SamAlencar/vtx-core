# Evidência — VTX-255: reconciliação do mestre e verificação fail-closed

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-255); PRs abertos conferidos pela API antes de escrever (único
aberto ao fechar o pacote: #647 VTX-253, área disjunta, não
tocado; VTX-187 mesclada durante a produção e preservada na
sincronização com a main atual, sem duplicação). Estado reivindicado: **concluída com
evidência**, aguardando CI verde e veredito independente na HEAD
final exata. Sem A2 executada, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa. Produtor não mescla nem
revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-255, "Alerta de cliente defasado na
ressincronização", fase F9, entregável
`scripts/sincronizar_regras.py`, depende de VTX-242 (concluída no
PR #116). O aceite já estava entregue e mesclado no PR #467
(merge `0b9dd2c5`, `merged=true` conferido pela API em
2026-12-17): modo somente leitura `--verificar-inventario` sobre o
mesmo núcleo do `--verificar-lote` (mesma lista `GERIDOS`, mesma
validação de destino, nenhuma escrita nos repositórios listados),
esquema estrito `{"clientes": [{"nome", "caminho"}]}`, alerta por
cliente defasado com resumo e códigos de saída 0/1/2, e inventário
vazio válido — o estado atual fora dos projetos-piloto, pois
nenhum cliente gerado está registrado e nenhum inventário
operacional existe neste repositório. Evidência original em
`docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md`.

A defasagem era de registro: o diário de 2026-12-15 já marcava a
tarefa como concluída e o `knowledge/ROADMAP.md` gerado já não a
listava (35 pendentes na main `458239d7`, paridade do gerador
conferida localmente), mas o mestre seguia `em andamento` com a
nota antiga de que faltava validar o inventário completo.

## Lacunas reproduzidas e corrigidas nesta rodada

Auditoria somente-leitura do verificador sobre a main atual
reproduziu, com arquivos sintéticos em diretório temporário:

- **Chave JSON duplicada escondia cliente**: inventário com dois
  `"clientes"` (o primeiro com cliente inexistente, o segundo
  vazio) retornava código 0, "inventário vazio", porque o parser
  mantinha só a última chave. Um cliente defasado podia sumir do
  alerta sem erro.
- **Manifesto não UTF-8** no `--verificar-lote` saía com
  traceback e código 1, fora do contrato 0/1/2.
- **Link simbólico em loop** (arquivo gerido ou caminho do
  cliente) saía com traceback `RuntimeError` e código 1.
- **Falha de leitura** dos arquivos geridos propagava `OSError`
  sem código de saída definido.
- Nome/caminho com surrogate Unicode passava pela validação de
  caracteres de controle.

Correção em `scripts/sincronizar_regras.py`, sem mudar o contrato
nem escrever em cliente nenhum: chave JSON duplicada é recusada
em qualquer nível (`object_pairs_hook`); manifesto ilegível ou
não UTF-8, link em loop, caminho ilegível, surrogate em
nome/caminho e falha de leitura retornam código 2 com mensagem
curta, sem traceback e sem ecoar caminho absoluto do inventário
ou do manifesto. O resumo `verificados/desatualizados/inválidos`
e os códigos 0/1/2 dos casos já cobertos não mudaram.

## Verificação

- `tests/test_sincronizar_regras.py`: **19/19 local** (15
  anteriores + 4 novos: chaves JSON duplicadas no topo e no
  cliente, manifesto não UTF-8, link em loop no arquivo gerido e
  no caminho, falha de leitura como inválido; caso de surrogate
  somado à lista de rejeições existente). Os casos novos falham
  na main anterior pelos códigos reproduzidos acima.
- `python3 -m py_compile` nos dois arquivos Python alterados: ok.
- Gerador de ROADMAP executado localmente sobre mestre+diários
  reconciliados: paridade com o arquivo versionado, 35 tarefas
  pendentes, nenhum diff (o status efetivo já era concluído pelo
  diário de 2026-12-15). `knowledge/ROADMAP.md` não foi editado à
  mão.
- Ruff não está instalado no ambiente do produtor e **não foi
  executado** (declarado); a suíte completa do repositório também
  não foi rodada localmente, só a suíte relevante acima. Ambos
  rodam no CI do PR, cuja HEAD final exata é o que o revisor deve
  julgar. A primeira HEAD do PR ficou vermelha só no lint-python:
  o envio em lote derrubou o modo executável (100755) do script
  com shebang; o produtor corrigiu reenviando o arquivo com o
  modo explícito, sem mudar conteúdo.
- Reconciliação: mestre `em andamento` → `concluído` com nota
  atualizada, diário de 2026-12-17 com uma entrada, registro de
  frequência do produtor.

## Declaração de reuso

Reutilizados: o núcleo único de verificação já existente
(`GERIDOS`, `validar_destino`, `_verificar_destinos`) sem duplicar
lógica entre lote e inventário; o padrão de recusa de chaves
duplicadas já usado no backlog (`UniqueKeyLoader` em
`scripts/backlog_lib.py`) aplicado ao JSON do inventário; o
padrão de reconciliação mestre/diário e de evidência das
reconciliações recentes (VTX-256, VTX-258, VTX-091). Nenhuma
biblioteca, serviço, skill ou ferramenta externa nova; nenhum
dado de cliente, caminho real ou segredo incluído — os ensaios
usaram somente arquivos sintéticos temporários.

## Limite operacional nomeado

Fora do aceite desta tarefa: o inventário real de clientes deve
ficar fora deste repositório, em local privado, por nomear
repositórios de clientes. Ao gerar o primeiro cliente pelo
bootstrap, registrar nome e caminho nesse arquivo privado e rodar
`python scripts/sincronizar_regras.py --verificar-inventario
<inventario-privado.json>` a cada ressincronização de regras é
rotina de operação; cliente defasado aparece no alerta antes de
qualquer escrita, e aplicar a ressincronização continua sendo o
modo sem `--verificar`, cliente a cliente, com backup das
divergências. Nenhuma pendência desta tarefa depende de Samuel ou
de cliente real para o aceite já entregue.
