# Evidência VTX-154 — expiração limitada de reservas pendentes em lotes

Data: 2026-12-15  
Base exata: `10eb8e80fd4925cc5a63991e3e126e7d404b489a`.

## Escopo do incremento

- Adiciona a RPC `vtx_storage_expirar_reservas_lote(integer)`, com lote padrão de 250 e limite máximo de 1.000 registros por chamada.
- Seleciona somente reservas `pending` com `expires_at <= now()`, em ordem determinística por vencimento e identificador.
- Usa `FOR UPDATE SKIP LOCKED` para permitir workers concorrentes sem selecionar as mesmas linhas bloqueadas.
- Atualiza apenas reservas ainda pendentes para `released` e retorna a quantidade efetivamente alterada.
- Exige `service_role`, valida o limite e preserva a RPC anterior sem alteração.
- Não exclui objetos físicos, não altera metadados confirmados e não agenda execução automaticamente.

## Testes

Arquivo: `templates/api/tests/expirar-reservas-lote-vtx154.test.ts`.

O teste Vitest verifica estruturalmente autorização, limite, filtro, ordenação, bloqueio concorrente, atualização restrita e ausência de exclusão física. É um teste contratual do SQL; não equivale à execução PostgreSQL/PLpgSQL nem comprova concorrência real.

## Verificação e limites

- [x] Branch criada diretamente da main `10eb8e80fd4925cc5a63991e3e126e7d404b489a`.
- [x] Migração aditiva, teste dedicado e evidência própria.
- [ ] Teste e CI integral verde na HEAD exata: aguardando CI do PR.
- [ ] Revisão independente na HEAD exata.
- [x] Nenhuma conexão Supabase/PostgreSQL ou serviço externo.
- [x] Nenhuma chave, credencial, conta, bucket, custo, deploy, produção ou dado pessoal.
- [x] Nenhum nome de projeto Supabase Free ou Cloudflare Pages foi presumido.
- [x] Produtor não mescla.

## Limites e continuidade

O limite por chamada reduz o tamanho de cada transação de manutenção; não cria scheduler, worker, telemetria ou política de retry. A função anterior sem limite permanece disponível, portanto este incremento apenas oferece uma alternativa controlada para futura integração. Aplicação da migração, teste PostgreSQL concorrente, escolha/configuração do ambiente dev e integração do backend continuam pendentes de autorização e execução em ambiente identificado.

VTX-154 permanece parcial. Este artefato não comprova persistência real, operação agendada nem limpeza de objetos físicos.
