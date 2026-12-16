# VTX-204 — preview Cloudflare publicado e fechamento (2026-12-16)

Build técnico do site da VTX. Esta evidência registra a publicação do
preview gratuito e o fechamento da VTX-204 como **concluída com
evidência**, reconciliando o aceite integral da tarefa.

## Aceite e evidência

Critério de aceite do mestre: site publicado em hospedagem gratuita
permitida para uso comercial, aviso de privacidade, Lighthouse de pelo
menos 90; publicar é A2.

- **Publicação gratuita (A2-2026-005):** Samuel aprovou em 2026-12-16
  14:58 publicar o preview gratuito, sem produção, domínio próprio ou
  custo novo. Às 18:09 escolheu a opção mais robusta, a integração Git,
  em vez de upload direto manual.
- **Aviso de privacidade:** mesclado na origem
  `SamAlencar/vtx-systems-site` PR #1 (merge `0a364dba`) e validado no
  ar em `/privacidade`, com controlador VTX SYSTEMS SOLUCOES EM
  TECNOLOGIA LTDA, CNPJ 65.514.134/0001-76, Presidente Prudente/SP e
  e-mail samuel.vtxsystems@gmail.com.
- **Lighthouse >= 90:** evidenciado na origem no PR #4 (HEAD `bea355ad`,
  merge `8abed25e`): mobile com mediana de performance 94 e
  acessibilidade/best-practices/SEO em 100; desktop 100/100/100/100.
  Ver `docs/evidencias/vtx-204-reconciliacao-parcial-2026-12-16.md`.

## Publicação do preview (2026-12-16 ~18:26–18:30 America/Sao_Paulo)

- Samuel instalou/autorizou o app Cloudflare Workers and Pages somente
  no repositório privado `SamAlencar/vtx-systems-site` e concluiu o
  vínculo da conta GitHub no painel da Cloudflare (projeto
  `vtx-site-template` conectado ao repositório), destravando a API, que
  antes recusava criar projeto Git com erro de instalação (8000011).
- Projeto Pages gratuito `vtx-systems-site-preview` criado pela API
  conectado ao GitHub (owner `SamAlencar`, repo `vtx-systems-site`):
  branch de produção `producao` (criada no repositório na mesma HEAD da
  `main`), `production_deployments_enabled=false`,
  `preview_deployment_setting=custom` com
  `preview_branch_includes=[main]`, build `npm run build`, saída `out`.
  Assim a `main` gera somente preview, nunca produção.
- Deployment preview `68ce2114-2568-4929-9b54-bd325b9624a7`, branch
  `main`, commit `0a364dba1b5e59e1e3ff5fe7a18af210e567c661`, ambiente
  preview, stage deploy **success**.
  - URL do deployment:
    https://68ce2114.vtx-systems-site-preview.pages.dev
  - Alias estável da branch:
    https://main.vtx-systems-site-preview.pages.dev
- Validação no ar: página inicial e `/privacidade` responderam com o
  conteúdo esperado (site institucional VTX SYSTEMS e aviso de
  privacidade com controlador e contato confirmados).
- Deployments automáticos do projeto duplicado `vtx-site-template`
  foram desligados (`production_deployments_enabled=false`, preview
  `none`), para não duplicar deploys do mesmo repositório.
- Sem produção, domínio próprio, DNS ou custo novo. O repositório de
  origem permanece privado.

## Reconciliação no backlog

- Mestre `backlog/projeto.yaml`: VTX-204 `concluído`, com nota de
  fechamento apontando para esta evidência.
- Diário `backlog/2026-12-16.yaml`: entrada única da VTX-204 atualizada
  para `concluído`, mantendo o histórico e citando `A2-2026-005`.
- Entregável `projects/site-vtx/README.md`: checklist e estado final
  atualizados; o item de domínio/DNS/produção permanece aberto por ser
  fora do aceite desta tarefa.
- ROADMAP regenerado pelo gerador oficial `scripts/gerar_roadmap.py`
  no mesmo diff.

## Fora do aceite, não executado

- Produção e domínio próprio: exigem nova decisão A2 de Samuel.
- Páginas de ofertas, formulário que vira lead e funil comercial:
  dependências externas, não aceite desta tarefa.
- E-mail comercial em `components/Contact.tsx` da origem
  (`contato@vtx.systems`): fora do escopo; decidir depois se troca pelo
  e-mail confirmado.

Produtor não mescla nem revisa o próprio PR.
