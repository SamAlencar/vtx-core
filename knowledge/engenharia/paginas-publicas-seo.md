# Páginas públicas de portfólio com SEO

> VTX-158 · Fase F13 · Engenharia. Preparação completa, nenhuma página
> publicada: checklist SEO, página-modelo sintética validável e revisão de
> publicidade pela ética profissional. A tarefa segue parcial nomeada,
> adiada até 3 clientes pagantes; publicar página real de portfólio e
> validar comercialmente dependem do Samuel e dos clientes. Especializa o
> [fluxo de site / landing page](../processos/fluxos/site-landing-page.md) e
> o [desenvolvimento frontend web](../tecnologia/frontend-web.md)
> (VTX-026, dependência concluída). Só ferramentas grátis ou open-source;
> sem texto de ABNT ou de fonte paga.

## 1. Estado e fronteiras

- Preparação completa, nenhuma página publicada e nenhum dado real usado:
  a página-modelo da §3 é sintética, com dados fictícios rotulados.
- Publicação é decisão do Samuel (A2), conforme
  [governança e aprovações](../processos/governanca-e-aprovacoes.md):
  domínio, hospedagem, analytics e qualquer dado de cliente ou projeto
  real entram só com aprovação registrada dele.
- Nada neste documento é parecer jurídico nem transcrição de código de
  ética: a §4 é uma revisão operacional do que a página pode e não pode
  prometer, para conferência humana contra o código vigente do conselho
  aplicável (CONFEA/CREA para engenharia, CAU para arquitetura) antes de
  qualquer publicação.
- Escopo: página pública de portfólio de um projetista ou escritório
  (quem é, serviços, projetos exibidos, contato), indexável por buscador
  e compartilhável. Não cobre loja, área logada, blog nem captura de
  leads com CRM; formulário de contato, se existir, segue a §2.9.

## 2. Checklist SEO completo

Cada item é verificável na página gerada (HTML final), não na intenção do
template. A página-modelo da §3 satisfaz os itens marcados como modelo;
os demais são portões da publicação real.

### 2.1 Renderização no servidor

- [ ] HTML completo gerado no servidor ou na build (SSR/SSG): título,
  texto principal, links e metadados presentes sem executar JavaScript.
- [ ] Nenhum conteúdo essencial depende de script do cliente para
  aparecer; script só melhora (visualizador, galeria), nunca revela o
  conteúdo indexável.
- [ ] Uma URL canônica por página, estável e legível (sem parâmetro de
  sessão, sem duplicata com e sem barra final); redirecionamento 301 das
  variantes.
- [ ] Página responde 200 para o conteúdo e 404 real para o que não
  existe (sem soft-404); HTTPS em tudo, sem conteúdo misto.
- [ ] `lang="pt-BR"` no elemento raiz e codificação UTF-8 declarada.

### 2.2 Metadados e OpenGraph

- [ ] `<title>` único por página, descritivo, com o nome do profissional
  ou escritório e a especialidade; sem repetir o mesmo título no site.
- [ ] Meta description única, resumo fiel da página, sem promessa que a
  página não cumpre (ver §4).
- [ ] `<link rel="canonical">` apontando para a URL canônica absoluta.
- [ ] Meta robots explícita: `index,follow` na página pública;
  `noindex` em prévia, rascunho e página de agradecimento.
- [ ] OpenGraph completo: `og:title`, `og:description`, `og:type`
  (`profile` ou `website`), `og:url`, `og:image` absoluta com
  `og:image:alt`, `og:locale` `pt_BR`.
- [ ] Twitter Card `summary_large_image` com título, descrição e imagem
  coerentes com o OpenGraph.
- [ ] Favicon e ícone de toque declarados; cor de tema (`theme-color`)
  coerente com a identidade.
- [ ] Nenhum metadado com dado pessoal além do que o dono aprovou
  publicar (endereço completo só se obrigatório).

### 2.3 Dados estruturados schema.org

- [ ] JSON-LD válido (parseável) em `<script type="application/ld+json">`,
  sem comentário nem vírgula sobrando.
- [ ] Tipo principal coerente: `Person` para o projetista ou
  `ProfessionalService`/`LocalBusiness` para o escritório, com `name`,
  `url`, `description` e `image` iguais ao conteúdo visível.
- [ ] `BreadcrumbList` quando houver hierarquia; `ItemList` para a lista
  de projetos exibidos, cada item com nome e URL.
