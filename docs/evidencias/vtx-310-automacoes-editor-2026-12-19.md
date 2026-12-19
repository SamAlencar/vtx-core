# VTX-310 — automações de agente VS Code e Cursor (2026-12-19)

Decisão de Samuel em 2026-12-19: gerar as três automações de agente
aprovadas — quadro do dia diária, manutenção da base semanal e
retrospectiva de etapa — servindo VS Code e Cursor.

## O que cada editor suporta de fato

- **VS Code**: automações locais ou na nuvem a partir de prompt salvo,
  com agenda recorrente; arquivo `.automation.md` (Markdown com
  frontmatter YAML: versão, id, nome, descrição, agenda cron e
  `timeZone: local`) é importável na tela Automations. O arquivo não
  carrega workspace, modelo, permissões nem estado ativo; quem importa
  escolhe e ativa. Fonte: documentação oficial do VS Code,
  "Create and manage agent automations" e referência de formato de
  template de automação, consultadas em 2026-12-19.
- **Cursor**: automações agendadas de agente na nuvem, criadas em
  cursor.com/automations, na janela Agents ou com `/automate`, com
  gatilho Scheduled/cron, prompt e ferramentas configuráveis. Não há
  importação documentada de arquivo do repositório equivalente à do
  VS Code; por isso a superfície `.cursor/automations/` guarda a mesma
  fonte (prompt e cron) para colar/configurar, sem prometer descoberta
  automática. Execução na nuvem pode consumir uso do plano.

## Entrega

- Três arquivos idênticos nas quatro superfícies:
  `.github/automations/`, `.cursor/automations/` e equivalentes em
  `templates/projeto/`, para projeto novo nascer com elas.
- Prompt somente-leitura nas três: sem alterar arquivo, abrir ou
  mesclar PR, despachar agente ou decidir por Samuel.
- README de importação nos dois editores em cada superfície.
- `tests/test_automacoes_editor.py` trava formato, guardas do prompt e
  paridade byte a byte entre superfícies.
- Esqueleto `projeto` 1.2.1 para 1.3.0, inventário e changelog
  atualizados; projetos já gerados copiam manualmente.

## Reuso declarado

Reaproveitados: formato oficial `.automation.md` da documentação do
VS Code; padrão de superfícies espelhadas e paridade testada da
VTX-309; inventário de templates e registro de frequência existentes.
Lacuna: Cursor sem importação de arquivo documentada, nomeada acima;
ativação real nos dois editores é passo de Samuel no editor dele e não
é inferida desta entrega.

## Bolinhas de status no painel (requisito de Samuel, 2026-12-19)

Duas bolinhas no topo do painel de acompanhamento: automação diária e
automação semanal. Verde em dia, amarela precisando de atenção,
vermelha desatualizada. O status nasce do registro estruturado que a
própria automação emite ao rodar, aplicado pelo orquestrador como
evento com última execução e resultado; o painel só lê e deriva a cor
pela idade e pelo resultado, nunca inventa verde sem execução
registrada. Registrado na concepção e no contrato das automações;
nenhum redesenho antes do desenho aprovado.

## Revisão independente (orquestrador, 2026-12-19)

Sincronizado em união sem reversão sobre a main `3f3fa4c8` pós-merge do
PR #840, com a atualização das bolinhas de status relida dos arquivos
locais. Achado de revisão: as automações constavam como arquivos
geridos no inventário, mas fora da lista GERIDOS de
`scripts/sincronizar_regras.py`, e `validar_inventario_templates.py`
falhava; corrigido registrando as oito superfícies do template em
GERIDOS, para projeto gerado receber e sincronizar as automações.
Linha morta do teste de README removida. Declaração de reuso do
revisor: reaproveitados o formato `.automation.md`, o padrão de
superfícies espelhadas da VTX-309, a lista GERIDOS e os validadores de
inventário/backlog existentes; lacuna nomeada inalterada — Cursor sem
importação de arquivo documentada e ativação real com Samuel.
