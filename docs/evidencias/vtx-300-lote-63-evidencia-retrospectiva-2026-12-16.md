# VTX-300 — lote 63: evidência retrospectiva verificável (2026-12-16)

Base: `13280689b063ab89d6c7b0b026dece0b012fa0f0` (44 pendentes no ROADMAP).
Produtor não mescla nem revisa o próprio PR.

## Decisão e critério

Decisão A2-2026-003 de Samuel em 2026-12-16, registrada em
`backlog/decisoes.yaml`: evidência retrospectiva verificável em lotes, sem
inventar proprietário, datas ou maturidade e sem critério frouxo.

Cada registro promovido neste lote tem, já existentes na árvore:

- o documento catalogado;
- a origem já registrada no próprio catálogo;
- um teste existente referenciado no registro;
- este arquivo de evidência, gerado no lote citando origem e teste.

A curadoria é ato datado de 2026-12-16: proprietário `agente-orquestrador`,
maturidade `experimental` com limite nomeado por registro,
`revisado_em: 2026-12-16` e intervalo de revisão de 30 dias. Nenhum
metadado foi inferido da origem: a origem comprova proveniência, o teste
comprova contrato existente e o limite nomeado mantém o registro
experimental.

## Promovidos da fila pendente (8)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/engenharia/pagamentos.md` | decisão de Samuel de 23/10/2026 (Stripe principal, Mercado Pago alternativa) | `tests/test_catalogo_coringa.py` | padrão operacional de pagamentos; não autoriza conta live, contratação, taxas ou credenciais reais |
| `knowledge/ferramentas/mobile/expo.md` | VTX-105, revisão em 30/10/2026 | `tests/test_catalogo_coringa.py` | guia Expo/EAS; não autoriza plano pago, contas de loja, build em nuvem ou submissão |
| `knowledge/ferramentas/observabilidade/sentry.md` | VTX-107, revisão em 31/10/2026 | `tests/test_catalogo_coringa.py` | guia Sentry; não substitui logs, política de privacidade nem avaliação de plano e custos |
| `knowledge/ferramentas/pagamentos/stripe-mercado-pago.md` | ficha comparativa revisada em 31/10/2026 | `tests/test_catalogo_coringa.py` | comparação Stripe × Mercado Pago; preços históricos, reconferir antes de decisão comercial ou ativação |
| `knowledge/ferramentas/radar.md` | princípios atribuídos a Samuel em 24/10/2026 e 23/10/2026 | `tests/test_catalogo_coringa.py` | processo de radar de ferramentas; não autoriza executar código de terceiros, contratar ou copiar código sem licença |
| `knowledge/ferramentas/revisao-periodica.md` | VTX-113 e VTX-129 | `tests/test_catalogo_coringa.py` | procedimento de revisão periódica do catálogo; não promove adoção nem autoriza custo, contrato ou dado pessoal |
| `knowledge/organizacao/papeis-de-agentes.md` | commit 1980883 | `tests/test_catalogo_coringa.py` | referência de papéis de agentes; não comprova aprovação ou operação atual dos agentes |
| `knowledge/processos/pesquisa-de-dominio.md` | commit 26563d0 | `tests/test_catalogo_coringa.py` | método de pesquisa de domínio; não autoriza contornar acesso, copiar normas pagas ou tratar hipóteses como fatos |

## Bloqueados preservados (12, não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, intactas:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md` — a exclusão registrada não foi revogada
  pela decisão A2-2026-003.
- Registros de tarefas não concluídas no status efetivo seguem pendentes,
  intactos: fluxo entre agentes (VTX-010), backup e restauração (VTX-251),
  sandbox de código (VTX-147), contas de serviço (VTX-292), golden paths
  (VTX-285) e LGPD e compliance (VTX-031, `a fazer`).

Após este lote, só restam esses 12 bloqueados na fila pendente.

## Contagens

- Antes (base `1328068`): 134 registros, 114 completos, 20 pendentes, 0 sem registro.
- Depois: **134 registros, 122 completos, 12 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 12 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59, 10 no
  lote 60, 10 no lote 61, 10 no lote 62 e 8 no lote 63. Testes históricos
  atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: após este lote só restam os 12
  bloqueados (6 exclusões de escopo e 6 de tarefas não concluídas), e a
  VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas
  fecharem com evidência.
- Maturidade `experimental` não alega adoção nem operação real de nenhuma
  ferramenta: cada evidência nomeia o limite que mantém o registro
  experimental, sem autorizar conta, custo, deploy ou publicação.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda e o backlog segue com 44 pendentes, sem diff de ROADMAP.
