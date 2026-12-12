-- VTX-201: mensagens do formulário de contato (ADR 0001 e 0002).
-- O visitante anônimo só INSERE, pela API REST do Supabase com a chave
-- publicável; ninguém além do service_role lê. Sem dado pessoal em seed.
-- Aplicar num projeto Supabase: supabase db push (ou colar no SQL Editor).

create table if not exists public.contato_mensagens (
  id bigint generated always as identity primary key,
  nome text not null check (char_length(btrim(nome)) between 2 and 100),
  email text not null check (
    char_length(email) <= 254
    and email = lower(email)
    and email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
  ),
  mensagem text not null check (char_length(btrim(mensagem)) between 10 and 2000),
  aceite_privacidade boolean not null check (aceite_privacidade),
  criado_em timestamptz not null default now()
);

-- Índices para o gatilho de limite e para a leitura por data no painel.
create index if not exists contato_mensagens_criado_em_idx on public.contato_mensagens (criado_em);
create index if not exists contato_mensagens_email_criado_em_idx on public.contato_mensagens (email, criado_em);

-- RLS ligada. Não usamos FORCE: o gatilho de limite roda como dono da tabela
-- (security definer) e precisa contar as linhas; anon e authenticated seguem
-- sob a RLS e o dono não é usado por cliente nenhum.
alter table public.contato_mensagens enable row level security;

-- No Supabase as default privileges dão ALL a anon, authenticated e service_role
-- em tabela nova do public: revoga de todos e concede só o necessário.
revoke all on table public.contato_mensagens from public, anon, authenticated, service_role;
-- Só as colunas do formulário: id e criado_em nascem no banco.
grant insert (nome, email, mensagem, aceite_privacidade) on table public.contato_mensagens to anon;
-- Leitura e limpeza (retenção) só no servidor, com a chave service_role (que
-- ignora a RLS, mas fica sem insert e update).
grant select, delete on table public.contato_mensagens to service_role;

drop policy if exists contato_mensagens_insert_anon on public.contato_mensagens;
create policy contato_mensagens_insert_anon on public.contato_mensagens
  for insert to anon
  with check (
    char_length(btrim(nome)) between 2 and 100
    and char_length(email) <= 254
    and email = lower(email)
    and email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
    and char_length(btrim(mensagem)) between 10 and 2000
    and aceite_privacidade is true
  );
-- Sem policy de select, update ou delete: com RLS ligada, isso nega tudo ao anon.

-- Limite básico contra abuso: até 30 mensagens por minuto e 200 por 24 horas
-- no total, e 3 por e-mail por hora. O teto de 24 horas é o que protege a cota
-- do plano Free (pior caso ~0,5 MB/dia com mensagens de 2000 caracteres). Fica num schema que a API REST
-- não expõe e não pode ser chamado por RPC (devolve trigger). O código PT429
-- vira HTTP 429 no PostgREST. Troca aceita: o limite global pode ser esgotado
-- por quem troca o e-mail (ver ADR 0002).
create schema if not exists privado;
revoke all on schema privado from public, anon, authenticated;

create or replace function privado.contato_limitar_envios() returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  if (
    select count(*) from public.contato_mensagens
    where criado_em > now() - interval '1 minute'
  ) >= 30 then
    raise exception 'limite de envios atingido; tente mais tarde' using errcode = 'PT429';
  end if;
  if (
    select count(*) from public.contato_mensagens
    where criado_em > now() - interval '24 hours'
  ) >= 200 then
    raise exception 'limite de envios atingido; tente mais tarde' using errcode = 'PT429';
  end if;
  if (
    select count(*) from public.contato_mensagens
    where email = new.email and criado_em > now() - interval '1 hour'
  ) >= 3 then
    raise exception 'limite de envios atingido; tente mais tarde' using errcode = 'PT429';
  end if;
  return new;
end;
$$;

revoke all on function privado.contato_limitar_envios() from public, anon, authenticated;

drop trigger if exists contato_mensagens_limite on public.contato_mensagens;
create trigger contato_mensagens_limite
  before insert on public.contato_mensagens
  for each row execute function privado.contato_limitar_envios();
