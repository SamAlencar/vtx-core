# plataforma-projetos (nome provisório) — ponteiro do piloto da VTX

Plataforma de projetos de engenharia/arquitetura: ambiente BIM/IFC flexível onde projetistas projetam com as ferramentas de IA da Tekto, colaboram e versionam o modelo ("GitHub de projetos"); ver o briefing de 31/10. Construída pelos agentes da VTX, em paralelo ao med-hub (decisão do Samuel, 20/10/2026).

- **Repositório do produto:** [SamAlencar/plataforma-projetos](https://github.com/SamAlencar/plataforma-projetos) (ideação, contexto e `docs/TEKTO.md` já vivem lá; branch padrão `master`).
- **Migração da documentação (VTX-187, parcial nomeada):** índice e destinos em `docs/migracao-vtx-187.md` no repositório do produto; manifesto classificado por arquivo em [`docs/evidencias/vtx-187-manifesto.yaml`](../../docs/evidencias/vtx-187-manifesto.yaml) e evidência em [`docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md`](../../docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md). O `conexoes.yaml` já está migrado e idêntico na raiz do destino; a cópia daqui é o manifesto-ponteiro permitido pela política de isolamento (VTX-175). PRD, ficha, conhecimento, lacunas, PoC e retrospectiva ainda estão nesta pasta porque o repositório do produto está público temporariamente (para o CI rodar) e copiar documento interno para repositório público seria publicação nova. Eles migram quando o destino estiver privado, ou com autorização expressa de publicação do Samuel; aí esta pasta fica só com este ponteiro, o `conexoes.yaml` e metadados públicos.
- Entrevista do cliente (VTX-084): 31/10/2026.
- Triagem (VTX-050, concluída): [ficha.md](ficha.md) — fluxo principal sistema-web-saas + módulo agente-ia; classificação firme após a aprovação do escopo pelo Samuel em 2026-12-16 (A2-2026-009).
- PRD (VTX-050): [docs/produto/PRD.md](docs/produto/PRD.md) — definição, triagem fundamentada e escopo/MVP aprovados por Samuel em 2026-12-16 (opção A, decisão A2-2026-009; seção 10 do PRD). Aprovação sem custo, publicação, dado real ou execução do piloto.
- Lacunas da VTX para este projeto: [docs/lacunas-vtx.md](docs/lacunas-vtx.md).
- Domínio BIM/IFC (VTX-143): [conhecimento/bim-ifc.md](conhecimento/bim-ifc.md).
- Inventário das ferramentas Tekto para a v1 (VTX-164): [conhecimento/tekto-ferramentas.md](conhecimento/tekto-ferramentas.md).
- Retrospectiva do piloto antecipado (VTX-052): [docs/retrospectivas/2026-12-16-piloto-vtx051.md](docs/retrospectivas/2026-12-16-piloto-vtx051.md).
- Skill IFC no backend (VTX-145): [.cursor/skills/ifc-python/](../../.cursor/skills/ifc-python/SKILL.md).
- Versionamento de IFC, proposta de ADR (VTX-151): [knowledge/engenharia/bim/versionamento-ifc.md](../../knowledge/engenharia/bim/versionamento-ifc.md).

## Estrutura legada (até a cópia da VTX-187)
- `docs/produto/` PRD e histórias · `docs/adr/` decisões · `conhecimento/` pesquisa de domínio e SaaS de referência (RES).
