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
