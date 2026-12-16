# Handoff entre agentes

Passagem por artefato, um dono por etapa, quem produz não aprova.

## Contrato validável

O payload é YAML e deve obedecer a [handoff.schema.json](handoff.schema.json). Os campos são estritos: campos desconhecidos também são rejeitados.

Campos obrigatórios:

- `schema_version`: versão inteira do contrato (atualmente `1`).
- `origem` e `destino`: identificadores dos agentes/papéis que transferem e recebem.
- `dono`: responsável explícito pela próxima etapa.
- `tarefa`: tarefa e objetivo em uma frase.
- `artefato`: artefato concreto produzido ou a produzir.
- `criterio_saida`: condição verificável para considerar a etapa entregue.
- `estado`: situação declarada do artefato (`pronto`, `em andamento`, `bloqueado` ou `concluído`). O campo não implementa transições nem autoriza execução.
- `evidencias`: ao menos uma referência tipada a PR, commit, teste, arquivo, checklist ou outra evidência verificável.
- `pendencias`: lista explícita; use lista vazia quando não houver.
- `duvidas`: dúvidas que exigem esclarecimento; use lista vazia quando não houver.
- `decisoes.A1`: decisões reversíveis tomadas dentro da autonomia existente.
- `decisoes.A2`: decisões que aguardam aprovação explícita; lista vazia quando não houver.
- `proximo_passo`: ação seguinte concreta.

## Exemplo

```yaml
schema_version: 1
origem: agente-implementador
destino: agente-revisor
dono: agente-revisor
tarefa: "VTX-253: validar o contrato de handoff"
artefato: "knowledge/processos/handoff.md"
criterio_saida: "Payload validado e evidência verificável presente."
estado: pronto
evidencias:
  - tipo: teste
    referencia: tests/test_validar_handoff.py
pendencias: []
duvidas: []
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

Payload incompleto, malformado ou com valor fora do contrato falha fechado e deve voltar ao emissor para correção. Campos de lista sem itens devem ser representados por `[]`; não omita o campo.

## Prompts da VTX-239 e fronteira de transferência

Os cinco prompts de operação foram avaliados:

- `executar-tarefa`: exige o payload validado antes de transferir trabalho a outro agente.
- `revisar-pr`: valida o handoff recebido quando a revisão decorre de transferência; rejeita ausência obrigatória, payload inválido ou sem evidência.
- `auditar-repositorio`: a auditoria é somente leitura e não cria tarefas nem PR; ao entregar relatório a outro agente para continuidade, deve anexar handoff validado. O auditor não registra o diário.
- `registrar-diario`: registrar o diário é uma operação de escrita do próprio agente, não uma transferência; se o registro for delegado/passado a outro agente, exige handoff validado.
- `buscar-repositorio`: a pesquisa retorna recomendações ao solicitante e não delega instalação; se a implementação/avaliação for transferida a outro agente, exige handoff validado.

Assim, todos os prompts citam o contrato e o comando, mas a validação só é obrigatória nos fluxos em que há transferência real de responsabilidade. Não se cria handoff artificial para uma ação executada pelo próprio agente.

## Limites de governança

O schema apenas valida a estrutura e os valores do artefato. Não concede permissões, não aprova decisões A2, não autoriza merge/deploy/gasto e não altera A2/A3. Decisão listada em A2 continua pendente até aprovação pela governança existente. Quem produz não aprova o próprio trabalho.

Este contrato não define máquina de estados, transições, aceite/rejeição operacional, cancelamento, retomada, retry, timeout, idempotência ou correlação de execução; esses temas permanecem nos escopos próprios do backlog.
