# VTX-158 — endurecimento fail-closed do contrato da página-modelo (17/12/2026)

## Estado reverificado

Sobre a main `52f4b7aa`, pela API do helper, sem duplicar os
PRs 676, 677 e 678 em revisão, as frentes ChatGPT
VTX-172/250/091 nem os produtores VTX-227/252 desta rodada:

- Mestre: VTX-158 `aguardando`, fase F13, entregável
  `knowledge/engenharia/paginas-publicas-seo.md`, depende de VTX-026;
  aceite checklist e página-modelo, adiado até 3 clientes pagantes.
- Diário 2026-12-17: uma entrada VTX-158 `aguardando` (parcial nomeada
  da preparação, PR #633 mesclado).
- ROADMAP lista a VTX-158; status, título e entregável inalterados
  neste pacote, sem diff de ROADMAP (paridade do gerador no gate
  qualidade; gerador não rodado localmente sobre árvore parcial).
- Decisão A2-2026-002 (`backlog/decisoes.yaml`, 2026-12-14) confirmada:
  libera só a base técnica F13 e mantém VTX-158 (SEO) aguardando, fora
  da liberação. Nenhuma liberação nova foi executada.

A VTX-158 segue **parcial nomeada (não concluída)**: nenhuma página
real foi publicada e nenhum dado real foi usado.

## Lacuna executável encontrada e entregue

Sondagem adversarial só com sintético sobre o contrato mesclado
(`tests/test_vtx158_paginas_publicas_seo.py`, 11 testes): 12 de 14
mutações do modelo passavam, violando o próprio documento (§2/§3/§4 —
modelo nasce `noindex`, só `exemplo.invalid`, sem dado real, sem
promessa, sem avaliação/preço/credencial no dado estruturado):

- meta robots `index,follow` duplicada antes da `noindex` (o coletor
  guardava só a última);
- canonical duplicada e `og:image` protocol-relative para domínio
  fora do exemplo (a varredura de URL só via `https?://`);
- script rastreador protocol-relative, formulário com `action`
  externa, `mailto:`/`tel:` e iframe externo;
- e-mail, telefone e endereço no JSON-LD da `Person`;
- promessa e superlativo no texto visível ("o melhor da região",
  "projeto aprovado garantido", "economize 40%");
- imagem com `width="0"`, `height="abc"`, `alt=""` e `src` fora do
  exemplo;
- `<title>` duplicado e meta refresh para fora do exemplo;
- registro profissional, CPF e telefone sem formatação no texto.

As 2 recusadas já eram cobertas por substring (`price` no JSON-LD
bruto e nome da `Person` sem "Fictício").

Correção no mesmo contrato: `validar_modelo` fail-closed sobre o
modelo sintético, com 13 testes locais e 16 mutações sintéticas
recusadas (as 14 da sondagem, mais atributo duplicado e âncora sem
alvo):

- duplicatas recusadas: meta, link `rel`, título, h1, atributo na
  mesma tag, `id` e chave JSON-LD em qualquer nível
  (`object_pairs_hook`, constante `NaN`/`Infinity` recusada);
- robots exatamente `noindex,follow`, canonical e `og:url` exatamente
  `https://exemplo.invalid/portfolio/`, `og:type`/`og:locale`/
  `twitter:card` fixos, `twitter:image` igual a `og:image`,
  `theme-color` hexadecimal, título e `og:title` com rótulo fictício;
- toda URL de atributo (`href`, `src`, `action`, `srcset`, metas
  sociais) só `https://exemplo.invalid/` ou âncora com alvo existente;
  protocol-relative, `mailto:`, `tel:`, relativo e qualquer outro
  esquema recusados; script só o JSON-LD, sem `form`, `iframe`,
  `object`, `embed`, `base`, meta `http-equiv`, manipulador inline
  `on*` nem CSS com recurso externo;
- imagem WebP do exemplo, dimensões inteiras positivas, `alt`
  descritivo, `decoding="async"`, exatamente uma prioritária sem
  lazy-load e as demais com lazy-load;
- JSON-LD com tipos exatamente `Person`/`ItemList`/`BreadcrumbList`,
  posições em sequência, nome e cargo fictícios, e chave proibida
  recusada em qualquer nível após normalização (avaliação, oferta,
  preço, prêmio, e-mail, telefone, endereço, identificador — inclusive
  grafia escapada como `\u0061ggregateRating`);
- texto do modelo normalizado (entidades, acento e caixa) sem
  promessa ou superlativo e sem dado pessoal ou registro profissional
  em qualquer formatação (e-mail, CPF/CNPJ, CEP, telefone, sequência
  longa de dígitos, CREA/CAU com número).

Regra espelhada na §6 de
`knowledge/engenharia/paginas-publicas-seo.md`; modelo sintético
inalterado e íntegro no validador. Linha no INDEX, mestre e diário
2026-12-17 com uma entrada `aguardando`, frequência do produtor
acrescentada. Ruff indisponível local e suíte completa não rodada
localmente (declarado); o CI integral na HEAD exata é o gate.

## Correção do revisor independente

Sondagem sintética adicional do revisor reproduziu fail-open restantes
no contrato do produtor: meta `googlebot` com `index` e `ROBOTS`
maiúsculo duplicado, meta `author`/`geo.position`, `ping` rastreador,
`manifest` e `imagesrcset` externos, `url()` em estilo inline e em
`fill` de SVG, `sameAs` sem esquema e `worksFor`/`priceRange`/`rating`
no JSON-LD, `@context` com vocabulário externo, promessa variante
("entrega garantida, o mais premiado, numero 1, mais barato"),
telefone fixo, CPF e CEP espaçados, `<frame>` e lista de itens vazia
passavam. Correção no mesmo contrato, sem ampliar escopo: conjunto
exato de metas/links normalizado por caixa, atributos de URL ampliados
(`ping`, `manifest`, `imagesrcset`, `dynsrc`/`lowsrc`, applet) e
`url()` recusado em qualquer atributo, tags de mídia/frame recusadas,
JSON-LD com `@context` exato e conjunto exato de chaves por tipo
(`Person`/`ItemList`/`BreadcrumbList`/`ListItem`, lista não vazia,
posição inteira), domínio fora do exemplo recusado mesmo sem esquema,
e padrões de promessa/dado pessoal ampliados. Regressões sintéticas no
mesmo teste; modelo íntegro continua passando.

Sondagem complementar do revisor (rodada seguinte, HEAD `6501bf85`,
CI verde, sem veredito do revisor anterior) reproduziu fail-open
restantes só com sintético: URL de `url`/`@id`/`image`/`item` do
JSON-LD sem esquema (`portfolio-real.xyz/...`), telefone com hífen no
DDD e `9` espaçado, promessa e e-mail partidos por caractere
zero-width, domínio `.xyz` no texto, `ping` com segunda URL após a
do exemplo e promessa "primeiro lugar, 100% aprovado". Correção no
mesmo contrato: chaves de URL do JSON-LD sempre validadas contra
`exemplo.invalid`, normalização remove caracteres de formato/controle
antes das varreduras, telefone aceita hífen/espaço nas variantes,
domínio fora do exemplo recusado para qualquer TLD (extensões de
arquivo do modelo excetuadas), URL com espaço interno recusada e
padrões de promessa ampliados. Regressões sintéticas no mesmo teste;
modelo íntegro continua passando; ruff indisponível local (declarado).

CI da HEAD sincronizada vermelha só em `qualidade`/Gitleaks
(`leaks found: 1`, redigido): contaminação entre refs do JWT
sintético de teste do primeiro commit do PR #685/VTX-302
(`27747aea`, regra `jwt`), posterior à HEAD anterior verde deste PR;
fingerprint exato acrescentado em `.gitleaksignore` (precedente dos
PRs 502/507/605/669), sem afrouxar regra nem expor valor.

## Restante nomeado (parcial)

- Samuel: liberar a VTX-158 da A2-2026-002 (gatilho de 3 clientes
  pagantes ou antecipação registrada) e aprovar dono, conteúdo,
  domínio, hospedagem e analytics da primeira página real; publicação
  é A2 dele.
- Cliente/projetista dono da página: fornecer e aprovar dados, imagens
  e projetos exibidos, autorizar depoimento e responder pela
  publicidade perante o conselho da profissão (CONFEA/CREA ou CAU).
- Página real no ar, Search Console na conta do dono, Core Web Vitals
  de campo e validação comercial só existem após a publicação; nada
  disso é reivindicado neste endurecimento.

## Declaração de reuso

- `knowledge/engenharia/paginas-publicas-seo.md` e
  `knowledge/engenharia/paginas-publicas-seo.exemplo.html` — checklist,
  modelo sintético e fronteiras da preparação mesclada (PR #633).
- `docs/evidencias/vtx-158-paginas-publicas-seo-2026-12-17.md` —
  evidência da preparação e restante nomeado.
- `backlog/projeto.yaml`, `backlog/2026-12-17.yaml`,
  `backlog/decisoes.yaml` (A2-2026-002) e `knowledge/ROADMAP.md` —
  estado, aceite e bloqueio reverificados na main.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Endurecimento de contrato sobre modelo sintético: não comprova
indexação, posição em buscador, desempenho de campo nem geração de
contato, e não autoriza publicação, uso de dado real ou promessa
comercial. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético.
Produtor não mescla nem revisa o próprio PR; revisão independente
confere CI e veredito na HEAD final exata.
