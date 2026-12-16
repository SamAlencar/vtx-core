# VTX-300 — lote 59: evidência retrospectiva verificável (2026-12-16)

Base: `e54eb7cf2af56490512de107ad6c0896e1daf0a2` (44 pendentes no ROADMAP).
Produtor não mescla nem revisa o próprio PR.

## Decisão e critério

Decisão A2-2026-003 de Samuel em 2026-12-16, registrada em
`backlog/decisoes.yaml`: evidência retrospectiva verificável em lotes, sem
inventar proprietário, datas ou maturidade e sem critério frouxo.

Cada registro promovido neste lote tem, já existentes na árvore:

- o documento catalogado;
- a origem PR/merge ou commit já registrada no próprio catálogo;
- um teste existente referenciado no registro;
- este arquivo de evidência, gerado no lote citando origem e teste.

A curadoria é ato datado de 2026-12-16: proprietário `agente-orquestrador`,
maturidade `experimental` com limite nomeado por registro,
`revisado_em: 2026-12-16` e intervalo de revisão de 30 dias. Nenhum
metadado foi inferido da origem: a origem comprova proveniência, o teste
comprova contrato existente e o limite nomeado mantém o registro
experimental. Tarefa citada somente quando o título/entregável mapeia o
documento e o status efetivo (mestre + diários) é `concluído`.

## Promovidos da fila pendente (10)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/templates/memoria-projeto/contexto-ativo.md` | VTX-272 e VTX-132 concluídas no status efetivo; PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | modelo de checkpoint; não prova retomada real num projeto nem substitui o estado atual conferido |
| `knowledge/templates/memoria-projeto/decisions.md` | VTX-132 concluída no status efetivo; PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | modelo de decisão leve; decisão cara de reverter pertence a ADR e não fica provada pelo modelo |
| `knowledge/templates/memoria-projeto/observacoes.md` | VTX-132 concluída no status efetivo; PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | modelo de notas tipadas; observação antiga não é fato atual sem conferência de frescor |
| `knowledge/templates/memoria-projeto/padroes.md` | VTX-132 concluída no status efetivo; PR #13 (merge 3e036c4) e PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | modelo de padrões locais; não prova padrão adotado num projeto nem substitui mapa de codebase ou ADR |
| `knowledge/templates/memoria-projeto/troubleshooting.md` | VTX-132 concluída no status efetivo; PR #13 (merge 3e036c4) e PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | modelo de troubleshooting; não prova sintoma resolvido e nunca deve conter segredo ou dado pessoal |
| `knowledge/gestao/gestao-de-projetos.md` | VTX-029 concluída no status efetivo; PR #64 (merge a1306c4) | `tests/test_gestao_projetos.py` | guia de gestão; não prova plano executado nem autoriza preço, contrato ou comunicação externa |
| `knowledge/engenharia/verificacao-rapida.md` | VTX-269 concluída no status efetivo; PR #126 (merge ab42b92) | `tests/test_qualidade_exemplos.py` | lista de verificações mínimas; não substitui CI completo nem revisão independente na HEAD exata |
| `knowledge/processos/porta-para-producao.md` | VTX-222 concluída no status efetivo; PR #220 (merge 661e96a) | `tests/test_fluxo_entre_agentes.py` | processo de portões; não autoriza deploy nem publicação, que seguem decisão A2 de Samuel |
| `knowledge/processos/pacote-de-contexto.md` | VTX-264 concluída no status efetivo; PR #177 (merge 504fc34) | `tests/test_pacote_contexto.py` | especificação do gerador; pacote gerado é somente leitura e não substitui o backlog como fonte |
| `knowledge/tecnologia/design-de-apis.md` | VTX-024 concluída no status efetivo; commit 3d88030 | `tests/test_regras_assunto_testes_api.py` | referência de desenho de APIs; não substitui contrato específico do projeto nem análise de segurança |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, mesmo com
  tarefa concluída e evidência conjunta no caso do piloto Trail-code
  (VTX-186): `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md`
  (VTX-146), `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada pela decisão A2-2026-003.
- Registros de tarefas não concluídas no status efetivo não promovem:
  por exemplo fluxo entre agentes (VTX-010), backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço (VTX-292),
  golden paths (VTX-285) e LGPD e compliance (VTX-031, `a fazer` no
  mestre, apesar de origem PR #63 e teste existente).
- Registros sem teste existente referenciado ficam para lotes seguintes,
  que podem gerar novo teste de contrato antes de promover, conforme a
  decisão; nenhum foi promovido neste lote sem esse teste.

## Contagens

- Antes (base `e54eb7c`): 134 registros, 74 completos, 60 pendentes, 0 sem registro.
- Depois: **134 registros, 84 completos, 50 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 50 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58 e 10 no lote 59. Testes
  históricos atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 50 registros continuam pendentes.
  Os próximos lotes retrospectivos podem promover os que tiverem origem e
  teste verificáveis (ou novo teste de contrato gerado no lote); exclusões
  de escopo e tarefas não concluídas continuam fora até revogação ou
  fechamento formal.
- Maturidade `experimental` não alega operação real: cada evidência nomeia
  o limite que mantém o documento experimental.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda e o backlog segue com 44 pendentes, sem diff de ROADMAP.
