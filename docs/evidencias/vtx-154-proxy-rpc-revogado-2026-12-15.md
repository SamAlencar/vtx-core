# Evidência VTX-154 — envelope RPC com Proxy revogado

Data: 15/12/2026  
Base exata: `72c1e86cacc6ae9591d2fb85b7a39a0dbed1e1fe`.

## Escopo

Incremento corretivo e restrito ao adaptador server-side `expirarReservasLote`. A validação estrutural do envelope retornado pela RPC agora captura exceções lançadas por `Array.isArray` ao receber um Proxy revogado, convertendo-as no erro controlado de resposta inválida.

Antes desta alteração, a leitura de propriedades `error` e `data` já estava protegida contra getters/proxies que lançam exceções, mas a verificação inicial de array podia lançar antes de alcançar esse tratamento. A chamada RPC, o limite do lote, a validação da contagem, o contexto `this` e a política sem retry permanecem inalterados.

## Teste

Arquivo: `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`.

Novo caso sintético:
- a dependência RPC retorna um Proxy revogado;
- o adaptador rejeita com `resposta inválida da RPC de expiração de reservas`;
- a mensagem interna de runtime não é propagada;
- a dependência é chamada uma única vez.

O teste é mockado e não acessa rede, Supabase, PostgreSQL ou serviço externo. A execução local não foi realizada via API; exigir CI integral verde na HEAD exata.

## Limites e governança

- Nenhuma chave, credencial, conta, bucket, custo, deploy, produção ou dado pessoal.
- Nenhuma migração aplicada ou execução operacional criada.
- Persistência real, RLS, integração autenticada e validação PostgreSQL continuam pendentes.
- VTX-154 permanece parcial.
- Produtor não mescla; sem auto-merge.