- [ ] Nenhum dado estruturado que não apareça na página: sem avaliação,
  nota, preço, prêmio ou credencial inventada ou não exibida (§4).
- [ ] Registro profissional (CREA/CAU) só no JSON-LD se estiver visível na
  página, for real e o dono tiver aprovado publicar.
- [ ] Validação no validador de schema e no teste de resultados
  enriquecidos antes de publicar (§5), com o resultado registrado.

### 2.4 Imagens otimizadas

- [ ] Formato moderno (AVIF ou WebP) com reserva (fallback) quando o
  público exigir; nunca imagem maior que o dobro do tamanho exibido.
- [ ] `width` e `height` declarados (ou `aspect-ratio`) em toda imagem,
  para não deslocar o layout (CLS).
- [ ] `srcset`/`sizes` para servir o tamanho certo por tela; imagem
  principal (LCP) com `fetchpriority="high"` e sem lazy-load; demais
  imagens com `loading="lazy"` e `decoding="async"`.
- [ ] Texto alternativo (`alt`) descritivo em imagem informativa e vazio
  (`alt=""`) em imagem decorativa; nome de arquivo legível.
- [ ] Orçamento de peso: imagem principal alvo até 200 KB e página
  inicial até 1 MB transferidos, medidos na publicação (§2.6).
- [ ] Imagem de projeto só com autorização do cliente e do autor; imagem
  de banco só com licença que permita o uso comercial pretendido.

### 2.5 Visualizador leve

- [ ] Visualizador 3D (modelo do projeto) é melhoria progressiva: a
  página funciona, indexa e converte sem ele; imagem estática e texto
  descrevem o projeto antes de qualquer script.
- [ ] Carregamento sob demanda: o visualizador só baixa e inicia após
  interação ou quando entra na tela, nunca bloqueando a primeira
  pintura.
- [ ] Modelo leve e derivado (glTF/GLB simplificado ou IFC reduzido), sem
  dado interno do cliente, sem metadado sensível e com teto de tamanho
  declarado; o modelo completo nunca é o arquivo público.
- [ ] Alternativa acessível: descrição textual do que o modelo mostra,
  controles por teclado e botão para fechar/pausar animação (§2.7).
- [ ] Falha do visualizador não quebra a página: erro contido, imagem
  estática permanece.

### 2.6 Desempenho e Core Web Vitals

- [ ] Metas no percentil 75 de usuários reais (ou laboratório, antes de
  haver tráfego): LCP até 2,5 s, INP até 200 ms, CLS até 0,1.
- [ ] CSS crítico mínimo embutido ou priorizado; fonte com
  `font-display: swap` e reserva de espaço para não deslocar texto.
- [ ] JavaScript total orçado e medido; nada de biblioteca pesada para
  efeito decorativo em página de portfólio.
- [ ] Cache de longa duração para ativo versionado e compressão
  (Brotli/gzip) ativa; medição registrada a cada publicação (§5).
- [ ] Sem script de terceiro não essencial bloqueando a renderização;
  analytics, se aprovado, assíncrono e fora do caminho crítico.

### 2.7 Acessibilidade

- [ ] Alvo WCAG 2.2 AA: contraste mínimo de texto, foco visível e ordem
  de tabulação lógica, tudo operável por teclado.
- [ ] Estrutura semântica: um `h1` por página, títulos em ordem,
  `header`/`main`/`footer`/`nav` e link de salto para o conteúdo.
- [ ] Link com texto que faz sentido fora de contexto; alvo de toque
  mínimo confortável; nada transmitido só por cor.
- [ ] Formulário, se houver: rótulo associado a cada campo, erro descrito
  em texto e associado ao campo, sem depender só de placeholder.
- [ ] Movimento respeita `prefers-reduced-motion`; animação e
  visualizador pausáveis.
- [ ] Auditoria automática (axe-core ou Pa11y) sem violação crítica ou
  séria, mais passagem manual por teclado, registrados na publicação.

### 2.8 Indexação e descoberta

- [ ] `sitemap.xml` só com URLs canônicas públicas, atualizado na build;
  `robots.txt` permitindo o conteúdo público e apontando o sitemap.
- [ ] Links internos com âncora descritiva; nenhuma página pública
  órfã, alcançável só por script.
- [ ] Search Console (grátis) configurado pelo dono após publicar, com
  sitemap enviado e cobertura conferida; isso é etapa da publicação
  real, não desta preparação.
