# Evidência VTX-083 — papéis administrativos preparados, ativação aguardando gatilho (2026-12-17)

VTX-083 segue **aguardando (parcial nomeada)**: o pacote executável de
preparação foi entregue inteiro, mas a tarefa não fecha porque o aceite
final depende do gatilho comercial e de validações que só o Samuel, com
advogado e contador, pode fornecer. Base: `main` em `0227c9a9` (VTX-081 mesclada durante a produção e preservada). PRs
abertos conferidos antes de escrever (#627 VTX-093, #625 VTX-154, #624
VTX-081, #622 VTX-160 — áreas disjuntas; o #622 declara a VTX-083
`aguardando` e este pacote não duplica as minutas dele).

## Aceite no mestre e recorte entregue

Mestre: "Papéis administrativos para software house (comercial,
financeiro, jurídico e LGPD)", entregável
`knowledge/papeis/administrativos/`, status `aguardando`, nota: "iniciar
somente quando a VTX estiver próxima de atender o primeiro cliente.
Não é trabalho executável antes disso. Adaptar os papéis genéricos do
tek-team; assinaturas, atos jurídicos, pagamentos e obrigações fiscais
permanecem sob responsabilidade do Samuel."

Recorte executável sem A2/custo/publicação/dado real, entregue:

- `knowledge/papeis/administrativos/README.md` — índice, regras comuns
  A0–A3, fluxo entre papéis, gatilho de ativação e checklist do dia do
  gatilho.
- `comercial.md` — qualificação, proposta como minuta, funil; preço só
  de condição aprovada pelo Samuel, senão `[A CONFIRMAR — Samuel]`.
- `financeiro.md` — recebíveis, custos e calendário de obrigações com
  fonte do contador; nenhuma movimentação, emissão ou cobrança.
- `juridico.md` — minutas preliminares e mapa de riscos; assinatura e
  publicação do Samuel, validação por advogado.
- `lgpd-encarregado.md` — mapa de dados, direitos do titular e
  preparação de incidente; encarregado formal designado pelo Samuel.
- Cada papel: missão, quando ativar, entradas, saídas por artefato,
  fluxo, limites A2/A3, exemplo sintético nomeado e checklist.
- Registro no catálogo documental (5 documentos, `experimental`,
  proprietário `agente-orquestrador`, revisão em 90 dias, uso
  operacional/sob demanda) e contagens históricas dos testes do
  catálogo atualizadas: 140 registros, 129 completos, 11 pendentes,
  0 sem registro.
- Exclusão justificada dos 5 documentos em `knowledge/roteamento.json`
  (`fora_roteamento`): papel administrativo ainda não é agente em
  `agents/`; descoberta pelo índice do pacote e por linha de intenção
  no `knowledge/INDEX.md`. Roteamento próprio nasce na ativação.
- Teste de contrato `tests/test_vtx083_papeis_administrativos.py`.
- Reconciliação: mestre (nota atualizada, status `aguardando`
  preservado) + diário 2026-12-17, uma entrada `aguardando`; registro de
  frequência do produtor; ROADMAP sem diff esperado (status, título e
  entregável inalterados) — revisor confere a paridade com
  `scripts/gerar_roadmap.py`, nunca edição manual.

## Declaração de reuso

Reaproveitados, sem duplicar conteúdo: governança A0–A3 e regra
definitiva do Samuel (`knowledge/processos/governanca-e-aprovacoes.md`),
SOP/handoff entre agentes, papéis técnicos existentes
(`knowledge/organizacao/papeis-de-agentes.md`), estimativas, métricas da
software house e de produto SaaS, suporte/SLA, assinaturas SaaS BR,
pagamentos, guias de LGPD/compliance/por projeto, privacidade em IA,
isolamento por cliente, cofre de segredos e contas e acessos — todos
citados por link relativo nos documentos novos. Nenhum papel genérico do
tek-team foi copiado (sem acesso a esse repositório nesta sessão); a
adaptação foi feita a partir das fontes internas acima, e a conferência
contra o tek-team, se o Samuel quiser, é item da ativação. Nenhuma
minuta da VTX-160 (PR #622) foi duplicada: o papel jurídico/LGPD aponta
para ela como consumidora futura.

## Verificação do produtor

- Teste de contrato novo executado sobre os arquivos finais preparados
  (ver corpo do PR para o resultado exato); YAML/JSON/JSONL validados
  localmente; links relativos dos documentos novos conferidos contra a
  árvore da `main`.
- Suíte completa, ruff e gerador do ROADMAP não executados localmente
  nesta sessão (declarado); CI integral na HEAD exata e revisão
  independente são o gate. Produtor não mescla nem revisa o próprio PR.

## Restante nomeado (não concluído)

1. **Gatilho comercial (Samuel):** VTX próxima do primeiro cliente;
   só então ativar papéis, criar definições em `agents/` e roteamento.
2. **Validação profissional (Samuel com advogado/contador):** minutas,
   regime/obrigação fiscal e designação formal de encarregado.
3. **Condições comerciais (Samuel):** preços e condições aprovados antes
   de qualquer proposta real.
4. Sem isso, fechar a VTX-083 seria fabricar evidência de operação que
   ainda não existe.

Sem A2 executado, custo, publicação, assinatura, cobrança, segredo ou
dado real/pessoal. Produtor não mescla nem revisa o próprio PR.
