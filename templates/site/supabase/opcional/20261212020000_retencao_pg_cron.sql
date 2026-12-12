-- VTX-201: retenção das mensagens de contato (ADR 0001): apaga com mais de 12 meses.
-- Opcional, aplicar por projeto (fora de migrations/ porque depende da extensão
-- pg_cron, que não existe no Postgres local do teste). O job roda como dono da
-- tabela, que ignora a RLS e os grants de service_role.
create extension if not exists pg_cron with schema pg_catalog;

select cron.schedule(
  'contato-retencao-12-meses',
  '17 6 * * *',
  $$delete from public.contato_mensagens where criado_em < now() - interval '12 months'$$
);
