# ADR 0002 — Envio do formulário direto à API REST do Supabase

- Status: aceito
- Data: 2026-12-12
- Decisor: agente (A1, dentro do ADR 0001; VTX-201)

## Contexto

O [ADR 0001](0001-destino-formulario-contato.md) decidiu gravar as mensagens numa tabela do Supabase, com o anônimo só inserindo e a leitura só pelo `service_role`. Faltava escolher quem recebe o `POST` de um site estático (`output: export`).

## Opções

1. Navegador → API REST do Supabase (`/rest/v1/contato_mensagens`) com a chave publicável (anon) e RLS só de `INSERT`.
2. Função do Cloudflare Pages que insere com a chave `service_role`.
3. Edge Function do Supabase.

## Decisão

Opção 1. É a menor peça que atende o ADR 0001: nada para hospedar além de `out/`, sem custo e sem segredo no navegador (a chave publicável é pública por desenho).

- Migração [`supabase/migrations/20261212010000_contato.sql`](../../supabase/migrations/20261212010000_contato.sql): RLS ligada; `anon` só tem `INSERT` nas colunas do formulário e uma policy de insert com checagem de tamanho e formato (iguais ao Zod); nenhuma policy de `SELECT`, `UPDATE` ou `DELETE`; `service_role` lê e apaga.
- Limite básico: gatilho `security definer` com `search_path` fixo, num schema que a API não expõe (30 mensagens por minuto e 200 por 24 horas no total, e 3 por e-mail por hora) e intervalo de 1 minuto entre envios no mesmo navegador; honeypot continua.
- O envio usa `Prefer: return=minimal` (devolver a linha exigiria `SELECT`) e manda a chave no `apikey`; a chave anon antiga (JWT) vai também no `Authorization`. O site recusa chave secreta (`sb_secret_...` ou JWT com `service_role`) e não envia.

## Consequências

- **Cota do plano Free:** o teto de 200 por 24 horas limita o pior caso a cerca de 0,5 MB por dia (mensagens de 2000 caracteres), longe dos 500 MB do Free; só o limite por minuto deixaria passar dezenas de milhares de linhas por dia.
- **Troca aceita nos limites globais:** como os tetos de 30 por minuto e 200 por 24 horas valem para todos, quem trocar o e-mail a cada envio pode esgotá-los e bloquear leads legítimos por minutos ou até um dia (o visitante vê "Muitos envios agora" e o e-mail de contato segue na página). Para um template sem captcha, isso é melhor do que deixar a cota aberta.
- O gatilho levanta o código `PT429`, que o PostgREST devolve como HTTP 429; o site mostra o aviso de limite só nesse caso.
- `service_role` sai do `revoke all` junto com os outros papéis (no Supabase as default privileges dão `ALL` a ele) e recebe só `SELECT` e `DELETE`.
- Sem captcha: se houver spam ou o limite global for esgotado de propósito, a evolução é a opção 2 (função com verificação de captcha, por exemplo Turnstile no plano Free), registrada em novo ADR.
- `FORCE ROW LEVEL SECURITY` não é usado: o gatilho conta as linhas como dono da tabela. Os papéis do cliente (`anon`, `authenticated`) continuam sob a RLS.
- Prova local: `scripts/teste-postgres.sh` aplica a migração num Postgres descartável e confere as regras; o CI confere o SQL por parse (`tests/unit/migracao-contato.test.ts`).
