# VTX-252 — relatório sanitizado da varredura dos quatro históricos (2026-12-17)

Estado: **parcial nomeada, não concluída**. A varredura dos quatro
históricos foi executada e veio limpa, mas o escopo de repositórios
de clientes segue decisão de Samuel e a rotação de eventual achado
futuro é A2 dele; por isso a VTX-252 segue `em andamento`.

## Execução

- Workflow `.github/workflows/vtx-252-varredura-historico.yml`
  (entregue no PR #631, merge `f1e06241da4a3d5ab71b968bf698404d0cf11955`),
  disparado manualmente (`workflow_dispatch`) pela API, guardado pela
  HEAD exata da `main` do `vtx-core`:
  `b2ebf6901b901967290c79a60f40c0fc6a337f0c`.
- Run `49983272630`, conclusão `success`, tentativa 1, criado em
  2026-12-17T05:23:30Z e concluído em 2026-12-17T05:23:49Z.
- Gitleaks 8.30.1 com SHA-256 fixado e conferido no job
  (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`),
  `detect --no-banner --redact` sem `--log-opts`, checkout de cada
  alvo com `fetch-depth: 0` (histórico completo) e sem credencial
  persistida, permissões mínimas `contents: read`, sem escrita e sem
  artefato. Relatório e log brutos do scanner foram apagados no
  próprio job; só a saída sanitizada abaixo foi lida.

## Resultado sanitizado por repositório

| Repositório | HEAD varrida | Commits no histórico | Achados | Job |
| --- | --- | ---: | ---: | --- |
| `SamAlencar/vtx-acompanhamento` | `0a030542e8f0ea916e424a2177122f05f1557f36` | 84 | 0 | `154069234209` |
| `SamAlencar/plataforma-projetos` | `7fa44ca01fe17df1eaf1e99fe728322e4cfbbf85` | 61 | 0 | `154069233905` |
| `SamAlencar/4medco-med-hub` | `05f0ab925ff07344fd8612b91441c7783616b90c` | 18 | 0 | `154069234364` |
| `SamAlencar/painel-central` | `93a2f927ca6749dd45c326b57025b0b4620b756d` | 110 | 0 | `154069234200` |

Os quatro jobs concluíram com `success` e a saída sanitizada de cada
um registrou `achados: 0` e `resultado: nenhum vazamento encontrado`.
Nenhum valor de segredo, trecho casado, arquivo ou linha foi impresso
ou registrado; não há achado real a rotacionar nesta rodada.

Somado ao histórico do próprio `vtx-core`, já varrido antes (572
commits, sem vazamentos, run `49115919251`), os cinco repositórios
conhecidos da operação estão varridos no histórico completo até as
HEADs acima. Commits futuros não estão cobertos por este relatório;
o workflow manual pode ser redisparado quando necessário.

## Pendências nomeadas (parcial, não concluída)

- **Escopo de repositórios de clientes (dono: Samuel)**: definir se
  há repositórios de clientes além dos cinco conhecidos e como
  varrê-los; a lista de repositórios instalados não identifica quais
  são de clientes e o workflow não acessa repositório privado sem
  credencial, que não foi criada aqui.
- **Rotação de eventual achado (dono: Samuel, A2)**: se uma varredura
  futura encontrar segredo real, a rotação/revogação é decisão A2 de
  Samuel, registrada de forma sanitizada (repositório, regra e
  commit), sem expor o valor.

Sem A2 executada, custo, publicação, segredo, dado pessoal ou mudança
administrativa/de visibilidade nesta rodada. Clones locais da
tentativa anterior, sinalizados por verificação de segurança, não
foram processados; toda a varredura rodou no CI. ROADMAP sem mudança
de status ou contagem (VTX-252 segue pendente), só pelo gerador, sem
edição manual do gerado. Produtor não mescla nem revisa o próprio PR.

## Declaração de reuso

Reaproveitados sem alteração: o workflow somente-leitura entregue no
PR #631 (mesma versão e checksum do Gitleaks do workflow principal,
matriz dos quatro alvos, saída sanitizada), a evidência da rota CI em
[vtx-252-varredura-historico-ci-2026-12-17.md](vtx-252-varredura-historico-ci-2026-12-17.md)
como registro do mecanismo e do bloqueio local, e o plano
`docs/planos/2026-12-13-vtx-252.md`, atualizado com este resultado.
O código novo é só o teste de contrato deste relatório
(`tests/test_vtx252_relatorio_varredura.py`) e esta reconciliação.
