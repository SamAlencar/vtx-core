# Evidência VTX-293 — sanitização dos diagnósticos do validador

Data: 15/12/2026

## Escopo

Quinto incremento técnico da VTX-293, baseado na main `19ed5c45db174620fa9e82d0df018f185bd171fc`. Corrige uma via de exposição em mensagens de erro do validador JSONL: nomes arbitrários de propriedades desconhecidas podiam aparecer no caminho do erro, apesar de os valores rejeitados serem omitidos.

## Entregas

- `scripts/validar_eventos_auditoria.py`: caminhos de erro preservam somente nomes de campos definidos no schema; segmentos não reconhecidos são substituídos por `[campo-nao-reconhecido]`.
- Ordenação dos diagnósticos usa o mesmo caminho sanitizado, evitando que a ordenação reintroduza nomes não confiáveis.
- `tests/test_validar_eventos_auditoria.py`: teste sintético injeta um marcador no nome de uma propriedade desconhecida e confirma que o diagnóstico não o reproduz, mantendo a identificação genérica do campo.
- Os diagnósticos para campos conhecidos, como `$.action`, continuam específicos.

## Limites

A correção reduz exposição acidental em diagnósticos, mas não é sanitizador de logs. A entrada continua sendo JSONL previamente sanitizado; não usar arquivos brutos. Não foram consultadas contas, permissões, sessões, fontes reais ou logs reais. Sem coleta, retenção, alertas, integração, alteração de acesso, A2, custo, deploy, publicação ou alteração do backlog/ROADMAP.

## Verificação

- Teste local: não executado nesta sessão.
- CI e revisão independente: pendentes na HEAD do PR.
- O caso novo é inteiramente sintético; não contém segredo ou dado pessoal real.

VTX-293 permanece parcial. A auditoria operacional depende de fonte autorizada, consulta somente leitura, evidência sanitizada e revisão humana; qualquer alteração de acesso continua sujeita a A2.
