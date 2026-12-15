# Evidência VTX-154 — reserva concorrente de cota em memória

Data: 2026-12-15

## Escopo

- `RegistroReservasMemoria` adiciona reserva atômica em memória sob `threading.Lock`.
- O cálculo soma o uso informado pelo chamador às reservas ativas do mesmo projeto.
- Reservas de projetos distintos são independentes; uma reserva liberada deixa de consumir cota.
- A liberação de identificador inexistente/já liberado retorna falso; identificadores inválidos são rejeitados.
- Teste concorrente executa dez tentativas de 30 bytes contra cota de 100 bytes e confirma exatamente três autorizações.
- Testes adicionais cobrem isolamento por projeto, liberação e validação.

## Verificações e limites

A validação automatizada integral será registrada pelo CI deste PR na HEAD exata. Não foi alegada execução local.

A implementação é volátil e válida somente dentro de um objeto/processo. Não persiste estado, não coordena workers/instâncias, não confirma upload e não substitui reserva transacional/lock em banco. O chamador precisa manter a reserva durante a transferência e liberar/reconciliar em todos os caminhos. Nenhuma conta, bucket, credencial, provedor, serviço ou custo foi criado. VTX-154 permanece parcial.
