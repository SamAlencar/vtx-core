# VTX-300 — lote 54: curadoria com evidência formal (2026-12-16)

Base: `f143a7a60fef2efe1d533ed777cc90e666ac39ec` (50 pendentes no ROADMAP);
ressincronizado contra a main `439a1e78c99980edf6d81bdfb6900472b99179bf`
(pós-merge do PR #565/VTX-186, 49 pendentes), contagens inalteradas e
ROADMAP pelo gerador oficial sem diff nessa main.
Produtor não mescla nem revisa o próprio PR.

## Critério (sem inferência)

Mesmo critério do lote 53: só registros cuja tarefa de origem já está
**concluída com evidência** no mestre (documento, testes e arquivo de
evidência nomeados), registrando a curadoria como ato datado de 2026-12-16:
proprietário `agente-orquestrador`, maturidade `experimental` com o limite
nomeado na evidência de cada registro, `revisado_em: 2026-12-16` e intervalo
de revisão (30 dias para processo operacional, 90 para guia/referência).
Nenhum registro sem essa evidência conjunta foi promovido. As duas exclusões
de escopo F13/IFC da matriz do lote 36 (`versionamento-ifc.md` VTX-151 e
`funcoes-de-dominio.md` VTX-146) não foram promovidas neste lote, mesmo com
tarefa concluída, porque a exclusão de escopo registrada não foi revogada.

## Promovidos da fila pendente (7)

| Documento | Tarefa concluída | Evidência formal |
|---|---|---|
| `knowledge/operacao/devops-sre.md` | VTX-231 | fechamento formal 16/12, `tests/test_devops_sre.py`, `docs/evidencias/vtx-231-fechamento-devops-sre-2026-12-16.md`; sem deploy/rollback real |
| `knowledge/gestao/estimativas.md` | VTX-248 | previsão por throughput, `tests/test_previsao_backlog.py`, `docs/evidencias/vtx-248-previsao-roadmap-2026-12-15.md`; não é promessa de data |
| `knowledge/operacao/contas-e-acessos.md` | VTX-281 | mapa verificado somente-leitura pela API, `tests/test_vtx281_contas_acessos.py`, `docs/evidencias/vtx-281-fechamento-2026-12-15.md`; permissões/sessões/billing não auditados |
| `knowledge/seguranca/auditoria-de-acessos.md` | VTX-293 | registrador append-only com cadeia de hashes, `tests/test_registrar_uso_acesso.py`, `docs/evidencias/vtx-293-registro-uso-2026-12-15.md`; não é WORM |
| `knowledge/engenharia/padroes-de-projeto-ddd.md` | VTX-016 | guia + exercício, `tests/test_padroes_projeto_ddd.py`, `docs/evidencias/vtx-016-exercicio-ddd-2026-12-16.md`; exercício fictício |
| `knowledge/ferramentas/ci-cd/github-actions.md` | VTX-101 | ficha revisada 16/12, `tests/test_guia_github_actions.py`, `docs/evidencias/vtx-101-github-actions-2026-12-16.md`; operação com clientes exige identidade distinta |
| `knowledge/processos/evals-agentes.md` | VTX-254 | método + linha de base, `tests/test_evals_agentes.py`, `docs/evidencias/vtx-254-evals-agentes-2026-12-15.md`; reabertura não observável em 7 dias |

## Contagens

- Antes (base `f143a7a6`): 133 registros, 35 completos, 98 pendentes, 0 sem registro.
- Depois: **133 registros, 42 completos, 91 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 91 pendentes + 6 promovidos no lote 53 + 7 promovidos no lote 54.
  Testes históricos atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado (VTX-186 em merge).
- Templates não foram tocados.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 91 registros continuam pendentes
  porque ainda não têm evidência conjunta de proprietário, maturidade e
  revisão; promovê-los exige o mesmo fechamento formal por tarefa ou decisão
  de curadoria registrada, nunca inferência.
- Maturidade `experimental` não alega operação real: cada evidência nomeia o
  limite que mantém o documento experimental.
- Sem A2, custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py` (49 pendentes na main
  ressincronizada, sem diff e sem mudança de status da VTX-300).
