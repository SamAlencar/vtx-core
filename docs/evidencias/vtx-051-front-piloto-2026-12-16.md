# VTX-051 — Front do piloto: registro parcial e retroalimentação (2026-12-16)

## Decisão e limites

Samuel autorizou construir o front do piloto VTX-051 e pediu
retroalimentação da base. Só dado sintético, sem publicação e sem
custo. A VTX-051 segue **parcial nomeada**: visualizador 3D real,
persistência/identidade/storage, parser IFC real, Tekto/LLM reais,
backend/auth e ações executáveis seguem fora; não fecha sem aceite
integral.

## Front entregue no `SamAlencar/plataforma-projetos`

Três frentes com revisão independente e correções dos revisores,
merges sequenciais confirmados (`merged=true`):

| Fatia | PR | HEAD final | CI | Merge |
|---|---|---|---|---|
| Casca/contrato/fixture | plataforma-projetos #9 | `3dc1c4d` | 3/3 | `4455a64` |
| Versões/diff | plataforma-projetos #10 | `b5d8693` | 2/2 | `d2382b4` |
| BCF/propostas/quantitativos | plataforma-projetos #8 | `f63e815` | 2/2 | `21f7c79` |

Integrado: 45 testes web OK local e `node --check` nos 3 JS.

Como ver: clonar o `plataforma-projetos`, `cd web`,
`python3 -m http.server 8000` e abrir `http://localhost:8000`.

## Lacunas corrigidas pelos revisores

A revisão independente corrigiu, antes dos merges, entre outras:

- CI vermelho causado pelo glob de testes;
- skip-link e roteador;
- NaN propagado via `String()`;
- data inválida aceita;
- decisão de proposta divergente do estado registrado;
- saldo fracionário.

Cada correção entrou com a revisão da fatia correspondente; o
registro detalhado fica nos PRs #8, #9 e #10 do
`plataforma-projetos`.

## Lacunas de contrato nomeadas (sem inventar decisão de produto)

O contrato único entre fatias não fixava, e a costura teve de
nomear: a forma de antes/depois (valor cru vs envelope
`{presente, valor}` do backend), a forma de `diff.problemas`, o
upload por versão e o mapa autor id→nome. A retroalimentação em
`knowledge/processos/fluxo-entre-agentes.md` (seções 3.1 e 3.3, com
teste de contrato em `tests/test_fluxo_entre_agentes.py`) passa a
exigir essas formas no contrato antes do despacho e a declaração de
reuso da base no PR.

## Declaração de reuso, item a item

Lacuna real desta rodada — existiam na base e **não foram
consultados pelos produtores do front**:

- `knowledge/tecnologia/frontend-web.md` — não consultado;
- `knowledge/processos/fluxos/sistema-web-saas.md` — não consultado;
- instruções `frontend-seguranca`
  (`.github/instructions/frontend-seguranca.instructions.md`) — não
  consultadas;
- skill `ifc-web` (`.github/skills/ifc-web`) — não consultada.

Consultado e reaproveitado neste registro no `vtx-core`:

- `knowledge/processos/fluxo-entre-agentes.md` — documento ajustado
  (seções 3.1/3.3 e checklist do Orquestrador);
- `tests/test_fluxo_entre_agentes.py` — padrão de teste de contrato
  existente, estendido com a nova classe;
- `docs/evidencias/vtx-051-piloto-antecipado-2026-12-16.md` — padrão
  de nome e estrutura desta evidência;
- `backlog/2026-12-16.yaml` — entrada existente da VTX-051 unida,
  sem ID repetido;
- `scripts/gerar_roadmap.py` — ROADMAP regenerado pelo gerador,
  nunca à mão;
- `scripts/validar_backlog.py` — validação do backlog.

Produtor não mescla nem revisa o próprio PR; merge só com CI verde
e revisão independente na HEAD exata.
