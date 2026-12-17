# VTX-292 — reconciliação do fluxo por conta de serviço (2026-12-17)

## Estado

Parcial nomeada, não concluída. Aceite no mestre: fluxo aprovado
por ferramenta, nunca conta pessoal compartilhada, com menor
privilégio; entregável `knowledge/operacao/contas-de-servico.md`.
O mestre estava defasado em `a fazer`, mas o pacote normativo já
foi entregue e mesclado no PR #464 (merge `e7fbaa5b`,
`merged=true` reverificado pela API em 2026-12-17, HEAD final
`40c1e0ce`): guia com identidade técnica dedicada por
ferramenta/projeto/ambiente, proibição de conta pessoal
compartilhada, aprovação A2 individual de Samuel antes de
qualquer autenticação, escolha de método (OIDC/OAuth/token
técnico), menor privilégio, fluxo de provisionamento, uso,
auditoria, revisão e offboarding, registro não secreto e
checklist; teste de contrato `tests/test_contas_de_servico.py`;
registro no índice e no roteamento por intenção. O diário de
2026-12-15 já registrava `em andamento` e o mapa de contas e
acessos (VTX-281) confirma: nenhuma conta de serviço
provisionada ou confirmada.

## Entrega executável sem Samuel

O restante executável sem decisão de Samuel era a reconciliação
(padrão VTX-031/253/255), entregue inteira neste pacote:

- `backlog/projeto.yaml`: VTX-292 `a fazer` → `em andamento`, sem
  apagar histórico, com a parcial e a pendência nomeadas nas
  notas.
- `backlog/2026-12-17.yaml`: uma entrada VTX-292 `em andamento`.
- `tests/test_vtx292_reconciliacao.py`: contrato de mestre,
  diários de 2026-12-15 e 2026-12-17, aceite no guia, nenhuma
  conta provisionada no mapa e presença no ROADMAP de pendentes,
  sem duplicar `tests/test_contas_de_servico.py`.
- `registro/frequencia-acesso/2026-12.jsonl`: frequência do
  produtor, com a lacuna do mestre defasado.

Validação local do produtor registrada no PR; ruff e suíte
completa conforme declarado lá (CI integral na HEAD). ROADMAP
sem diff esperado (status efetivo inalterado), regeneração só
pelo gerador oficial.

## Declaração de reuso

Reaproveita o guia e o teste de contrato do PR #464, o mapa de
contas e acessos da VTX-281, o padrão de reconciliação
mestre/diário/evidência/teste das VTX-031/253/255 e o registro
de frequência da VTX-076. Nenhuma dependência nova, nenhum
código copiado de fora do repositório, catálogo VTX-300 não
tocado.

## Limites nomeados (parcial)

- Samuel aprovar uma ferramenta concreta (A2 com finalidade,
  custo, dados acessados e escopos) — ferramenta e
  provisionamento real são decisão dele.
- Depois da aprovação, provisionamento e teste pelo responsável
  autorizado, com evidência sanitizada e registro não secreto no
  mapa de contas e acessos; só então a VTX-292 fecha.

Sem A2 executada, conta, sessão, credencial, custo, publicação,
segredo, dado pessoal ou mudança administrativa. Produtor não
mescla nem revisa o próprio PR.