- [ ] Prévia e ambiente de teste fora do índice (`noindex` e/ou acesso
  protegido), para não duplicar a página pública.

### 2.9 Privacidade

- [ ] Sem rastreador não essencial antes de consentimento; analytics só
  com base legal, aviso de privacidade linkado e decisão do Samuel.
- [ ] Formulário de contato coleta o mínimo, declara a finalidade e não
  pede dado sensível; sem lista de e-mail sem opt-in.
- [ ] Nenhum dado de cliente, projeto, endereço ou documento publicado
  sem autorização específica de quem é dono do dado.

## 3. Página-modelo sintética

Arquivo: [paginas-publicas-seo.exemplo.html](paginas-publicas-seo.exemplo.html).
É uma página completa e validável — HTML semântico, metadados/OpenGraph,
JSON-LD schema.org, imagem com dimensões e alt, visualizador leve como
melhoria progressiva e acessibilidade básica — preenchida só com dados
fictícios rotulados como exemplo (`exemplo.invalid`, nomes marcados
"fictício", registro profissional fictício). Nenhum dado real, nenhuma
pessoa real e nenhum projeto real aparecem no modelo; ele não deve ser
publicado como está; por isso nasce com `noindex` e só vira
`index,follow` na publicação aprovada.

Campos obrigatórios ao instanciar o modelo para um dono real, todos com
aprovação dele: nome e especialidade, cidade de atuação (endereço
completo só se obrigatório), serviços oferecidos, projetos exibidos com
autorização de imagem, registro profissional se for exibido, canal de
contato aprovado e imagem social própria. Campo sem dado aprovado sai da
página e do JSON-LD; nunca se preenche com estimativa.

## 4. Publicidade e ética profissional (CONFEA/CREA/CAU)

Revisão operacional, sem transcrever norma e sem substituir o código de
ética vigente nem parecer jurídico. Antes de publicar, o responsável
confere a página contra o código do conselho da sua profissão e, havendo
dúvida, consulta o conselho ou advogado. A regra prática: a página
informa e comprova; não promete, não compara e não captura cliente por
vantagem indevida.

Pode:

- Identificar o profissional ou escritório, formação, área de atuação e
  registro profissional real, quando o dono aprovar publicar.
- Descrever serviços oferecidos e etapas do trabalho, em linguagem
  factual, sem garantir resultado.
- Exibir projetos próprios ou em que atuou, com o papel exercido e
  autorização de quem é dono da imagem e do projeto.
- Publicar conteúdo técnico educativo (artigo, explicação de processo)
  assinado, sem se apresentar como norma nem como orientação para um
  caso concreto alheio.
- Informar canal de contato e cidade de atuação aprovados pelo dono.
- Citar depoimento real, identificado e autorizado por escrito, sem
  editar o sentido.

Não pode:

- Prometer resultado, prazo, aprovação em órgão, economia ou desempenho
  ("projeto aprovado garantido", "o mais rápido", "economize X%") sem
  base comprovável — e, mesmo com base, sem transformar em garantia.
- Superlativo ou comparação com concorrente ("o melhor da região",
  "único que faz") e qualquer alegação de superioridade não comprovada.
- Anunciar serviço fora das atribuições profissionais do responsável, ou
  assinar/exibir responsabilidade técnica (ART/RRT) que não seja dele e
  do projeto exibido.
- Exibir projeto, imagem, depoimento, logotipo de cliente ou prêmio sem
  autorização, ou atribuir a si trabalho de outro profissional.
- Preço, desconto ou condição comercial como isca quando o código
  aplicável restringir a divulgação; na dúvida, não publicar preço.
- Captar cliente por promessa de vantagem indevida, intermediação
  irregular ou depreciação de colega ou de outro profissional.
- Dado estruturado, metadado ou texto oculto dizendo o que a página
  visível não sustenta (avaliação, nota, credencial, cidade atendida).

Portão: nenhuma página real vai ao ar sem revisão humana desta seção
item a item, registrada com quem revisou e quando; agente prepara e
aponta risco, quem responde pela publicidade é o profissional dono da
página.

## 5. Ferramentas grátis ou open-source

- Lighthouse (Apache-2.0) e PageSpeed Insights (grátis): desempenho,
  acessibilidade e SEO em laboratório, com os orçamentos da §2.6.
- axe-core (MPL-2.0) ou Pa11y (LGPL-3.0): auditoria de acessibilidade
  automatizável no CI.
