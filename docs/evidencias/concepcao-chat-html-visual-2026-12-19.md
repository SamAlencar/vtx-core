# Concepção: texto no chat, HTML só para o visual (2026-12-19)

Decisão de Samuel em 2026-12-19 às 11:35: formulário só de perguntas
e respostas é conduzido pelo próprio agente no chat, em etapas, sem
formulário externo; HTML só quando for visual ou interativo e ajudar
a concepção mais completa (layout, fontes, tipo de menu, efeitos
visuais, cores, organização visual), com prévia viva e exportação
testada. Desenho aprovado pelo cliente continua portão da etapa 1.5;
agente/gestor registra as respostas e nunca responde pelo cliente.

## Auditoria

Mandavam formulário HTML para a descoberta inteira: o guia
`knowledge/processos/concepcao-ui-formularios.md` (descoberta em
múltiplos formulários em etapas antes do HTML final), a etapa 1.5 do
SOP em `fluxo-entre-agentes.md` e o fluxo `sistema-web-saas.md`.
Histórico de 2026-12-16/17 preservado no guia; só o instrumento de
cada parte mudou.

## Arquivos alterados

- `knowledge/processos/concepcao-ui-formularios.md` — refinamento no
  topo, descoberta textual em etapas no chat, HTML só visual/
  interativo, papel do gestor e checklist alinhados.
- `knowledge/processos/fluxo-entre-agentes.md` — etapa 1.5 item 1.
- `knowledge/processos/fluxos/sistema-web-saas.md` — tabela e checklist.
- `.cursor/rules/assuntos/frontend-seguranca.mdc` e espelho Copilot,
  no core e em `templates/projeto/` — regra curta.
- `templates/projeto/AGENTS.md` — seção "Concepção de interface".
- `tests/test_formulario_concepcao_ui.py` — paridade do refinamento
  nas superfícies e asserção do SOP alinhada.

## Testes

`test_formulario_concepcao_ui`, `test_regras_assunto_frontend_seguranca`,
`test_metodo_um_pr`, `test_registros_template` e `test_evento_registro`:
OK na cópia de trabalho. Ruff fica para o CI na HEAD exata.

## Reuso e disjunção

Reaproveitados guia, gerador HTML e testes existentes; nenhum arquivo
novo de processo. Não é disjunto dos pacotes metodo-1pr/registros/
evento-json: toca `fluxo-entre-agentes.md` e `templates/projeto/AGENTS.md`.
Juntar no mesmo PR ou sequenciar após o merge, reaplicando sobre a
main nova. Frequência/reuso declarados aqui; evento JSON de registro
entra na integração pelo orquestrador.
