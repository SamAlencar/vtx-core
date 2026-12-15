# Evidência VTX-154 — pré-validação determinística de nova carga

Data: 2026-12-15

## Escopo

- `core/vtx_ifc/armazenamento.py` adiciona `avaliar_nova_carga(uso_bytes, cota_bytes, tamanho_upload_bytes)`.
- O cálculo informa bytes disponíveis, uso projetado, autorização booleana e limiar projetado (70/85/95%).
- Carga que ultrapassa a cota é rejeitada; uso já acima da cota permanece bloqueado, inclusive para upload de tamanho zero.
- Entradas booleanas, não inteiras e valores negativos/cota não positiva são rejeitados.
- Testes sintéticos cobrem carga permitida, excesso de cota, estado já excedido, limite exato e entradas inválidas.

## Verificações e limites

A suíte `tests/test_armazenamento_cotas.py` é executada pelo CI do PR. Não foi alegada execução local.

A função é uma pré-validação pura, não reserva espaço, não resolve concorrência e não executa upload. A aplicação ainda precisa autorizar o projeto, medir o uso real e realizar reserva transacional antes de transferir bytes. Nenhuma conta, bucket, credencial, provedor, serviço ou custo foi criado. VTX-154 permanece parcial.
