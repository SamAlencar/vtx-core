# Evidência VTX-293 — limite inclusivo de 10 MiB por arquivo

Data: 15/12/2026
Base: `f8f81db797ee7a9d1e0dd58fb1ff10a874cdca8b` (main após o merge do PR #414).

## Escopo

Vigésimo primeiro incremento técnico, restrito à fronteira inclusiva do limite máximo de arquivo do validador local de eventos JSONL previamente sanitizados. Não altera parser, produção ou JSON Schema.

## Cobertura adicionada

- Constrói em arquivo temporário um fluxo inteiramente sintético com exatamente `MAX_ARQUIVO_BYTES` (10 MiB).
- Inclui um evento JSON válido seguido apenas por linhas em branco, cada uma respeitando o limite individual de linha.
- Confirma que o tamanho exato do limite é aceito, com um evento validado e nenhum diagnóstico.
- A asserção verifica o tamanho físico do arquivo antes de chamar o validador; não depende de aproximação nem de `stat` simulado.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_limite_exato.py`.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Entrada temporária sintética; nenhum log real, fonte externa, conta, credencial, segredo ou dado pessoal.
- Sem alteração de produção, schema, procedimento operacional, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
