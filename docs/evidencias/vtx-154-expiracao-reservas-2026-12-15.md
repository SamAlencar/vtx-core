# Evidência VTX-154 — expiração idempotente de reservas pendentes

Data: 2026-12-15  
Base exata: `946bfa7eec402a96bf26ffcae63c215dd440b2bb`.

## Escopo do incremento

- Adiciona a migração `20261215020000_vtx154_expirar_reservas.sql`.
- Define a RPC `vtx_storage_expirar_reservas()`, restrita a `service_role`.
- A rotina altera exclusivamente reservas `pending` cujo `expires_at` já venceu, marcando-as como `released`.
- Retorna a quantidade de linhas alteradas. Reexecuções não alteram reservas já liberadas/confirmadas; chamadas concorrentes disputam o mesmo conjunto por UPDATE atômico.
- Não exclui objetos do bucket, não remove metadados e não recalcula bytes já confirmados.

## Teste

Arquivo: `templates/api/tests/expirar-reservas-vtx154.test.ts`.

O teste Vitest verifica o contrato textual da migração: papel permitido, revogação de EXECUTE dos papéis cliente, filtro de estado e vencimento, ausência de exclusão física e retorno de ROW_COUNT. É um teste estrutural; não equivale à execução PL/pgSQL em PostgreSQL.

## Verificação e limites

- [x] Branch criada diretamente da main informada (`946bfa7eec402a96bf26ffcae63c215dd440b2bb`).
- [x] Uma migração aditiva, um teste dedicado e esta evidência.
- [ ] Execução local e CI integral verde na HEAD exata: pendentes de confirmação após abertura do PR.
- [ ] Revisão independente na HEAD exata.
- [x] Nenhuma conexão PostgreSQL/Supabase ou serviço externo.
- [x] Nenhuma chave, credencial, custo, conta, bucket, deploy, produção ou dado pessoal.
- [x] Produtor não mescla.

## Dependências para persistência real

A migração ainda precisa ser aplicada e testada em um projeto Supabase de desenvolvimento identificado e autorizado. Ainda faltam testes reais de autorização/RLS, concorrência transacional, execução agendada/observabilidade da rotina, integração do backend e upload/download sintético no bucket privado. A rotina aqui criada só libera reservas lógicas expiradas; não limpa objetos físicos nem prova reconciliação de bytes.

VTX-154 permanece parcial até comprovação de persistência real em ambiente dev, sem inferir sucesso operacional a partir deste artefato.
