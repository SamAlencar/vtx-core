# VTX-095/VTX-096 — ADR aceito e interface web (2026-12-16)

## Decisão

Samuel aprovou em 2026-12-16 18:45 (America/Sao_Paulo) Cloudflare
Pages + Access (Free) para a interface interna de acompanhamento,
ativou o Zero Trust Free e autorizou somente
`samuel.vtxsystems@gmail.com` às 18:49. Registrado como
**A2-2026-008** em `backlog/decisoes.yaml`. Proposta comparada em
`docs/evidencias/vtx-095-adr-interface-web-2026-12-16.md`.

## VTX-095 — concluída com evidência

- ADR aceito em `SamAlencar/vtx-acompanhamento`
  `docs/adr/0001-interface-web-acesso-restrito.md`, citando a
  A2-2026-008 e as condições de ativação vinculantes (proteger
  produção, previews e eventual domínio antes de dado real; Allow
  só com e-mails nomeados; PIN de e-mail; teste negativo; build sem
  segredo; teto de 50 usuários com nova A2 acima disso).
- PR #8 do `vtx-acompanhamento`: HEAD final revisada
  `be97c0b6d93b564743fbb3d25005d910dfff159d`, CI
  `preview-and-generator-tests` success, veredito independente na
  HEAD exata, merge `92a5e4dd13a192b745aaaa58b84c129ac48142de`
  confirmado `closed/merged=true`.
- Correção do revisor no mesmo PR (CI vermelho inicial): o gerador
  passou a redigir dado pessoal (e-mail/CPF/CNPJ públicos nas notas
  do backlog) como `[removido]` em vez de bloquear a exportação;
  segredo continua bloqueando. Dois testes novos.

## VTX-096 — parcial nomeada

Entregue e mesclado o pacote de código:

- `web/` estrutura + portfólio somente leitura, sem backend, DOM
  seguro, `noindex,nofollow`, fronteira "sem login = bloqueio"
  declarada; lê o mesmo JSON, nesta etapa somente
  `data/preview.synthetic.json` (sem dado real/segredo/fonte
  externa), com validação de fixture sintética no cliente.
- Build Pages documentado: copia a fixture para `web/data`, destino
  `web`, raiz `/`.
- PR #9 do `vtx-acompanhamento`: HEAD
  `8e90367c7f92655ec8dbc3f769927d9e977c8008`, CI success na HEAD
  exata, veredito independente, merge
  `6879a358d87fb67cf8dd8604324a6c661b26bc74` confirmado
  `closed/merged=true`. Testes locais da suíte completa verdes
  antes do push (45 testes) e `node --check web/app.js`.

Pendência nomeada, dona a aprovação de Samuel: a chamada agrupada à
API da Cloudflare (criar Access protegendo produção e previews com
Allow somente para o e-mail autorizado + projeto Pages
`vtx-acompanhamento-interno` conectado ao GitHub) não foi executada
porque o cartão de aprovação da escrita expirou sem resposta; a URL
ainda não resolve. Sem a publicação protegida e o teste negativo
registrado (sem login, produção e preview respondem a tela de
login), a VTX-096 **não** fecha. Nenhum dado real foi publicado.
