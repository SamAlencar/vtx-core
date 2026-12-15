# Evidência VTX-154 — validação da dependência RPC injetada

Data: 15/12/2026  
Base exata: `27614fc717f1ddf56efb37247436ab35e5f157f3`.

## Escopo

O adaptador `expirarReservasLote` agora valida a dependência injetada antes de invocá-la. Rejeita dependência nula, array, objeto sem método `rpc`, método não funcional e falha ao ler a propriedade (por exemplo, getter/proxy), usando erro controlado sem propagar detalhes internos.

A invocação usa o contexto original do objeto (`this`) e mantém a normalização de exceções síncronas e rejeições assíncronas da RPC. Limites, nome da RPC, payload, validação da contagem e ausência de retry permanecem inalterados.

## Testes

Arquivo: `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`.

Casos adicionais:
- dependência nula, array, objeto vazio e propriedade `rpc` não funcional;
- getter de `rpc` que lança exceção, sem vazar mensagem;
- preservação do contexto do método;
- exceção síncrona da função RPC normalizada.

Os testes usam dependências simuladas. Não acessam rede, Supabase, PostgreSQL ou serviços externos. Execução local não realizada nesta sessão via API; a validação automatizada será o CI integral desta PR na HEAD exata.

## Limites e governança

- Nenhuma chave, credencial, conta, bucket, custo, deploy, produção ou dado pessoal.
- Nenhum scheduler, worker, retry ou execução automática criado.
- Nenhuma migração aplicada; persistência real, RLS e integração operacional permanecem pendentes.
- VTX-154 permanece parcial.
- Produtor não mescla; sem auto-merge.
