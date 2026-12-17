# VTX-158 — páginas públicas de portfólio com SEO: preparação (17/12/2026)

## Entrega

Pacote executável de preparação entregue inteiro em
`knowledge/engenharia/paginas-publicas-seo.md`, com página-modelo
sintética em `knowledge/engenharia/paginas-publicas-seo.exemplo.html`,
sem A2, custo, publicação ou dado real. A VTX-158 segue **parcial nomeada (não concluída)**, status `aguardando` no mestre e no diário:
nenhuma página real foi publicada.

## Aceite versus evidência

| Critério do mestre | Evidência |
|---|---|
| Renderização no servidor | §2.1: SSR/SSG, conteúdo sem JavaScript, URL canônica, 404 real |
| Metadados | §2.2: título, description, canonical, robots, OpenGraph e Twitter Card; modelo com todos os campos |
| schema.org | §2.3: JSON-LD `Person`/`ItemList`/`BreadcrumbList`, só dado visível; modelo com JSON-LD válido |
| Imagens otimizadas | §2.4: AVIF/WebP, dimensões, `srcset`, lazy-load, orçamento de peso |
| Visualizador leve | §2.5: melhoria progressiva, sob demanda, modelo derivado leve, alternativa acessível |
| Desempenho/Core Web Vitals | §2.6: LCP até 2,5 s, INP até 200 ms, CLS até 0,1 no percentil 75 |
| Acessibilidade | §2.7: WCAG 2.2 AA, semântica, teclado, movimento reduzido |
| Página-modelo | §3 e arquivo `.exemplo.html`: HTML completo, dados fictícios rotulados, `exemplo.invalid`, nasce `noindex` |
| Publicidade pela ética CONFEA/CREA/CAU | §4: pode/não pode prometer, sem transcrever norma, portão de revisão humana |
| Só ferramentas grátis/open-source | §5: Lighthouse, axe-core/Pa11y, sharp/libvips, validadores e Search Console grátis, visualizador open-source |

Contrato automatizado: `tests/test_vtx158_paginas_publicas_seo.py`
(checklist, metadados obrigatórios do modelo, JSON-LD válido e coerente,
sem dado real, publicidade, ferramentas, links, catálogo/roteamento/
INDEX, backlog com uma entrada no diário de 2026-12-17 e esta evidência).

## Catálogo, roteamento e índice

- `knowledge/catalogo.yaml`: +1 registro `experimental`, operacional, sob
  demanda (142 registros, 131 completos, 11 pendentes, 0 sem registro);
  contagens históricas dos testes do catálogo atualizadas no mesmo pacote.
- `knowledge/roteamento.json`: exclusão justificada em `fora_roteamento`
  (preparação aguardando validação comercial; roteamento próprio nasce
  na ativação).
- `knowledge/INDEX.md`: linha de intenção e documento 124 (parcial).
- ROADMAP: status, título e entregável inalterados, sem diff esperado;
  paridade do gerador (`scripts/gerar_roadmap.py`) a conferir na revisão.

## Restante nomeado (parcial)

- Samuel: decidir a ativação (tarefa adiada até 3 clientes pagantes),
  aprovar dono, conteúdo, domínio, hospedagem e analytics da primeira
  página real; publicação é A2 dele.
- Cliente/projetista dono da página: fornecer e aprovar dados, imagens e
  projetos exibidos, autorizar depoimento e responder pela publicidade
  perante o conselho da profissão (CONFEA/CREA ou CAU).
- Página real no ar, Search Console na conta do dono, Core Web Vitals de
  campo e validação comercial só existem após a publicação; nada disso é
  reivindicado nesta preparação.

## Declaração de reuso

- `backlog/projeto.yaml` (VTX-158) — aceite, dependência VTX-026,
  adiamento até 3 clientes pagantes e entregável.
- `knowledge/processos/fluxos/site-landing-page.md` — SEO técnico, Core
  Web Vitals, imagens e portões de publicação do fluxo de site.
- `knowledge/tecnologia/frontend-web.md` (VTX-026) — base de frontend da
  dependência concluída.
- `knowledge/processos/governanca-e-aprovacoes.md` — publicação, domínio
  e dado pessoal como decisão do Samuel (A2).
- `projects/plataforma-projetos/docs/lacunas-vtx.md` — lacuna de portfólio
  público e SEO que originou a tarefa.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Preparação documental com modelo sintético: não comprova indexação,
posição em buscador, desempenho de campo nem geração de contato. O
gerador do ROADMAP e a suíte completa do repositório não foram executados
localmente pelo produtor (clone bloqueado pela checagem de risco de
execução do ambiente); o contrato novo foi validado sobre os arquivos
autorados e o CI confere o pacote inteiro na HEAD exata.
Produtor não mescla nem revisa o próprio PR; revisão independente confere CI e
veredito na HEAD final exata.
