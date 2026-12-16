# dados-com-rls

Exemplo mínimo de tabela pertencente a usuário autenticado, baseado no padrão de isolamento aplicado no med-hub.

1. Copie migrations/001_registros_usuario.sql para supabase/migrations/ e atribua timestamp único.
2. Renomeie tabela/colunas e adapte tipos ao domínio.
3. Garanta vínculo de dono em tabelas filhas (FK composta quando necessário).
4. Aplique em ambiente local descartável e teste com dois usuários distintos antes de ambiente compartilhado.

RLS fica habilitada; USING e WITH CHECK comparam usuario_id a auth.uid(); anon/public não recebem privilégios. O exemplo não concede service_role nem cria RPC privilegiada. O teste estático não substitui ensaio real no Postgres/Supabase.
