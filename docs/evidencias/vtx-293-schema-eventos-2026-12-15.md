# VTX-293 — contrato executável do evento de auditoria

Data: 15/12/2026

## Escopo

Segundo incremento da VTX-293, a partir da main `67c197649fbf78cf429a22977c0dd0ad70d64a41`. Formaliza como JSON Schema o evento sanitizado já descrito no procedimento e liga o contrato aos testes existentes.

## Entregas

- `knowledge/seguranca/auditoria-de-acessos.schema.json`: JSON Schema Draft 2020-12, campos permitidos, enumerações de ação/decisão/resultado, timestamp RFC 3339 UTC terminado em Z, limites de tamanho e recusa de propriedades extras.
- `knowledge/seguranca/auditoria-de-acessos.md`: referência ao schema, limites de uso e comando de teste.
- `tests/test_auditoria_acessos.py`: valida o exemplo documental contra o schema e cobre valores inválidos, timestamp não UTC, propriedades desconhecidas e campos opcionais ausentes/nulos.

## Limites

O schema valida estrutura, não sanitiza conteúdo. Não garante ausência de PII ou segredo em strings; portanto, não autoriza ingestão ou publicação de logs brutos. Fonte autorizada, consulta somente leitura e sanitização prévia continuam obrigatórias. Não houve acesso a contas, permissões, sessões ou logs reais; nenhuma credencial, dado pessoal, integração, coleta automática, alteração de acesso, A2, custo, deploy ou publicação.

## Verificação

- Testes locais: não executados nesta sessão; aguardando CI.
- O CI e a revisão independente devem ser avaliados na HEAD final do PR.
- ROADMAP não editado manualmente; não houve mudança no backlog nem no diário.
- Escopo disjunto: nenhum arquivo ou artefato da VTX-300, VTX-148 ou VTX-302 (incluindo B-01 a B-03) foi alterado.
- VTX-293 permanece parcial; o schema não implementa coleta, retenção, alertas ou auditoria operacional de contas.
