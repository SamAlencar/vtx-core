# Evidência VTX-154 — resposta RPC malformada no adaptador de expiração

Data: 2026-12-15  
Base exata: `616147eea8a4d583f7f7562b4d07d0a725c0897c`.

## Escopo

- Endurece a fronteira de resposta do adaptador `expirarReservasLote`.
- Antes de acessar `error` e `data`, rejeita envelope nulo, primitivo ou array com erro genérico de resposta inválida.
- Preserva a normalização genérica de falhas RPC, a validação da contagem e a chamada única sem retry.
- Não altera a migração SQL, o contrato da RPC, o scheduler ou o fluxo de upload.

## Testes

Arquivo: `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`.

Quatro respostas mockadas (nulo, string, número e array) verificam rejeição controlada e uma única chamada à dependência. Nenhuma rede, Supabase, credencial ou serviço externo é utilizado.

## Verificação e limites

- [x] Branch criada diretamente da main informada: `616147eea8a4d583f7f7562b4d07d0a725c0897c`.
- [x] Implementação, teste dedicado e evidência próprios.
- [x] Inventário e versão do template API reconciliados.
- [ ] Testes locais executados nesta sessão: não disponíveis via API.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Sem serviço externo, chaves, credenciais, custo, deploy, produção ou dados pessoais.
- [x] VTX-154 permanece parcial; produtor não mescla.

Este teste valida somente a fronteira mockada em TypeScript. Não substitui teste PostgreSQL/PLpgSQL, persistência real ou validação de ambiente dev autorizado.
