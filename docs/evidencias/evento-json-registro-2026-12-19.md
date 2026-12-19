# Evento JSON por atualização de registro — evidência

Decisão de Samuel em 2026-12-19 às 11:25: evento JSON por atualização,
orquestrador aplica. Produtor entrega o evento e não edita arquivo
compartilhado direto; orquestrador é o único escritor de backlog, diário,
decisões/aprovações, frequência e ROADMAP.

## Delta

- `registro/eventos/esquema.json` — schema versionado (versao 1): tarefa,
  status, notas/motivo, evidência, decisão A2, aprovação, frequência/reuso,
  chave de idempotência, autor/papel e data. Conclusão exige evidência;
  aguardando/cancelado exigem motivo; decisão exige evidência.
- `registro/eventos/exemplo.json` — exemplo mínimo.
- `scripts/aplicar_evento_registro.py` — valida fail-closed sem escrever em
  caso de recusa (schema inválido, chave desconhecida, tarefa inexistente,
  conclusão sem evidência, padrão sensível), planeja o novo conteúdo de
  diário/decisões/frequência/ledger, aplica tudo ou nada com rollback,
  regenera o ROADMAP por `scripts/gerar_roadmap.py` e valida com
  `scripts/validar_backlog.py` quando presentes. Idempotente por
  `registro/eventos/aplicados.jsonl` (hash do evento): repetido idêntico é
  no-op, chave reutilizada com conteúdo diferente é recusada. `--dry-run`
  mostra o plano sem escrever. Reaproveita os formatos existentes de
  backlog/diário/decisões (SCHEMA.md, VTX-257), frequência
  (`registro/frequencia-acesso/esquema.json`) e o princípio de registro
  estruturado validado da VTX-304, sem duplicar regra.
- Processo: SOP `knowledge/processos/fluxo-entre-agentes.md` §4.1 e
  checklist do Orquestrador; frase curta no `AGENTS.md` da raiz.
- Template de projeto: cópias do script e do schema/exemplo em
  `templates/projeto/scripts/` e `templates/projeto/registro/eventos/`,
  seção de registros do `templates/projeto/AGENTS.md` atualizada.
- `tests/test_evento_registro.py` — 9 testes: aplicação, idempotência,
  schema inválido, tarefa inexistente, conclusão sem evidência,
  aguardando sem motivo, decisão+frequência, dry-run e schema versionado.

## Testes locais

- `tests.test_evento_registro` + `tests.test_metodo_um_pr` +
  `tests.test_registros_template`: 17 OK.
- Dry-run contra a cópia do core: plano de escrita do diário e do ledger,
  nada escrito.

## Limites nomeados

- Diário e decisões são reescritos via YAML ao aplicar (comentários desses
  arquivos não sobrevivem à reescrita); o conteúdo e o histórico de
  entradas são preservados.
- Índice (`knowledge/INDEX.md`) não tem gerador; continua validado por
  `validar_index.py` no CI e editado quando documento novo entra, fora do
  evento de status.
- Frequência dentro do evento é validada no contrato mínimo (versão,
  tarefa, id); a validação completa segue no agregador/validador existente
  no CI.
