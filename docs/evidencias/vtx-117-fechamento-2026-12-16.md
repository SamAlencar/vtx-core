# VTX-117 — evidência de fechamento (2026-12-16)

Tarefa: Painel Markdown — conexões por projeto e alertas de conexão
(fase F11; entregável `vtx-acompanhamento/painel/conexoes.md`;
depende de VTX-116 e VTX-090).

## Aceite e evidência verificável (SamAlencar/vtx-acompanhamento)

- Conexões por projeto em `painel/conexoes.md` a partir dos manifestos
  VTX-115, somente leitura, fora da árvore Git, modo 0600, sem
  `segredo_ref` — PR #4, merge `219f5f74`.
- Alertas sem verificação > 48 h e expirando em 30 dias (mais vencido,
  timestamp futuro e desconhecido sem metadado) — PR #5, merge
  `a3af12f8`.
- Alerta de conexão quebrada por `resultado` declarado (`ok`/`falha`;
  outro valor rejeitado), fechando a lacuna que mantinha a tarefa
  parcial nos PRs #4/#5 — PR #7, merge `fbdb4f53`, HEAD final
  `77e534d89abfc72508a80cb7e6cabef40402cdf1` sobre a base `4c8ae98c`
  (PR #6, VTX-090), check `preview-and-generator-tests` com conclusão
  `success`; testes sintéticos 21/21 e `painel/EVIDENCIA-VTX-117.md`
  com validação sobre os manifestos reais do vtx-core (2 manifestos,
  0 conexões declaradas, nenhum alerta calculado, nenhum número
  inventado).

## Limites

- Status, timestamp, expiração e resultado são declarados pela origem;
  não provam conectividade ou saúde. Nenhuma conexão foi ativada ou
  testada; fonte de observação real ou credencial exigiria A2 próprio,
  fora deste aceite.
- Relatório real não versionado nem publicado.
- A dependência VTX-090 está entregue no vtx-acompanhamento (PR #6,
  merge `4c8ae98c`); a reconciliação dela no vtx-core segue no PR #559,
  aprovado e aguardando a cadeia de merge — ordem de merge a respeitar
  se a cadeia exigir.
- VTX-095 (depende da VTX-117) fica fora: exige aprovação A2 de
  serviço/custo de Samuel.
- Sem custo, deploy, publicação, segredo, dado pessoal ou mudança
  administrativa.

## Métrica

- Tarefas incluídas/concluídas neste PR: 1/1 (VTX-117).
- Entregável: 3 PRs mesclados no vtx-acompanhamento (#4, #5, #7),
  CI verde na HEAD final do PR #7.

Nota de revisão (2026-12-16): o campo `entregavel` da VTX-117 no mestre foi reapontado para este documento de evidência no vtx-core (mesmo padrão do PR #559/VTX-090), pois o validador do backlog exige entregável existente neste repositório; o entregável funcional segue sendo `painel/conexoes.md` no SamAlencar/vtx-acompanhamento, gerado fora da árvore Git.
