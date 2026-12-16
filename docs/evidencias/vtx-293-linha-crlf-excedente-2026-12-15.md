# Evidência VTX-293 — linha acima do limite com CRLF

Data: 15/12/2026
Base: `4e131c55e100c4dbf1a1c2fb259c00116e061c9f` (main após o PR #419).

## Escopo

Vigésimo terceiro incremento técnico, restrito à rejeição de uma linha JSONL cujo conteúdo excede o limite individual em exatamente um byte e termina com CRLF. Não altera o validador de produção, parser ou JSON Schema.

## Cobertura adicionada

- Monta registro de evento inteiramente sintético e completa o conteúdo até `MAX_LINHA_BYTES + 1`.
- Acrescenta CRLF e confirma o tamanho físico esperado (`MAX_LINHA_BYTES + 3`).
- Confirma que a leitura rejeita a linha com diagnóstico de limite, sem contar evento válido.
- Exercita o descarte da continuação da linha sem carregamento integral.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_linha_crlf_excedente.py`.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Entrada temporária sintética; nenhum log real, fonte externa, conta, credencial, segredo ou dado pessoal.
- Sem alteração de produção, schema, procedimento operacional, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
