# Evidência VTX-293 — endurecimento do validador JSONL

Data: 15/12/2026

## Escopo

Sexto incremento técnico da VTX-293, baseado na main `123e436db3cc22552039e02d60ea8678a353a403`. Trata somente o processamento local de eventos JSONL previamente sanitizados, sem alterar o contrato do evento ou habilitar coleta.

## Entregas

- `scripts/validar_eventos_auditoria.py`: captura falhas de profundidade excessiva durante o parsing JSON e durante a avaliação do schema, convertendo-as em diagnósticos controlados por linha, sem traceback.
- `tests/test_validar_eventos_auditoria.py`: adiciona regressão sintética com 10.000 níveis de arrays, acima do limite de recursão do parser Python, e verifica rejeição controlada, sem exceção exposta.
- Mantém limites de arquivo/linha, rejeição de chaves duplicadas, sanitização dos diagnósticos e contrato JSON Schema existentes.

## Verificação

- Limita a 100 diagnósticos por arquivo e interrompe o processamento após o limite, acrescentando uma única mensagem de truncamento; isso evita crescimento ilimitado da lista de erros e saída desproporcional em arquivos com muitas linhas inválidas.
- Caso novo é inteiramente sintético; não usa fonte, conta, sessão, log ou dado real.
- Teste de regressão adicionado para 105 linhas JSON inválidas, verificando exatamente 100 diagnósticos e uma mensagem de truncamento. Execução local não realizada nesta sessão de edição via API; exigir CI integral verde e revisão independente na HEAD exata antes de integração.

## Limites e governança

O validador continua sendo somente leitura e aceita apenas JSONL previamente sanitizado. Não detecta nem redige todos os segredos/PII, não consulta sistemas externos, não altera permissões e não implementa coleta, retenção, alertas ou integração. Sem A2 nova, custo, deploy, publicação ou alteração manual do backlog/ROADMAP.

VTX-293 permanece parcial.
