# VTX-062 — endurecimento do validador do ambiente de nuvem (2026-12-17)

Parcial nomeada (não concluída): a VTX-062 segue `em andamento`. O
aceite continua exigindo a prova real que só Samuel fornece — criar o
ambiente na conta Cursor dele apontando para o
`.cursor/environment.json` do med-hub (imagem base Node 24; qualquer
segredo só no cofre do provedor, A2, nunca em chat, PR ou arquivo) e
despachar a prova registrando PR, HEAD, CI, tempo e intervenções.
Nenhuma conta foi criada, nenhum ambiente real foi executado e nada
foi cobrado de Samuel nesta rodada; o piloto no editor segue VTX-279.

## Reverificação na main

Conferido pela API antes de escrever: main do vtx-core em
`01c66b971fff587315e886f9c656f953e2863946`, nenhum PR aberto no
vtx-core nem no med-hub; mestre e diário de 2026-12-17 com uma entrada
`em andamento` da VTX-062; ROADMAP listando a tarefa entre as
pendentes. O `.cursor/environment.json` atual do med-hub foi relido
pela API e validado no perfil `med-hub` (install travado, MCP
desligado, egress só `registry.npmjs.org`). O executável anterior já
estava mesclado (ambiente do núcleo e template/validador por perfis,
arquivo do produto no med-hub e perfil `med-hub`); esta rodada sondou
só com dado sintético o restante executável do mesmo contrato.

## Lacunas reproduzidas e fechadas

Sondagem adversarial sintética sobre `scripts/validar_ambiente_nuvem.py`
e o contrato do documento encontrou variantes do mesmo mecanismo
ainda aceitas ou derrubando o validador:

- **Chave JSON duplicada**: arquivo com `disableAllMcpServers: false`
  e `install` divergente primeiro e os valores válidos depois era
  aceito, porque a leitura ficava com o último valor — outro parser
  pode ler o primeiro. Agora a CLI recusa chave duplicada em qualquer
  objeto, inclusive aninhado.
- **Constante não JSON e UTF-8 inválido**: `NaN`/`Infinity` entravam
  na leitura e byte inválido derrubava com exceção não tratada. Agora
  a leitura é estrita (arquivo regular de até 64 KiB, UTF-8 válido,
  sem constante não JSON, aninhamento excessivo recusado) e falha
  fechado com código 2.
- **Caminho ecoado**: erro de leitura imprimia o caminho informado,
  que pode carregar valor sensível. A mensagem não ecoa caminho nem
  valor recusado.
- **Tipos forjados**: subclasse de `dict` com `get` divergente e
  subclasse de `str` com igualdade forjada passavam na validação com
  valor diferente do real; perfil não textual derrubava com
  `TypeError`; egress/terminais fora de lista exata e comando gigante
  não tinham teto. Agora tipo exato em raiz, chaves, textos, egress e
  terminais, perfil malformado recusado e comando acima do tamanho
  da política recusado antes da varredura.
- **Documento só por presença**: o contrato aceitava cláusula
  contraditória acrescentada ao documento (tarefa concluída, ambiente
  já criado, segredo embutido, MCP ligado, `allow_all`, agente
  mesclando o próprio PR, push direto, alteração administrativa) e
  checklist pré-marcado. Agora varredura normalizada por oração, sem
  sobrebloquear a prosa negada legítima, checklist aberto ancorado e
  reconciliação ancorada de mestre, diário, ROADMAP e frequência.

Nenhum perfil, comando, egress ou arquivo `environment.json` mudou: a
política exata por perfil (`vtx-core`, `web-next`, `med-hub`) é a
mesma; só a leitura e a validação ficaram fail-closed.

## Evidência e declaração de reuso

- Regressões sintéticas em `tests/test_ambiente_nuvem.py` cobrindo
  cada lacuna acima, incluindo valores sintéticos montados em tempo
  de execução e conferência de que nenhum deles é ecoado.
- Declaração de reuso: reaproveitados o validador por perfis, os
  padrões de segredo/comando perigoso, o documento
  `knowledge/processos/ambiente-agentes-nuvem.md`, o INDEX e o
  registro de frequência existentes; nenhum validador, documento ou
  perfil paralelo foi criado. A leitura estrita usa só a biblioteca
  padrão (`json` com `object_pairs_hook`/`parse_constant`).
- Reconciliação: mestre e diário de 2026-12-17 mantêm uma entrada
  `em andamento` da VTX-062 com esta rodada registrada; ROADMAP sem
  mudança de status (paridade pelo gerador oficial no gate de
  qualidade); frequência do produtor registrada com id único.
- Limites declarados: ruff e a suíte completa rodam no CI integral da
  HEAD exata; localmente rodou o recorte do contrato sobre os arquivos
  da main mais os alterados. Varredura de padrões conhecidos não prova
  ausência de todo segredo, e nada aqui prova o ambiente real do
  Cursor — essa é exatamente a pendência nomeada de Samuel.

Correção do revisor independente (mesmo contrato, só sintético):
variantes do mesmo mecanismo ainda escapavam — sinônimos de conclusão,
MCP ativo/habilitado, segredo embutido aceitável, egress sem restrição,
mesclar o próprio PR, commit direto e mudar visibilidade, negação em
outra oração ("não é proibido:", "não há dúvida de que") suprimindo a
cláusula, checklist pré-marcado indentado e link simbólico aceito como
arquivo regular. Varredura ampliada sem sobrebloquear a prosa negada,
checklist em qualquer marcador/indentação e leitura recusando link
simbólico, com regressões no mesmo teste.

Sem A2 executada, custo, conta, publicação, segredo, dado real ou
pessoal nem mudança administrativa; só dado sintético. Produtor não
revisa nem mescla o próprio PR.
