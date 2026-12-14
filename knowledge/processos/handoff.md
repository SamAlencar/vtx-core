# Handoff entre agentes

Passagem por artefato, um dono por etapa, quem produz não aprova.

## Contrato validável

O payload é YAML e deve obedecer a [handoff.schema.json](handoff.schema.json). Os campos são estritos: campos desconhecidos também são rejeitados.

Campos obrigatórios:

- `schema_version`: versão inteira do contrato (atualmente `1`).
- `origem` e `destino`: identificadores dos agentes/papéis que transferem e recebem.
- `tarefa`: tarefa e objetivo em uma frase.
- `estado`: situação declarada do artefato (`pronto`, `em andamento`, `bloqueado` ou `concluído`). O campo não implementa transições nem autoriza execução.
- `evidencias`: ao menos uma referência tipada a PR, commit, teste, arquivo, checklist ou outra evidência verificável.
- `pendencias`: lista explícita; use lista vazia quando não houver.
- `decisoes.A1`: decisões reversíveis tomadas dentro da autonomia existente.
- `decisoes.A2`: decisões que aguardam aprovação explícita; lista vazia quando não houver.
- `proximo_passo`: ação seguinte concreta, com responsável implícito no destino ou indicado no texto.

## Exemplo

```yaml
schema_version: 1
origem: agente-implementador
destino: agente-revisor
tarefa: "VTX-253: validar o contrato de handoff"
estado: pronto
evidencias:
  - tipo: teste
    referencia: tests/test_validar_handoff.py
pendencias: []
decisoes:
  A1:
    - "Contrato não define transições de estado."
  A2: []
proximo_passo: "Revisar o PR e conferir o CI na HEAD exata."
```

O validador lê o payload YAML com `yaml.safe_load` e aplica o JSON Schema versionado.

Valide antes de transferir:

```bash
python scripts/validar_handoff.py caminho/do-handoff.yaml
```

Payload incompleto, malformado ou com valor fora do contrato falha fechado e deve voltar ao emissor para correção. A ausência de pendências deve ser representada por `pendencias: []`; não omita o campo.

## Limites de governança

O schema apenas valida a estrutura e os valores do artefato. Não concede permissões, não aprova decisões A2, não autoriza merge/deploy/gasto e não altera A2/A3. Decisão listada em A2 continua pendente até aprovação pela governança existente. Quem produz não aprova o próprio trabalho.

Este contrato não define máquina de estados, transições, aceite/rejeição operacional, cancelamento, retomada, retry, timeout, idempotência ou correlação de execução; esses temas permanecem nos escopos próprios do backlog.
