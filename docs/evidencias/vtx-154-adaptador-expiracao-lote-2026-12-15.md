# Evidência VTX-154 — adaptador server-side para expiração em lote

Data: 2026-12-15  
Base exata: `f0ca6a14ee680f61fd7c29d5405b851baa41d09d`.

## Escopo

- Adiciona `expirarReservasLote`, adaptador puro com dependência RPC injetada.
- Encaminha exclusivamente a RPC `vtx_storage_expirar_reservas_lote`, com lote padrão 250 e domínio permitido de 1 a 1.000.
- Valida o limite antes de qualquer chamada e valida a contagem retornada como inteiro entre zero e o limite solicitado.
- Falhas da RPC são convertidas em erro genérico, sem propagar detalhes internos do provedor.
- O cliente RPC deve ser fornecido pelo backend com `service_role`; o adaptador não cria cliente, lê variáveis de ambiente, agenda execuções ou registra dados.

## Testes

Arquivo: `templates/api/tests/expirar-reservas-adaptador-vtx154.test.ts`.

Cobertura: chamada padrão, limites mínimo/máximo, limite inválido sem chamada, falha da RPC, respostas inválidas/acima do lote, resultado zero e ausência de retry implícito. Dependências inteiramente simuladas; nenhum acesso de rede ou Supabase.

## Checklist e limites

- [x] Branch criada diretamente da main `f0ca6a14ee680f61fd7c29d5405b851baa41d09d`.
- [x] Implementação, teste dedicado e evidência próprios.
- [x] Inventário e versão do template API reconciliados.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Nenhum serviço externo, chave, credencial, custo, deploy, produção ou dado pessoal.
- [x] Nenhum nome de projeto Supabase Free ou Cloudflare Pages presumido.
- [x] Nenhum scheduler, worker ou execução automática criado.
- [x] VTX-154 permanece parcial; produtor não mescla.

Este adaptador só prepara a fronteira de chamada. Não comprova configuração de cliente confiável, execução PostgreSQL, concorrência real, agendamento, telemetria ou persistência em ambiente dev.
