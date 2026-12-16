# Evidência VTX-293 — limite exato de arquivo com CRLF

Data: 15/12/2026
Base: `8bcf7921239f5668d7c333f8b94def854e815dc1` (main após o PR #417).

## Escopo

Vigésimo segundo incremento técnico, restrito à fronteira inclusiva de 10 MiB quando o JSONL usa separadores CRLF. Não altera parser, produção ou JSON Schema.

## Cobertura adicionada

- Constrói arquivo temporário inteiramente sintético com exatamente `MAX_ARQUIVO_BYTES`.
- Usa um evento válido seguido por linhas em branco com CRLF; cada linha completa respeita o limite individual de conteúdo.
- Completa o tamanho físico exato com bytes de espaço, sem depender de `stat` simulado.
- Confirma que o validador aceita o arquivo no limite, conta um evento e não produz diagnósticos.

## Verificação e limites

- Teste: `tests/test_validar_eventos_auditoria_limite_crlf_exato.py`.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Entrada temporária sintética; nenhum log real, fonte externa, conta, credencial, segredo ou dado pessoal.
- Sem alteração de produção, schema, procedimento operacional, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- ROADMAP não editado manualmente; VTX-293 permanece parcial.

**Produtor não mescla.**
