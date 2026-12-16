# Site institucional da VTX — build técnico

> **VTX-204 · F14 · Em andamento.** Este documento é o ponteiro técnico do projeto. O código-fonte permanece no repositório privado [SamAlencar/vtx-systems-site](https://github.com/SamAlencar/vtx-systems-site); não copiar código, dados, credenciais ou configurações privadas para o vtx-core.

## 1. Objetivo e limites

Preparar o site institucional da VTX SYSTEMS para publicação em hospedagem gratuita compatível com uso comercial, com aviso de privacidade e Lighthouse mínimo de 90.

Esta entrega não autoriza:
- criar conta ou projeto de hospedagem em nome da VTX;
- conectar o repositório privado a um provedor;
- configurar DNS, domínio, redirecionamentos ou e-mail;
- publicar preview público ou produção;
- assumir custos, habilitar add-ons ou fornecer credenciais.

**Toda publicação em produção é A2 do Samuel.** Esta documentação prepara a decisão, mas não a solicita nem a presume.

Fora do escopo: páginas de ofertas, formulário de captação/lead e funil comercial, que dependem dos agentes de marketing/vendas.

## 2. Origem e baseline auditada

- Repositório: [SamAlencar/vtx-systems-site](https://github.com/SamAlencar/vtx-systems-site) (privado).
- Branch de referência: `main`.
- HEAD da auditoria documental inicial em 14/12/2026: `511f5eb0908d141a872336ee295015d20c33e8e4`.
- HEAD usada na validação real do build estático em 14/12/2026: `5b8e79657a1a502357efc1577b066eafd006d64f`.
- Stack observada: Next.js 14.1.0 (App Router), React 18, TypeScript, Tailwind CSS, Framer Motion e Lucide React.
- Estrutura observada: uma rota principal em `app/page.tsx`, layout em `app/layout.tsx` e componentes em `components/`.
- Seções: Hero, Sobre, Serviços, Diferenciais, CTA, Contato e Rodapé.
- Contato atual: links `mailto:` e WhatsApp externo. Não foi identificado formulário de envio, checkout, rota de API, autenticação ou banco de dados na árvore e nos arquivos inspecionados.
- `next.config.mjs` ainda não declara `output: "export"`.
- O inventário consultado não contém política de privacidade, sitemap, robots.txt, workflow de CI ou configuração de Lighthouse.
- O `package.json` declara `build: next build`, `start: next start` e `lint: next lint`; dependências e lockfile pertencem à origem privada e devem ser alterados lá, não neste repositório.

A auditoria inicial foi documental via API do GitHub. Em seguida, o revisor final (Devi) baixou a origem via API na HEAD `5b8e79657a1a502357efc1577b066eafd006d64f` e executou localmente `npm ci` e `npm run build`: ambos concluíram com sucesso, com `npm run build` em exit 0. O Next.js 14.1.0 gerou 4/4 páginas estáticas; `out/` contém 1,2 MB e 28 arquivos, e `out/index.html` tem 32 KB. Esta evidência comprova a execução do build estático nessa HEAD; não comprova Lighthouse, validação em navegador, aviso de privacidade nem publicação.

## 3. Hospedagem candidata

**Cloudflare Pages Free com exportação estática do Next.js** é a primeira opção técnica a validar.

Fundamentos e ressalvas:
- O Next.js suporta exportação estática por `output: "export"`; `next build` gera o diretório `out/`, servível por hospedagem estática. Recursos que exigem servidor Node.js não são suportados nesse modo: [Next.js — Static Exports](https://nextjs.org/docs/app/guides/static-exports).
- Cloudflare Pages oferece hospedagem de arquivos estáticos; a documentação lista, no plano Free, até 500 builds/mês, um build simultâneo, até 20.000 arquivos e 25 MiB por arquivo: [limites do Pages](https://developers.cloudflare.com/pages/platform/limits/).
- O acordo de autoatendimento proíbe, em serviços gratuitos, processar/coletar dados de cartões de crédito em propriedades hospedadas e também restringe contratar em nome de terceiros: [Cloudflare — Subscription Agreement, §2.2.1](https://www.cloudflare.com/terms/).
- Os termos específicos da Developer Platform incluem Pages e reconhecem expressamente que a plataforma pode hospedar conteúdo: [Cloudflare — Developer Platform Terms](https://www.cloudflare.com/service-specific-terms-developer-platform/).
- A página de planos descreve o Free como voltado a projetos pessoais/de hobby que não sejam críticos para o negócio. O Free não deve ser tratado como SLA ou garantia de continuidade: [planos Cloudflare](https://www.cloudflare.com/plans/).

**Conclusão provisória:** os termos consultados não apresentam uma proibição geral explícita a um site institucional comercial estático; contudo, a descrição do plano Free e a ausência de SLA exigem confirmação dos termos vigentes e aceitação do risco antes da publicação. A conta e o projeto, se aprovados, devem pertencer à própria VTX, não ser criados em nome de terceiro.

Alternativa a reavaliar se o Pages não atender: outro host estático gratuito com permissão comercial expressa e limites adequados. Não usar Vercel Hobby como pressuposto de hospedagem comercial.

## 4. Caminho técnico proposto

A implementação deve ocorrer no repositório privado de origem, em branch e PR próprios, após esta revisão documental:

1. Confirmar que a aplicação não depende de recursos incompatíveis com exportação estática (cookies, headers, redirects, rewrites, middleware/proxy, Server Actions, rotas dinâmicas sem parâmetros estáticos ou APIs dinâmicas).
2. Adicionar `output: "export"` a `next.config.mjs`, mantendo a configuração mínima existente. Não adicionar adapter, função serverless ou serviço pago sem necessidade demonstrada.
3. Fixar uma versão Node LTS compatível e reproduzível no projeto/CI; instalar pelo lockfile com `npm ci`.
4. Executar `npm run lint`, verificação TypeScript disponível, `npm run build` e conferir a existência/estrutura do diretório `out/`.
5. Servir `out/` localmente e validar navegação, links, imagens, fontes, responsividade, acessibilidade e página 404.
6. Configurar preview isolado somente depois de autorização explícita para criar/conectar o projeto de hospedagem. Preview público também exige validação de conteúdo e dados publicados.
7. Produção, DNS e domínio `vtx.systems` somente após decisão A2.

Comandos-base, após a alteração na origem:

```bash
npm ci
npm run lint
npm run build
test -s out/index.html
```

A configuração do provedor deve usar build command `npm run build` e diretório de saída `out`. Não configurar domínio ou deploy neste PR.

## 5. Aviso de privacidade — requisitos para concluir

O aviso precisa existir como página acessível no site e link visível no rodapé. A versão final não pode ser publicada com dados presumidos.

A inspeção atual encontrou apenas links para e-mail e WhatsApp, sem formulário próprio. O texto deverá explicar, de modo fiel:
- quem é o controlador e seu canal oficial de contato;
- que dados podem ser enviados voluntariamente pelo visitante ao iniciar contato por e-mail/WhatsApp;
- que esses canais são serviços externos, sujeitos às políticas próprias;
- dados técnicos de acesso tratados pelo provedor de hospedagem (por exemplo, IP, data/hora, agente do navegador e logs, conforme configuração real);
- finalidades, bases legais, retenção, compartilhamentos, direitos dos titulares e canal para solicitações;
- uso ou não de cookies, analytics, pixels, embeds e ferramentas de terceiros, depois de verificação real.

**Dados a confirmar pelo responsável:** identificação empresarial e endereço/canal do controlador; contato de privacidade; períodos de retenção; configuração de logs/analytics; e texto jurídico final. Não inventar encarregado, base legal ou prazo. A aprovação do texto e da divulgação é humana; este documento não constitui parecer jurídico.

## 6. Critério de desempenho

A meta é Lighthouse **>= 90**. Para evitar aprovação parcial ambígua, registrar as quatro categorias separadamente:
- Performance >= 90;
- Accessibility >= 90;
- Best Practices >= 90;
- SEO >= 90.

Executar em build de produção, com Chrome/Lighthouse, em mobile e desktop, pelo menos três execuções por perfil; registrar mediana, URL/artefato testado, versão da ferramenta e data. A pontuação deve ser obtida no preview autorizado ou em ambiente local equivalente; não inventar resultado nem usar pontuação de desenvolvimento.

Investigar especialmente:
- conteúdo e fontes carregados no primeiro paint;
- animações Framer Motion e custo de JavaScript;
- imagens em `public/images` (dimensões, formato, peso e texto alternativo);
- contraste, foco visível, navegação por teclado e semântica;
- metadados, canonical, Open Graph, sitemap e robots.

A meta não está comprovada nesta auditoria: nenhum relatório Lighthouse foi produzido.

## 7. Checklist de conclusão

- [x] Build estático executado com sucesso no repositório privado e evidência vinculada ao commit `5b8e79657a1a502357efc1577b066eafd006d64f` (execução local pelo revisor final Devi: `npm ci` + `npm run build`, exit 0; 4/4 páginas estáticas; `out/` 1,2 MB/28 arquivos; `out/index.html` 32 KB).
- [x] Preview autorizado e validado, sem publicação de produção (2026-12-16, alias `https://main.vtx-systems-site-preview.pages.dev`).
- [x] Aviso de privacidade finalizado com dados confirmados e validado no ar em `/privacidade` (2026-12-16).
- [x] Lighthouse mobile e desktop >= 90 nas quatro categorias, com relatórios anexados ao PR da origem (mobile mediana 94; desktop 100/100/100/100).
- [x] Termos/limites do host revalidados na data de publicação e ausência de custos confirmada (Cloudflare Pages Free, preview gratuito, sem custo novo).
- [ ] Domínio, DNS e publicação de produção autorizados em decisão A2 explícita do Samuel.
- [x] URL publicada e evidências registradas após a autorização (`docs/evidencias/vtx-204-preview-cloudflare-2026-12-16.md`).

## 8. Estado em 14/12/2026

**Em andamento — preparação técnica/documental.** A origem foi identificada e inspecionada pela API; o build estático foi executado localmente com sucesso na HEAD `5b8e79657a1a502357efc1577b066eafd006d64f`, conforme evidência e checklist acima. Não houve Lighthouse, validação em navegador, criação de conta, preview ou publicação. Permanecem pendentes: aviso de privacidade com dados confirmados, Lighthouse >=90 nas quatro categorias, atualização do Next.js 14.1.0 por vulnerabilidade conhecida, validação final dos termos/limites do host e decisão A2 do Samuel para publicação. VTX-204 não pode ser marcada como concluída enquanto esses itens permanecerem pendentes.

## Fontes oficiais

- [Next.js — Static Exports](https://nextjs.org/docs/app/guides/static-exports)
- [Cloudflare Pages — Limits](https://developers.cloudflare.com/pages/platform/limits/)
- [Cloudflare — Self-Serve Subscription Agreement](https://www.cloudflare.com/terms/)
- [Cloudflare — Developer Platform Service-Specific Terms](https://www.cloudflare.com/service-specific-terms-developer-platform/)
- [Cloudflare — Plans](https://www.cloudflare.com/plans/)

## 9. Estado final em 16/12/2026 — preview publicado, VTX-204 concluída

Samuel escolheu a opção mais robusta (integração Git) e autorizou o app
Cloudflare Workers and Pages somente no repositório privado
`SamAlencar/vtx-systems-site`, concluindo o vínculo no painel da Cloudflare.
O projeto Pages gratuito `vtx-systems-site-preview` foi criado pela API
conectado ao GitHub, com branch de produção `producao`,
`production_deployments_enabled=false`, preview automático somente da
branch `main`, build `npm run build` e saída `out`.

Deployment preview `68ce2114-2568-4929-9b54-bd325b9624a7` (branch `main`,
commit `0a364dba1b5e59e1e3ff5fe7a18af210e567c661`, ambiente preview, stage
deploy success): URL do deployment
`https://68ce2114.vtx-systems-site-preview.pages.dev` e alias estável
`https://main.vtx-systems-site-preview.pages.dev`. Página inicial e
`/privacidade` validadas no ar. Sem produção, domínio próprio ou custo
(decisão A2-2026-005); produção/domínio seguem exigindo nova decisão A2.
Evidência completa em
`docs/evidencias/vtx-204-preview-cloudflare-2026-12-16.md`.
