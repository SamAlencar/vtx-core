# VTX-051 — preview do front do piloto na Cloudflare (2026-12-16)

Pedido de Samuel em 2026-12-16 22:11: ver o front sem rodar código.

- Projeto Cloudflare Pages: `plataforma-projetos-preview`
  (`plataforma-projetos-preview.pages.dev`), plano gratuito, sem
  domínio próprio nem DNS.
- Integração Git tentada primeiro (preferência robusta): projeto criado
  conectado a `SamAlencar/plataforma-projetos`, branch de produção
  `producao` com `production_deployments_enabled=false`, preview só da
  `master`, destino `web`. O deployment Git foi recusado com erro
  8000032 (branch não encontrada): o app GitHub da Cloudflare não
  alcança esse repositório.
- Alternativa executada: upload direto do conteúdo de `web/` da
  `master` (`21f7c79`), 7 arquivos, só dado sintético.
- Deployment preview `da4cefe3-82f6-424a-83fc-2be3ee698d40`, estágio
  deploy `success` em 2026-12-17T01:12:25Z pela API.
- URLs: https://master.plataforma-projetos-preview.pages.dev (alias) e
  https://da4cefe3.plataforma-projetos-preview.pages.dev.
- Validação: deploy success confirmado pela API; fetch automatizado da
  URL foi recusado com 403 pela proteção do pages.dev, sem contornar.
- Produção segue desligada; VTX-051 continua parcial nomeada.
