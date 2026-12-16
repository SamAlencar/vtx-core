# Receita de domínio — Auth (VTX-274)

> Decisão: **Supabase Auth adotado com restrições** como provedor padrão;
> **jose adotado** para verificar JWT no servidor. Auth.js e Better Auth:
> **não adotar agora** (motivos abaixo). Revisado em 2026-12-16;
> **próxima revisão: 2027-03-16**. Registro: [`../recursos.yaml`](../recursos.yaml)
> (ids `supabase-auth`, `jose`, `authjs`, `better-auth`). Estar no catálogo
> não autoriza entrar em cliente: projeto novo confirma a escolha em ADR e
> piloto isolado antes de dado real.

## Candidatos oficiais avaliados (API do GitHub, 2026-12-16)

| Candidato | Licença | Manutenção (último push) | Decisão |
|---|---|---|---|
| [supabase/auth](https://github.com/supabase/auth) | MIT | 2026-12-15 | adotado com restrições |
| [panva/jose](https://github.com/panva/jose) | MIT | 2026-12-12 | adotado |
| [nextauthjs/next-auth](https://github.com/nextauthjs/next-auth) (Auth.js) | ISC | 2026-07-22 | não adotar agora |
| [better-auth/better-auth](https://github.com/better-auth/better-auth) | MIT | 2026-12-16 | não adotar agora |

Pins: `@supabase/supabase-js ^2.120.0` no template web-next (lockfile do
projeto fixa a resolução); `jose ^6.3.1` no template de API. A versão do
servidor Supabase Auth hospedado não é controlável pelo cliente — limitação
declarada no registro; quem precisa de pin de servidor usa a imagem oficial
em piloto isolado, com ADR.

## Receita (uso permitido)

1. Login OAuth/OIDC (Google) com PKCE pelo Supabase Auth; sem senha própria
   guardada. Vincular pelo `sub` estável do provedor, nunca só pelo e-mail
   (detalhe em [`../../engenharia/saas-multitenant-auth.md`](../../engenharia/saas-multitenant-auth.md)).
2. Autorização é a linha de membro + RLS no banco; autenticação sozinha não
   concede acesso a organização nenhuma (negar por padrão).
3. API própria verifica o JWT com `jose` pelo JWKS do provedor
   (`templates/api/src/http/auth.ts`); nunca confiar em claim sem assinatura.
4. Sessão curta com refresh rotativo; revogar membro encerra o acesso na
   hora via RLS. `service_role` só no servidor, fora do repo e do chat.
5. Piloto isolado antes de cliente: projeto Supabase de desenvolvimento,
   usuários fictícios, teste de convite/papéis/RLS; conta, plano pago ou
   dado pessoal real exigem decisão do Samuel (A2).

## Segurança

OWASP Cheat Sheets (já adotado, id `owasp-cheatsheets`) é a referência de
sessão/OAuth; token de convite só como hash, uso único e expiração curta;
segredo nunca em repo, chat ou log. Segurança funcional do provedor não foi
auditada aqui — a evidência é metadados oficiais + uso existente nos
templates e no piloto med-hub.

## Não adotados e por quê

- **Auth.js**: duplicaria o provedor já integrado aos templates e o último
  push observado (2026-07-22) é bem anterior aos demais candidatos;
  reavaliar só se a VTX sair do Supabase.
- **Better Auth**: ativo e MIT, mas sem piloto isolado na VTX e sem
  necessidade que o Supabase Auth não cubra; adotar agora seria trocar a
  fronteira de auth sem evidência. Reavaliar na próxima revisão ou se
  surgir requisito de auth self-hosted.
