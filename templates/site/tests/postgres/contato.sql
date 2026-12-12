-- VTX-201: prova ao vivo da migração do contato (scripts/teste-postgres.sh).
-- Dados sintéticos. Cada bloco falha (ON_ERROR_STOP) se a regra não valer.
create or replace function pg_temp.espera_erro(comando text, estados text[]) returns void
language plpgsql as $$
begin
  execute comando;
  raise exception 'deveria falhar: %', comando using errcode = 'VX001';
exception when others then
  if sqlstate = 'VX001' or not (sqlstate = any (estados)) then
    raise exception 'erro inesperado % em: % (%)', sqlstate, comando, sqlerrm;
  end if;
end;
$$;
grant execute on function pg_temp.espera_erro(text, text[]) to anon, authenticated, service_role;

set role anon;
insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade)
values ('Pessoa Teste', 'pessoa@example.com', 'Quero um orçamento para o site.', true);
select pg_temp.espera_erro('select count(*) from public.contato_mensagens', array['42501']);
select pg_temp.espera_erro($q$update public.contato_mensagens set nome = 'Outro Nome'$q$, array['42501']);
select pg_temp.espera_erro('delete from public.contato_mensagens', array['42501']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (id, nome, email, mensagem, aceite_privacidade) values (999, 'Pessoa Teste', 'p2@example.com', 'Mensagem de teste longa.', true)$q$, array['42501', '428C9']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'sem-arroba', 'Mensagem de teste longa.', true)$q$, array['42501', '23514']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'Maiuscula@Example.com', 'Mensagem de teste longa.', true)$q$, array['42501', '23514']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'p3@example.com', 'curta', true)$q$, array['42501', '23514']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'p3@example.com', 'Mensagem de teste longa.', false)$q$, array['42501', '23514']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'p3@example.com', repeat('a', 2001), true)$q$, array['42501', '23514']);
select pg_temp.espera_erro('select privado.contato_limitar_envios()', array['42501', '0A000']);
-- Limite: 3 por e-mail por hora (a primeira já entrou acima).
insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade)
values ('Pessoa Teste', 'pessoa@example.com', 'Segunda mensagem de teste.', true),
       ('Pessoa Teste', 'pessoa@example.com', 'Terceira mensagem de teste.', true);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'pessoa@example.com', 'Quarta mensagem de teste.', true)$q$, array['PT429']);
reset role;

set role authenticated;
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'p4@example.com', 'Mensagem de teste longa.', true)$q$, array['42501']);
select pg_temp.espera_erro('select count(*) from public.contato_mensagens', array['42501']);
reset role;

set role service_role;
do $$
begin
  if (select count(*) from public.contato_mensagens) <> 3 then
    raise exception 'service_role deveria ler as 3 mensagens';
  end if;
end;
$$;
delete from public.contato_mensagens where criado_em < now() - interval '1 day';
select pg_temp.espera_erro($q$update public.contato_mensagens set nome = 'Outro Nome'$q$, array['42501']);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'p5@example.com', 'Mensagem de teste longa.', true)$q$, array['42501']);
reset role;

-- Limite global: 30 por minuto.
set role anon;
insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade)
select 'Pessoa Teste', 'lote' || g || '@example.com', 'Mensagem de teste em lote.', true
from generate_series(1, 27) g;
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'ultimo@example.com', 'Mensagem de teste longa.', true)$q$, array['PT429']);
reset role;

-- Teto de 24 horas: 200 mensagens antigas (fora do minuto) já bloqueiam.
truncate public.contato_mensagens;
alter table public.contato_mensagens disable trigger contato_mensagens_limite;
insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade, criado_em)
select 'Pessoa Teste', 'dia' || g || '@example.com', 'Mensagem de teste do dia.', true, now() - interval '2 hours'
from generate_series(1, 199) g;
alter table public.contato_mensagens enable trigger contato_mensagens_limite;
set role anon;
insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade)
values ('Pessoa Teste', 'dia-200@example.com', 'Mensagem de teste do dia.', true);
select pg_temp.espera_erro($q$insert into public.contato_mensagens (nome, email, mensagem, aceite_privacidade) values ('Pessoa Teste', 'dia-201@example.com', 'Mensagem de teste do dia.', true)$q$, array['PT429']);
reset role;
