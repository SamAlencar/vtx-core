# Evidência VTX-050 — definição, triagem e PRD do piloto (2026-12-16)

Base: `main` `0693ce5d313522a22adc84bf919afa8eb7ff7611`. Nenhum PR aberto
cobria a VTX-050 ao despachar (conferido via API, `list-prs`).

## Aceite × evidência

| Item do aceite | Evidência |
|---|---|
| Definição do piloto | `projects/plataforma-projetos/docs/produto/PRD.md` §1 e §3, a partir do briefing/entrevista de 31/10/2026 já registrados no README do projeto e em `docs/lacunas-vtx.md` |
| Triagem do tipo pelo guia VTX-066 | `projects/plataforma-projetos/ficha.md` (modelo da §5 do guia) + PRD §2 com as 6 perguntas respondidas na ordem: principal `sistema-web-saas` (VTX-067), módulo obrigatório `agente-ia` (VTX-198), incerteza média/alta, riscos LGPD/pagamento/custo escalonados |
| Seguir o fluxo correspondente | PRD estruturado como artefato da etapa 1 do fluxo VTX-067 (personas/papéis, histórias, RNF, LGPD), com o portão "Samuel aprova escopo e MVP" nomeado na §10 |
| PRD | PRD §§4–9: objetivos/métricas sem meta inventada, escopo do MVP proposto e fora de escopo, histórias MoSCoW, RNF, dependências F13 com estados próprios, riscos |
| Dependências VTX-066..072 concluídas | Diário de 2026-12-11 (VTX-050 volta a `a fazer`) e `docs/decisoes/2026-12-11-decisoes-samuel.md` §5 |
| Reconciliação backlog/diário | Mestre `em andamento` com nota da parcial; uma entrada no diário de 2026-12-16 |
| ROADMAP só pelo gerador oficial | `python3 scripts/gerar_roadmap.py` → "ROADMAP com 58 tarefas pendentes", arquivo idêntico ao da main (mudança de status não altera a lista); nenhum diff de ROADMAP neste pacote |

## Verificação executada localmente (antes do push)

- `python3 -m unittest tests.test_vtx050_plataforma_projetos` → 3 testes OK
  (ficha no modelo da triagem, seções do PRD, links existentes).
- `python3 scripts/validar_backlog.py` → "Backlog e INDEX válidos."
- `python3 scripts/gerar_roadmap.py` → 58 pendentes, sem diff.
- Ruff não disponível no ambiente local do produtor; o lint roda no CI do
  PR sobre a HEAD exata.

## Limites — por que parcial nomeada, não concluída

O fluxo VTX-067 (etapa 1) e o guia VTX-066 (passo 6) exigem aprovação do
escopo/MVP pelo Samuel para a classificação ficar firme. Essa decisão não
foi tomada e não é do produtor inventar: opções A/B/C e recomendação estão
na §10 do PRD. Até lá, VTX-050 fica `em andamento` (parcial nomeada, dono
Samuel) e VTX-051/VTX-052 seguem `aguardando`. Nenhum custo, publicação,
segredo, dado pessoal ou A2 foi executado.

Correção do revisor independente: a ficha nasceu como `ficha.yaml` e o CI
reprovou em `test_isolamento_clientes` (legado em `projects/` só aceita
`.md`/diagrama, VTX-175); convertida para `ficha.md` com o mesmo YAML em
bloco, referências e teste de contrato atualizados, sem mudar a triagem.

## Fechamento — aprovação do Samuel (2026-12-16 20:39)

Samuel aprovou o escopo e o corte do MVP como propostos (opção A da
seção 10 do PRD), decisão **A2-2026-009** em `backlog/decisoes.yaml`.
Com isso o portão da etapa 1 do fluxo VTX-067 está cumprido, a
classificação `sistema-web-saas` + módulo `agente-ia` fica firme e o
aceite integral da VTX-050 (definição, triagem pelo guia VTX-066, fluxo
correspondente e PRD) está evidenciado: VTX-050 **concluída**.

Limites explícitos registrados: a aprovação não autoriza custo,
publicação, dado real nem a execução do piloto. VTX-051 segue
`aguardando` as capacidades F13 centrais e não foi despachada; VTX-052
segue `aguardando` a execução. Decisão reversível antes da VTX-051.
