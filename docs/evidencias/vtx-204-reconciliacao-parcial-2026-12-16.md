# VTX-204 — reconciliação parcial nomeada (2026-12-16)

Build técnico do site da VTX. Esta evidência reconcilia no `vtx-core` o que já foi
executado e mesclado no repositório de origem `SamAlencar/vtx-systems-site`.
A VTX-204 permanece **em andamento (parcial nomeada)**; nada foi publicado.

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
2. Aviso de privacidade (site PR #1): faltam os dados do controlador e de retenção
   confirmados por Samuel para fechar o texto.

## Reconciliação no backlog

- Mestre `backlog/projeto.yaml`: VTX-204 segue `em andamento`, com nota
  apontando para esta evidência e para as pendências nomeadas.
- Diário `backlog/2026-12-16.yaml`: uma entrada `em andamento` da VTX-204.
- ROADMAP: status efetivo inalterado (em andamento), sem regeneração
  necessária; se o CI exigir, regenerar só pelo gerador oficial
  `scripts/gerar_roadmap.py`.

Sem custo, publicação/deploy, segredo, dado pessoal ou A2 executado.
Produtor não mescla nem revisa o próprio PR.
