# VTX-051 — concepção de UI com o cliente (feedback de 2026-12-16)

## O que aconteceu

O front do piloto plataforma-projetos foi construído em 2026-12-16
(PRs #8, #9 e #10 do `SamAlencar/plataforma-projetos`, registro no
PR #604) direto a partir do PRD aprovado e do contrato de dados,
com dono de contrato, produtores em áreas disjuntas e revisão
independente. O preview foi publicado na Cloudflare a pedido de
Samuel para ele visualizar sem rodar código.

Em 2026-12-16 às 22:26, Samuel — cliente do piloto — avaliou a
primeira página como bem ruim e apontou a lacuna de processo: não
existia fase de concepção da UI com participação do cliente,
opiniões, feedback e alinhamento de expectativas e necessidades.

## Diagnóstico na base

- `knowledge/processos/fluxo-entre-agentes.md`: as etapas padrão
  iam de requisitos direto para arquitetura e implementação; não
  havia etapa de concepção de interface nem portão de aprovação
  do desenho.
- `knowledge/processos/fluxos/sistema-web-saas.md`: existia etapa
  "UX/UI", mas o portão era apenas "Produto valida contra
  histórias" — o cliente não participava, não havia protótipo
  navegável aprovado nem registro de feedback.
- Aprovação de escopo/MVP no PRD (A2-2026-009) foi tratada na
  prática como se aprovasse também a tela. Não aprova.

## Correção aplicada

- SOP entre agentes: princípio 9 ("interface se concebe com o
  cliente, não se adivinha"), etapa 1.5 obrigatória quando houver
  interface — descoberta com o cliente, referências, jornada e
  telas-chave, protótipo/wireframe navegável com dado sintético,
  rodada de feedback registrada como artefato, alinhamento de
  expectativas e necessidades e aprovação do desenho pelo cliente
  como portão antes de despachar o front definitivo; checklist de
  saída, item no checklist do Orquestrador e item no checklist de
  revisão (PR de front cita o desenho aprovado).
- Fluxo sistema-web-saas: etapa 2 vira "Concepção de UI com o
  cliente", com portão "cliente aprova o desenho", descoberta da
  etapa 1 incluindo expectativas e referências, ponto de aprovação
  explícito e item no checklist de conclusão.
- Teste de contrato em `tests/test_fluxo_entre_agentes.py`
  (`TestConcepcaoUIComClienteVTX051`).

## Como teria mudado o piloto

Com a etapa 1.5, antes de codar o front Samuel teria participado
da descoberta (o que ele, como cliente, espera de um "GitHub de
projetos"), trazido ou aprovado referências, navegado um protótipo
descartável das telas-chave e dado feedback registrado; só o
desenho aprovado viraria front definitivo. O custo de descobrir
que a página estava ruim seria o de ajustar um protótipo, não o de
refazer código revisado e mesclado — e a avaliação dele entraria
como artefato do fluxo, não como surpresa depois do preview.

## Limite nomeado

Esta correção é de processo; o front não foi redesenhado nela. O
feedback concreto de Samuel e a primeira rodada de concepção de UI
do piloto vêm na sequência, e a VTX-051 segue parcial nomeada
(visualizador 3D real, persistência/identidade/storage, parser IFC
real, Tekto/LLM reais, backend/auth e ações executáveis).
