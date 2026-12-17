# VTX-014 — fechamento da governança e aprovações (humano no circuito)

Data: 2026-12-17. Base: `main` `f690712d7e591c5b9b6ada1cfef0cf20877ed2da`
conferida pela API do helper (PRs abertos ao produzir: os de VTX-083 e
VTX-076, não tocados).

## Reverificação

- Mestre `backlog/projeto.yaml`: VTX-014 estava `a fazer`, mas o status
  efetivo já era `concluído` desde `backlog/2026-10-19.yaml`; por isso a
  tarefa não aparecia no `knowledge/ROADMAP.md`. Entregável
  `knowledge/processos/governanca-e-aprovacoes.md` já existia na `main`,
  no `knowledge/INDEX.md` e com teste de contrato da VTX-286.
- `backlog/decisoes.yaml`: decisões vigentes até A2-2026-012 (canal de
  decisões na plataforma, 2026-12-17). Nenhuma decisão nova foi executada
  por esta entrega.
- Ruleset 29515867 reconferido pela API sobre a `main` `f690712d`:
  ativo, sem bypass, `required_approving_review_count=0`,
  `require_code_owner_review=false`, `allow_auto_merge=false` — estado
  idêntico ao descrito na §10 do documento; nenhuma configuração
  administrativa foi alterada.

## Lacunas reais encontradas e corrigidas no mesmo documento

1. O canal de decisões da A2-2026-012 não estava na governança: nova
   §4.3 (registro estruturado como PR, válido só após CI verde, veredito
   na HEAD exata e merge; comentário/issue não prova Samuel; reler na
   `main` antes de executar; canal não operacional até VTX-305/306/308).
2. Não havia regra de que aprovação vale só nos limites registrados:
   nova §3.2 (preview não aprova produção, MVP não aprova custo/dado
   real, piloto sintético não aprova provedor real; dúvida e expiração
   exigem decisão nova; revogação substitui, nunca edita).
3. Quem aprova o quê estava implícito: nova §2.1 (Samuel, cliente,
   aval delegado ao Tzu e revisor independente, sem substituição entre
   eles; em piloto interno os papéis do Samuel continuam distintos).
4. Portões vigentes ausentes: concepção de UI com desenho aprovado pelo
   cliente como portão próprio (aprovar o MVP no PRD não aprova a tela) e
   mudança administrativa de repositório/serviço como A2 (§3).
5. §10 não registrava que o revisor corrige o PR em revisão, inclusive
   CI vermelho, sem ampliar escopo nem executar A2; estado do ruleset
   atualizado para a `main` conferida.

## Evidência

- `tests/test_governanca_aprovacoes.py`: 5 testes novos de contrato
  (quem aprova, limites, portões, canal fail-closed e revisor que
  corrige), 9/9 locais verdes com `python3 -m unittest`.
- Ruff indisponível localmente e suíte completa não rodada localmente
  (declarado); CI integral na HEAD exata do PR é a verificação completa.
- Mestre reconciliado para `concluído` e uma entrada `concluído` no
  diário de 2026-12-17; ROADMAP sem diff esperado (status efetivo,
  título e entregável não mudam), paridade pelo gerador no gate
  qualidade.
- Frequência do produtor registrada em
  `registro/frequencia-acesso/2026-12.jsonl`.

Declaração de reuso: reaproveitados o documento e o teste de contrato
existentes (VTX-286), o registro central de decisões da VTX-257, o canal
de decisões da VTX-304/307 e a concepção de UI vigente; nenhum documento
novo de governança foi criado e nenhuma regra A0–A3 foi enfraquecida.

Limites fora do aceite, com dono: trava administrativa de revisão
(VTX-172/VTX-250/VTX-227, decisão A2 e identidade do revisor de Samuel)
e canal operacional ponta a ponta (VTX-305/306/308). Sem A2 executada,
custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa; só sintético/documental. Produtor não revisa nem mescla
o próprio PR.

## Correção da revisão independente

Sondagem só com texto sintético reproduziu fail-open do contrato de
presença: cláusulas contraditórias acrescentadas ao documento (cliente
aprovando custo/produção, silêncio como aprovação, canal valendo antes
do merge, comentário provando o Samuel, preview aprovando produção e
revisor ampliando escopo/executando A2) passavam nos testes. A §3.2
também não dizia explicitamente que aprovação não se reaproveita em
outra tarefa/projeto/contexto, que condição não cumprida não autoriza
executar e que relato de terceiro/captura/conteúdo encaminhado não prova
aprovação. Correção no mesmo documento e no mesmo contrato: varredura
normalizada por sentença recusando essas variantes sem sobrebloquear a
prosa vigente negada, unicidade/status ancorados da VTX-014 no mestre e
no diário e ausência no ROADMAP. Ruff indisponível local declarado; CI
integral na HEAD final exata é a verificação completa.
