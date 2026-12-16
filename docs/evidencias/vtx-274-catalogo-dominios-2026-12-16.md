# VTX-274 — Catálogo coringa de auth, pagamentos BR, IFC e diagramas (2026-12-16)

Base: main `0693ce5d`. Dependências VTX-266 (curadoria dos 31 em avaliação)
e VTX-267 concluídas. Entregável: `knowledge/ferramentas/recursos.yaml` +
receitas por domínio em `knowledge/ferramentas/receitas/`.

## Aceite, item a item

| Item do aceite | Evidência |
|---|---|
| Candidatos oficiais por domínio | Auth: supabase/auth, panva/jose, nextauthjs/next-auth, better-auth/better-auth. Pagamentos BR: stripe/stripe-node, mercadopago/sdk-nodejs. IFC: IfcOpenShell, ThatOpen/engine_web-ifc, ThatOpen/engine_components. Diagramas: cathrynlavery/diagram-design (já adotado) e mermaid-js/mermaid (em avaliação). Licença SPDX e último push conferidos na API oficial do GitHub em 2026-12-16 (tabela abaixo). |
| Licença, pin, manutenção, segurança, uso permitido | Campos obrigatórios de adotado no `recursos.yaml` (licenca_spdx, pin, manutencao, auditoria, permissoes, compatibilidade, receita, exemplo_local, testes, remocao, custo, proxima_revisao), validados por `tests/test_recursos.py`. Restrições LGPL-3.0 (IfcOpenShell) e MPL-2.0 (web-ifc) nomeadas: uso por import/dependência, sem copiar/modificar upstream. |
| Receita ou motivo de rejeição | Receitas `auth.md`, `pagamentos-br.md`, `ifc.md`, `diagramas.md`; Auth.js e Better Auth descartados com `motivo_rejeicao` + `substituto`; Asaas/Pagar.me não adotados sem ADR (receita de pagamentos); Mermaid segue em avaliação sem promoção. |
| Piloto isolado quando necessário | Cada receita exige piloto isolado antes de cliente (projeto dev/usuários fictícios em auth; modo teste/sandbox em pagamentos; modelo autorizado em IFC; revisão de conteúdo em diagramas). Nenhum piloto novo foi executado nesta tarefa. |
| Nada entra em cliente só por estar no catálogo | Declarado nas quatro receitas e no §3.17 de `bibliotecas-e-recursos.md`; dinheiro real/conta/live, dado pessoal e modelo de cliente seguem decisão do Samuel (A2). |
| Cada domínio tem opção adotada ou não-adoção explícita, com próxima revisão | Auth: Supabase Auth com restrições + jose. Pagamentos BR: Stripe principal e Mercado Pago alternativa, com restrições. IFC: IfcOpenShell, web-ifc e That Open, com restrições. Diagramas: diagramas editoriais adotado. Próxima revisão 2027-03-16 (diagramas editoriais: 2027-03-13). Teste `test_vtx274_cada_dominio_tem_decisao_receita_e_revisao` trava o contrato. |

## Metadados oficiais conferidos (API do GitHub, 2026-12-16)

| Repositório | Licença | Último push |
|---|---|---|
| supabase/auth | MIT | 2026-12-15 |
| panva/jose | MIT | 2026-12-12 |
| nextauthjs/next-auth | ISC | 2026-07-22 |
| better-auth/better-auth | MIT | 2026-12-16 |
| stripe/stripe-node | MIT | 2026-12-16 |
| mercadopago/sdk-nodejs | MIT | 2026-12-04 |
| IfcOpenShell/IfcOpenShell | LGPL-3.0 | 2026-12-16 |
| ThatOpen/engine_web-ifc | MPL-2.0 | 2026-12-15 |
| ThatOpen/engine_components | MIT | 2026-12-08 |
| cathrynlavery/diagram-design | MIT | 2026-12-16 |
| mermaid-js/mermaid | MIT | 2026-12-16 |

## Limites nomeados

- Evidência de metadados oficiais + uso/decisão já registrados (templates
  de auth, decisão Stripe/Mercado Pago e ficha de taxas de 2026-10-31,
  skills/pacote/testes IFC, skill de diagramas com pin/NOTICE). Nenhum
  upstream foi instalado ou executado nesta tarefa; segurança funcional
  não foi auditada.
- SDKs de pagamento ainda não estão instalados em template: o pin exato é
  fixado no lockfile e no ADR do primeiro projeto, antes do piloto —
  registrado como restrição, não como pin inventado.
- Os 31 recursos em avaliação da VTX-266 não mudam; nenhum registro novo
  entrou em avaliação. Mermaid continua em avaliação.
- Sem custo, conta, segredo, dado pessoal, publicação, deploy ou A2.
  Produtor não mescla nem revisa o próprio PR.
