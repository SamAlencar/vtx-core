# Evidência VTX-293 — UTF-8 inválido isolado por registro

Data: 15/12/2026

## Escopo

Décimo quarto incremento técnico da VTX-293, baseado na `main` `c9d7c08e34297a2226d67f0679d044b89cbba3e2`. Trata somente do comportamento do validador local de JSONL previamente sanitizado diante de bytes UTF-8 inválidos em um registro.

## Achado tratado

A decodificação UTF-8 ocorria fora do tratamento de erro por registro. Um único registro com bytes inválidos acionava o tratamento externo de `UnicodeError`, encerrando a validação do arquivo inteiro com diagnóstico genérico e impedindo a análise dos registros posteriores.

## Entregas

- `scripts/validar_eventos_auditoria.py`: captura `UnicodeDecodeError` no limite do registro, emite apenas `linha N: UTF-8 inválido` e continua a leitura.
- Falhas efetivas de abertura/leitura do arquivo continuam com diagnóstico genérico, sem expor conteúdo.
- `tests/test_validar_eventos_auditoria.py`: ajusta o caso de UTF-8 inválido isolado e adiciona regressão com um registro inválido seguido por evento sintético válido.
- `knowledge/seguranca/auditoria-de-acessos.md`: documenta a continuidade por registro e aponta esta evidência.

## Verificação

Testes adicionados; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata antes de qualquer integração.

## Limites e governança

A ferramenta continua somente leitura e aceita apenas JSONL previamente sanitizado. O tratamento não corrige nem substitui bytes inválidos, não sanitiza PII/segredos e não altera o contrato JSON Schema. Não consulta sistemas externos, não coleta eventos reais e não altera contas, credenciais, permissões ou dados de clientes.

Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP. VTX-293 permanece parcial. Produtor não mescla.
