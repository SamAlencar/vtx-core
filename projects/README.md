# Projetos

Política: [isolamento por cliente](../knowledge/seguranca/isolamento-clientes.md) (VTX-175). Cada cliente tem repositório próprio, gerado por `scripts/bootstrap_projeto.sh`. Neste diretório o vtx-core guarda **só ponteiro e metadados públicos**. Código, dados e segredos não entram aqui.

## Ponteiros e legado

- [plataforma-projetos](plataforma-projetos/) — piloto da plataforma de projetos (VTX), produto em [SamAlencar/plataforma-projetos](https://github.com/SamAlencar/plataforma-projetos). Migração da documentação indexada (VTX-187, parcial nomeada): `conexoes.yaml` já migrado e idêntico; PRD, ficha e conhecimento aguardam o destino voltar a privado para copiar sem publicar documento interno. Sem código de produto nem segredo.
- [med-hub](med-hub/) — 4med.co, em paralelo ao piloto (20/10/2026), produto em [SamAlencar/4medco-med-hub](https://github.com/SamAlencar/4medco-med-hub). Migração da documentação indexada (VTX-187, parcial nomeada): PRD, ADRs, plano e pesquisa aguardam o destino voltar a privado para copiar sem publicar documento interno. Sem código de aplicativo nem segredo.
- [sandbox-impeccable](sandbox-impeccable/) — piloto da skill/detector Impeccable (VTX-127); é sandbox de ferramenta da VTX, não repositório de cliente.
- [sandbox-trail-code](sandbox-trail-code/) — piloto do Trail-code / graft map (VTX-135); é sandbox de ferramenta da VTX, não repositório de cliente.
- [sandbox-exemplo-agente](sandbox-exemplo-agente/) — exemplo ponta a ponta de agente rodando (VTX-183): 1 ferramenta, eval, log de custo e homologação local gratuita, com dados sintéticos; é sandbox de exemplo da VTX, não repositório de cliente.

## Na fila (fluxo site/landing page, depois do piloto e do med-hub; ordem a confirmar)

Repositórios próprios, quando existirem — não pastas novas de código neste `projects/`:

- [site-vtx](site-vtx/README.md) — build técnico em andamento; origem privada [SamAlencar/vtx-systems-site](https://github.com/SamAlencar/vtx-systems-site) (Next.js, base parcial de 03/2026). Hospedagem estática gratuita em avaliação; publicação bloqueada por A2.
- site-med-hub — base em [SamAlencar/4medco-website](https://github.com/SamAlencar/4medco-website) (Vite + React + Tailwind, 12/2025).
- site-tekto — parcialmente iniciado; repositório ainda não localizado (aguardando o Samuel indicar).

## Manifestos de conexões

- [Contrato e schema VTX-115](CONEXOES.md).
- [Manifesto do núcleo](vtx-core/conexoes.yaml) e [manifesto-ponteiro do piloto](plataforma-projetos/conexoes.yaml); o repositório privado do piloto mantém a cópia em sua raiz.
