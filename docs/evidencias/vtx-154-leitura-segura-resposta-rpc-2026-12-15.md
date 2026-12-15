# Evidência VTX-154 — leitura segura de propriedades da resposta RPC

Data: 2026-12-15  
Base exata: `b8f68625abcdfcce4c489f3bc718f1a2ecfcbdb4`.

## Escopo

- Complementa o adaptador server-side `expirarReservasLote`.
- Captura exceções lançadas ao ler as propriedades `error` e `data` de objetos não-JSON (por exemplo, getters ou proxies).
- Converte essas falhas em erro genérico de resposta inválida, sem propagar a mensagem interna.
- Preserva a normalização de rejeições da Promise, a validação da contagem, o limite do lote e a chamada única sem retry.

## Testes

Arquivo: `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`.

Dois casos mockados criam getters que lançam exceções ao acessar `error` e `data`. Ambos verificam erro controlado, ausência da mensagem interna e chamada única à dependência. Nenhuma rede, Supabase, PostgreSQL, credencial ou serviço externo é utilizado.

## Verificação e limites

- [x] Branch criada diretamente da main informada: `b8f68625abcdfcce4c489f3bc718f1a2ecfcbdb4`.
- [x] Implementação, testes e evidência próprios.
- [x] Changelog e versão do template API reconciliados.
- [ ] Testes locais executados nesta sessão: não disponíveis via API.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Sem serviço externo, chaves, credenciais, custo, deploy, produção ou dados pessoais.
- [x] VTX-154 permanece parcial; produtor não mescla.

Este incremento cobre exceções de leitura de propriedades em envelopes não-JSON injetados. Não substitui validação PostgreSQL/PLpgSQL, persistência real ou validação de ambiente dev autorizado.
