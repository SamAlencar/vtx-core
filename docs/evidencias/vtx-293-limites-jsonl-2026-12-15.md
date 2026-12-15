# Evidência VTX-293 — limites de entrada do validador JSONL

Data: 15/12/2026

## Escopo

Quarto incremento técnico da VTX-293, a partir da main `bbed8871a7a8e4a58beaeab70237fea385a19ef1`. O trabalho endurece a fronteira de entrada do CLI local já existente; não amplia o validador para coleta ou sanitização.

## Entregas

- `scripts/validar_eventos_auditoria.py`: limita a leitura a 10 MiB por arquivo e 256 KiB por linha, rejeitando entradas acima dos limites antes de validar os eventos.
- Rejeita objetos JSON com chaves duplicadas, inclusive em estruturas aninhadas, para impedir interpretação ambígua entre parsers.
- Exige que cada linha não vazia tenha um objeto JSON na raiz.
- Rejeita bytes que não sejam UTF-8 válido.
- Mantém mensagens de erro sem reproduzir conteúdo, valores rejeitados ou bytes de entrada.
- `tests/test_validar_eventos_auditoria.py`: adiciona casos sintéticos para arquivo/linha acima do limite, chaves duplicadas, raiz não objeto e UTF-8 inválido.

## Limites de segurança

O CLI continua sendo somente leitura e aceita apenas arquivos JSONL previamente sanitizados. Limites de tamanho e rejeição de chaves duplicadas reduzem risco de consumo excessivo e ambiguidade de parsing; não detectam nem removem PII, tokens, senhas, cookies, IPs ou conteúdo privado. Não usar com logs brutos. Nenhuma conta, permissão, sessão, fonte real ou log real foi consultado. Nenhuma coleta, retenção, alerta, integração, alteração de acesso, A2, custo, deploy ou publicação foi realizada.

## Verificação

- Testes locais: não executados nesta sessão; aguardar CI integral na HEAD do PR.
- Os novos testes são inteiramente sintéticos e não contêm dados de contas ou eventos reais.
- A revisão independente deve conferir o diff e o CI na HEAD exata.
- O PR é disjunto da VTX-300/catálogo e não altera `backlog/2026-12-15.yaml`, compartilhado por PRs concorrentes.
- ROADMAP não foi editado manualmente.

VTX-293 permanece parcial. Este incremento endurece apenas o validador local; não comprova sanitização nem auditoria operacional de contas.
