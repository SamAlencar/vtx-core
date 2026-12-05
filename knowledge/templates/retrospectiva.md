# Modelo: retrospectiva de entrega

> VTX-205 · Templates. Uma retrospectiva por **entrega encerrada** (incremento do piloto interno ou entrega técnica ao cliente), escrita pelo Orquestrador na etapa 7 do [SOP](../processos/fluxo-entre-agentes.md). Saída: **no máximo 3 ajustes na base**, cada um virando tarefa VTX ou PR. Copie este arquivo; não o edite.

## Como usar

- **Quando:** até 2 dias úteis depois do merge final ou do aceite da entrega. Incidente SEV1/2 tem postmortem próprio (`docs/postmortems/`, ver [DevOps e SRE](../operacao/devops-sre.md)); aqui só o link.
- **Onde salvar:** `projects/<projeto>/docs/retrospectivas/AAAA-MM-DD-<entrega>.md` no vtx-core (piloto interno) ou `docs/retrospectivas/` no repositório do cliente.
- **Entrada:** diário do backlog, PRs e vereditos do revisor, plano em `docs/planos/`. Dado antes de opinião.
- **Sem culpa e sem dado pessoal:** cite papéis (Dev, QA, revisor), não pessoas; nada de cliente final, segredo ou valor de contrato.
- **Limite:** 3 ajustes. Se surgir mais, escolha os 3 de maior efeito e descarte o resto (ou registre como observação, sem tarefa). Sem lição nova, escreva `Nenhum ajuste: <motivo>`.
- **Verificação:** `python scripts/verificar_retrospectiva.py [arquivo]` (sem argumento, confere `projects/*/docs/retrospectivas/`). Recusa mais de 3 ajustes, ajuste sem tarefa VTX ou PR e, no vtx-core, id que não existe no backlog.
- **Fechamento:** cada ajuste entra no `backlog/projeto.yaml` (ou vira PR) no mesmo dia; a retrospectiva cita o id. O ciclo de mudança de regra ou skill segue a [auditoria de skills](../seguranca/auditoria-de-skills.md) quando for de terceiro.

---

<!-- markdownlint-disable-next-line MD025 -->
# Retrospectiva: `<entrega>` (`<projeto>`)

## 1. Dados da entrega

| Campo | Valor |
|---|---|
| Entrega / incremento | `<nome curto>` |
| Período | AAAA-MM-DD a AAAA-MM-DD |
| PRs e release | #000 |
| Prazo planejado × real | `<x dias × y dias>` (erro %) |
| Ciclos de retrabalho no revisor | `<n>` (máximo do SOP: 2 por issue) |
| CI vermelho na HEAD final / incidentes | `<n>` / `<link do postmortem ou "nenhum">` |
| Esforço do Samuel | `<horas ou "nenhum">` |

## 2. O que funcionou

- `<fato com evidência: PR, teste, métrica>`

## 3. O que travou

- `<fato com evidência; causa sistêmica, não pessoa>`

## 4. Ajustes na base (máximo 3)

| # | Ajuste | Onde na base | Tarefa ou PR | Dono |
|---|---|---|---|---|
| 1 | `<o que muda e por quê>` | `knowledge/...` | VTX-000 | `<papel>` |
| 2 | `<o que muda e por quê>` | `.cursor/rules/...` | #000 | `<papel>` |

## 5. Fontes

- `<links dos PRs, diário e plano usados>`

---

## Fontes do modelo

- Schwaber & Sutherland, *The Scrum Guide* (2020), Sprint Retrospective: https://scrumguides.org/scrum-guide.html
- Derby & Larsen, *Agile Retrospectives* (Pragmatic Bookshelf, 2006) — reunir dados antes de decidir ações: https://pragprog.com/titles/dlret/agile-retrospectives/
- Kerth, N., *Project Retrospectives* (2001) — Prime Directive (sem culpa): https://retrospectivewiki.org/index.php?title=The_Prime_Directive
- Google, *Site Reliability Engineering*, cap. Postmortem Culture: https://sre.google/sre-book/postmortem-culture/
- Formato das 3 perguntas já usado na VTX: [Scrum e Kanban adaptados a agentes](../processos/scrum-kanban-agentes.md).
