# VTX-204 — reconciliação parcial nomeada (2026-12-16)

Build técnico do site da VTX. Esta evidência reconcilia no `vtx-core` o que já foi
executado e mesclado no repositório de origem `SamAlencar/vtx-systems-site`.
A VTX-204 permanece **em andamento (parcial nomeada)**; o preview gratuito foi
aprovado por Samuel em 2026-12-16 14:58 (A2-2026-005), mas nada foi publicado
ainda por falta do nome/conexão do projeto Cloudflare Pages.

## Evidência na origem (já mesclada)

- PR #3 do `vtx-systems-site`: atualização de `next`/`eslint-config-next`
  14.1.0 → 14.2.35, resolvendo a pendência de vulnerabilidade conhecida do
  `next@14.1.0` registrada no mestre. Merge `3952eb3f`.
- PR #4 do `vtx-systems-site`: Lighthouse. HEAD `bea355ad`, merge `8abed25e`,
  veredito no comentário `7772266588`. Resultados: mobile com mediana de
  performance 94 e acessibilidade/best-practices/SEO em 100; desktop
  100/100/100/100. Com isso o critério Lighthouse >= 90 do aceite está
  evidenciado localmente na origem.
- PR #2 do `vtx-systems-site`: exportação estática (`output: "export"` +
  `images.unoptimized`, workflow manual `static-export-build.yml` e
  Lighthouse servindo `out/` em vez de `next start`), mesclado depois desta
  reconciliação inicial, ainda em 2026-12-16. HEAD final
  `0f6c2babd9f2400c4f1224c11e986dba90e6a585`, veredito aprovado no
  comentário `7777129101`, merge
  `e3e04954fadbf8d2d3fa866c8bfb85e7ffe3a4c2` (`closed/merged=true`
  conferido pela API). Build local real na árvore idêntica à HEAD final:
  `npm ci` + `next build` com next 14.2.35, rotas `/` e `/_not-found`
  estáticas, `out/` servido localmente com `GET /` → 200.
- Limite da evidência: sem CI na origem — o GitHub Actions do repositório
  privado não alocou runner; os números acima são de execução local
  registrada no PR #4, não de pipeline.

## Pendências nomeadas (não concluídas)

1. Publicação/deploy do site: decisão A2 de Samuel. Nenhuma publicação, deploy,
   domínio ou custo foi executado nesta reconciliação.
2. Aviso de privacidade: fechado na origem (ver seção abaixo); não é mais
   pendência.

## Aviso de privacidade mesclado na origem (2026-12-16)

- PR #1 do `vtx-systems-site`: aviso de privacidade mesclado, HEAD `c9265848`,
  merge `0a364dba`.
- Dados confirmados por Samuel em 2026-12-16: controlador
  VTX SYSTEMS SOLUCOES EM TECNOLOGIA LTDA, nome fantasia VTX SYSTEMS,
  CNPJ 65.514.134/0001-76, Presidente Prudente/SP sem endereço completo,
  e-mail samuel.vtxsystems@gmail.com, retenção confirmada como estava na
  página.
- Evidência: build local real. CI não executado na origem (repositório
  privado sem runner) — limitação nomeada, não CI verde.
- Pendência restante da VTX-204: somente publicação/deploy do site, decisão
  A2 de Samuel, não autorizada. A tarefa segue parcial nomeada.

## Reconciliação no backlog

- Mestre `backlog/projeto.yaml`: VTX-204 segue `em andamento`, com nota
  apontando para esta evidência e para as pendências nomeadas.
- Diário `backlog/2026-12-16.yaml`: uma entrada `em andamento` da VTX-204.
- ROADMAP: status efetivo inalterado (em andamento), sem regeneração
  necessária; se o CI exigir, regenerar só pelo gerador oficial
  `scripts/gerar_roadmap.py`.

Sem custo, publicação/deploy, segredo, dado pessoal ou A2 executado.
Produtor não mescla nem revisa o próprio PR.

## Preview gratuito aprovado, publicação pendente (2026-12-16 14:58)

- Decisão A2-2026-005: Samuel aprovou publicar o preview gratuito do site,
  sem produção, domínio próprio ou custo novo.
- Conferência na origem: `SamAlencar/vtx-systems-site` privado, `main`
  `0a364dba`, exportação estática pronta (`output: "export"`, saída `out/`),
  mas sem workflow de deploy, sem `wrangler.toml` e sem configuração de
  preview; só workflows manuais de build e Lighthouse.
- Rota recomendada: Cloudflare Pages gratuito com integração Git ao
  repositório privado, comando de build `npm run build` e diretório de saída
  `out`. Isso não exige tornar o repositório público nem chave no chat.
- Falta exatamente: Samuel informar o nome do projeto Cloudflare Pages já
  criado e conectar o repositório `SamAlencar/vtx-systems-site` a esse
  projeto no painel da Cloudflare (ou autorizar rota alternativa). Sem isso,
  qualquer URL seria inventada.
- GitHub Pages não foi usado: em repositório privado ele exigiria plano pago
  ou tornar o repositório público, nenhum dos dois autorizado nesta decisão.
- Após a conexão, validar a URL do preview (página inicial e `/privacidade`)
  e só então reconciliar a VTX-204 como concluída ou parcial nomeada.

## Conta Cloudflare conectada, preview ainda não publicado (2026-12-16 15:39)

- Conta Cloudflare de Samuel conectada ao Muse pelo conector oficial
  (status `connected`, uma conta). Projetos Pages existentes conferidos:
  só `vtx-site-template` (sem fonte Git), que não é o site institucional.
- Tentativa de criar projeto Pages com integração Git ao repositório privado
  `SamAlencar/vtx-systems-site` falhou na API da Cloudflare com erro de
  instalação Git do Pages (a instalação GitHub da Cloudflare não alcança o
  repositório). Nenhum projeto com fonte Git foi criado.
- Projeto Pages gratuito `vtx-systems-site-preview` criado sem fonte Git,
  branch de produção `producao` (inexistente), para que qualquer deployment
  da `main` seja preview, nunca produção. Subdomínio reservado:
  `vtx-systems-site-preview.pages.dev`. Nenhum deployment foi criado e a
  URL ainda não serve o site.
- Build local real da `main` `0a364dba` executado: `npm ci` +
  `npm run build`, rotas `/`, `/_not-found` e `/privacidade` estáticas,
  `out/` com 31 arquivos (1,3 MB).
- Upload direto dos assets não concluído nesta rodada: os arquivos maiores
  excedem o limite de argumento da ferramenta do conector e a transferência
  intermediária tentada foi bloqueada; a etapa seguinte aguardava aprovação
  que expirou sem resposta, portanto não foi executada.
- Pendência nomeada: concluir o upload direto do build já pronto (ou
  instalar/autorizar o app GitHub da Cloudflare no repositório do site) e
  validar a URL do preview (inicial e `/privacidade`). Sem produção,
  domínio, DNS ou custo novo. VTX-204 permanece em andamento.
