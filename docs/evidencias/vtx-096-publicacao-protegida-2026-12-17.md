# VTX-096 — publicação protegida e teste negativo (2026-12-17)

## Estado

Concluída com evidência. A interface web de estrutura, login restrito
e portfólio (`SamAlencar/vtx-acompanhamento`, `web/`, somente fixture
sintética, sem backend) está publicada no Cloudflare Pages atrás do
Cloudflare Access, com produção e previews protegidos e teste
negativo sem login registrado. URL de produção:
https://vtx-acompanhamento-interno.pages.dev

Autorização: Samuel, em 2026-12-17 às 06:23 (America/Sao_Paulo),
decisão A2-2026-008 (Cloudflare Pages + Access Free, Allow somente
para o e-mail autorizado, login por PIN, proteger produção e
previews antes de dado real, teste negativo registrado, custo zero).
Execução e verificação por Devi em 2026-12-17; esta reconciliação no
`vtx-core` é do produtor e aguarda revisão independente na HEAD
exata — quem produziu não mescla nem revisa o próprio PR.

## Estado prévio conferido e rota executada

Antes da escrita: nenhum projeto Pages
`vtx-acompanhamento-interno`, nenhum aplicativo Access e o provedor
de identidade `onetimepin` já existente (id
`335964b1-d3d3-413a-acbd-dae0898556a3`). A primeira tentativa de criar
o Access antes do projeto foi recusada com HTTP 400, código 12130
("domain does not belong to zone"), sem efeito. A rota executada foi
uma única escrita agrupada, nesta ordem:

1. Projeto Pages `vtx-acompanhamento-interno` criado conectado ao
   GitHub `SamAlencar/vtx-acompanhamento` (repo_id `1423327927`,
   owner_id `105219321`), com deployments desligados,
   `production_branch` `main`, comando de build documentado no
   `web/README.md` copiando as 5 fixtures sintéticas para `web/data`,
   destino `web` e raiz `/`.
2. Aplicativo Access de previews (id
   `db1ca799-c738-456b-8ac6-640a6bf0849e`), domínio
   `*.vtx-acompanhamento-interno.pages.dev`.
3. Aplicativo Access de produção (id
   `1f855f0c-6e55-49b0-a2d1-027eefb2ce15`), domínio
   `vtx-acompanhamento-interno.pages.dev`.

   Ambos `self_hosted`, `allowed_idps` somente o PIN
   (`onetimepin`), `auto_redirect` e política Allow somente para
   `samuel.vtxsystems@gmail.com`.
4. Deployments habilitados somente depois do Access no lugar
   (produção `true`, preview `all`), de modo que nenhuma superfície
   ficou pública sem login em nenhum momento.
5. Deployment `df478f1b-ef9c-4112-b141-4e5d83572b12`, commit
   `06e740ce0f66f203abe213e03a92ceb8bce7f46c` da `main` do
   `vtx-acompanhamento` (merge do PR #19, preparação do teste
   negativo), estágio deploy `success` em 2026-12-17T09:25:58Z, URL
   hash https://df478f1b.vtx-acompanhamento-interno.pages.dev

## Teste negativo sem login

Em 2026-12-17 às 09:28Z, sem login e sem cookies:

- Produção https://vtx-acompanhamento-interno.pages.dev/ respondeu
  HTTP 302 com `Location` para
  `vtxsystems.cloudflareaccess.com/cdn-cgi/access/login/...`.
- O hostname hash/preview
  https://df478f1b.vtx-acompanhamento-interno.pages.dev também
  respondeu HTTP 302 para o mesmo login do Access.

Ou seja, sem login = bloqueio nas duas superfícies, que é a condição
3 do ADR 0001 e o critério "sem login = bloqueio" do mestre. O
verificador fail-closed `gerador/verificar_acesso.py` (PR #19 do
`vtx-acompanhamento`, 16 testes sintéticos) é o instrumento
registrado para repetir essa conferência.

## Aceite, item a item

- Estrutura e portfólio: `web/` mesclado no `vtx-acompanhamento`
  (PR #9, merge `6879a358`) e publicado pelo deployment acima, a
  partir do commit `06e740ce` da `main`.
- Login restrito: Access em produção e previews, somente PIN e
  política Allow somente para `samuel.vtxsystems@gmail.com`.
- Sem backend: Pages estático servindo `web/` com as 5 fixtures
  sintéticas copiadas para `web/data` no build; nenhum serviço de
  backend foi criado.
- Sem login = bloqueio: teste negativo registrado acima (302 para o
  login do Access em produção e no preview/hash).
- Custo zero, sem domínio próprio e sem DNS: somente o subdomínio
  `pages.dev` do plano Free autorizado na A2-2026-008.
- Só dado sintético: nenhum dado real ou pessoal foi publicado;
  dado real atrás do Access pertence às tarefas seguintes
  (VTX-091/093/094/118), não ao aceite da VTX-096.

## Declaração de reuso

Reaproveita o ADR 0001 e as condições da A2-2026-008 (VTX-095), o
código `web/` e o comando de build do `web/README.md` (VTX-096,
PR #9), o verificador fail-closed do teste negativo (PR #19) e o
padrão evidência + diário + mestre + ROADMAP pelo gerador +
frequência do produtor das reconciliações recentes. Nenhuma
dependência nova, nenhum código copiado de fora dos repositórios,
nenhum segredo registrado.

## Limites nomeados (fora do aceite)

- Teto de 50 usuários do Access Free: acima disso, nova decisão A2
  (condição da A2-2026-008).
- Domínio próprio, dado real atrás do Access e semana de uso real
  são das tarefas seguintes e dos portões de Samuel (VTX-094),
  não desta tarefa.
- A política Allow tem um único e-mail; adicionar pessoas é mudança
  de acesso e pede decisão de Samuel.

ROADMAP regenerado somente pelo gerador oficial no mesmo diff
(VTX-096 sai dos pendentes). Produtor não mescla nem revisa o
próprio PR.
