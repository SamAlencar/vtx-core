# Evidência VTX-293 — diagnósticos específicos de parsing JSON

Data: 15/12/2026

## Escopo

Décimo sétimo incremento técnico da VTX-293, baseado na `main` `d34595f5dec8cc98fc8441b4c167fab1a235369e` (após a integração do PR #409). Trata somente da precisão dos diagnósticos do parser local de eventos JSONL previamente sanitizados.

## Achado tratado

A revisão técnica do PR #403 observou que erros distintos de parsing eram apresentados como `JSON inválido ou com chave duplicada`, mensagem que não identificava corretamente a causa. O diagnóstico foi separado por categoria, sem incluir o valor rejeitado ou o conteúdo da linha.

## Alterações

- JSON sintaticamente malformado: `JSON malformado`.
- Chaves repetidas: `JSON contém chave duplicada`.
- Constantes não padronizadas: `constante JSON não permitida`.
- Inteiro acima do limite: `inteiro JSON excede limite de dígitos`.
- Surrogate isolado: `Unicode inválido (surrogate isolado)`.
- Atualiza as regressões existentes para exigir a mensagem correspondente e preservar a ausência de eco de conteúdo rejeitado.

## Arquivos

- `scripts/validar_eventos_auditoria.py`
- `tests/test_validar_eventos_auditoria.py`
- Esta evidência.

## Verificação e limites

Testes adicionados/atualizados; execução local não realizada nesta sessão via API. Exigir CI integral verde e revisão independente na HEAD exata antes da integração.

A ferramenta permanece somente leitura e restrita a JSONL previamente sanitizado. Sem fontes reais, contas, credenciais, segredos, dados pessoais, permissões, coleta, integração, retenção, A2 nova, custo, deploy ou publicação. Contrato JSON Schema, backlog e ROADMAP não alterados. VTX-293 permanece parcial. Produtor não mescla.
