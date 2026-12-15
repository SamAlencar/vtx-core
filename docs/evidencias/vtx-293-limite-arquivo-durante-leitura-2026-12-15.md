# VTX-293 — limite de tamanho durante leitura

## Escopo

Vigésimo incremento técnico, restrito à regressão do limite máximo de 10 MiB quando o tamanho informado inicialmente pelo sistema de arquivos não representa o volume efetivamente lido. Não altera o parser nem o contrato JSON Schema.

## Cobertura adicionada

- Simula arquivo sintético cujo `stat` inicial informa zero bytes.
- Entrega primeiro um evento JSONL válido e, em seguida, conteúdo suficiente para ultrapassar 10 MiB durante a leitura incremental.
- Confirma que o validador aplica o limite sobre os bytes efetivamente lidos e retorna contagem zero, sem preservar resultado parcial.
- O fluxo é inteiramente em memória; nenhum log real, caminho externo, conta ou credencial é consultado.

## Verificação e limites

- Teste determinístico adicionado em `tests/test_validar_eventos_auditoria_limite_durante_leitura.py`.
- Imports do teste organizados conforme os grupos exigidos pelo Ruff após sincronização com a `main`.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Sem alteração de produção, JSON Schema, procedimento operacional, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- Sem logs reais, fontes externas, segredos ou dados pessoais.
- VTX-293 permanece parcial; ROADMAP não editado manualmente.

**Produtor não mescla.**