- sharp/libvips (Apache-2.0/LGPL) ou Squoosh (Apache-2.0): gerar AVIF/
  WebP e os tamanhos do `srcset` na build.
- Validador de schema.org e teste de resultados enriquecidos do Google
  (grátis): conferir o JSON-LD antes de publicar.
- Search Console (grátis): cobertura, sitemap e Core Web Vitals de
  campo após a publicação, na conta do dono.
- Visualizador: `<model-viewer>` (Apache-2.0) para glTF/GLB leve ou os
  componentes That Open (MIT) já avaliados na VTX-152 para IFC, sempre
  sob demanda (§2.5).
- Gerador estático open-source (Astro, Hugo ou equivalente já adotado no
  projeto) para SSR/SSG da §2.1; nenhuma ferramenta paga entra sem
  decisão do Samuel.

## 6. Validação antes de publicar

- [ ] Checklist da §2 conferido na página gerada, com evidência
  (relatório Lighthouse/axe, validação de schema, pesos medidos).
- [ ] Revisão de publicidade da §4 registrada, com revisor humano.
- [ ] Autorizações de imagem, projeto e depoimento arquivadas.
- [ ] Teste de contrato do modelo verde:
  `tests/test_vtx158_paginas_publicas_seo.py` (JSON-LD válido, metadados
  obrigatórios, sem dado real no modelo). O validador do modelo é
  fail-closed: duplicata de meta, canonical, título, atributo ou chave
  JSON-LD, URL fora de `exemplo.invalid` em qualquer grafia
  (protocol-relative, `mailto:`, `tel:`, formulário, iframe, script,
  meta refresh, meta de robô específico ou fora do conjunto do modelo
  em qualquer caixa, `ping`/`manifest`/`imagesrcset`/`url()` inline,
  URL do JSON-LD sem esquema, domínio de qualquer TLD fora do exemplo,
  caractere zero-width, homóglifo cirílico/grego/armênio e `ø`/`ł`/`đ`,
  leet inclusive com símbolo (`€`, `@`, `$`, `!`), letra espaçada,
  palavra partida por espaço ou separador (`-`, `.`, `_`, `/`, `*`, `+`,
  `~`, `:`, `|`, `\\`, travessão, marcador) partindo promessa, sinônimo
  ou inglês de superlativo (referência do setor, nota 10, sem
  concorrência, `world-class`, `five-star`, `best-selling`, `no. 1`),
  e-mail ofuscado `[at]`/`[dot]`/`{at}`/`{dot}` ou `at`/`dot` por
  extenso, telefone com pontos, barras, DDD colado ou `0800`, CEP
  pontuado, RG e CREA/CAU com letra antes do número, IP inclusive
  espaçado e IPv6, domínio espaçado ou com `[dot]`/`dot` em TLD
  restante (`.tech`, `.blog`, `.store`, `.pro`, `.design`), handle
  curto ou com `_` fora do exemplo, separador `=`/`;`/`,` partindo
  promessa, sinônimo restante (líderes, menor preço, topo do ranking,
  risco zero, preço por extenso, estrelas) e inglês restante
  (`industry leader`, `top choice`, `best-in-class`), registro de
  conselho rotulado (OAB/CRM e afins), contato rotulado curto
  (WhatsApp/`4003`), IP hexadecimal e domínio espaçado em TLD
  setorial (`.advocacia`, `.arquitetura`), escape CSS de
  `url()`/`@import` e animação SMIL trocando destino),
  dado pessoal ou registro profissional em qualquer formatação,
  promessa ou superlativo visível e avaliação, preço, credencial,
  vínculo ou chave fora do conjunto do JSON-LD (inclusive com chave
  escapada, `@context` divergente ou domínio sem esquema) reprovam o
  modelo, não só a ausência de campo obrigatório.
- [ ] Aprovação de publicação do Samuel registrada (A2), com domínio e
  analytics decididos.

## 7. Restante nomeado (parcial)

- Samuel: decidir quando ativar (tarefa adiada até 3 clientes pagantes),
  aprovar dono, conteúdo, domínio, hospedagem e analytics da primeira
  página real.
- Cliente/projetista dono da página: fornecer e aprovar dados, imagens e
  projetos exibidos, e responder pela publicidade (§4).
- Publicação real, Search Console, Core Web Vitals de campo e validação
  comercial (a página gera contato qualificado?) só existem com a página
  no ar; nada disso é reivindicado nesta preparação.
