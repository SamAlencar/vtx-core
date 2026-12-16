# Evidência VTX-154 — validação de envelope com Proxy revogado

Data: 15/12/2026  
Base exata: `72c1e86cacc6ae9591d2fb85b7a39a0dbed1e1fe`.

## Escopo

Isola a validação estrutural do envelope RPC em `validar-envelope-rpc.ts`. O validador trata exceções de introspecção — inclusive `TypeError` de `Array.isArray` com Proxy revogado — como envelope inválido, sem propagar detalhes internos. O adaptador utiliza o validador após receber a resposta.

## Particularidade do runtime Promise

Uma função RPC tipada como `Promise` não consegue entregar um Proxy revogado como valor resolvido: a resolução/assimilação da Promise tenta inspecionar a propriedade `then` do valor e rejeita antes de o adaptador receber o envelope. Por isso a evidência separa dois comportamentos:
- teste direto do validador puro com Proxy revogado: retorna `false`;
- teste do adaptador com Promise simulada resolvendo para Proxy revogado: normaliza a rejeição de assimilação como `RPC de expiração de reservas indisponível`, sem vazar a mensagem interna e sem retry.

## Arquivos

- `templates/api/src/armazenamento/validar-envelope-rpc.ts`
- `templates/api/src/armazenamento/expirar-reservas.ts`
- `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`

## Verificação e limites

Os testes usam valores sintéticos e mocks. Não acessam rede, Supabase, PostgreSQL ou serviço externo. Aguardar CI integral verde na HEAD exata; a execução local não foi realizada nesta sessão via API.

Nenhuma chave, credencial, conta, bucket, custo, deploy, produção, dado pessoal, migração aplicada ou execução operacional. Persistência real, RLS, integração autenticada e validação PostgreSQL continuam pendentes. VTX-154 permanece parcial. Produtor não mescla; sem auto-merge.
