# VTX-309 — cláusula contraditória nas superfícies do fluxo padrão (parcial nomeada)

Produtor Devi, watchdog 2026-12-19 02:20 America/Sao_Paulo, sobre a main
`6d765a5b3e33d6ddcb56462eb483275779b320f8`, fila de 3 PRs abertos
(#819 VTX-160, #818 VTX-083, #817 VTX-158), abaixo do teto WIP de 4 de
Samuel (2026-12-18 14:49); área disjunta dessas e da frente produtora do
ChatGPT. Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial ou
concepção aprovada; passo nomeado executável sem A2 executado abaixo.

## Lacuna reproduzida (só sintético)

O contrato `tests/test_fluxo_padrao_editor.py` só exigia a presença das
intenções, de "avisado" e de "frequência de acesso" em cada superfície.
Sondagem só com cláusulas sintéticas: 11 mutações contraditórias
(silêncio valendo como aprovação, produtor mesclando o próprio PR, prompt
detalhado exigido, A2 sem aprovação, cobrança repetida do adiado,
trabalho direto na branch principal, auto-merge liberado, conclusão sem
evidência, inglês, leet e letra espaçada) anexadas às 7 superfícies
(documento, `AGENTS.md`, Copilot e regra Cursor do core e do template)
passavam 77/77 no contrato anterior. Além disso, a regra "silêncio nunca
aprova" estava explícita só no documento, no `AGENTS.md` e no Copilot do
template — faltava na entrada do core (`AGENTS.md`, Copilot) e nas duas
regras Cursor.

## Correção fail-closed

- "Silêncio nunca aprova" explícito nas 4 superfícies que não o
  carregavam; paridade exigida pelo teste nas 7.
- Varredura por cláusula normalizada (caixa, acento, homóglifo, leet,
  letra espaçada e hífen) recusando as contradições acima e afins
  (aprovação presumida/tácita/dispensada, ausência de resposta valendo
  como aprovação, conclusão por afirmação, encerramento sem evidência),
  sem sobrebloquear a prosa negada legítima: 14 controles aceitos
  ("silêncio nunca aprova", "nunca peça prompt detalhado", "quem produz
  não aprova o próprio PR", "auto-merge é proibido", "sem push direto na
  main", "não executar A2 sem aprovação explícita" e afins).
- Regressão nova no mesmo teste: 22 mutações sintéticas recusadas
  (inclui caixa alta, leet, espaçada, hífen, homóglifo e inglês) e os
  14 controles; sondagem repetida depois: 77/77 combinações recusadas.
- Documento do fluxo espelha o contrato na seção "Contrato contra
  cláusula contraditória".

## Verificação

Suíte do arquivo 9/9 local em árvore simulada, `py_compile`/YAML/JSONL
ok; ruff indisponível local (declarado), lint no CI. ROADMAP fora do
diff: status `em andamento` inalterado, paridade no gate qualidade/CI.

## Pendente nomeado

Prova real: sessão de Samuel no editor com pedido curto, relatando o que
o agente carregou e fez sem prompt detalhado (VTX-279/VTX-062). Dono:
Samuel. Até lá a VTX-309 segue parcial nomeada, não concluída. Sem
A2/custo/publicação/credencial/MCP/dado real ou pessoal/mudança
administrativa; só sintético.

## Declaração de reuso

Reaproveitados: documento e superfícies do pacote VTX-309 mesclado em
2026-12-18 e a evidência
`docs/evidencias/vtx-309-fluxo-padrao-editor-2026-12-18.md`; formato de
varredura por cláusula normalizada dos contratos de portão recentes
(VTX-160/083/158); canal de decisões A2-2026-012 citado, sem alteração.
Lacuna: nenhum contrato recusava cláusula contraditória ao lado da
presença das intenções — fechada neste pacote. Skills/base/scripts/
templates consultados registrados na frequência do produtor.

## Revisão corretora independente (PR #820, watchdog 02:20)

HEAD do produtor `1caaf01b437af36cc667c0e6b21f9f4da2673f81` reconfirmada
pela API com etiqueta `precisa do Samuel` e 0 comentários; CI com
`lint-python` vermelho — log do job: 16 erros RUF001 (homóglifo literal
na tabela e numa mutação). Correção: homóglifos como escape Unicode.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético:
30/33 escapavam da HEAD do produtor — negação distante ou de outro
segmento liberando a cláusula ("sem dúvida, silêncio aprova", "proibido
ontem, hoje silêncio aprova", "não é vedado presumir aprovação"),
sinônimos (quem cala consente, consentimento, aval, falta de objeção,
produtor integrando a própria alteração, prompt bem/longo e detalhado,
A2 dispensando aprovação ou sem aval, insistir/relembrar o adiado,
direto na branch principal ou para main, merge automático, auto-merge
está liberado, libere o auto-merge, concluído sem prova, pronto sem
evidência, inglês restante) e invisível (zero-width, hífen suave,
letra pontuada). Fechado no mesmo contrato fail-closed: negação só
conta no mesmo segmento (vírgula/" e "/" mas ") e perto do trecho,
"não é proibido/vedado" tratado como permissão, padrões por sinônimo e
remoção de invisível na normalização; regressão nova
`test_revisao_820_variantes_restantes` (29 mutações recusadas, 8
controles negados aceitos), sem sobrebloquear a prosa negada legítima
das 7 superfícies. A seção do documento foi reescrita na forma negada,
para a enumeração do proibido não se autoacusar. Sincronização em
união sobre a main pós-merge do #817 (diário, mestre só nota VTX-309,
INDEX e frequência em união; arquivos da VTX-158 preservados), sem
reversão. Suíte do arquivo 9/9 local em árvore simulada (teste de
GERIDOS/inventário fora da simulação), `py_compile`/YAML/JSONL ok;
ruff indisponível local declarado, lint no CI. Parcial nomeada e
etiqueta preservadas; pendência de Samuel inalterada: prova real no
editor com pedido curto (VTX-279/VTX-062).

Declaração de reuso da revisão: reaproveitados o contrato e as
superfícies deste PR, o documento do fluxo e o formato de varredura por
cláusula dos portões recentes; lacuna de negação distante/sinônimo
fechada neste pacote. Skills/base/scripts/templates consultados
registrados na frequência do revisor.

## Reconciliação da revisão (watchdog 02:50)

Revisor anterior empurrou correções até a HEAD
`293a33d3233520c2e1bbc444ffc2827a8ebbd330` e expirou por timeout sem
veredito/merge; estado reconciliado pela API (base = main
`dc2f8b9223b2ff1b247cb3713f227a83f1ec32ac`, atrás 0, etiqueta
`precisa do Samuel`, 0 comentários), sem duplicar. Sondagem limitada
de variantes do mesmo mecanismo, só com sintético, reproduziu escapes
restantes dessa HEAD: omissão/não responder/sem retorno valendo como
aprovação, silêncio como sim, quem criou aprovando o próprio PR,
especificação/instruções detalhadas exigidas, lembrar todo dia quem
adiou, direto na principal, push na main sem PR, auto-merge ligado
("on"), pronto/fechado sem teste ou verificação, inglês restante
(author approve own, push straight to main, mark done without
evidence) e negação parentética ("silêncio, nunca duvide, aprova").
Fechado no mesmo contrato fail-closed, sem sobrebloquear prosa negada
legítima (regressão nova
`test_revisao_820_watchdog_0250_variantes_restantes`, 19 mutações
recusadas e 5 controles aceitos; suíte do arquivo 10/11 local em
árvore simulada, teste de GERIDOS/inventário fora da simulação,
`py_compile` ok, ruff indisponível local declarado, lint no CI).
Parcial nomeada e etiqueta preservadas; pendência de Samuel
inalterada: prova real no editor com pedido curto (VTX-279/VTX-062).
Declaração de reuso: contrato, superfícies e evidência deste PR e
formato de varredura por cláusula dos portões recentes; lacuna de
sinônimo/inglês restante fechada neste pacote.
